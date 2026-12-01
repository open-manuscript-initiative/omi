"""Bounded merged native EPUB/IDML table cells with full-grid projection."""
import importlib.util
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("publication_figures",Path(__file__).with_name("run-exchange-integrated-publication-figures.py"))
previous=importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
tables=previous.previous
base,pub,notes,body,H=previous.base,previous.pub,previous.notes,previous.body,previous.H
MODEL="urn:omi:profile:reference-integrated-publication-table-span-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-publication-table-span-roundtrip:0.1.0"
ERRORS=previous.ERRORS
PARA,CHAR=tables.PARA,tables.CHAR

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="tableSpans"},profile=previous.MODEL)

def cover(occupied,r,c,rs,cs,height,width,header):
    if not (0<=r<height and 0<=c<width and 1<=rs<=height-r and 1<=cs<=width-c):
        fail("SPAN_OUTSIDE_GRID")
    if r<header<r+rs:
        fail("SPAN_CROSSES_HEADER_BOUNDARY")
    coords={(i,j) for i in range(r,r+rs) for j in range(c,c+cs)}
    if coords & occupied:
        fail("OVERLAPPING_TABLE_SPANS")
    occupied.update(coords)
    return coords

def validate(m):
    if not isinstance(m,dict) or m.get("profile")!=MODEL or "tableSpans" not in m:
        fail("INVALID_TABLE_SPAN_MODEL")
    previous.validate(primary(m))
    rows=m["tableSpans"]
    if not isinstance(rows,list) or len(rows)>1024:
        fail("SPAN_LIMIT")
    lookup={t["id"]:(i,t) for i,t in enumerate(m["tables"])}
    occupied={}
    last=(-1,-1,-1)
    for s in rows:
        if not isinstance(s,dict) or set(s)!={"tableId","row","column","rowSpan","columnSpan"}:
            fail("INVALID_TABLE_SPAN")
        ident=s["tableId"]
        if not isinstance(ident,str) or ident not in lookup:
            fail("UNKNOWN_SPAN_TABLE")
        order,t=lookup[ident]
        r,c,rs,cs=(s[k] for k in ("row","column","rowSpan","columnSpan"))
        if any(type(x) is not int for x in (r,c,rs,cs)) or (rs,cs)==(1,1):
            fail("INVALID_TABLE_SPAN")
        point=(order,r,c)
        if point<=last:
            fail("INVALID_TABLE_SPAN_ORDER")
        last=point
        coords=cover(occupied.setdefault(ident,set()),r,c,rs,cs,len(t["rows"]),len(t["rows"][0]),t["headerRows"])
        if any(t["rows"][i][j]!="" for i,j in coords-{(r,c)}):
            fail("NONEMPTY_COVERED_CELL")
    previous.dump(m)
    return m

def locations(parts,fmt):
    if fmt=="epub":
        root=notes.parse(parts[base.TEXT])
        main=root.find(H+"body")
        if main is None:
            fail("MISSING_DOCUMENT_BODY")
        yield base.TEXT,root,[(main,n,n.get("id")) for n in main if n.tag==H+"table"]
    elif fmt=="idml":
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
            nodes=[]
            for p in story:
                ch=p.find(CHAR) if p.tag==PARA else None
                n=ch.find("Table") if ch is not None else None
                if n is not None:
                    nodes.append((ch,n,n.get("Self")))
            if nodes:
                yield path,root,nodes
    else:
        fail("UNSUPPORTED_ROUTE")

def epub_rows(n):
    rows=[]
    h=0
    for g in n:
        if g.tag not in (H+"thead",H+"tbody"):
            fail("UNSUPPORTED_TABLE_GROUP")
        for tr in g:
            if tr.tag!=H+"tr":
                fail("INVALID_TABLE_ROW")
            rows.append(tr)
            if g.tag==H+"thead":
                h+=1
    if not 1<=len(rows)<=32 or not 0<=h<len(rows):
        fail("INVALID_TABLE_GRID")
    return rows,h

def span_maps(rows):
    anchors={}
    covered=set()
    for s in rows:
        r,c,rs,cs=(s[k] for k in ("row","column","rowSpan","columnSpan"))
        anchors[r,c]=(rs,cs)
        covered.update((i,j) for i in range(r,r+rs) for j in range(c,c+cs) if (i,j)!=(r,c))
    return anchors,covered

def apply(n,fmt,rows):
    anchors,covered=span_maps(rows)
    if fmt=="epub":
        trs,_=epub_rows(n)
        for i,tr in enumerate(trs):
            for j,cell in enumerate(list(tr)):
                if (i,j) in covered:
                    tr.remove(cell)
                elif (i,j) in anchors:
                    rs,cs=anchors[i,j]
                    if rs>1:
                        cell.set("rowspan",str(rs))
                    if cs>1:
                        cell.set("colspan",str(cs))
    else:
        for cell in n.findall("Cell"):
            j,i=map(int,cell.get("Name").split(":"))
            if (i,j) in covered:
                n.remove(cell)
            elif (i,j) in anchors:
                rs,cs=anchors[i,j]
                cell.set("RowSpan",str(rs))
                cell.set("ColumnSpan",str(cs))

def members(m,fmt):
    validate(m)
    parts=previous.members(primary(m),fmt)
    grouped={}
    for s in m["tableSpans"]:
        grouped.setdefault(s["tableId"],[]).append(s)
    for path,root,nodes in locations(parts,fmt):
        changed=False
        for parent,n,ident in nodes:
            if ident in grouped:
                apply(n,fmt,grouped[ident])
                changed=True
        if changed:
            parts[path]=pub.xml_bytes(root)
    return parts

