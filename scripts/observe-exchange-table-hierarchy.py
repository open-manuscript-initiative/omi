"""Partial native table hierarchy and explicit cell-content observations."""
import importlib.util
import json
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("table_media", Path(__file__).with_name("observe-exchange-tables-media.py"))
native = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(native)
W, W14, O, T, X, TB = native.W, native.W14, native.O, native.T, native.X, native.TB
PROFILE = "urn:omi:profile:native-table-hierarchy:0.1.0"
MAX_TABLES, MAX_CELLS, MAX_EVENTS, MAX_TEXT = 256, 4096, 16000, 1000000


def observe(data, fmt):
    base = native.body.extract(data, fmt)
    if fmt == "docx":
        root = native.body.xml(native.body.package(data, ["word/document.xml"])["word/document.xml"])
        root = root.find(W+"body")
        table_tag, row_tag, cell_tags = W+"tbl", W+"tr", {W+"tc"}
    elif fmt == "odt":
        root = native.body.xml(native.body.package(data, ["content.xml"])["content.xml"])
        root = root.find(O+"body/"+O+"text")
        table_tag, row_tag, cell_tags = TB+"table", TB+"table-row", {TB+"table-cell",TB+"covered-table-cell"}
    else:
        root = native.body.xml(data)
        root = root.find("body")
        table_tag, row_tag, cell_tags = "table", "tr", {"td","th"}

    tables, cells = [], []
    diagnostics = {"PARTIAL_HIERARCHY_SCOPE","POSITIONAL_IDS_ONLY","STYLE_CASCADE_NOT_RESOLVED",
                   "RENDERED_DIRECTION_NOT_ASSESSED","GRID_COORDINATES_NOT_ASSESSED","NON_CELL_CONTENT_NOT_ASSESSED"}
    event_count = text_count = 0
    ids = set()

    def bound(value):
        nonlocal text_count
        value = value or ""
        text_count += len(value)
        if len(value)>65536 or text_count>MAX_TEXT:
            raise native.body.ReviewError("RESOURCE_LIMIT")
        return value

    def event(dest, kind, **fields):
        nonlocal event_count
        event_count += 1
        if event_count>MAX_EVENTS:
            raise native.body.ReviewError("RESOURCE_LIMIT")
        dest.append(dict(kind=kind,**fields))

    def attribute(node, name):
        v = node.get(name)
        return bound(v) if v is not None else None

    def identifier(node):
        key = node.get(X+"id") or (node.get("id") if fmt=="jats" else None)
        if key:
            if key in ids:
                diagnostics.add("DUPLICATE_NATIVE_ID")
            ids.add(key)
        return bound(key) if key else None

    def props_word(run):
        prop = run.find(W+"rPr")
        result = {}
        if prop is None:
            return result
        for p in prop:
            name = p.tag.removeprefix(W)
            if name in ("b","i","strike","dstrike","rtl","cs","bCs","iCs"):
                raw = p.get(W+"val","true")
                if raw in ("true","1","on","false","0","off"):
                    result[name] = raw in ("true","1","on")
                else:
                    diagnostics.add("UNSUPPORTED_WORD_BOOLEAN")
            elif name in ("u","vertAlign","rStyle"):
                result[name] = attribute(p,W+"val") or ("single" if name=="u" else "")
            elif name == "lang":
                result["language"] = {k:attribute(p,W+k) for k in ("val","eastAsia","bidi") if p.get(W+k) is not None}
            else:
                diagnostics.add("OTHER_WORD_RUN_PROPERTIES_NOT_ASSESSED")
        return result

    def paragraph(dest,node,parent_table,parent_cell,depth):
        event(dest,"paragraph-start",nativeId=attribute(node,W14+"paraId") if fmt=="docx" else attribute(node,X+"id") or attribute(node,"id"),
              language=attribute(node,X+"lang"))
        if fmt=="docx":
            pp=node.find(W+"pPr")
            if pp is not None:
                for tag in ("pStyle","bidi"):
                    p=pp.find(W+tag)
                    if p is not None:
                        event(dest,"paragraph-property",name=tag,value=attribute(p,W+"val") or ("true" if tag=="bidi" else ""))
        for child in node:
            if fmt=="docx" and child.tag==W+"pPr":
                continue
            walk(child,dest,parent_table,parent_cell,depth+1)
        event(dest,"paragraph-end")

    def walk(node,dest,parent_table,parent_cell,depth):
        if depth>native.body.MAX_DEPTH:
            raise native.body.ReviewError("RESOURCE_LIMIT")
        tag=node.tag
        if tag==table_tag:
            if len(tables)>=MAX_TABLES:
                raise native.body.ReviewError("RESOURCE_LIMIT")
            idx=len(tables)
            rec=dict(tableIndex=idx,parentTableIndex=parent_table,parentCellIndex=parent_cell,nativeId=identifier(node),rowCount=0)
            if fmt=="odt":
                rec["nativeName"]=attribute(node,TB+"name")
            tables.append(rec)
            if dest is not None:
                event(dest,"nested-table",tableIndex=idx)
            if parent_table is not None and parent_cell is None:
                diagnostics.add("NESTED_TABLE_WITHOUT_CELL")
            def rows(container,group=None):
                for child in container:
                    if child.tag==row_tag:
                        row_idx=rec["rowCount"]
                        rec["rowCount"]+=1
                        if rec["rowCount"]>256:
                            raise native.body.ReviewError("RESOURCE_LIMIT")
                        ordinal=0
                        for c in child:
                            if c.tag not in cell_tags:
                                if c.tag!=W+"trPr":
                                    diagnostics.add("OTHER_ROW_CONTENT_NOT_ASSESSED")
                                continue
                            if len(cells)>=MAX_CELLS:
                                raise native.body.ReviewError("RESOURCE_LIMIT")
                            ci=len(cells)
                            cell=dict(cellIndex=ci,tableIndex=idx,rowOrdinal=row_idx,cellOrdinal=ordinal,
                                      rowGroup=group,nativeId=identifier(c),content=[])
                            if fmt=="odt":
                                cell.update(covered=c.tag==TB+"covered-table-cell",
                                            rowRepeat=attribute(child,TB+"number-rows-repeated"),
                                            columnRepeat=attribute(c,TB+"number-columns-repeated"))
                                if cell["rowRepeat"] or cell["columnRepeat"]:
                                    diagnostics.add("REPEATED_CELL_HIERARCHY_NOT_EXPANDED")
                            if fmt=="jats":
                                cell["header"]=c.tag=="th"
                            cells.append(cell)
                            ordinal+=1
                            cell_content(c,cell["content"],idx,ci,depth+1)
                    elif (fmt=="odt" and child.tag in (TB+"table-header-rows",TB+"table-rows",TB+"table-row-group")) or (fmt=="jats" and child.tag in ("thead","tbody","tfoot")):
                        rows(child,child.tag.split("}")[-1])
            rows(node)
            return
        if fmt=="docx" and tag==W+"r":
            if dest is not None:
                event(dest,"run-start",properties=props_word(node))
            for n in node:
                if n.tag==W+"t":
                    if dest is not None:
                        event(dest,"text",text=bound(n.text))
                elif n.tag in (W+"tab",W+"br",W+"cr"):
                    if dest is not None:
                        event(dest,"control",name=n.tag.removeprefix(W),value=attribute(n,W+"type"))
                elif n.tag!=W+"rPr":
                    diagnostics.add("OTHER_WORD_RUN_CONTENT_NOT_ASSESSED")
            if dest is not None:
                event(dest,"run-end")
            return
        if fmt=="docx":
            if tag==W+"p":
                if dest is not None:
                    paragraph(dest,node,parent_table,parent_cell,depth)
                else:
                    for child in node:
                        walk(child,None,parent_table,parent_cell,depth+1)
                return
            if tag in (W+"tcPr",W+"tblPr",W+"tblGrid",W+"trPr",W+"pPr"):
                return
            if dest is not None:
                diagnostics.add("OTHER_WORD_CELL_CONTENT_NOT_ASSESSED")
        else:
            inline = (tag in (T+"span",T+"a",T+"s",T+"tab",T+"line-break") if fmt=="odt" else
                      tag in ("bold","italic","underline","strike","sup","sub","monospace","styled-content","named-content","xref"))
            if dest is not None and inline:
                event(dest,"inline-start",name=tag.split("}")[-1],style=attribute(node,T+"style-name") if fmt=="odt" else attribute(node,"style-type"),
                      language=attribute(node,X+"lang"),direction=attribute(node,"dir"),
                      repeat=attribute(node,T+"c") if fmt=="odt" else None)
            if dest is not None and tag in (T+"p",T+"h","p"):
                event(dest,"paragraph-start",nativeId=attribute(node,X+"id") or attribute(node,"id"),
                      language=attribute(node,X+"lang"),style=attribute(node,T+"style-name"),direction=attribute(node,"dir"))
            if dest is not None and node.text:
                event(dest,"text",text=bound(node.text))
            for child in node:
                walk(child,dest,parent_table,parent_cell,depth+1)
                if dest is not None and child.tail:
                    event(dest,"text",text=bound(child.tail))
            if dest is not None and tag in (T+"p",T+"h","p"):
                event(dest,"paragraph-end")
            if dest is not None and inline:
                event(dest,"inline-end",name=tag.split("}")[-1])
            return
        for child in node:
            walk(child,dest,parent_table,parent_cell,depth+1)

    def cell_content(node,dest,table_index,cell_index,depth):
        # A nested table is a content event, not text in the parent cell.
        if fmt!="docx" and node.text:
            event(dest,"text",text=bound(node.text))
        for child in node:
            walk(child,dest,table_index,cell_index,depth+1)
            if fmt!="docx" and child.tail:
                event(dest,"text",text=bound(child.tail))

    walk(root,None,None,None,0)
    return dict(profile=PROFILE,format=fmt,sourceDigest=base["sourceDigest"],coverage="partial",
                tables=tables,cells=cells,diagnostics=sorted(diagnostics))


def compare(a,b):
    if a.get("profile")!=PROFILE or b.get("profile")!=PROFILE or a.get("format")!=b.get("format"):
        return dict(outcome="indeterminate",diagnostics=["INCOMPATIBLE_OBSERVATION_SCOPE"])
    return dict(outcome="indeterminate",observedDifferences=[k for k in ("tables","cells") if a[k]!=b[k]],
                diagnostics=["PARTIAL_HIERARCHY_SCOPE"])


def main():
    if len(sys.argv)!=3:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        with Path(sys.argv[2]).open("rb") as stream:
            data=stream.read(native.body.MAX_BYTES+1)
        print(json.dumps(observe(data,sys.argv[1]),ensure_ascii=True))
        return 0
    except native.body.ReviewError as error:
        print(json.dumps({"code":str(error)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_UNAVAILABLE"}))
        return 1


if __name__=="__main__":
    sys.exit(main())
