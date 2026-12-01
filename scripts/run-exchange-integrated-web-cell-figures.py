"""Figures in explicit hierarchical JATS/HTML cell block sequences."""
import copy
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("references",Path(__file__).with_name("run-exchange-integrated-web-visual-references.py"))
references=importlib.util.module_from_spec(spec)
spec.loader.exec_module(references)
assets,visual,base,body=references.assets,references.visual,references.base,references.body
hier,marks=references.hier,references.marks
MODEL="urn:omi:profile:reference-integrated-web-cell-figure-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-web-cell-figure-roundtrip:0.1.0"
ERRORS=references.ERRORS

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="cellFigures"},profile=references.MODEL)

def cells(root,fmt):
    tag="table-wrap" if fmt=="jats" else "table"
    fig="fig" if fmt=="jats" else "figure"
    def table(n,depth):
        if depth>hier.MAX_DEPTH:
            fail("TABLE_NESTING_LIMIT")
        t=n.find("table") if fmt=="jats" else n
        if t is None:
            fail("MISSING_TABLE")
        ident=n.get("id")
        for gi,g in enumerate((g for g in t if g.tag in visual.SECTIONS),1):
            for ri,tr in enumerate(g,1):
                for ci,c in enumerate(tr,1):
                    yield (ident,"cell",gi,ri,ci),c
                    for ch in c:
                        if ch.tag==tag:
                            yield from table(ch,depth+1)
    main=root.find("body")
    if main is None:
        fail("MISSING_DOCUMENT_BODY")
    for n in main:
        if n.tag==tag:
            yield from table(n,1)

def explicit(node,fmt):
    tag="table-wrap" if fmt=="jats" else "table"
    return not node.text and bool(len(node)) and all(ch.tag in ("p",tag) and not ch.tail for ch in node)

def asset_figures(m):
    return m["figures"]+[r["figure"] for r in m["cellFigures"]]

def placements(root,fmt,rows):
    """Derive canonical order by walking the actual interleaved tree.
    The boundary counts only existing non-figure blocks."""
    lookup={}
    for r in rows:
        lookup.setdefault(tuple(r["slot"]),{}).setdefault(r["after"],[]).append(r)
    tag="table-wrap" if fmt=="jats" else "table"
    ordered=[]
    by_key=dict(cells(root,fmt))
    def visit(n):
        t=n.find("table") if fmt=="jats" else n
        for gi,g in enumerate((g for g in t if g.tag in visual.SECTIONS),1):
            for ri,tr in enumerate(g,1):
                for ci,c in enumerate(tr,1):
                    key=(n.get("id"),"cell",gi,ri,ci)
                    group=lookup.get(key,{})
                    ordered.extend(group.get(0,[]))
                    for i,ch in enumerate(c,1):
                        if ch.tag==tag:
                            visit(ch)
                        ordered.extend(group.get(i,[]))
    for n in root.find("body"):
        if n.tag==tag:
            visit(n)
    return ordered,by_key

