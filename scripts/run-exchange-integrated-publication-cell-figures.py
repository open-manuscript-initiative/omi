"""Native EPUB/IDML figures inside explicit hierarchical table cells."""
import importlib.util
import json
import sys
from pathlib import Path

spec=importlib.util.spec_from_file_location("nested_tables",Path(__file__).with_name("run-exchange-integrated-publication-nested-tables.py"))
previous=importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
rich,spans=previous.previous,previous.spans
figures=spans.previous
base,pub,notes,body,H=previous.base,previous.pub,previous.notes,previous.body,previous.H
PARA,CHAR=previous.PARA,previous.CHAR
MODEL="urn:omi:profile:reference-integrated-publication-cell-figure-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-publication-cell-figure-roundtrip:0.1.0"
ERRORS=previous.ERRORS

def fail(code):
    raise body.ReviewError(code)

def position(v):
    return v["tableId"],v["row"],v["column"],v["afterBlock"]

def primary(m):
    result=dict({k:v for k,v in m.items() if k!="cellFigures"},profile=previous.MODEL)
    owner=m["records"][-1]["id"]
    count=sum(t["after"]==owner for t in m["tables"])
    result["figures"]=list(m["figures"])+[dict(v["figure"],after=owner,afterTables=count) for v in m["cellFigures"]]
    return result

def validate(m):
    if not isinstance(m,dict) or m.get("profile")!=MODEL or "cellFigures" not in m:
        fail("INVALID_CELL_FIGURE_MODEL")
    rows=m["cellFigures"]
    if not isinstance(rows,list) or len(rows)>32:
        fail("CELL_FIGURE_LIMIT")
    for v in rows:
        if not isinstance(v,dict) or set(v)!={"tableId","row","column","afterBlock","figure"}:
            fail("INVALID_CELL_FIGURE")
        if not isinstance(v["tableId"],str) or any(type(v[k]) is not int for k in ("row","column","afterBlock")):
            fail("INVALID_CELL_FIGURE_POSITION")
        f=v["figure"]
        if not isinstance(f,dict) or set(f)!={"id","asset","alt","caption"}:
            fail("INVALID_CELL_FIGURE_CONTENT")
    # The temporary last-record inventory validates all top-level and cell
    # images together, including unique IDs, shared assets and byte limits.
    previous.validate(primary(m))
    slots={(v["tableId"],v["row"],v["column"]):len(v["paragraphs"]) for v in m["cellParagraphs"]}
    for v in m["nestedTables"]:
        for p in v["cellParagraphs"]:
            slots[p["tableId"],p["row"],p["column"]]=len(p["paragraphs"])
    for v in m["nestedTables"]:
        k=(v["parentTableId"],v["row"],v["column"])
        slots[k]+=1
    last=None
    for v in rows:
        key=position(v)
        if key[:3] not in slots or not 0<=key[3]<=slots[key[:3]]:
            fail("UNKNOWN_OR_INVALID_CELL_FIGURE_SLOT")
        if last is not None and key<last:
            fail("INVALID_CELL_FIGURE_ORDER")
        last=key
    figures.dump(m)
    return m

def figure_node(n,fmt):
    if fmt=="epub":
        return n if n.tag==H+"figure" else None
    return n.find(CHAR+"/Rectangle") if n.tag==PARA else None

def identity(n,fmt):
    return n.get("id" if fmt=="epub" else "Self")

def top(parts,fmt):
    """Last record's visual sequence; never include note or bibliography stories."""
    if fmt=="epub":
        path=base.TEXT
        root=notes.parse(parts[path])
        main=root.find(H+"body")
        if main is None:
            fail("MISSING_DOCUMENT_BODY")
        indices=[i for i,n in enumerate(main) if n.tag==H+"p"]
        if not indices:
            fail("MISSING_BODY_RECORD")
        end=indices[-1]+1
        while end<len(main) and main[end].tag in (H+"table",H+"figure"):
            end+=1
        return path,root,main,indices[-1]+1,end
    paths,_=base.inventory(parts,fmt)
    if not paths:
        fail("MISSING_BODY_RECORD")
    path=paths[-1]
    root=notes.parse(parts[path])
    story=root.find("Story")
    if story is None:
        fail("MISSING_STORY")
    return path,root,story,1,len(story)

def all_cells(n,ident,fmt,depth=1):
    if depth>previous.MAX_DEPTH:
        fail("TABLE_NESTING_LIMIT")
    for r,c,cell in rich.cells(n,fmt):
        yield (ident,r,c),cell
        for child in list(cell):
            nested=previous.nested_child(child,fmt)
            if nested is not None:
                yield from all_cells(nested,identity(nested,fmt),fmt,depth+1)