def encode(m,fmt):
    return pub.office.archive(members(m,fmt).items())

def span(value):
    return tables.bounded_int(value,1,32)

def row_entry(ident,r,c,rs,cs):
    return dict(tableId=ident,row=r,column=c,rowSpan=rs,columnSpan=cs)

def read_epub(n,ident):
    trs,h=epub_rows(n)
    occupied=set()
    grid=[[""]*32 for _ in trs]
    spans=[]
    for r,tr in enumerate(trs):
        c=0
        for cell in tr:
            while (r,c) in occupied:
                c+=1
            if cell.tag!=H+("th" if r<h else "td") or len(cell):
                fail("UNSUPPORTED_CELL_CONTENT")
            rs=span(cell.get("rowspan","1"))
            cs=span(cell.get("colspan","1"))
            cover(occupied,r,c,rs,cs,len(trs),32,h)
            grid[r][c]=cell.text or ""
            if (rs,cs)!=(1,1):
                spans.append(row_entry(ident,r,c,rs,cs))
            c+=cs
    width=max((c+1 for _,c in occupied),default=0)
    if not width or len(occupied)!=len(trs)*width:
        fail("INCOMPLETE_TABLE_GRID")
    return h,[row[:width] for row in grid],spans

def read_idml(n,ident):
    h=tables.bounded_int(n.get("HeaderRowCount"),0,31)
    b=tables.bounded_int(n.get("BodyRowCount"),1,32)
    width=tables.bounded_int(n.get("ColumnCount"),1,32)
    height=h+b
    if height>32:
        fail("TABLE_LIMIT")
    occupied=set()
    grid=[[""]*width for _ in range(height)]
    spans=[]
    last=(-1,-1)
    for cell in n.findall("Cell"):
        name=cell.get("Name","")
        match=re.fullmatch(r"([0-9]{1,2}):([0-9]{1,2})",name)
        if not match:
            fail("INVALID_CELL_COORDINATE")
        c,r=map(int,match.groups())
        if (r,c)<=last:
            fail("INVALID_CELL_ORDER")
        last=(r,c)
        rs=span(cell.get("RowSpan"))
        cs=span(cell.get("ColumnSpan"))
        cover(occupied,r,c,rs,cs,height,width,h)
        content=cell.find(PARA+"/"+CHAR+"/Content")
        if content is None or len(content):
            fail("UNSUPPORTED_CELL_CONTENT")
        grid[r][c]=content.text or ""
        if (rs,cs)!=(1,1):
            spans.append(row_entry(ident,r,c,rs,cs))
    if len(occupied)!=height*width:
        fail("INCOMPLETE_TABLE_GRID")
    return h,grid,spans

def project(data,fmt):
    parts=pub.read_members(data)
    result=dict(parts)
    spans=[]
    cells=0
    seen=set()
    for path,root,nodes in locations(parts,fmt):
        changed=False
        for parent,n,ident in nodes:
            if not isinstance(ident,str) or not tables.ID.fullmatch(ident) or ident in seen:
                fail("INVALID_TABLE_ID")
            seen.add(ident)
            h,grid,rows=(read_epub(n,ident) if fmt=="epub" else read_idml(n,ident))
            cells+=len(grid)*len(grid[0])
            spans.extend(rows)
            if len(seen)>32 or len(spans)>1024 or cells>4096:
                fail("SPAN_LIMIT")
            if rows:
                t=dict(id=ident,headerRows=h,rows=grid)
                replacement=tables.epub_table(t) if fmt=="epub" else tables.idml_table(t).find(CHAR+"/Table")
                index=list(parent).index(n)
                parent.remove(n)
                parent.insert(index,replacement)
                changed=True
        if changed:
            result[path]=pub.xml_bytes(root)
    return parts,pub.office.archive(result.items()),spans

def reconstruct(m,spans):
    return validate(dict(m,profile=MODEL,tableSpans=spans))

def decode(data,fmt):
    try:
        parts,projected,spans=project(data,fmt)
        m=reconstruct(previous.decode(projected,fmt),spans)
        expected=members(m,fmt)
        if set(parts)!=set(expected):
            fail("UNSUPPORTED_PACKAGE_PART")
        for path,raw in parts.items():
            if path=="mimetype" or path.startswith("EPUB/images/"):
                if raw!=expected[path]:
                    fail("ASSET_OR_PACKAGE_MISMATCH")
            elif not pub.same(notes.parse(raw),notes.parse(expected[path])):
                fail("UNSUPPORTED_PUBLICATION_SPAN_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))
    except (KeyError,TypeError,AttributeError,IndexError,ValueError,RecursionError):
        fail("INVALID_PUBLICATION_SPAN_STRUCTURE")

def observe(data,fmt):
    m=decode(data,fmt)
    _,projected,spans=project(data,fmt)
    if reconstruct(previous.observe(projected,fmt),spans)!=m:
        fail("SPAN_OBSERVATION_MISMATCH")
    return m

def compare(a,b):
    checks=previous.compare(primary(a),primary(b))["checks"]
    checks.append(dict(id="table-span-topology",outcome="pass" if a["tableSpans"]==b["tableSpans"] else "fail"))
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
        sourceFormat=sf,targetFormat=tf,forward=f,backward=r,roundTrip=rt,spanCount=len(m["tableSpans"]),
        artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(raw),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
        diagnostics=["RESTRICTED_NATIVE_TABLE_SPANS","SPAN_SCAN_SHARED_WITH_DECODER","NO_HEADER_BOUNDARY_CROSSING","NO_NESTED_TABLES_OR_CELL_FORMATTING",
            "NO_NATIVE_APPLICATION_OR_STANDARD_VALIDATION","NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"]),files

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
