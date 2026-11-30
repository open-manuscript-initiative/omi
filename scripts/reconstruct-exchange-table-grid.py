"""Bounded rectangular cell-grid reconstruction for native exchange observations."""
import importlib.util
import json
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("table_media", Path(__file__).with_name("observe-exchange-tables-media.py"))
native = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(native)
PROFILE = "urn:omi:profile:native-table-topology:0.1.0"
MAX_AXIS = 256
MAX_SLOTS = 16384
MAX_EXPANDED_TEXT = 1000000
MAX_REPORT_SLOTS = 65536
UNSUPPORTED = {
    "NESTED_TABLE_STRUCTURE_NOT_ASSESSED", "WORD_GRID_OFFSETS_NOT_ASSESSED",
    "LEGACY_HORIZONTAL_MERGE_NOT_ASSESSED", "ODT_ROW_GROUP_NOT_ASSESSED",
    "UNSUPPORTED_TABLE_CELL", "UNSUPPORTED_TABLE_REPRESENTATION",
    "JATS_MULTIPLE_OR_MISSING_TABLES",
}


class GridError(ValueError):
    def __init__(self, code, outcome="indeterminate"):
        super().__init__(code)
        self.outcome = outcome


def require(condition, code, outcome="indeterminate"):
    if not condition:
        raise GridError(code, outcome)


class Grid:
    def __init__(self):
        self.anchors = []
        self.occupied = {}
        self.text_size = 0

    def place(self, r, c, rs, cs, value, header=None):
        require(0 <= r < MAX_AXIS and 0 <= c < MAX_AXIS and
                1 <= rs <= MAX_AXIS-r and 1 <= cs <= MAX_AXIS-c, "GRID_RESOURCE_LIMIT")
        require(len(self.occupied)+rs*cs <= MAX_SLOTS, "GRID_RESOURCE_LIMIT")
        coords = [(i,j) for i in range(r,r+rs) for j in range(c,c+cs)]
        require(not any(p in self.occupied for p in coords), "OVERLAPPING_CELLS", "invalid")
        self.text_size += len(value)
        require(self.text_size <= MAX_EXPANDED_TEXT, "GRID_RESOURCE_LIMIT")
        cell = dict(row=r,column=c,rowSpan=rs,columnSpan=cs,text=value)
        if header is not None:
            cell["header"] = header
        index = len(self.anchors)
        self.anchors.append(cell)
        for p in coords:
            self.occupied[p] = index
        return index

    def extend(self, r, c, width, index):
        anchor = self.anchors[index]
        require(anchor["column"]==c and anchor["columnSpan"]==width and
                anchor["row"]+anchor["rowSpan"]==r, "WORD_MERGE_SPAN_MISMATCH", "invalid")
        require(r < MAX_AXIS and c+width <= MAX_AXIS and
                len(self.occupied)+width <= MAX_SLOTS, "GRID_RESOURCE_LIMIT")
        require(not any((r,j) in self.occupied for j in range(c,c+width)), "OVERLAPPING_CELLS", "invalid")
        for j in range(c,c+width):
            self.occupied[r,j] = index
        anchor["rowSpan"] += 1

    def finish(self, height, width=None):
        require(height > 0 and self.occupied, "EMPTY_TABLE_NOT_ASSESSED")
        inferred = max(c for _,c in self.occupied)+1
        width = inferred if width is None else width
        require(1 <= width <= MAX_AXIS and height <= MAX_AXIS and height*width <= MAX_SLOTS,
                "GRID_RESOURCE_LIMIT")
        require(all(r<height and c<width for r,c in self.occupied), "SPAN_OUTSIDE_GRID", "invalid")
        require(len(self.occupied)==height*width, "NON_RECTANGULAR_GRID_NOT_ASSESSED")
        return dict(rowCount=height,columnCount=width,cells=self.anchors)


def word_grid(table):
    width = table["declaredGridColumns"]
    require(isinstance(width,int) and 1<=width<=MAX_AXIS, "WORD_DECLARED_GRID_REQUIRED")
    g = Grid()
    previous = {}
    for r,row in enumerate(table["rows"]):
        c = 0
        current = {}
        for cell in row:
            cs = cell["columnSpan"]
            require(c+cs<=width, "WORD_GRID_WIDTH_EXCEEDED")
            merge = cell["verticalMerge"]
            if merge=="continue":
                require(c in previous, "WORD_ORPHAN_VERTICAL_MERGE", "invalid")
                require(not cell["text"], "WORD_CONTINUATION_CONTENT_NOT_ASSESSED")
                index = previous[c]
                g.extend(r,c,cs,index)
                current[c] = index
            else:
                index = g.place(r,c,1,cs,cell["text"])
                if merge=="restart":
                    current[c] = index
            c += cs
        require(c==width, "WORD_INCOMPLETE_ROW_NOT_ASSESSED")
        previous = current
    return g.finish(len(table["rows"]),width)


