"""Hierarchical native EPUB/IDML cell tables, including nested spans and marks."""
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("formatted_cells",Path(__file__).with_name("run-exchange-integrated-publication-formatted-cells.py"))
previous=importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
spans=previous.previous
tables=previous.tables
base,pub,notes,body,H=previous.base,previous.pub,previous.notes,previous.body,previous.H
PARA,CHAR=previous.PARA,previous.CHAR
MODEL="urn:omi:profile:reference-integrated-publication-nested-table-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-publication-nested-table-roundtrip:0.1.0"
ERRORS=previous.ERRORS
MAX_DEPTH=4
MAX_NESTED=32

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="nestedTables"},profile=previous.MODEL)

def grouped(rows):
    out={}
    for v in rows:
        key=(v["parentTableId"],v["row"],v["column"])
        out.setdefault(key,{}).setdefault(v["afterParagraph"],[]).append(v)
    return out

def validate(m):
    if not isinstance(m,dict) or m.get("profile")!=MODEL or "nestedTables" not in m:
        fail("INVALID_NESTED_TABLE_MODEL")
    first=primary(m)
    previous.validate(first)
    rows=m["nestedTables"]
    if not isinstance(rows,list) or len(rows)>MAX_NESTED:
        fail("NESTED_TABLE_LIMIT")
    known={t["id"]:1 for t in m["tables"]}
    ps={(v["tableId"],v["row"],v["column"]):v["paragraphs"] for v in m["cellParagraphs"]}
    flat=dict(first,tables=list(first["tables"]),tableSpans=list(first["tableSpans"]),cellParagraphs=list(first["cellParagraphs"]))
    for v in rows:
        if not isinstance(v,dict) or set(v)!={"parentTableId","row","column","afterParagraph","table","tableSpans","cellParagraphs"}:
            fail("INVALID_NESTED_TABLE")
        parent,r,c,after=(v[k] for k in ("parentTableId","row","column","afterParagraph"))
        if not isinstance(parent,str) or parent not in known or any(type(x) is not int for x in (r,c,after)):
            fail("INVALID_NESTED_TABLE_PARENT")
        if known[parent]>=MAX_DEPTH:
            fail("TABLE_NESTING_LIMIT")
        key=(parent,r,c)
        if key not in ps or not 0<=after<=len(ps[key]):
            fail("NESTED_TABLE_REQUIRES_EXPLICIT_PARAGRAPHS")
        t=v["table"]
        if not isinstance(t,dict) or set(t)!={"id","headerRows","rows"} or not isinstance(t["id"],str) or not tables.ID.fullmatch(t["id"]) or t["id"] in known:
            fail("INVALID_NESTED_TABLE_ID")
        ident=t["id"]
        known[ident]=known[parent]+1
        flat["tables"].append(dict(t,after=first["records"][-1]["id"]))
        for name in ("tableSpans","cellParagraphs"):
            items=v[name]
            if not isinstance(items,list) or len(items)>4096 or any(not isinstance(x,dict) or x.get("tableId")!=ident for x in items):
                fail("INVALID_NESTED_LOCAL_INVENTORY")
            flat[name].extend(items)
        # Reuse the exact earlier global identity, topology, text and budget
        # validation before admitting this table as a host.
        previous.validate(flat)
        for x in v["cellParagraphs"]:
            ps[ident,x["row"],x["column"]]=x["paragraphs"]
    lookup=grouped(rows)
    order=[]
    def visit(ident):
        for key in sorted(k for k in lookup if k[0]==ident):
            for boundary in sorted(lookup[key]):
                for v in lookup[key][boundary]:
                    order.append(v)
                    visit(v["table"]["id"])
    for t in m["tables"]:
        visit(t["id"])
    if order!=rows:
        fail("INVALID_NESTED_TABLE_PREORDER")
    previous.previous.previous.dump(m)
    return m

def nested_node(v,fmt,lookup):
    t=v["table"]
    wrapper=None
    if fmt=="epub":
        n=tables.epub_table(t)
    else:
        wrapper=tables.idml_table(t)
        n=wrapper.find(CHAR+"/Table")
    spans.apply(n,fmt,v["tableSpans"])
    selected={(r["row"],r["column"]):r["paragraphs"] for r in v["cellParagraphs"]}
    for r,c,cell in previous.cells(n,fmt):
        if (r,c) in selected:
            previous.replace(cell,fmt,selected[r,c])
        insert(cell,fmt,lookup.get((t["id"],r,c),{}),lookup)
    return n if fmt=="epub" else wrapper

def insert(cell,fmt,boundaries,lookup):
    if not boundaries:
        return
    original=list(cell)
    inserted=0
    for i in sorted(boundaries):
        for v in boundaries[i]:
            cell.insert(i+inserted,nested_node(v,fmt,lookup))
            inserted+=1

def members(m,fmt):
    validate(m)
    parts=previous.members(primary(m),fmt)
    lookup=grouped(m["nestedTables"])
    for path,root,nodes in spans.locations(parts,fmt):
        changed=False
        for _,n,ident in nodes:
            for r,c,cell in previous.cells(n,fmt):
                boundaries=lookup.get((ident,r,c),{})
                if boundaries:
                    insert(cell,fmt,boundaries,lookup)
                    changed=True
        if changed:
            parts[path]=pub.xml_bytes(root)
    return parts

