"""Restricted EPUB/IDML table cell paragraphs and direct inline marks."""
import importlib.util
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("publication_spans",Path(__file__).with_name("run-exchange-integrated-publication-table-spans.py"))
previous=importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
base,pub,notes,body,H=previous.base,previous.pub,previous.notes,previous.body,previous.H
formatted=notes.formatted
tables=previous.tables
PARA,CHAR=previous.PARA,previous.CHAR
MODEL="urn:omi:profile:reference-integrated-publication-formatted-cell-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-publication-formatted-cell-roundtrip:0.1.0"
ERRORS=previous.ERRORS+(formatted.body.ReviewError,)

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="cellParagraphs"},profile=previous.MODEL)

def text(paragraphs):
    return "".join(r["text"] for p in paragraphs for r in p)

def validate(m):
    if not isinstance(m,dict) or m.get("profile")!=MODEL or "cellParagraphs" not in m:
        fail("INVALID_FORMATTED_CELL_MODEL")
    previous.validate(primary(m))
    rows=m["cellParagraphs"]
    if not isinstance(rows,list) or len(rows)>256:
        fail("FORMATTED_CELL_LIMIT")
    lookup={t["id"]:(i,t) for i,t in enumerate(m["tables"])}
    covered={}
    for s in m["tableSpans"]:
        r,c=s["row"],s["column"]
        covered.setdefault(s["tableId"],set()).update((i,j)
            for i in range(r,r+s["rowSpan"]) for j in range(c,c+s["columnSpan"]) if (i,j)!=(r,c))
    last=(-1,-1,-1)
    count=paras=0
    for v in rows:
        if not isinstance(v,dict) or set(v)!={"tableId","row","column","paragraphs"}:
            fail("INVALID_FORMATTED_CELL")
        ident,r,c,ps=(v[k] for k in ("tableId","row","column","paragraphs"))
        if not isinstance(ident,str) or ident not in lookup:
            fail("UNKNOWN_FORMATTED_CELL_TABLE")
        order,t=lookup[ident]
        if type(r) is not int or type(c) is not int or not 0<=r<len(t["rows"]) or not 0<=c<len(t["rows"][0]) or (r,c) in covered.get(ident,set()):
            fail("INVALID_FORMATTED_CELL_COORDINATE")
        point=(order,r,c)
        if point<=last:
            fail("INVALID_FORMATTED_CELL_ORDER")
        last=point
        if not isinstance(ps,list) or not 1<=len(ps)<=16:
            fail("CELL_PARAGRAPH_LIMIT")
        paras+=len(ps)
        for p in ps:
            if not isinstance(p,list):
                fail("INVALID_CELL_PARAGRAPH")
            prev=None
            for run in p:
                if not isinstance(run,dict) or set(run)!={"text","marks"} or not isinstance(run["text"],str) or not run["text"]:
                    fail("INVALID_CELL_RUN")
                try:
                    formatted.validate_marks(run["marks"])
                except ERRORS as exc:
                    fail(str(exc))
                if run["marks"]==prev:
                    fail("NONCANONICAL_CELL_RUNS")
                prev=run["marks"]
                count+=1
                if count>2048:
                    fail("CELL_RUN_LIMIT")
        if paras>512 or text(ps)!=t["rows"][r][c]:
            fail("CELL_TEXT_OR_PARAGRAPH_LIMIT")
    previous.previous.dump(m)
    return m

def cells(n,fmt):
    if fmt=="epub":
        trs,h=previous.epub_rows(n)
        occupied=set()
        for r,tr in enumerate(trs):
            c=0
            for cell in tr:
                while (r,c) in occupied:
                    c+=1
                if cell.tag!=H+("th" if r<h else "td"):
                    fail("INVALID_NATIVE_CELL")
                rs=previous.span(cell.get("rowspan","1"))
                cs=previous.span(cell.get("colspan","1"))
                previous.cover(occupied,r,c,rs,cs,len(trs),32,h)
                yield r,c,cell
                c+=cs
    else:
        for cell in n.findall("Cell"):
            match=re.fullmatch(r"([0-9]{1,2}):([0-9]{1,2})",cell.get("Name",""))
            if not match:
                fail("INVALID_CELL_COORDINATE")
            c,r=map(int,match.groups())
            yield r,c,cell

def replace(cell,fmt,ps):
    for child in list(cell):
        cell.remove(child)
    cell.text=None
    for p in ps:
        if fmt=="epub":
            cell.append(formatted.xhtml_p(p))
        else:
            formatted.ranges(ET.SubElement(cell,PARA,tables.PSTYLE),p)

