"""Restricted native EPUB/IDML tables integrated with the note/citation model."""
import importlib.util
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("publication_note_citations",Path(__file__).with_name("run-exchange-integrated-publication-note-citations.py"))
previous=importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
base,pub,notes,body,H=previous.base,previous.pub,previous.notes,previous.body,previous.H
MODEL="urn:omi:profile:reference-integrated-publication-table-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-publication-table-roundtrip:0.1.0"
ERRORS=previous.ERRORS
ID=re.compile(r"omi-table-[a-zA-Z0-9]{1,32}\Z")
PARA="ParagraphStyleRange"
CHAR="CharacterStyleRange"
PSTYLE={"AppliedParagraphStyle":"ParagraphStyle/$ID/[No paragraph style]"}
CSTYLE={"AppliedCharacterStyle":"CharacterStyle/$ID/[No character style]"}

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="tables"},profile=previous.MODEL)

def validate(m):
    if not isinstance(m,dict) or set(m)!={"profile","records","notes","bibliography","citations","callOrder","noteCitations","tables"} or m["profile"]!=MODEL:
        fail("INVALID_PUBLICATION_TABLE_MODEL")
    previous.validate(primary(m))
    rows=m["tables"]
    if not isinstance(rows,list) or len(rows)>32:
        fail("TABLE_LIMIT")
    order={r["id"]:i for i,r in enumerate(m["records"])}
    ids={r["id"] for r in m["records"]+m["notes"]+m["bibliography"]}
    last=-1
    count=chars=0
    for t in rows:
        if not isinstance(t,dict) or set(t)!={"id","after","headerRows","rows"}:
            fail("INVALID_TABLE")
        ident,owner,grid,h=t["id"],t["after"],t["rows"],t["headerRows"]
        if not isinstance(ident,str) or not ID.fullmatch(ident) or ident in ids:
            fail("INVALID_TABLE_ID")
        ids.add(ident)
        if not isinstance(owner,str) or owner not in order or order[owner]<last:
            fail("INVALID_TABLE_ORDER")
        last=order[owner]
        if not isinstance(grid,list) or not 1<=len(grid)<=32 or type(h) is not int or not 0<=h<len(grid):
            fail("INVALID_TABLE_GRID")
        if not isinstance(grid[0],list) or not 1<=len(grid[0])<=32:
            fail("INVALID_TABLE_GRID")
        width=len(grid[0])
        for row in grid:
            if not isinstance(row,list) or len(row)!=width:
                fail("INVALID_TABLE_GRID")
            for value in row:
                if not isinstance(value,str) or len(value)>4096 or any(ord(x)<32 or 0xD800<=ord(x)<=0xDFFF or ord(x) in (0xFFFE,0xFFFF) for x in value):
                    fail("INVALID_CELL_TEXT")
                count+=1
                chars+=len(value)
        if count>4096 or chars>100000:
            fail("TABLE_LIMIT")
    previous.dump(m)
    return m

def epub_table(t):
    n=ET.Element(H+"table",{"id":t["id"]})
    for start,end,section,tag in ((0,t["headerRows"],"thead","th"),(t["headerRows"],len(t["rows"]),"tbody","td")):
        if start==end:
            continue
        group=ET.SubElement(n,H+section)
        for row in t["rows"][start:end]:
            tr=ET.SubElement(group,H+"tr")
            for value in row:
                ET.SubElement(tr,H+tag,{"scope":"col"} if tag=="th" else {}).text=value
    return n

def idml_table(t):
    ident=t["id"]
    grid=t["rows"]
    p=ET.Element(PARA,PSTYLE)
    ch=ET.SubElement(p,CHAR,CSTYLE)
    n=ET.SubElement(ch,"Table",dict(Self=ident,HeaderRowCount=str(t["headerRows"]),FooterRowCount="0",
        BodyRowCount=str(len(grid)-t["headerRows"]),ColumnCount=str(len(grid[0])),AppliedTableStyle="TableStyle/$ID/[Basic Table]"))
    for i in range(len(grid)):
        ET.SubElement(n,"Row",dict(Self=f"{ident}-r{i}",Name=str(i),SingleRowHeight="24"))
    for j in range(len(grid[0])):
        ET.SubElement(n,"Column",dict(Self=f"{ident}-c{j}",Name=str(j),SingleColumnWidth="72"))
    for i,row in enumerate(grid):
        for j,value in enumerate(row):
            cell=ET.SubElement(n,"Cell",dict(Self=f"{ident}-cell-{j}-{i}",Name=f"{j}:{i}",RowSpan="1",ColumnSpan="1",AppliedCellStyle="CellStyle/$ID/[None]"))
            ET.SubElement(ET.SubElement(ET.SubElement(cell,PARA,PSTYLE),CHAR,CSTYLE),"Content").text=value
    return p

def members(m,fmt):
    validate(m)
    parts=previous.members(primary(m),fmt)
    groups={}
    for t in m["tables"]:
        groups.setdefault(t["after"],[]).append(t)
    if fmt=="epub":
        root=notes.parse(parts[base.TEXT])
        main=root.find(H+"body")
        for p in list(main):
            if p.tag==H+"p":
                for i,t in enumerate(groups.get(p.get("id"),[]),1):
                    main.insert(list(main).index(p)+i,epub_table(t))
        parts[base.TEXT]=pub.xml_bytes(root)
    elif fmt=="idml":
        for owner,tables in groups.items():
            path=base.story_path(owner)
            root=notes.parse(parts[path])
            story=root.find("Story")
            for t in tables:
                story.append(idml_table(t))
            parts[path]=pub.xml_bytes(root)
    else:
        fail("UNSUPPORTED_ROUTE")
    return parts

