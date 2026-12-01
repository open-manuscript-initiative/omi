"""Hierarchical native Office cells over the formatted visual reference model."""
import importlib.util
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("rich",Path(__file__).with_name("run-exchange-integrated-office-formatted-visual.py"))
rich=importlib.util.module_from_spec(spec)
spec.loader.exec_module(rich)
visual,base,body,ref=rich.visual,rich.base,rich.body,rich.ref
W,O,T,X,TB,S=rich.W,rich.O,rich.T,rich.X,rich.TB,rich.S
hierarchy=visual.load("observe-exchange-table-hierarchy")
MODEL="urn:omi:profile:reference-integrated-office-hierarchical-table-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-office-hierarchical-table-roundtrip:0.1.0"
ERRORS=rich.ERRORS+(hierarchy.native.body.ReviewError,)
PREFIX="OMIHierarchy_"
MAX_DEPTH=4
MAX_BLOCKS=4096

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="cellBlocks"},profile=rich.MODEL)

def lexical(blocks,separator=""):
    return separator.join(rich.text(b["runs"]) for b in blocks if b["kind"]=="paragraph")

def plain_table(t):
    return dict(id=t["id"],rowCount=t["rowCount"],columnCount=t["columnCount"],
                cells=[dict({k:v for k,v in c.items() if k!="blocks"},text=lexical(c["blocks"])) for c in t["cells"]])

def validate(m):
    if not isinstance(m,dict) or set(m)!={"profile",*visual.KEYS,"tables","figures","blockOrder","cellMarks","captions","cellBlocks"} or m["profile"]!=MODEL:
        fail("INVALID_OFFICE_HIERARCHICAL_MODEL")
    visual.prior.old.dump(m)
    rich.validate(primary(m))
    rows=m["cellBlocks"]
    if not isinstance(rows,list) or len(rows)>MAX_BLOCKS:
        fail("RESOURCE_LIMIT")
    inventory={(t["id"],c["row"],c["column"]):(i,j,c["text"]) for i,t in enumerate(m["tables"]) for j,c in enumerate(t["cells"])}
    marked={(r["tableId"],r["row"],r["column"]) for r in m["cellMarks"]}
    nested=[]
    count=runs_count=0
    def blocks(values,depth):
        nonlocal count,runs_count
        if not isinstance(values,list) or not values:
            fail("INVALID_CELL_BLOCKS")
        for b in values:
            count+=1
            if count>MAX_BLOCKS or not isinstance(b,dict):
                fail("INVALID_CELL_BLOCK")
            if b.get("kind")=="paragraph" and set(b)=={"kind","runs"}:
                runs_count+=rich.check_runs(b["runs"])
                if runs_count>4096:
                    fail("RESOURCE_LIMIT")
            elif b.get("kind")=="table" and set(b)=={"kind","table"}:
                table(b["table"],depth+1)
            else:
                fail("UNSUPPORTED_CELL_BLOCK")
        if values[-1]["kind"]!="paragraph":
            fail("CELL_FINAL_PARAGRAPH_REQUIRED")
    def table(t,depth):
        if depth>MAX_DEPTH:
            fail("TABLE_NESTING_LIMIT")
        if not isinstance(t,dict) or set(t)!={"id","rowCount","columnCount","cells"} or not isinstance(t["cells"],list) or len(t["cells"])>4096:
            fail("INVALID_NESTED_TABLE")
        # Reserve preorder identity before descending.
        i=len(nested)
        nested.append(None)
        if len(nested)+len(m["tables"])+len(m["figures"])>128:
            fail("RESOURCE_LIMIT")
        for c in t["cells"]:
            if not isinstance(c,dict) or set(c)!={"row","column","rowSpan","columnSpan","blocks"}:
                fail("INVALID_NESTED_CELL")
            blocks(c["blocks"],depth)
        nested[i]=plain_table(t)
    last=(-1,-1)
    for r in rows:
        if not isinstance(r,dict) or set(r)!={"tableId","row","column","blocks"} or not isinstance(r["tableId"],str) or any(type(r[k]) is not int for k in ("row","column")):
            fail("INVALID_CELL_BLOCK_SLOT")
        key=(r["tableId"],r["row"],r["column"])
        if key not in inventory or key in marked:
            fail("UNKNOWN_OR_CONFLICTING_CELL_SLOT")
        i,j,value=inventory[key]
        if (i,j)<=last:
            fail("INVALID_CELL_BLOCK_ORDER")
        last=(i,j)
        blocks(r["blocks"],1)
        if len(r["blocks"])<2 or lexical(r["blocks"])!=value:
            fail("CELL_BLOCK_TEXT_OR_STRUCTURE_MISMATCH")
    flat=rich.primary(primary(m))
    flat["tables"]=flat["tables"]+nested
    flat["blockOrder"]=flat["blockOrder"]+[t["id"] for t in nested]
    visual.validate(flat)
    return m

