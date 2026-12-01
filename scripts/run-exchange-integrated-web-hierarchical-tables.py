"""Bounded hierarchical table cells in integrated JATS/HTML reference bundles."""
import copy
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("rich",Path(__file__).with_name("run-exchange-integrated-web-formatted-visual.py"))
rich=importlib.util.module_from_spec(spec)
spec.loader.exec_module(rich)
assets,visual,base,body,marks=rich.assets,rich.visual,rich.base,rich.body,rich.marks
hierarchy=visual.load("observe-exchange-table-hierarchy")
MODEL="urn:omi:profile:reference-integrated-web-hierarchical-table-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-web-hierarchical-table-roundtrip:0.1.0"
ERRORS=rich.ERRORS+(hierarchy.native.body.ReviewError,)
MAX_DEPTH=4
MAX_BLOCKS=4096
MAX_RUNS=4096

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="cellBlocks"},profile=rich.MODEL)

def text(runs):
    return "".join(r["text"] for r in runs)

def direct_text(blocks):
    # Nested content has its own identity and lexical scope.
    return "".join(text(b["runs"]) for b in blocks if b["kind"]=="paragraph")

def validate(m):
    if not isinstance(m,dict) or set(m)!={"profile",*visual.KEYS,"tables","figures","blockOrder","visualMarks","cellBlocks"} or m["profile"]!=MODEL:
        fail("INVALID_HIERARCHICAL_TABLE_DOCUMENT")
    assets.dump(m)
    rich.validate(primary(m))
    rows=m["cellBlocks"]
    if not isinstance(rows,list) or len(rows)>MAX_BLOCKS:
        fail("RESOURCE_LIMIT")
    inventory={key:(i,value) for i,(key,value) in enumerate(rich.slots(m)) if key[1]=="cell"}
    marked={tuple(r["slot"]) for r in m["visualMarks"]}
    nested=[]
    runs_count=blocks_count=0
    def runs(values):
        nonlocal runs_count
        if not isinstance(values,list):
            fail("INVALID_CELL_RUNS")
        previous=None
        for r in values:
            if not isinstance(r,dict) or set(r)!={"text","marks"}:
                fail("INVALID_CELL_RUN")
            visual.lexical(r["text"],empty=False)
            try:
                marks.office.validate_marks(r["marks"])
            except marks.office.body.ReviewError as exc:
                fail(str(exc))
            if previous==r["marks"]:
                fail("NONCANONICAL_ADJACENT_RUNS")
            previous=r["marks"]
            runs_count+=1
            if runs_count>MAX_RUNS:
                fail("RESOURCE_LIMIT")
        return text(values)
    def table(t,depth):
        if depth>MAX_DEPTH:
            fail("TABLE_NESTING_LIMIT")
        if not isinstance(t,dict) or set(t)!={"id","caption","groups"} or not isinstance(t["groups"],list):
            fail("INVALID_NESTED_TABLE")
        plain=dict(id=t["id"],caption=runs(t["caption"]),groups=[])
        nested.append(plain)
        if len(nested)+len(m["tables"])>128:
            fail("RESOURCE_LIMIT")
        for g in t["groups"]:
            if not isinstance(g,dict) or set(g)!={"section","rows"} or not isinstance(g["rows"],list):
                fail("INVALID_NESTED_ROW_GROUP")
            group=dict(section=g["section"],rows=[])
            plain["groups"].append(group)
            for row in g["rows"]:
                if not isinstance(row,list):
                    fail("INVALID_NESTED_ROW")
                cells=[]
                group["rows"].append(cells)
                for c in row:
                    if not isinstance(c,dict) or set(c)!={"header","rowSpan","columnSpan","blocks"}:
                        fail("INVALID_NESTED_CELL")
                    blocks(c["blocks"],depth)
                    cells.append(dict(text=direct_text(c["blocks"]),**{k:c[k] for k in ("header","rowSpan","columnSpan")}))
    def blocks(values,depth):
        nonlocal blocks_count
        if not isinstance(values,list) or not values:
            fail("INVALID_CELL_BLOCKS")
        for b in values:
            blocks_count+=1
            if blocks_count>MAX_BLOCKS:
                fail("RESOURCE_LIMIT")
            if not isinstance(b,dict):
                fail("INVALID_CELL_BLOCK")
            if b.get("kind")=="paragraph" and set(b)=={"kind","runs"}:
                runs(b["runs"])
            elif b.get("kind")=="table" and set(b)=={"kind","table"}:
                table(b["table"],depth+1)
            else:
                fail("UNSUPPORTED_CELL_BLOCK")
    last=-1
    for r in rows:
        if not isinstance(r,dict) or set(r)!={"slot","blocks"} or not isinstance(r["slot"],list):
            fail("INVALID_CELL_BLOCK_SLOT")
        key=r["slot"]
        if len(key)!=5 or not isinstance(key[0],str) or key[1]!="cell" or any(type(i) is not int or i<1 for i in key[2:]):
            fail("INVALID_CELL_BLOCK_SLOT")
        key=tuple(key)
        if key not in inventory or key in marked:
            fail("UNKNOWN_OR_CONFLICTING_CELL_SLOT")
        index,value=inventory[key]
        if index<=last:
            fail("INVALID_CELL_BLOCK_ORDER")
        last=index
        blocks(r["blocks"],1)
        if direct_text(r["blocks"])!=value:
            fail("CELL_BLOCK_TEXT_MISMATCH")
    # Reuse the aggregate identity, row-group, span and resource checks.
    # This is a validation-only inventory, not a native document or block order.
    flat=rich.primary(primary(m))
    flat["tables"]=flat["tables"]+nested
    flat["blockOrder"]=flat["blockOrder"]+[t["id"] for t in nested]
    visual.validate(flat)
    return m

