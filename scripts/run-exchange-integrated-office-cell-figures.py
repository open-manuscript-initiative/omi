"""Native embedded figures in hierarchical Office cells, with exact assets."""
import importlib.util
import json
import sys
from pathlib import Path

spec=importlib.util.spec_from_file_location("references",Path(__file__).with_name("run-exchange-integrated-office-visual-references.py"))
references=importlib.util.module_from_spec(spec)
spec.loader.exec_module(references)
hier,rich,visual,base,body,ref=references.hier,references.rich,references.visual,references.base,references.body,references.ref
W,T,X,TB=hier.W,hier.T,hier.X,hier.TB
MODEL="urn:omi:profile:reference-integrated-office-cell-figure-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-office-cell-figure-roundtrip:0.1.0"
ERRORS=references.ERRORS

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    p=dict({k:v for k,v in m.items() if k!="cellFigures"},profile=references.MODEL)
    additions=[r["figure"] for r in m["cellFigures"]]
    p["figures"]=p["figures"]+additions
    p["blockOrder"]=p["blockOrder"]+[f["id"] for f in additions]
    return p

def slot(r):
    return r["tableId"],r["row"],r["column"]

def ordered(m):
    """Walk figure-free cell blocks in actual native order."""
    _,scopes=hier.table_inventory(m)
    lookup={}
    for r in m["cellFigures"]:
        lookup.setdefault(slot(r),{}).setdefault(r["after"],[]).append(r)
    result=[]
    def visit(t):
        for c in t["cells"]:
            k=(t["id"],c["row"],c["column"])
            blocks=scopes.get(k,[])
            group=lookup.get(k,{})
            result.extend(group.get(0,[]))
            for i,b in enumerate(blocks,1):
                if b["kind"]=="table":
                    visit(b["table"])
                result.extend(group.get(i,[]))
    for t in m["tables"]:
        visit(t)
    return result,scopes

def validate(m):
    if not isinstance(m,dict) or set(m)!={"profile",*visual.KEYS,"tables","figures","blockOrder","cellMarks","captions","cellBlocks","visualCalls","visualNotes","cellFigures"} or m["profile"]!=MODEL:
        fail("INVALID_OFFICE_CELL_FIGURE_MODEL")
    references.dump(m)
    rows=m["cellFigures"]
    if not isinstance(rows,list) or len(rows)>128:
        fail("RESOURCE_LIMIT")
    for r in rows:
        if not isinstance(r,dict) or set(r)!={"tableId","row","column","after","figure"} or not isinstance(r["tableId"],str) or any(type(r[k]) is not int or r[k]<0 for k in ("row","column","after")):
            fail("INVALID_CELL_FIGURE_SLOT")
        if not isinstance(r["figure"],dict) or set(r["figure"])!={"id","asset","alt","widthUm","heightUm"} or not isinstance(r["figure"]["id"],str):
            fail("INVALID_CELL_FIGURE")
    # All images participate in the preceding profile's global identity,
    # reserved paragraph ID, geometry and aggregate resource checks.
    references.validate(primary(m))
    base_order=set(m["blockOrder"])
    if any(r["figure"]["id"] in base_order for r in rows):
        fail("CELL_FIGURE_ID_COLLISION")
    if any(c["target"] not in base_order for c in m["captions"]):
        fail("CELL_FIGURE_CAPTION_UNSUPPORTED")
    canonical,scopes=ordered(m)
    for r in rows:
        blocks=scopes.get(slot(r))
        # A final explicit paragraph remains after every inserted image.
        if blocks is None or not 0<=r["after"]<len(blocks):
            fail("INVALID_CELL_FIGURE_BOUNDARY")
    if canonical!=rows:
        fail("INVALID_CELL_FIGURE_ORDER")
    return m

def table_tag(fmt):
    return W+"tbl" if fmt=="docx" else TB+"table"

def content(tc,fmt):
    return [n for n in tc if fmt!="docx" or n.tag!=W+"tcPr"]

def cells(root,fmt):
    tag=table_tag(fmt)
    def visit(t,depth):
        if depth>hier.MAX_DEPTH:
            fail("TABLE_NESTING_LIMIT")
        for r,c,_,tc in hier.anchors(t,fmt):
            yield (t.get(X+"id"),r,c),tc
            for n in content(tc,fmt):
                if n.tag==tag:
                    yield from visit(n,depth+1)
    for t in visual.container(root,fmt).findall(tag):
        yield from visit(t,1)

def members(m,fmt,payloads):
    validate(m)
    parts=references.members(primary(m),fmt,payloads)
    root=base.parse(parts[base.path(fmt)])
    main=visual.container(root,fmt)
    wanted={r["figure"]["id"] for r in m["cellFigures"]}
    nodes={}
    for n in list(main):
        ident=rich.visual_owner(n,fmt)
        if ident in wanted:
            if ident in nodes:
                fail("DUPLICATE_CELL_FIGURE")
            nodes[ident]=n
            main.remove(n)
    if set(nodes)!=wanted:
        fail("MISSING_CELL_FIGURE")
    lookup=dict(cells(root,fmt))
    inserted={}
    for r in m["cellFigures"]:
        k=slot(r)
        tc=lookup[k]
        children=content(tc,fmt)
        boundary=r["after"]+inserted.get(k,0)
        # Insert before the specified existing block, respecting tcPr.
        tc.insert(list(tc).index(children[boundary]),nodes[r["figure"]["id"]])
        inserted[k]=inserted.get(k,0)+1
    parts[base.path(fmt)]=base.base.xml(root)
    return parts