def odt_grid(table):
    g = Grid()
    r = 0
    for row in table["rows"]:
        require(r+row["repeated"]<=MAX_AXIS, "GRID_RESOURCE_LIMIT")
        for _ in range(row["repeated"]):
            c = 0
            for cell in row["cells"]:
                require(c+cell["repeated"]<=MAX_AXIS, "GRID_RESOURCE_LIMIT")
                for _ in range(cell["repeated"]):
                    if cell["covered"]:
                        require((r,c) in g.occupied, "ODT_ORPHAN_COVERED_CELL", "invalid")
                        require(not cell["text"] and cell["rowSpan"]==1 and cell["columnSpan"]==1,
                                "ODT_COVERED_CONTENT_NOT_ASSESSED")
                    else:
                        g.place(r,c,cell["rowSpan"],cell["columnSpan"],cell["text"])
                    c += 1
            require(c>0, "EMPTY_ROW_NOT_ASSESSED")
            # Every covered slot in this row must be explicitly represented.
            require(all(j<c for i,j in g.occupied if i==r), "ODT_MISSING_COVERED_CELL", "invalid")
            r += 1
    return g.finish(r)


def jats_grid(table):
    g = Grid()
    rows = table["rows"]
    for r,row in enumerate(rows):
        c = 0
        for cell in row["cells"]:
            while (r,c) in g.occupied:
                c += 1
            rs,cs = cell["rowSpan"],cell["columnSpan"]
            require(r+rs<=len(rows), "SPAN_OUTSIDE_GRID", "invalid")
            require(all(rows[i]["groupId"]==row["groupId"] for i in range(r,r+rs)),
                    "JATS_SPAN_CROSSES_ROW_GROUP", "invalid")
            g.place(r,c,rs,cs,cell["text"],cell["header"])
            c += cs
    return g.finish(len(rows))


def reconstruct(data, fmt):
    report = native.observe(data,fmt)
    tables = []
    report_slots = 0
    report_text = 0
    blocked = sorted(UNSUPPORTED.intersection(report["diagnostics"]))
    for index,table in enumerate(report["tables"]):
        item = dict(tableIndex=index,nativeId=table["nativeId"])
        if blocked:
            item.update(outcome="indeterminate",diagnostics=blocked)
        else:
            try:
                grid = {"docx":word_grid,"odt":odt_grid,"jats":jats_grid}[fmt](table)
                report_slots += grid['rowCount']*grid['columnCount']
                report_text += sum(len(c['text']) for c in grid['cells'])
                if report_slots > MAX_REPORT_SLOTS or report_text > MAX_EXPANDED_TEXT:
                    raise native.body.ReviewError('RESOURCE_LIMIT')
                item.update(outcome="resolved-within-scope",grid=grid,diagnostics=[])
            except GridError as error:
                item.update(outcome=error.outcome,diagnostics=[str(error)])
        tables.append(item)
    outcome = ("invalid" if any(t["outcome"]=="invalid" for t in tables) else
               "indeterminate" if not tables or blocked or any(t["outcome"]!="resolved-within-scope" for t in tables)
               else "resolved-within-scope")
    return dict(profile=PROFILE,format=fmt,sourceDigest=report["sourceDigest"],outcome=outcome,
                coverage="partial",tables=tables,diagnostics=blocked)


def compare(a,b):
    """Compare positional grids only; no document or semantic identity claim."""
    if (a.get("profile")!=PROFILE or b.get("profile")!=PROFILE or
            any(x.get("outcome")!="resolved-within-scope" for x in (a,b))):
        return dict(outcome="indeterminate",diagnostics=["UNRESOLVED_GRID"])
    def geometry(report):
        return [dict(rows=t["grid"]["rowCount"],columns=t["grid"]["columnCount"],
                     cells=[{k:c[k] for k in ("row","column","rowSpan","columnSpan","text")}
                            for c in t["grid"]["cells"]]) for t in report["tables"]]
    # Header semantics are not consistently available in all three formats.
    return dict(outcome="indeterminate",observedGeometryAndTextEqual=geometry(a)==geometry(b),
                diagnostics=["POSITIONAL_COMPARISON_ONLY","HEADER_SEMANTICS_NOT_COMPARED"])


def main():
    if len(sys.argv)!=3:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        with Path(sys.argv[2]).open("rb") as stream:
            data=stream.read(native.body.MAX_BYTES+1)
        print(json.dumps(reconstruct(data,sys.argv[1]),ensure_ascii=True))
        return 0
    except native.body.ReviewError as error:
        print(json.dumps({"code":str(error)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_UNAVAILABLE"}))
        return 1


if __name__=="__main__":
    sys.exit(main())