def fill(node,runs,fmt):
    p=marks.paragraph(runs,fmt)
    node.text=p.text
    node.extend(list(p))

def nested_node(t,fmt):
    if fmt=="jats":
        node=ET.Element("table-wrap",{"id":t["id"]})
        caption=ET.SubElement(ET.SubElement(node,"caption"),"p")
        table=ET.SubElement(node,"table")
    else:
        node=table=ET.Element("table",{"id":t["id"]})
        caption=ET.SubElement(table,"caption")
    fill(caption,t["caption"],fmt)
    for g in t["groups"]:
        group=ET.SubElement(table,g["section"])
        for row in g["rows"]:
            tr=ET.SubElement(group,"tr")
            for c in row:
                attrs={}
                for k,attr in (("rowSpan","rowspan"),("columnSpan","colspan")):
                    if c[k]!=1:
                        attrs[attr]=str(c[k])
                cell=ET.SubElement(tr,"th" if c["header"] else "td",attrs)
                fill_blocks(cell,c["blocks"],fmt)
    return node

def fill_blocks(node,blocks,fmt):
    node.text=None
    for ch in list(node):
        node.remove(ch)
    for b in blocks:
        node.append(marks.paragraph(b["runs"],fmt) if b["kind"]=="paragraph" else nested_node(b["table"],fmt))

def encode(m,fmt):
    validate(m)
    root=base.parse(rich.encode(primary(m),fmt),fmt)
    values={tuple(r["slot"]):r["blocks"] for r in m["cellBlocks"]}
    for key,node in rich.native_slots(root,fmt):
        if key in values:
            fill_blocks(node,values[key],fmt)
    return visual.serialize(root,fmt)

def read_runs(n,fmt):
    try:
        return marks.read_runs(rich.wrapper(n),fmt)
    except marks.body.ReviewError as exc:
        fail(str(exc))

def read_nested(n,fmt,depth):
    if depth>MAX_DEPTH:
        fail("TABLE_NESTING_LIMIT")
    table=n.find("table") if fmt=="jats" else n
    caption=n.find("caption/p" if fmt=="jats" else "caption")
    if table is None or caption is None:
        fail("MISSING_NESTED_TABLE_OR_CAPTION")
    result=dict(id=n.get("id"),caption=read_runs(caption,fmt),groups=[])
    for g in table:
        if fmt=="html" and g.tag=="caption":
            continue
        if g.tag not in visual.SECTIONS:
            fail("UNSUPPORTED_ROW_GROUP")
        group=dict(section=g.tag,rows=[])
        result["groups"].append(group)
        for tr in g:
            if tr.tag!="tr":
                fail("UNSUPPORTED_TABLE_ROW")
            row=[]
            group["rows"].append(row)
            for c in tr:
                if c.tag not in ("th","td"):
                    fail("UNSUPPORTED_TABLE_CELL")
                row.append(dict(header=c.tag=="th",rowSpan=visual.span(c,"rowspan"),
                                columnSpan=visual.span(c,"colspan"),blocks=read_blocks(c,fmt,depth)))
    if not base.web.same(n,nested_node(result,fmt)):
        fail("UNSUPPORTED_NESTED_TABLE_STRUCTURE")
    return result

def read_blocks(n,fmt,depth):
    if n.text or not len(n):
        fail("UNSUPPORTED_CELL_BLOCK_CONTENT")
    result=[]
    for ch in n:
        if ch.tail:
            fail("UNSUPPORTED_CELL_BLOCK_TAIL")
        if ch.tag=="p":
            if ch.attrib:
                fail("UNSUPPORTED_CELL_PARAGRAPH_ATTRIBUTES")
            result.append(dict(kind="paragraph",runs=read_runs(ch,fmt)))
        elif ch.tag==("table-wrap" if fmt=="jats" else "table"):
            result.append(dict(kind="table",table=read_nested(ch,fmt,depth+1)))
        else:
            fail("UNSUPPORTED_CELL_BLOCK")
    return result

def project(data,fmt):
    root=base.parse(data,fmt)
    rows=[]
    for key,node in rich.native_slots(root,fmt):
        if key[1]!="cell" or not any(c.tag in ("p","table","table-wrap") for c in node):
            continue
        blocks=read_blocks(node,fmt,1)
        rows.append(dict(slot=list(key),blocks=blocks))
        node.text=direct_text(blocks)
        for c in list(node):
            node.remove(c)
    return visual.serialize(root,fmt),rows