def anchors(table,fmt):
    for row,tr in enumerate(table.findall(W+"tr" if fmt=="docx" else TB+"table-row")):
        column=0
        for ordinal,tc in enumerate(tr):
            if fmt=="docx":
                if tc.tag!=W+"tc":
                    fail("UNSUPPORTED_TABLE_CELL")
                props=tc.find(W+"tcPr")
                gs=props.find(W+"gridSpan") if props is not None else None
                vm=props.find(W+"vMerge") if props is not None else None
                raw=gs.get(W+"val","") if gs is not None else "1"
                if not re.fullmatch(r"[1-9][0-9]{0,2}",raw) or int(raw)>256:
                    fail("INVALID_GRID_SPAN")
                if vm is None or vm.get(W+"val")=="restart":
                    yield row,column,ordinal,tc
                column+=int(raw)
            else:
                if tc.tag==TB+"table-cell":
                    yield row,column,ordinal,tc
                elif tc.tag!=TB+"covered-table-cell":
                    fail("UNSUPPORTED_TABLE_CELL")
                column+=1

def style_name(combo):
    return PREFIX+"_".join(combo)

def style_node(combo):
    n=rich.visual_style(combo)
    n.set(S+"name",style_name(combo))
    return n

def paragraph(runs,fmt):
    p=rich.rich_paragraph(runs,fmt)
    if fmt=="odt":
        for n in p.findall(T+"span"):
            n.set(T+"style-name",n.get(T+"style-name").replace(rich.STYLE_PREFIX,PREFIX,1))
    return p

def nested_node(t,fmt):
    n=visual.table_node(plain_table(t),fmt)
    lookup={(c["row"],c["column"]):c["blocks"] for c in t["cells"]}
    for r,c,_,tc in anchors(n,fmt):
        fill(tc,lookup[r,c],fmt)
    return n

def fill(tc,blocks,fmt):
    for n in list(tc):
        if fmt!="docx" or n.tag!=W+"tcPr":
            tc.remove(n)
    for b in blocks:
        tc.append(paragraph(b["runs"],fmt) if b["kind"]=="paragraph" else nested_node(b["table"],fmt))

def combos(m):
    found=set()
    def visit(blocks):
        for b in blocks:
            if b["kind"]=="paragraph":
                found.update(tuple(r["marks"]) for r in b["runs"] if r["marks"])
            else:
                for c in b["table"]["cells"]:
                    visit(c["blocks"])
    for r in m["cellBlocks"]:
        visit(r["blocks"])
    return found

def members(m,fmt,payloads):
    validate(m)
    parts=rich.members(primary(m),fmt,payloads)
    root=base.parse(parts[base.path(fmt)])
    lookup={(r["tableId"],r["row"],r["column"]):r["blocks"] for r in m["cellBlocks"]}
    for t in visual.container(root,fmt).findall(W+"tbl" if fmt=="docx" else TB+"table"):
        for r,c,_,tc in anchors(t,fmt):
            key=(t.get(X+"id"),r,c)
            if key in lookup:
                fill(tc,lookup[key],fmt)
    if fmt=="odt" and combos(m):
        auto=root.find(O+"automatic-styles")
        if auto is None:
            auto=ET.Element(O+"automatic-styles")
            root.insert(0,auto)
        for combo in sorted(combos(m),key=style_name):
            auto.append(style_node(combo))
    parts[base.path(fmt)]=base.base.xml(root)
    return parts