def plain_cell(cell,fmt,value):
    for child in list(cell):
        cell.remove(child)
    if fmt=="epub":
        cell.text=value
    else:
        cell.text=None
        p=ET.SubElement(cell,PARA,tables.PSTYLE)
        ET.SubElement(ET.SubElement(p,CHAR,tables.CSTYLE),"Content").text=value

def members(m,fmt):
    validate(m)
    parts=previous.members(primary(m),fmt)
    values={(v["tableId"],v["row"],v["column"]):v["paragraphs"] for v in m["cellParagraphs"]}
    for path,root,nodes in previous.locations(parts,fmt):
        changed=False
        for _,n,ident in nodes:
            for r,c,cell in cells(n,fmt):
                ps=values.get((ident,r,c))
                if ps is not None:
                    replace(cell,fmt,ps)
                    changed=True
        if changed:
            parts[path]=pub.xml_bytes(root)
    return parts

def encode(m,fmt):
    return pub.office.archive(members(m,fmt).items())

def read(cell,fmt):
    if fmt=="epub":
        if not len(cell):
            return None
        if cell.text or len(cell)>16:
            fail("UNSUPPORTED_CELL_CONTENT")
        return [formatted.read_xhtml(p) for p in cell]
    if len(cell)==1:
        p=cell[0]
        if p.tag==PARA and p.attrib==tables.PSTYLE and len(p)==1 and p[0].tag==CHAR and p[0].attrib==tables.CSTYLE:
            return None
    if cell.text or not 1<=len(cell)<=16:
        fail("UNSUPPORTED_CELL_CONTENT")
    ps=[]
    for p in cell:
        if p.tag!=PARA or p.attrib!=tables.PSTYLE or p.text or p.tail or not 1<=len(p)<=2048:
            fail("UNSUPPORTED_CELL_PARAGRAPH")
        runs=[]
        for ch in p:
            run,br=formatted.read_range(ch)
            if br:
                fail("UNSUPPORTED_CELL_BREAK")
            if run is not None:
                runs.append(run)
        ps.append(runs)
    return ps

def project(data,fmt):
    parts=pub.read_members(data)
    result=dict(parts)
    values=[]
    paras=runs=0
    for path,root,nodes in previous.locations(parts,fmt):
        changed=False
        for _,n,ident in nodes:
            for r,c,cell in cells(n,fmt):
                ps=read(cell,fmt)
                if ps is None:
                    continue
                paras+=len(ps)
                runs+=sum(len(p) for p in ps)
                if len(values)>=256 or paras>512 or runs>2048:
                    fail("FORMATTED_CELL_LIMIT")
                values.append(dict(tableId=ident,row=r,column=c,paragraphs=ps))
                plain_cell(cell,fmt,text(ps))
                changed=True
        if changed:
            result[path]=pub.xml_bytes(root)
    return parts,pub.office.archive(result.items()),values

def reconstruct(m,rows):
    return validate(dict(m,profile=MODEL,cellParagraphs=rows))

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
                fail("UNSUPPORTED_FORMATTED_CELL_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))
    except (KeyError,TypeError,AttributeError,IndexError,ValueError,RecursionError):
        fail("INVALID_FORMATTED_CELL_STRUCTURE")

def observe(data,fmt):
    m=decode(data,fmt)
    _,projected,rows=project(data,fmt)
    if reconstruct(previous.observe(projected,fmt),rows)!=m:
        fail("FORMATTED_CELL_OBSERVATION_MISMATCH")
    return m

def compare(a,b):
    checks=previous.compare(primary(a),primary(b))["checks"]
    checks.append(dict(id="cell-paragraphs-and-marks",outcome="pass" if a["cellParagraphs"]==b["cellParagraphs"] else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in pub.FORMATS or tf not in pub.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    m=decode(source,sf)
    raw=previous.previous.dump(m)
    target=encode(json.loads(raw),tf)
    returned=encode(decode(target,tf),sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    f,r,rt=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":raw,"target."+tf:target,"returned."+sf:returned}
    return dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
        fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (f,r,rt)) else "fail",
        sourceFormat=sf,targetFormat=tf,forward=f,backward=r,roundTrip=rt,formattedCellCount=len(m["cellParagraphs"]),
        artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(raw),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
        diagnostics=["RESTRICTED_NATIVE_CELL_PARAGRAPHS_AND_DIRECT_MARKS","CELL_SCAN_SHARED_WITH_DECODER","NO_NESTED_TABLES_OR_PARAGRAPH_STYLE_CONVERSION",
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
            f.write(previous.previous.dump(report))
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