def encode(m,fmt,payloads):
    if fmt not in base.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    try:
        return base.office.archive(members(m,fmt,payloads).items())
    except ERRORS as exc:
        fail(str(exc))

def project(data,fmt):
    parts=visual.read_parts(data,fmt)
    projected=dict(parts)
    if base.path(fmt) not in parts:
        fail("MISSING_DOCUMENT_BODY")
    root=base.parse(parts[base.path(fmt)])
    main=visual.container(root,fmt)
    rows=[]
    nodes=[]
    tag=table_tag(fmt)
    p_tag=W+"p" if fmt=="docx" else T+"p"
    seen=set()
    def visit(t,depth):
        if depth>hier.MAX_DEPTH:
            fail("TABLE_NESTING_LIMIT")
        for r,c,_,tc in hier.anchors(t,fmt):
            after=0
            for n in content(tc,fmt):
                if n.tag==tag:
                    visit(n,depth+1)
                elif n.tag==p_tag:
                    ident=rich.visual_owner(n,fmt)
                    if ident is not None:
                        if ident in seen or len(rows)>=128:
                            fail("DUPLICATE_OR_EXCESS_CELL_FIGURES")
                        seen.add(ident)
                        rows.append(dict(tableId=t.get(X+"id"),row=r,column=c,after=after,figureId=ident))
                        nodes.append(n)
                        tc.remove(n)
                        continue
                after+=1
    for t in main.findall(tag):
        visit(t,1)
    # Native image declarations, relationship targets and bytes travel
    # unchanged. Only the image paragraphs move in the validation copy.
    main.extend(nodes)
    projected[base.path(fmt)]=base.base.xml(root)
    return parts,base.office.archive(projected.items()),rows

def restore(old,rows):
    ids=[r["figureId"] for r in rows]
    count=len(ids)
    tail=old["figures"][-count:] if count else []
    if [f["id"] for f in tail]!=ids or (count and old["blockOrder"][-count:]!=ids):
        fail("CELL_FIGURE_PROJECTION_MISMATCH")
    records=[dict({k:v for k,v in r.items() if k!="figureId"},figure=f) for r,f in zip(rows,tail)]
    m=dict(old,profile=MODEL,figures=old["figures"][:-count] if count else old["figures"],
           blockOrder=old["blockOrder"][:-count] if count else old["blockOrder"],cellFigures=records)
    validate(m)
    if primary(m)!=old:
        fail("CELL_FIGURE_PROJECTION_MISMATCH")
    return m

def decode(data,fmt):
    try:
        parts,projected,rows=project(data,fmt)
        old,payloads=references.decode(projected,fmt)
        m=restore(old,rows)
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
                fail("UNSUPPORTED_CELL_FIGURE_STRUCTURE")
        return m,payloads
    except ERRORS as exc:
        fail(str(exc))

def observe(data,fmt):
    m,payloads=decode(data,fmt)
    try:
        _,projected,rows=project(data,fmt)
        old,actual=references.observe(projected,fmt)
        result=restore(old,rows)
        # The independent original media inventory must agree on every
        # occurrence, target, digest and alt text. Document order differs
        # intentionally in the validation copy.
        a=visual.native.observe(data,fmt)["media"]
        b=visual.native.observe(projected,fmt)["media"]
        def index(items):
            result={x["nativeId"]:x for x in items}
            if len(result)!=len(items):
                fail("DUPLICATE_NATIVE_MEDIA_ID")
            return result
        if index(a)!=index(b):
            fail("NATIVE_CELL_MEDIA_EVIDENCE_MISMATCH")
    except ERRORS as exc:
        fail(str(exc))
    if result!=m or actual!=payloads:
        fail("CELL_FIGURE_OBSERVATION_MISMATCH")
    return m,payloads

def compare(a,b):
    am,ap=a
    bm,bp=b
    checks=references.compare((primary(am),ap),(primary(bm),bp))["checks"]
    checks.extend(dict(id=k,outcome="pass" if equal else "fail") for k,equal in (
        ("cell-figure-content",am["cellFigures"]==bm["cellFigures"]),
        ("cell-figure-placement",[(slot(r),r["after"],r["figure"]["id"]) for r in am["cellFigures"]]==[(slot(r),r["after"],r["figure"]["id"]) for r in bm["cellFigures"]])))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in base.FORMATS or tf not in base.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    m,payloads=decode(source,sf)
    inventory=visual.inventory(primary(m),payloads)
    intermediate=references.dump(dict(document=m,assets=inventory))
    target=encode(json.loads(intermediate)["document"],tf,payloads)
    tm,tp=decode(target,tf)
    returned=encode(tm,sf,tp)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":intermediate,"target."+tf:target,"returned."+sf:returned}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,forward=forward,backward=backward,roundTrip=roundtrip,
                assetInventory=inventory,cellFigureCount=len(m["cellFigures"]),
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_NATIVE_CELL_IMAGE_PARAGRAPHS","EXPLICIT_CELL_BLOCK_BOUNDARIES",
                             "FIGURE_FREE_CALL_ORDINALS","FINAL_CELL_PARAGRAPH_REQUIRED",
                             "NO_SYNTHETIC_TOP_LEVEL_CELL_FIGURES_IN_OUTPUT","NATIVE_ORIGINAL_MEDIA_EVIDENCE",
                             "PLACEMENT_SCAN_SHARED_WITH_DECODER","NO_CELL_FIGURE_CAPTIONS_OR_INLINE_TEXT_IMAGES",
                             "NO_CROP_FLOATING_OR_EFFECTIVE_LAYOUT","NATIVE_STANDARD_VALIDATION_NOT_RUN",
                             "NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"])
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
            f.write(references.dump(report))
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