def encode(m,fmt,payloads):
    if fmt not in base.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    try:
        return base.office.archive(members(m,fmt,payloads).items())
    except ERRORS as exc:
        fail(str(exc))

def native_grids(data,fmt):
    observed=visual.native.observe(data,fmt)
    result={}
    try:
        for t in observed["tables"]:
            ident=t["nativeId"]
            if not ident or ident in result:
                fail("DUPLICATE_OR_MISSING_TABLE_ID")
            result[ident]=(visual.grid.word_grid if fmt=="docx" else visual.grid.odt_grid)(t)
    except visual.grid.GridError as exc:
        fail(str(exc))
    return result

def project(data,fmt):
    parts=visual.read_parts(data,fmt)
    projected=dict(parts)
    if base.path(fmt) not in parts:
        fail("MISSING_DOCUMENT_BODY")
    root=base.parse(parts[base.path(fmt)])
    styles={}
    if fmt=="odt":
        auto=root.find(O+"automatic-styles")
        if auto is not None:
            for n in list(auto):
                name=n.get(S+"name","")
                if name.startswith(PREFIX):
                    combo=name[len(PREFIX):].split("_")
                    try:
                        rich.marks.validate_marks(combo)
                    except rich.marks.body.ReviewError as exc:
                        fail(str(exc))
                    if name in styles or not base.base.same(n,style_node(combo)):
                        fail("INVALID_HIERARCHY_STYLE")
                    styles[name]=combo
                    auto.remove(n)
            if not len(auto):
                root.remove(auto)
    grids=native_grids(data,fmt)
    table_tag=W+"tbl" if fmt=="docx" else TB+"table"
    p_tag=W+"p" if fmt=="docx" else T+"p"
    seen=set()
    count=0
    def read_blocks(tc,depth):
        nonlocal count
        values=[]
        for n in tc:
            if fmt=="docx" and n.tag==W+"tcPr":
                continue
            count+=1
            if count>MAX_BLOCKS:
                fail("RESOURCE_LIMIT")
            if n.tag==p_tag:
                values.append(dict(kind="paragraph",runs=rich.read_rich(n,fmt,styles)))
            elif n.tag==table_tag:
                values.append(dict(kind="table",table=read_table(n,depth+1)))
            else:
                fail("UNSUPPORTED_CELL_BLOCK")
        if not values or values[-1]["kind"]!="paragraph":
            fail("CELL_FINAL_PARAGRAPH_REQUIRED")
        return values
    def read_table(n,depth):
        if depth>MAX_DEPTH:
            fail("TABLE_NESTING_LIMIT")
        ident=n.get(X+"id")
        if ident not in grids or ident in seen:
            fail("INVALID_NESTED_TABLE_ID")
        seen.add(ident)
        g=grids[ident]
        lookup={(c["row"],c["column"]):c for c in g["cells"]}
        cells=[]
        for r,c,_,tc in anchors(n,fmt):
            if (r,c) not in lookup:
                fail("GRID_ANCHOR_MISMATCH")
            blocks=read_blocks(tc,depth)
            a=lookup[r,c]
            if lexical(blocks,"\n")!=a["text"]:
                fail("CELL_PARAGRAPH_TEXT_EVIDENCE_MISMATCH")
            cells.append(dict({k:v for k,v in a.items() if k!="text"},blocks=blocks))
        result=dict(id=ident,rowCount=g["rowCount"],columnCount=g["columnCount"],cells=cells)
        if not base.base.same(n,nested_node(result,fmt)):
            fail("UNSUPPORTED_NESTED_TABLE_STRUCTURE")
        return result
    rows=[]
    for t in visual.container(root,fmt).findall(table_tag):
        ident=t.get(X+"id")
        if ident not in grids or ident in seen:
            fail("INVALID_TOP_LEVEL_TABLE_ID")
        seen.add(ident)
        lookup={(c["row"],c["column"]):c for c in grids[ident]["cells"]}
        for r,c,_,tc in anchors(t,fmt):
            content=[n for n in tc if fmt!="docx" or n.tag!=W+"tcPr"]
            if len(content)<=1 and not any(n.tag==table_tag for n in content):
                continue
            blocks=read_blocks(tc,1)
            if (r,c) not in lookup or lexical(blocks,"\n")!=lookup[r,c]["text"]:
                fail("CELL_PARAGRAPH_TEXT_EVIDENCE_MISMATCH")
            rows.append(dict(tableId=ident,row=r,column=c,blocks=blocks))
            for n in content:
                tc.remove(n)
            p=ET.SubElement(tc,p_tag)
            value=lexical(blocks)
            if fmt=="docx" and value:
                ET.SubElement(ET.SubElement(p,W+"r"),W+"t",{X+"space":"preserve"}).text=value
            elif fmt=="odt":
                p.text=value
    if seen!=set(grids):
        fail("UNRESOLVED_TABLE_HIERARCHY")
    projected[base.path(fmt)]=base.base.xml(root)
    return parts,base.office.archive(projected.items()),rows