def members(m,fmt):
    validate(m)
    parts=previous.members(primary(m),fmt)
    if not m["cellFigures"]:
        return parts
    expected=[v["figure"]["id"] for v in m["cellFigures"]]
    path,root,host,start,end=top(parts,fmt)
    moves={}
    # These are the last N figure occurrences of the temporary inventory.
    for n in list(host)[start:end]:
        rect=figure_node(n,fmt)
        if rect is not None and identity(rect,fmt) in expected:
            ident=identity(rect,fmt)
            if ident in moves:
                fail("DUPLICATE_CELL_FIGURE_ID")
            moves[ident]=n
            host.remove(n)
    if list(moves)!=expected:
        fail("UNRESOLVED_TEMPORARY_FIGURE")
    parts[path]=pub.xml_bytes(root)
    slots={}
    for v in m["cellFigures"]:
        key=position(v)
        slots.setdefault(key[:3],{}).setdefault(key[3],[]).append(v)
    consumed=set()
    for path,root,nodes in spans.locations(parts,fmt):
        changed=False
        for _,n,ident in nodes:
            for key,cell in all_cells(n,ident,fmt):
                if key not in slots:
                    continue
                inserted=0
                for index,rows in sorted(slots[key].items()):
                    for v in rows:
                        fid=v["figure"]["id"]
                        cell.insert(index+inserted,moves[fid])
                        inserted+=1
                        consumed.add(fid)
                        changed=True
        if changed:
            parts[path]=pub.xml_bytes(root)
    if consumed!=set(expected):
        fail("UNRESOLVED_CELL_FIGURE")
    return parts

def encode(m,fmt):
    return pub.office.archive(members(m,fmt).items())

def project(data,fmt):
    parts=pub.read_members(data)
    result=dict(parts)
    found=[]
    total=0
    visited=0
    for path,root,nodes in spans.locations(parts,fmt):
        changed=False
        for _,n,ident in nodes:
            for key,cell in all_cells(n,ident,fmt):
                visited+=1
                if visited>4096:
                    fail("CELL_FIGURE_SCAN_LIMIT")
                after=0
                for child in list(cell):
                    rect=figure_node(child,fmt)
                    if rect is None:
                        after+=1
                        continue
                    if fmt=="epub":
                        f,value=figures.read_epub(child,"",0,parts)
                    else:
                        f,value=figures.read_idml(child,rect,"",0)
                    total+=len(figures.binary(value))
                    if len(found)>=32 or total>figures.MAX_TOTAL:
                        fail("CELL_FIGURE_LIMIT")
                    v=dict(tableId=key[0],row=key[1],column=key[2],afterBlock=after,
                           figure={k:f[k] for k in ("id","asset","alt","caption")})
                    found.append((v,child))
                    cell.remove(child)
                    changed=True
        if changed:
            result[path]=pub.xml_bytes(root)
    # Canonical slot order, preserving equal-boundary physical order.
    found.sort(key=lambda pair:position(pair[0]))
    rows=[v for v,_ in found]
    if found:
        path,root,host,_,end=top(result,fmt)
        for i,(_,n) in enumerate(found):
            host.insert(end+i,n)
        result[path]=pub.xml_bytes(root)
    return parts,pub.office.archive(result.items()),rows

def reconstruct(m,rows):
    count=len(rows)
    top=m["figures"]
    if count and (len(top)<count or [f["id"] for f in top[-count:]]!=[v["figure"]["id"] for v in rows]):
        fail("CELL_FIGURE_PROJECTION_MISMATCH")
    return validate(dict(m,profile=MODEL,figures=top[:-count] if count else top,cellFigures=rows))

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
                fail("UNSUPPORTED_CELL_FIGURE_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))
    except (KeyError,TypeError,AttributeError,IndexError,ValueError,RecursionError):
        fail("INVALID_CELL_FIGURE_STRUCTURE")

def observe(data,fmt):
    m=decode(data,fmt)
    _,projected,rows=project(data,fmt)
    if reconstruct(previous.observe(projected,fmt),rows)!=m:
        fail("CELL_FIGURE_OBSERVATION_MISMATCH")
    return m

def compare(a,b):
    checks=previous.compare(primary(a),primary(b))["checks"]
    for k in ("figures","cellFigures"):
        checks.append(dict(id="original-"+k,outcome="pass" if a[k]==b[k] else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in pub.FORMATS or tf not in pub.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    m=decode(source,sf)
    raw=figures.dump(m)
    target=encode(json.loads(raw),tf)
    returned=encode(decode(target,tf),sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    f,r,rt=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":raw,"target."+tf:target,"returned."+sf:returned}
    return dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
        fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (f,r,rt)) else "fail",
        sourceFormat=sf,targetFormat=tf,forward=f,backward=r,roundTrip=rt,cellFigureCount=len(m["cellFigures"]),
        assetInventory=[dict(path=p,sha256=figures.hashlib.sha256(figures.binary(v)).hexdigest(),bytes=len(figures.binary(v))) for p,v in sorted(m["assets"].items())],
        artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(raw),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
        diagnostics=["RESTRICTED_NATIVE_CELL_FIGURES","CELL_FIGURE_SCAN_SHARED_WITH_DECODER","EXACT_ASSET_BYTES_SIGNATURE_CHECK_ONLY",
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
            f.write(figures.dump(report))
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