def reconstruct(m,rows):
    return validate(dict(m,profile=MODEL,cellBlocks=rows))

def decode(data,fmt):
    try:
        projected,rows=project(data,fmt)
        m=reconstruct(rich.decode(projected,fmt),rows)
        if not base.web.same(base.parse(data,fmt),base.parse(encode(m,fmt),fmt)):
            fail("UNSUPPORTED_HIERARCHICAL_TABLE_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))

def hierarchy_model(m):
    # Depth-first table inventory, with an explicit parent table and
    # lexical anchor-cell ordinal (not a covered grid coordinate).
    overrides={tuple(r["slot"]):r["blocks"] for r in m["cellBlocks"]}
    records=[]
    def visit(t,parent,cell,nested):
        idx=len(records)
        records.append(dict(id=t["id"],parentTableIndex=parent,parentCellOrdinal=cell))
        ordinal=0
        for gi,g in enumerate(t["groups"],1):
            for ri,row in enumerate(g["rows"],1):
                for ci,c in enumerate(row,1):
                    blocks=c["blocks"] if nested else overrides.get((t["id"],"cell",gi,ri,ci),[])
                    for b in blocks:
                        if b["kind"]=="table":
                            visit(b["table"],idx,ordinal,True)
                    ordinal+=1
    for t in m["tables"]:
        visit(t,None,None,False)
    return records

def hierarchy_evidence(data,m):
    observed=hierarchy.observe(data,"jats")
    expected=hierarchy_model(m)
    if len(observed["tables"])!=len(expected):
        fail("TABLE_HIERARCHY_OBSERVATION_MISMATCH")
    # Existing observer reports positional parent-cell identities.
    # Convert them to ordinals within the observed parent table.
    per_table={}
    cell_ordinals={}
    for c in observed["cells"]:
        ti=c["tableIndex"]
        cell_ordinals[c["cellIndex"]]=per_table.get(ti,0)
        per_table[ti]=per_table.get(ti,0)+1
    for a,b in zip(observed["tables"],expected):
        parent=a["parentCellIndex"]
        if (a["parentTableIndex"],cell_ordinals.get(parent))!=(b["parentTableIndex"],b["parentCellOrdinal"]):
            fail("TABLE_HIERARCHY_OBSERVATION_MISMATCH")

def observe(data,fmt):
    m=decode(data,fmt)
    try:
        projected,rows=project(data,fmt)
        result=reconstruct(rich.observe(projected,fmt),rows)
        if fmt=="jats":
            hierarchy_evidence(data,m)
    except ERRORS as exc:
        fail(str(exc))
    if m!=result:
        fail("HIERARCHICAL_TABLE_OBSERVATION_MISMATCH")
    return result

def compare(a,b):
    checks=rich.compare(primary(a),primary(b))["checks"]
    for k,equal in (("cell-block-content",a["cellBlocks"]==b["cellBlocks"]),
                    ("table-hierarchy",hierarchy_model(a)==hierarchy_model(b))):
        checks.append(dict(id=k,outcome="pass" if equal else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

class Codec:
    validate=staticmethod(validate)
    encode=staticmethod(encode)
    decode=staticmethod(decode)
    observe=staticmethod(observe)
    compare=staticmethod(compare)

def pack(document,fmt,payloads):
    return assets.pack(document,fmt,payloads,codec=Codec)

def unpack(raw,fmt):
    return assets.unpack(raw,fmt,codec=Codec)

def run(source,sf,tf):
    try:
        report,files=assets.run(source,sf,tf,codec=Codec)
    except ERRORS as exc:
        fail(str(exc))
    report["profile"]=PROFILE
    report["diagnostics"].remove("PLAIN_CELL_AND_CAPTION_TEXT_ONLY")
    report["diagnostics"].extend(["RESTRICTED_HIERARCHICAL_CELL_BLOCKS","NESTED_TEXT_SEPARATE_FROM_PARENT_TEXT",
                                  "JATS_POSITIONAL_HIERARCHY_EVIDENCE","HTML_HIERARCHY_SCAN_NOT_INDEPENDENT",
                                  "NO_CELL_LOCAL_CITATIONS_OR_NOTES","NO_EFFECTIVE_LAYOUT"])
    return report,files

def main():
    if len(sys.argv)!=5:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        _,sf,tf,src,dest=sys.argv
        with Path(src).open("rb") as f:
            raw=f.read(assets.MAX_BUNDLE_BYTES+1)
        report,files=run(raw,sf,tf)
        out=Path(dest)
        out.mkdir()
        for name,value in files.items():
            with (out/name).open("xb") as f:
                f.write(value)
        with (out/"report.json").open("xb") as f:
            f.write(assets.dump(report))
        print(json.dumps(report,ensure_ascii=True))
        return 0 if report["fixtureOutcome"]=="pass" else 1
    except ERRORS as exc:
        print(json.dumps({"code":str(exc)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