def reconstruct(m,rows):
    return validate(dict(m,profile=MODEL,cellBlocks=rows))

def decode(data,fmt):
    try:
        parts,projected,rows=project(data,fmt)
        old,payloads=rich.decode(projected,fmt)
        m=reconstruct(old,rows)
        expected=members(m,fmt,payloads)
        if set(expected)!=set(parts):
            fail("UNSUPPORTED_PACKAGE_PART")
        binaries={visual.part_path(p,fmt) for p in payloads}
        for name,raw in parts.items():
            value=expected[name]
            if isinstance(value,str):
                value=value.encode()
            if name=="mimetype" or name in binaries:
                if raw!=value:
                    fail("PACKAGE_BYTE_MISMATCH")
            elif not base.base.same(base.parse(raw),base.parse(value)):
                fail("UNSUPPORTED_HIERARCHICAL_OFFICE_STRUCTURE")
        return m,payloads
    except ERRORS as exc:
        fail(str(exc))

def table_inventory(m):
    overrides={(r["tableId"],r["row"],r["column"]):r["blocks"] for r in m["cellBlocks"]}
    tables=[]
    scopes={}
    def visit(t,parent,nested):
        tables.append(dict(id=t["id"],parent=parent))
        for c in t["cells"]:
            key=(t["id"],c["row"],c["column"])
            blocks=c["blocks"] if nested else overrides.get(key)
            if blocks is None:
                continue
            scopes[key]=blocks
            for b in blocks:
                if b["kind"]=="table":
                    visit(b["table"],key,True)
    for t in m["tables"]:
        visit(t,None,False)
    return tables,scopes