def encode(m,fmt):
    return pub.office.archive(members(m,fmt).items())

def read_epub(n,owner):
    grid=[]
    h=0
    for g in n:
        if g.tag not in (H+"thead",H+"tbody"):
            fail("UNSUPPORTED_TABLE_GROUP")
        for tr in g:
            if tr.tag!=H+"tr":
                fail("INVALID_TABLE_ROW")
            row=[]
            for c in tr:
                if c.tag!=(H+"th" if g.tag==H+"thead" else H+"td") or len(c):
                    fail("UNSUPPORTED_CELL_CONTENT")
                row.append(c.text or "")
            grid.append(row)
            if g.tag==H+"thead":
                h+=1
    return dict(id=n.get("id"),after=owner,headerRows=h,rows=grid)

def bounded_int(value,lo,hi):
    if not isinstance(value,str) or not re.fullmatch(r"[0-9]{1,2}",value):
        fail("INVALID_TABLE_COUNT")
    v=int(value)
    if not lo<=v<=hi:
        fail("INVALID_TABLE_COUNT")
    return v

def read_idml(n,owner):
    h=bounded_int(n.get("HeaderRowCount"),0,31)
    b=bounded_int(n.get("BodyRowCount"),1,32)
    width=bounded_int(n.get("ColumnCount"),1,32)
    if h+b>32:
        fail("TABLE_LIMIT")
    grid=[]
    cells=n.findall("Cell")
    if len(cells)!=(h+b)*width:
        fail("INVALID_TABLE_CELL_COUNT")
    for i in range(h+b):
        row=[]
        for j in range(width):
            c=cells[i*width+j]
            v=c.find(PARA+"/"+CHAR+"/Content")
            if c.get("Name")!=f"{j}:{i}" or v is None or len(v):
                fail("INVALID_TABLE_CELL")
            row.append(v.text or "")
        grid.append(row)
    return dict(id=n.get("Self"),after=owner,headerRows=h,rows=grid)

def project(data,fmt):
    if fmt not in pub.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    parts=pub.read_members(data)
    result=dict(parts)
    tables=[]
    if fmt=="epub":
        root=notes.parse(parts[base.TEXT])
        main=root.find(H+"body")
        if main is None:
            fail("MISSING_DOCUMENT_BODY")
        owner=None
        for n in list(main):
            if n.tag==H+"p":
                owner=n.get("id")
            elif n.tag==H+"table":
                if owner is None:
                    fail("INVALID_TABLE_POSITION")
                tables.append(read_epub(n,owner))
                main.remove(n)
            else:
                owner=None
        result[base.TEXT]=pub.xml_bytes(root)
    else:
        design=notes.parse(parts[base.DESIGN])
        seen=set()
        for d in design.findall(base.I+"Story"):
            path=d.get("src")
            if path in seen or path not in parts:
                fail("INVALID_STORY_INVENTORY")
            seen.add(path)
            root=notes.parse(parts[path])
            story=root.find("Story")
            if story is None:
                fail("MISSING_STORY")
            for p in list(story):
                n=p.find(CHAR+"/Table") if p.tag==PARA else None
                if n is not None:
                    tables.append(read_idml(n,story.get("Self")))
                    story.remove(p)
            result[path]=pub.xml_bytes(root)
    if len(tables)>32:
        fail("TABLE_LIMIT")
    return parts,pub.office.archive(result.items()),tables

def reconstruct(m,tables):
    return validate(dict(m,profile=MODEL,tables=tables))

def decode(data,fmt):
    try:
        parts,projected,tables=project(data,fmt)
        m=reconstruct(previous.decode(projected,fmt),tables)
        expected=members(m,fmt)
        if set(parts)!=set(expected):
            fail("UNSUPPORTED_PACKAGE_PART")
        for path,raw in parts.items():
            if path=="mimetype":
                if raw!=expected[path]:
                    fail("INVALID_PACKAGE_TYPE")
            elif not pub.same(notes.parse(raw),notes.parse(expected[path])):
                fail("UNSUPPORTED_PUBLICATION_TABLE_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))
    except (KeyError,TypeError,AttributeError,IndexError,ValueError,RecursionError):
        fail("INVALID_PUBLICATION_TABLE_STRUCTURE")

def observe(data,fmt):
    m=decode(data,fmt)
    _,projected,tables=project(data,fmt)
    if reconstruct(previous.observe(projected,fmt),tables)!=m:
        fail("TABLE_OBSERVATION_MISMATCH")
    return m

def compare(a,b):
    checks=previous.compare(primary(a),primary(b))["checks"]
    checks.append(dict(id="ordered-native-tables",outcome="pass" if a["tables"]==b["tables"] else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in pub.FORMATS or tf not in pub.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    m=decode(source,sf)
    raw=previous.dump(m)
    target=encode(json.loads(raw),tf)
    returned=encode(decode(target,tf),sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    f,r,rt=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":raw,"target."+tf:target,"returned."+sf:returned}
    return dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
        fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (f,r,rt)) else "fail",
        sourceFormat=sf,targetFormat=tf,forward=f,backward=r,roundTrip=rt,tableCount=len(m["tables"]),
        artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(raw),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
        diagnostics=["RESTRICTED_NATIVE_RECTANGULAR_TABLES","TABLE_SCAN_SHARED_WITH_DECODER","FIXED_IDML_TRACK_SIZES_NOT_LAYOUT_EQUIVALENCE","NO_SPANS_OR_CELL_FORMATTING","NO_NATIVE_APPLICATION_OR_STANDARD_VALIDATION","NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"]),files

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
            f.write(previous.dump(report))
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