def validate(m):
    if not isinstance(m,dict) or set(m)!={"profile",*visual.KEYS,"tables","figures","blockOrder","visualMarks","cellBlocks","visualCalls","visualNotes","cellFigures"} or m["profile"]!=MODEL:
        fail("INVALID_CELL_FIGURE_DOCUMENT")
    assets.dump(m)
    base_model=primary(m)
    references.validate(base_model)
    rows=m["cellFigures"]
    if not isinstance(rows,list) or len(rows)+len(m["figures"])+len(hier.hierarchy_model(m))>128:
        fail("RESOURCE_LIMIT")
    root=base.parse(references.encode(base_model,"jats"),"jats")
    lookup=dict(cells(root,"jats"))
    ids={n.get("id") for n in root.iter() if n.get("id")}
    run_count=total=0
    for r in rows:
        if not isinstance(r,dict) or set(r)!={"slot","after","figure","captionRuns"}:
            fail("INVALID_CELL_FIGURE")
        key=references.slot_key(r["slot"])
        if len(key)!=5 or key not in lookup or not explicit(lookup[key],"jats"):
            fail("UNKNOWN_OR_NONBLOCK_CELL")
        if type(r["after"]) is not int or not 0<=r["after"]<=len(lookup[key]):
            fail("INVALID_CELL_FIGURE_BOUNDARY")
        f=r["figure"]
        if not isinstance(f,dict) or set(f)!={"id","caption","alt","asset"}:
            fail("INVALID_CELL_FIGURE")
        ident=f["id"]
        if not isinstance(ident,str) or not visual.ID.fullmatch(ident) or ident in ids:
            fail("VISUAL_IDENTITY_COLLISION")
        ids.add(ident)
        total+=len(visual.lexical(f["caption"]))+len(visual.lexical(f["alt"]))
        path=f["asset"]
        if not isinstance(path,str) or not visual.ASSET.fullmatch(path) or ".." in path:
            fail("UNSUPPORTED_ASSET_REFERENCE")
        runs=r["captionRuns"]
        run_count+=references.runs_check(runs)
        if hier.text(runs)!=f["caption"]:
            fail("CELL_FIGURE_CAPTION_MISMATCH")
        if total>visual.ref.MAX_TOTAL or run_count>4096:
            fail("RESOURCE_LIMIT")
    if placements(root,"jats",rows)[0]!=rows:
        fail("INVALID_CELL_FIGURE_ORDER")
    assets.asset_paths(m,codec=Codec)
    return m

def figure_node(r,fmt):
    n=visual.figure_node(r["figure"],fmt)
    caption=n.find("caption/p" if fmt=="jats" else "figcaption")
    caption.text=None
    hier.fill(caption,r["captionRuns"],fmt)
    return n

def encode(m,fmt):
    validate(m)
    root=base.parse(references.encode(primary(m),fmt),fmt)
    lookup=dict(cells(root,fmt))
    inserted={}
    for r in m["cellFigures"]:
        key=tuple(r["slot"])
        count=inserted.get(key,0)
        lookup[key].insert(r["after"]+count,figure_node(r,fmt))
        inserted[key]=count+1
    return visual.serialize(root,fmt)

def read_figure(n,fmt):
    caption=n.find("caption/p" if fmt=="jats" else "figcaption")
    if caption is None:
        fail("MISSING_CELL_FIGURE_CAPTION")
    runs=hier.read_runs(caption,fmt)
    clone=copy.deepcopy(n)
    c=clone.find("caption/p" if fmt=="jats" else "figcaption")
    for ch in list(c):
        c.remove(ch)
    c.text=hier.text(runs)
    return visual.read_figure(clone,fmt),runs

def project(data,fmt):
    root=base.parse(data,fmt)
    fig="fig" if fmt=="jats" else "figure"
    tag="table-wrap" if fmt=="jats" else "table"
    rows=[]
    def visit(n,depth):
        if depth>hier.MAX_DEPTH:
            fail("TABLE_NESTING_LIMIT")
        t=n.find("table") if fmt=="jats" else n
        if t is None:
            fail("MISSING_TABLE")
        for gi,g in enumerate((g for g in t if g.tag in visual.SECTIONS),1):
            for ri,tr in enumerate(g,1):
                for ci,c in enumerate(tr,1):
                    key=[n.get("id"),"cell",gi,ri,ci]
                    after=0
                    found=False
                    for ch in list(c):
                        if ch.tag==fig:
                            if ch.tail or c.text:
                                fail("UNSUPPORTED_CELL_FIGURE_CONTENT")
                            f,runs=read_figure(ch,fmt)
                            rows.append(dict(slot=key,after=after,figure=f,captionRuns=runs))
                            if len(rows)>128:
                                fail("RESOURCE_LIMIT")
                            c.remove(ch)
                            found=True
                        else:
                            after+=1
                            if ch.tag==tag:
                                visit(ch,depth+1)
                    if found and not explicit(c,fmt):
                        fail("UNKNOWN_OR_NONBLOCK_CELL")
    main=root.find("body")
    if main is None:
        fail("MISSING_DOCUMENT_BODY")
    for n in main:
        if n.tag==tag:
            visit(n,1)
    return visual.serialize(root,fmt),rows