def hierarchy_evidence(data,fmt,m):
    observed=hierarchy.observe(data,fmt)
    expected,scopes=table_inventory(m)
    if len(observed["tables"])!=len(expected):
        fail("TABLE_HIERARCHY_EVIDENCE_MISMATCH")
    root=base.parse(visual.read_parts(data,fmt)[base.path(fmt)])
    tag=W+"tbl" if fmt=="docx" else TB+"table"
    # Convert independent native row/cell ordinals to actual anchor
    # coordinates, respecting Word continuations and ODF covered slots.
    coordinates={}
    for t in root.iter(tag):
        ident=t.get(X+"id")
        for r,c,ordinal,_ in anchors(t,fmt):
            coordinates[ident,r,ordinal]=(ident,r,c)
    ids=[t["nativeId"] for t in observed["tables"]]
    cells={c["cellIndex"]:c for c in observed["cells"]}
    by_key={}
    for c in cells.values():
        key=coordinates.get((ids[c["tableIndex"]],c["rowOrdinal"],c["cellOrdinal"]))
        if key is not None:
            by_key[key]=c
    for a,b in zip(observed["tables"],expected):
        parent=a["parentCellIndex"]
        actual=None
        if parent is not None:
            c=cells[parent]
            actual=coordinates.get((ids[c["tableIndex"]],c["rowOrdinal"],c["cellOrdinal"]))
            if actual is None or a["parentTableIndex"]!=c["tableIndex"]:
                fail("TABLE_PARENT_CELL_EVIDENCE_MISMATCH")
        elif a["parentTableIndex"] is not None:
            fail("TABLE_PARENT_CELL_EVIDENCE_MISMATCH")
        if a["nativeId"]!=b["id"] or actual!=b["parent"]:
            fail("TABLE_HIERARCHY_EVIDENCE_MISMATCH")
    for key,blocks in scopes.items():
        if key not in by_key:
            fail("MISSING_CELL_EVIDENCE")
        events=by_key[key]["content"]
        actual=[("paragraph",None) if e["kind"]=="paragraph-start" else ("table",ids[e["tableIndex"]])
                for e in events if e["kind"] in ("paragraph-start","nested-table")]
        wanted=[(b["kind"],b["table"]["id"] if b["kind"]=="table" else None) for b in blocks]
        if actual!=wanted:
            fail("CELL_BLOCK_ORDER_EVIDENCE_MISMATCH")

def observe(data,fmt):
    m,payloads=decode(data,fmt)
    try:
        _,projected,rows=project(data,fmt)
        old,actual=rich.observe(projected,fmt)
        result=reconstruct(old,rows)
        hierarchy_evidence(data,fmt,m)
    except ERRORS as exc:
        fail(str(exc))
    if result!=m or actual!=payloads:
        fail("HIERARCHICAL_OFFICE_OBSERVATION_MISMATCH")
    return m,payloads

def compare(a,b):
    am,ap=a
    bm,bp=b
    checks=rich.compare((primary(am),ap),(primary(bm),bp))["checks"]
    for k,equal in (("cell-block-content",am["cellBlocks"]==bm["cellBlocks"]),
                    ("table-hierarchy",table_inventory(am)[0]==table_inventory(bm)[0])):
        checks.append(dict(id=k,outcome="pass" if equal else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in base.FORMATS or tf not in base.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    m,payloads=decode(source,sf)
    intermediate=visual.prior.old.dump(dict(document=m,assets=visual.inventory(m,payloads)))
    target=encode(json.loads(intermediate)["document"],tf,payloads)
    tm,tp=decode(target,tf)
    returned=encode(tm,sf,tp)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":intermediate,"target."+tf:target,"returned."+sf:returned}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,forward=forward,backward=backward,roundTrip=roundtrip,
                assetInventory=visual.inventory(m,payloads),
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_HIERARCHICAL_OFFICE_CELLS","FINAL_PARAGRAPH_REQUIRED",
                             "DIRECT_LEXICAL_PROJECTION_EXCLUDES_NESTED_TABLE_TEXT",
                             "NATIVE_POSITIONAL_HIERARCHY_AND_BLOCK_ORDER_EVIDENCE",
                             "NATIVE_GRID_SCAN_SHARED_WITH_DECODER","MARK_SCAN_SHARED_WITH_DECODER",
                             "NO_NESTED_CAPTIONS_IMAGES_OR_CELL_LOCAL_CALLS","NO_EFFECTIVE_LAYOUT",
                             "NATIVE_STANDARD_VALIDATION_NOT_RUN","NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"])
    return report,files

def main():
    if len(sys.argv)!=5:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        _,sf,tf,src,dest=sys.argv
        with Path(src).open("rb") as f:
            raw=f.read(body.MAX_BYTES+1)
        report,files=run(raw,sf,tf)
        out=Path(dest)
        out.mkdir()
        for name,value in files.items():
            with (out/name).open("xb") as f:
                f.write(value)
        with (out/"report.json").open("xb") as f:
            f.write(visual.prior.old.dump(report))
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
