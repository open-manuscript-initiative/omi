"""Bounded native table and media observation for OMI-SPEC-340 (partial evidence)."""
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("exchange_body", Path(__file__).with_name("extract-exchange-body.py"))
body = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(body)
W, W14, O, T, X = body.W, body.W14, body.O, body.T, body.X
TB = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
D = "{urn:oasis:names:tc:opendocument:xmlns:drawing:1.0}"
SVG = "{urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
XL = "{http://www.w3.org/1999/xlink}"
PROFILE = "urn:omi:profile:native-table-media-observation:0.1.0"
LIMIT = 256
MAX_SPAN = 256


def observe(data, fmt):
    base = body.extract(data, fmt)
    tables, media, captions = [], [], []
    diagnostics = {"PARTIAL_TABLE_MEDIA_SCOPE", "LAYOUT_NOT_ASSESSED", "IMAGE_DECODING_NOT_ASSESSED"}
    text_total = 0
    cells_total = 0
    digest_cache = {}

    def bounded(value):
        nonlocal text_total
        value = value or ""
        text_total += len(value)
        if len(value) > body.MAX_TEXT or text_total > 1000000:
            raise body.ReviewError("RESOURCE_LIMIT")
        return value

    def add(collection, value):
        if len(collection) >= LIMIT:
            raise body.ReviewError("RESOURCE_LIMIT")
        collection.append(value)

    def span(raw):
        if raw is None:
            return 1
        if not re.fullmatch(r"[0-9]{1,3}", raw) or not 1 <= int(raw) <= MAX_SPAN:
            raise body.ReviewError("INVALID_OR_UNSUPPORTED_SPAN")
        return int(raw)

    def text(node):
        return "".join(node.itertext()) if node is not None else ""

    def cell(row, value):
        nonlocal cells_total
        cells_total += 1
        if cells_total > 4096:
            raise body.ReviewError("RESOURCE_LIMIT")
        add(row, value)

    def part_digest(path, prefix):
        # Deliberately restrict to uncomplicated package-local paths. No URL decoding,
        # path normalization, external fetching or image parsing.
        if not path or not re.fullmatch(re.escape(prefix) + r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*", path) or any(p in (".","..") for p in path.split("/")):
            diagnostics.add("UNSUPPORTED_MEDIA_TARGET")
            return None
        if path in digest_cache:
            return digest_cache[path]
        content = body.package(data, [], [path]).get(path)
        if content is None:
            diagnostics.add("MISSING_MEDIA_PART")
            digest_cache[path] = None
            return None
        digest_cache[path] = "sha256:" + hashlib.sha256(content).hexdigest()
        return digest_cache[path]

    def table_record(native, rows, **extra):
        add(tables, dict(nativeId=bounded(native), rows=rows, **extra))
        if not native:
            diagnostics.add("TABLE_ID_NOT_AVAILABLE")

    if fmt == "docx":
        parts = body.package(data, ["word/document.xml"], ["word/_rels/document.xml.rels"])
        root = body.xml(parts["word/document.xml"])
        main = root.find(W + "body")
        rels = {}
        if "word/_rels/document.xml.rels" in parts:
            relationships = body.xml(parts["word/_rels/document.xml.rels"])
            if relationships.tag != REL + "Relationships":
                raise body.ReviewError("INVALID_RELATIONSHIP_ROOT")
            for rel in relationships.findall(REL + "Relationship"):
                key = rel.get("Id")
                if not key or key in rels:
                    raise body.ReviewError("DUPLICATE_OR_MISSING_RELATIONSHIP_ID")
                rels[key] = rel
        for table in main.iter(W + "tbl"):
            rows = []
            if any(n is not table for n in table.iter(W + "tbl")):
                diagnostics.add("NESTED_TABLE_STRUCTURE_NOT_ASSESSED")
            for tr in table.findall(W + "tr"):
                row = []
                props = tr.find(W + "trPr")
                if props is not None and any(props.find(W + name) is not None for name in ("gridBefore","gridAfter")):
                    diagnostics.add("WORD_GRID_OFFSETS_NOT_ASSESSED")
                for tc in tr.findall(W + "tc"):
                    props = tc.find(W + "tcPr")
                    gs = props.find(W + "gridSpan") if props is not None else None
                    vm = props.find(W + "vMerge") if props is not None else None
                    hm = props.find(W + "hMerge") if props is not None else None
                    merge = vm.get(W + "val", "continue") if vm is not None else "none"
                    if merge not in ("none","restart","continue"):
                        raise body.ReviewError("INVALID_VERTICAL_MERGE")
                    if hm is not None:
                        diagnostics.add("LEGACY_HORIZONTAL_MERGE_NOT_ASSESSED")
                    value = "\n".join("".join(t.text or "" for t in p.iter(W + "t")) for p in tc.findall(W + "p"))
                    cell(row, dict(text=bounded(value), columnSpan=span(gs.get(W+"val") if gs is not None else None), verticalMerge=merge))
                add(rows, row)
            grid = table.find(W+"tblGrid")
            grid_count = len(grid.findall(W+"gridCol")) if grid is not None else None
            table_record(table.get(X+"id"), rows, declaredGridColumns=grid_count)
        for drawing in main.iter(W+"drawing"):
            prop = next(drawing.iter(WP+"docPr"), None)
            for blip in drawing.iter(A+"blip"):
                rid = blip.get(R+"embed")
                link = blip.get(R+"link")
                rel = rels.get(rid)
                target, digest = "", None
                if link:
                    diagnostics.add("LINKED_MEDIA_NOT_FETCHED")
                if rid and rel is None:
                    diagnostics.add("MISSING_MEDIA_RELATIONSHIP")
                if rel is not None:
                    target = rel.get("Target", "")
                    if rel.get("Type") != R[1:-1]+"/image" or rel.get("TargetMode","Internal") != "Internal":
                        diagnostics.add("UNSUPPORTED_MEDIA_RELATIONSHIP")
                    else:
                        digest = part_digest("word/"+target, "word/media/")
                add(media, dict(nativeId=bounded(prop.get("id") if prop is not None else ""), relationshipId=bounded(rid or link), target=bounded(target), digest=digest, alternativeText=bounded(prop.get("descr") if prop is not None else "")))
        for p in main.iter(W+"p"):
            style = p.find(W+"pPr/"+W+"pStyle")
            if style is not None and style.get(W+"val") == "Caption":
                add(captions, dict(nativeId=bounded(p.get(W14+"paraId")), text=bounded("".join(t.text or "" for t in p.iter(W+"t"))), association="unresolved-style-candidate"))
        diagnostics.add("WORD_VERTICAL_MERGE_TOPOLOGY_NOT_RESOLVED")
        diagnostics.add("WORD_CAPTION_ASSOCIATION_NOT_ASSESSED")
    elif fmt == "odt":
        parts = body.package(data, ["content.xml", "mimetype"])
        root = body.xml(parts["content.xml"])
        main = root.find(O+"body/"+O+"text")
        for table in main.iter(TB+"table"):
            rows = []
            if any(n is not table for n in table.iter(TB+"table")):
                diagnostics.add("NESTED_TABLE_STRUCTURE_NOT_ASSESSED")
            for row in table:
                if row.tag != TB+"table-row":
                    if row.tag in (TB+"table-header-rows",TB+"table-rows",TB+"table-row-group"):
                        diagnostics.add("ODT_ROW_GROUP_NOT_ASSESSED")
                    continue
                cells = []
                for c in row:
                    if c.tag not in (TB+"table-cell",TB+"covered-table-cell"):
                        diagnostics.add("UNSUPPORTED_TABLE_CELL")
                        continue
                    cell(cells, dict(text=bounded("\n".join(text(p) for p in c.findall(T+"p"))),
                                     columnSpan=span(c.get(TB+"number-columns-spanned")),
                                     rowSpan=span(c.get(TB+"number-rows-spanned")),
                                     repeated=span(c.get(TB+"number-columns-repeated")),
                                     covered=c.tag==TB+"covered-table-cell"))
                add(rows, dict(repeated=span(row.get(TB+"number-rows-repeated")), cells=cells))
            table_record(table.get(X+"id") or table.get(TB+"name"), rows)
        for frame in main.iter(D+"frame"):
            for image in frame.findall(D+"image"):
                target = image.get(XL+"href","")
                add(media, dict(nativeId=bounded(frame.get(X+"id") or frame.get(D+"name")), target=bounded(target),
                                digest=part_digest(target,"Pictures/"), alternativeText=bounded(text(frame.find(SVG+"desc"))),
                                title=bounded(text(frame.find(SVG+"title")))))
        diagnostics.add("ODT_CAPTION_ASSOCIATION_NOT_ASSESSED")
        diagnostics.add("ODT_COVERED_CELL_TOPOLOGY_NOT_RESOLVED")
    elif fmt == "jats":
        root = body.xml(data)
        for wrap in root.iter("table-wrap"):
            rows = []
            if len(wrap.findall("table")) != 1:
                diagnostics.add("JATS_MULTIPLE_OR_MISSING_TABLES")
            for table_index, table in enumerate(wrap.findall("table")):
                if any(n is not table for n in table.iter("table")):
                    diagnostics.add("NESTED_TABLE_STRUCTURE_NOT_ASSESSED")
                group_index = 0
                previous_direct = False
                for group in table:
                    if group.tag == "tr":
                        if not previous_direct:
                            group_index += 1
                        previous_direct = True
                        candidates = [(group, "direct")]
                    elif group.tag in ("thead","tbody","tfoot"):
                        group_index += 1
                        previous_direct = False
                        candidates = [(tr,group.tag) for tr in group.findall("tr")]
                    else:
                        previous_direct = False
                        continue
                    for tr, section in candidates:
                        row = []
                        for c in tr:
                            if c.tag not in ("td","th"):
                                diagnostics.add("UNSUPPORTED_TABLE_CELL")
                                continue
                            cell(row, dict(text=bounded(text(c)), columnSpan=span(c.get("colspan")),
                                           rowSpan=span(c.get("rowspan")), header=c.tag=="th"))
                        add(rows, dict(section=section,groupId=f"{table_index}:{group_index}",cells=row))
            if not wrap.findall("table"):
                diagnostics.add("UNSUPPORTED_TABLE_REPRESENTATION")
            table_record(wrap.get("id"),rows,caption=bounded(text(wrap.find("caption"))))
        for fig in root.iter("fig"):
            native = fig.get("id")
            caption = fig.find("caption")
            if caption is not None:
                add(captions,dict(nativeId=bounded(native),text=bounded(text(caption)),association="figure"))
            for graphic in fig.findall("graphic"):
                add(media,dict(nativeId=bounded(native),target=bounded(graphic.get(XL+"href")),digest=None,
                               alternativeText=bounded(text(graphic.find("alt-text")) or text(fig.find("alt-text")))))
        diagnostics.add("JATS_EXTERNAL_ASSET_BYTES_NOT_ASSESSED")
        diagnostics.add("JATS_ROWSPAN_TOPOLOGY_NOT_RESOLVED")
    else:
        raise body.ReviewError("UNSUPPORTED_FORMAT")
    return dict(profile=PROFILE,format=fmt,sourceDigest=base["sourceDigest"],coverage="partial",
                tables=tables,media=media,captions=captions,diagnostics=sorted(diagnostics))


def compare_observations(a,b):
    if a.get("profile")!=PROFILE or b.get("profile")!=PROFILE or a.get("format")!=b.get("format"):
        return dict(outcome="indeterminate",diagnostics=["INCOMPATIBLE_OBSERVATION_SCOPE"])
    return dict(outcome="indeterminate",observedDifferences=[k for k in ("tables","media","captions") if a[k]!=b[k]],
                diagnostics=["PARTIAL_TABLE_MEDIA_SCOPE"])


def main():
    if len(sys.argv)!=3:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        with Path(sys.argv[2]).open("rb") as stream:
            data=stream.read(body.MAX_BYTES+1)
        print(json.dumps(observe(data,sys.argv[1]),ensure_ascii=True))
        return 0
    except body.ReviewError as error:
        print(json.dumps({"code":str(error)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_UNAVAILABLE"}))
        return 1


if __name__=="__main__":
    sys.exit(main())