def reconstruct(m,rows):
    return validate(dict(m,profile=MODEL,cellFigures=rows))

def decode(data,fmt):
    try:
        projected,rows=project(data,fmt)
        m=reconstruct(references.decode(projected,fmt),rows)
        if not base.web.same(base.parse(data,fmt),base.parse(encode(m,fmt),fmt)):
            fail("UNSUPPORTED_CELL_FIGURE_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))

def observe(data,fmt):
    m=decode(data,fmt)
    try:
        projected,rows=project(data,fmt)
        result=reconstruct(references.observe(projected,fmt),rows)
        if fmt=="jats":
            # Existing media observer independently reads the original
            # figure IDs, paths, alternate text and lexical captions.
            observed=visual.grid.native.observe(data,fmt)
            figures={f["id"]:f for f in asset_figures(m)}
            expected=[dict(nativeId=f["id"],target=f["asset"],digest=None,alternativeText=f["alt"]) for f in figures.values()]
            # The independent observer reads visible caption text, including
            # cached call labels. The integrated model stores those labels
            # separately at code-point offsets in the lexical caption.
            calls={}
            for c in m["visualCalls"]:
                if c["slot"][1]=="caption" and c["slot"][0] in figures:
                    calls.setdefault(c["slot"][0],[]).append(c)
            captions=[]
            for f in figures.values():
                chunks=[]
                cursor=0
                for c in calls.get(f["id"],[]):
                    offset=c["offset"]
                    chunks.extend((f["caption"][cursor:offset],c["label"]))
                    cursor=offset
                chunks.append(f["caption"][cursor:])
                captions.append(dict(nativeId=f["id"],text="".join(chunks),association="figure"))
            if sorted(observed["media"],key=lambda x:x["nativeId"])!=sorted(expected,key=lambda x:x["nativeId"]) or sorted(observed["captions"],key=lambda x:x["nativeId"])!=sorted(captions,key=lambda x:x["nativeId"]):
                fail("CELL_FIGURE_MEDIA_OBSERVATION_MISMATCH")
    except ERRORS as exc:
        fail(str(exc))
    if m!=result:
        fail("CELL_FIGURE_OBSERVATION_MISMATCH")
    return result

def compare(a,b):
    checks=references.compare(primary(a),primary(b))["checks"]
    for k,equal in (
        ("cell-figure-content",a["cellFigures"]==b["cellFigures"]),
        ("cell-figure-placement",[(r["slot"],r["after"],r["figure"]["id"]) for r in a["cellFigures"]]==[(r["slot"],r["after"],r["figure"]["id"]) for r in b["cellFigures"]])):
        checks.append(dict(id=k,outcome="pass" if equal else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

class Codec:
    validate=staticmethod(validate)
    encode=staticmethod(encode)
    decode=staticmethod(decode)
    observe=staticmethod(observe)
    compare=staticmethod(compare)
    asset_figures=staticmethod(asset_figures)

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
    report["diagnostics"].extend(["RESTRICTED_CELL_FIGURES_AT_BLOCK_BOUNDARIES","NO_IMAGE_ONLY_OR_INLINE_CELL_INSERTION",
                                  "PROJECTED_NONFIGURE_BLOCK_ORDINALS","CELL_FIGURE_CAPTION_CALLS_UNSUPPORTED",
                                  "JATS_ORIGINAL_MEDIA_EVIDENCE","HTML_PLACEMENT_SCAN_SHARED_WITH_DECODER",
                                  "NO_EFFECTIVE_LAYOUT"])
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