def encode(m,fmt):
    return pub.office.archive(members(m,fmt).items())

def nested_child(n,fmt):
    if fmt=="epub":
        return n if n.tag==H+"table" else None
    return n.find(CHAR+"/Table") if n.tag==PARA else None

def project(data,fmt):
    parts=pub.read_members(data)
    result=dict(parts)
    found=[]
    seen=set()
    cells_count=0
    def scan(n,ident,depth,nested=False):
        nonlocal cells_count
        if depth>MAX_DEPTH:
            fail("TABLE_NESTING_LIMIT")
        if not isinstance(ident,str) or not tables.ID.fullmatch(ident) or ident in seen:
            fail("INVALID_NESTED_TABLE_ID")
        seen.add(ident)
        local=[]
        changed=False
        for r,c,cell in previous.cells(n,fmt):
            cells_count+=1
            if cells_count>4096:
                fail("NESTED_CELL_LIMIT")
            after=0
            had_child=False
            for child in list(cell):
                inner=nested_child(child,fmt)
                if inner is None:
                    after+=1
                    continue
                if len(found)>=MAX_NESTED:
                    fail("NESTED_TABLE_LIMIT")
                child_id=inner.get("id" if fmt=="epub" else "Self")
                record=dict(parentTableId=ident,row=r,column=c,afterParagraph=after)
                found.append(record)
                t,ss,ps,_=scan(inner,child_id,depth+1,True)
                record.update(table=t,tableSpans=ss,cellParagraphs=ps)
                cell.remove(child)
                had_child=changed=True
            if nested or had_child:
                paragraphs=previous.read(cell,fmt)
                if had_child and paragraphs is None:
                    fail("NESTED_TABLE_REQUIRES_EXPLICIT_PARAGRAPHS")
                if nested and paragraphs is not None:
                    local.append(dict(tableId=ident,row=r,column=c,paragraphs=paragraphs))
                    previous.plain_cell(cell,fmt,previous.text(paragraphs))
        if not nested:
            return None,None,None,changed
        header,grid,ss=(spans.read_epub(n,ident) if fmt=="epub" else spans.read_idml(n,ident))
        return dict(id=ident,headerRows=header,rows=grid),ss,local,changed
    for path,root,nodes in spans.locations(parts,fmt):
        changed=False
        for _,n,ident in nodes:
            _,_,_,modified=scan(n,ident,1)
            changed|=modified
        if changed:
            result[path]=pub.xml_bytes(root)
    return parts,pub.office.archive(result.items()),found

def reconstruct(m,rows):
    return validate(dict(m,profile=MODEL,nestedTables=rows))

def decode(data,fmt):
    try:
        parts,projected,rows=project(data,fmt)
        m=reconstruct(previous.decode(projected,fmt),rows)
        expected=members(m,fmt)
        if set(parts)!=set(expected):
            fail("UNSUPPORTED_PACKAGE_PART")
        for path,raw in parts.items():
            if path=="mimetype" or path.startswith("EPUB/images/"):
                if raw!=expected[path]:
                    fail("ASSET_OR_PACKAGE_MISMATCH")
            elif not pub.same(notes.parse(raw),notes.parse(expected[path])):
                fail("UNSUPPORTED_NESTED_TABLE_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))
    except (KeyError,TypeError,AttributeError,IndexError,ValueError,RecursionError):
        fail("INVALID_NESTED_TABLE_STRUCTURE")

def observe(data,fmt):
    m=decode(data,fmt)
    _,projected,rows=project(data,fmt)
    if reconstruct(previous.observe(projected,fmt),rows)!=m:
        fail("NESTED_TABLE_OBSERVATION_MISMATCH")
    return m

def compare(a,b):
    checks=previous.compare(primary(a),primary(b))["checks"]
    checks.append(dict(id="nested-table-hierarchy",outcome="pass" if a["nestedTables"]==b["nestedTables"] else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in pub.FORMATS or tf not in pub.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    m=decode(source,sf)
    raw=previous.previous.previous.dump(m)
    target=encode(json.loads(raw),tf)
    returned=encode(decode(target,tf),sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    f,r,rt=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":raw,"target."+tf:target,"returned."+sf:returned}
    return dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
        fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (f,r,rt)) else "fail",
        sourceFormat=sf,targetFormat=tf,forward=f,backward=r,roundTrip=rt,nestedTableCount=len(m["nestedTables"]),
        artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(raw),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
        diagnostics=["RESTRICTED_NATIVE_NESTED_TABLE_HIERARCHY","NESTED_SCAN_SHARED_WITH_DECODER",
            "NO_CELL_LOCAL_MEDIA_OR_REFERENCE_CALLS","NO_NATIVE_APPLICATION_OR_STANDARD_VALIDATION","NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"]),files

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
            f.write(previous.previous.previous.dump(report))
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
