"""Restricted flow-relative floating figures and quarter-turn transforms."""
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("geometry",Path(__file__).with_name("run-exchange-integrated-publication-figure-geometry.py"))
geo=importlib.util.module_from_spec(spec)
spec.loader.exec_module(geo)
base,pub,notes,body,H=geo.base,geo.pub,geo.notes,geo.body,geo.H
figures=geo.figures
ERRORS=geo.ERRORS
MODEL="urn:omi:profile:reference-integrated-publication-floating-figure-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-publication-floating-figure-roundtrip:0.1.0"
MAX_OFFSET=1000000
PLACEMENTS={"left":("left","RightSide"),"right":("right","LeftSide"),"block":("left","BothSides")}

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="floatingFigures"},profile=geo.MODEL)

def validate(m):
    if not isinstance(m,dict) or m.get("profile")!=MODEL or "floatingFigures" not in m:
        fail("INVALID_PUBLICATION_FLOATING_MODEL")
    geo.validate(primary(m))
    rows=m["floatingFigures"]
    if not isinstance(rows,list) or len(rows)>32:
        fail("FLOATING_FIGURE_LIMIT")
    top={f["id"] for f in m["figures"]}
    geometry={g["figureId"]:g for g in m["figureGeometry"]}
    last=""
    for v in rows:
        if not isinstance(v,dict) or set(v)!={"figureId","placement","xUm","yUm","distanceUm","rotation"}:
            fail("INVALID_FLOATING_FIGURE")
        ident=v["figureId"]
        if not isinstance(ident,str) or ident not in top or ident not in geometry or ident<=last:
            fail("INVALID_FLOATING_ID_OR_ORDER")
        last=ident
        g=geometry[ident]
        p=v["placement"]
        if not isinstance(p,str) or p not in PLACEMENTS or g["alignment"]!=PLACEMENTS[p][0] or g["rotation"]!=0:
            fail("INCOMPATIBLE_FLOATING_GEOMETRY")
        if not all(geo.integer(v[k],-MAX_OFFSET,MAX_OFFSET) for k in ("xUm","yUm")) or not geo.integer(v["distanceUm"],0,MAX_OFFSET):
            fail("INVALID_FLOATING_OFFSET")
        rot=v["rotation"]
        if type(rot) is not int or rot not in (0,90,180,270):
            fail("UNSUPPORTED_FLOATING_ROTATION")
        if rot in (90,270) and g["frameWidthUm"]!=g["frameHeightUm"]:
            fail("QUARTER_TURN_REQUIRES_SQUARE_FRAME")
        for k in ("xUm","yUm","distanceUm"):
            geo.pt(v[k])
    figures.dump(m)
    return m

def figure_style(g,v):
    p=v["placement"]
    return {"text-align":g["alignment"],"display":"block","float":p if p!="block" else "none",
            "clear":"both" if p=="block" else "none","position":"relative",
            "left":geo.mm(v["xUm"]),"top":geo.mm(v["yUm"]),
            "margin":geo.mm(v["distanceUm"]),"width":geo.mm(g["frameWidthUm"])}

def transform(g,v):
    w,h=g["frameWidthUm"],g["frameHeightUm"]
    return {0:"1 0 0 1 0 0",90:"0 1 -1 0 "+geo.pt(h)+" 0",
            180:"-1 0 0 -1 "+geo.pt(w)+" "+geo.pt(h),
            270:"0 -1 1 0 0 "+geo.pt(w)}[v["rotation"]]

def anchor(v):
    p=v["placement"]
    return ET.Element("AnchoredObjectSetting",{
        "AnchoredPosition":"Anchored","AnchorPoint":"TopRightAnchor" if p=="right" else "TopLeftAnchor",
        "HorizontalReferencePoint":"TextFrame","HorizontalAlignment":"RightAlign" if p=="right" else "LeftAlign",
        "VerticalReferencePoint":"TopOfLeading","VerticalAlignment":"TopAlign",
        "AnchorXoffset":geo.pt(v["xUm"]),"AnchorYoffset":geo.pt(v["yUm"]),
        "SpineRelative":"false","LockPosition":"false","PinPosition":"false"})

def wrap(v):
    p=v["placement"]
    n=ET.Element("TextWrapPreference",{"TextWrapMode":"JumpObjectTextWrap" if p=="block" else "BoundingBoxTextWrap",
                                      "TextWrapSide":PLACEMENTS[p][1],"Inverse":"false"})
    ET.SubElement(ET.SubElement(n,"Properties"),"TextWrapOffset",
                  dict.fromkeys(("Top","Left","Bottom","Right"),geo.pt(v["distanceUm"])))
    return n

def apply(n,p,fmt,g,v):
    if fmt=="epub":
        viewport=n.find(H+"span")
        if viewport is None:
            fail("MISSING_GEOMETRY_VIEWPORT")
        n.set("style",geo.css(figure_style(g,v)))
        s=geo.viewport(g)
        s["transform"]="rotate("+str(v["rotation"])+"deg)"
        viewport.set("style",geo.css(s))
    else:
        a=n.find("AnchoredObjectSetting")
        if a is None:
            fail("MISSING_INLINE_ANCHOR")
        i=list(n).index(a)
        n.remove(a)
        n.insert(i,anchor(v))
        n.insert(i+1,wrap(v))
        n.set("ItemTransform",transform(g,v))

def members(m,fmt):
    validate(m)
    parts=geo.members(primary(m),fmt)
    values={v["figureId"]:v for v in m["floatingFigures"]}
    geometry={g["figureId"]:g for g in m["figureGeometry"]}
    seen=set()
    for path,root,rows in geo.locations(parts,fmt):
        changed=False
        for ident,n,p in rows:
            if ident in values:
                if ident in seen:
                    fail("DUPLICATE_FLOATING_FIGURE")
                apply(n,p,fmt,geometry[ident],values[ident])
                seen.add(ident)
                changed=True
        if changed:
            parts[path]=pub.xml_bytes(root)
    if seen!=set(values):
        fail("MISSING_FLOATING_FIGURE")
    return parts

def encode(m,fmt):
    return pub.office.archive(members(m,fmt).items())

def read_epub(ident,n):
    raw=n.get("style","")
    if "float:" not in raw:
        return None
    s=geo.styles(raw,("text-align","display","float","clear","position","left","top","margin","width"))
    p={"left":"left","right":"right","none":"block"}.get(s["float"])
    if p is None:
        fail("UNSUPPORTED_FLOAT")
    view=n.find(H+"span")
    if view is None:
        fail("MISSING_GEOMETRY_VIEWPORT")
    vs=geo.styles(view.get("style"),("display","position","overflow","width","height","transform","vertical-align"))
    rotation={f"rotate({r}deg)":r for r in (0,90,180,270)}.get(vs["transform"])
    if rotation is None:
        fail("INVALID_FLOATING_ROTATION")
    v=dict(figureId=ident,placement=p,xUm=geo.read_mm(s["left"]),yUm=geo.read_mm(s["top"]),
           distanceUm=geo.read_mm(s["margin"]),rotation=rotation)
    # Restore the preceding native geometry profile, not a sidecar model.
    n.set("style","text-align:"+s["text-align"])
    vs["transform"]="rotate(0deg)"
    view.set("style",geo.css(vs))
    return v

def read_idml(ident,n,p):
    a=n.find("AnchoredObjectSetting")
    wr=n.find("TextWrapPreference")
    if wr is None and (a is None or a.get("AnchoredPosition")!="Anchored"):
        return None
    if a is None or wr is None:
        fail("INCOMPLETE_FLOATING_DECLARATIONS")
    mode=wr.get("TextWrapMode")
    side=wr.get("TextWrapSide")
    placement={("BoundingBoxTextWrap","RightSide"):"left",("BoundingBoxTextWrap","LeftSide"):"right",
               ("JumpObjectTextWrap","BothSides"):"block"}.get((mode,side))
    if placement is None:
        fail("UNSUPPORTED_FLOATING_WRAP")
    distances=wr.find("Properties/TextWrapOffset")
    if distances is None:
        fail("MISSING_WRAP_DISTANCE")
    vals=[geo.read_pt(distances.get(k)) for k in ("Top","Left","Bottom","Right")]
    if len(set(vals))!=1:
        fail("ASYMMETRIC_WRAP_DISTANCE")
    w,h=geo.pair(geo.path_points(n)[2].get("Anchor"))
    g=dict(frameWidthUm=w,frameHeightUm=h)
    rotation=next((r for r in (0,90,180,270) if n.get("ItemTransform")==transform(g,{"rotation":r})),None)
    if rotation is None:
        fail("INVALID_FLOATING_ROTATION")
    v=dict(figureId=ident,placement=placement,xUm=geo.read_pt(a.get("AnchorXoffset")),
           yUm=geo.read_pt(a.get("AnchorYoffset")),distanceUm=vals[0],rotation=rotation)
    if not pub.same(a,anchor(v)) or not pub.same(wr,wrap(v)):
        fail("UNSUPPORTED_NATIVE_FLOATING_DECLARATIONS")
    i=list(n).index(a)
    n.remove(a)
    n.remove(wr)
    n.insert(i,ET.Element("AnchoredObjectSetting",AnchoredPosition="InlinePosition"))
    n.set("ItemTransform","1 0 0 1 0 0")
    return v

def project(data,fmt):
    parts=pub.read_members(data)
    result=dict(parts)
    found=[]
    for path,root,rows in geo.locations(parts,fmt):
        changed=False
        for ident,n,p in rows:
            v=read_epub(ident,n) if fmt=="epub" else read_idml(ident,n,p)
            if v is not None:
                found.append(v)
                if len(found)>32:
                    fail("FLOATING_FIGURE_LIMIT")
                changed=True
        if changed:
            result[path]=pub.xml_bytes(root)
    found.sort(key=lambda v:v["figureId"])
    return parts,pub.office.archive(result.items()),found

def reconstruct(m,rows):
    return validate(dict(m,profile=MODEL,floatingFigures=rows))

def decode(data,fmt):
    try:
        parts,projected,rows=project(data,fmt)
        m=reconstruct(geo.decode(projected,fmt),rows)
        expected=members(m,fmt)
        if set(parts)!=set(expected):
            fail("UNSUPPORTED_PACKAGE_PART")
        for path,raw in parts.items():
            if path=="mimetype" or path.startswith("EPUB/images/"):
                if raw!=expected[path]:
                    fail("ASSET_OR_PACKAGE_MISMATCH")
            elif not pub.same(notes.parse(raw),notes.parse(expected[path])):
                fail("UNSUPPORTED_NATIVE_FLOATING_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))
    except (KeyError,TypeError,AttributeError,IndexError,ValueError,RecursionError):
        fail("INVALID_NATIVE_FLOATING_STRUCTURE")

def observe(data,fmt):
    m=decode(data,fmt)
    _,projected,rows=project(data,fmt)
    if reconstruct(geo.observe(projected,fmt),rows)!=m:
        fail("FLOATING_OBSERVATION_MISMATCH")
    return m

def compare(a,b):
    checks=geo.compare(primary(a),primary(b))["checks"]
    checks.append(dict(id="flow-relative-floating-declarations",outcome="pass" if a["floatingFigures"]==b["floatingFigures"] else "fail"))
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
        sourceFormat=sf,targetFormat=tf,forward=f,backward=r,roundTrip=rt,floatingFigureCount=len(m["floatingFigures"]),
        artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(raw),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
        diagnostics=["FLOW_RELATIVE_DECLARATIONS_ONLY","RECTANGULAR_ONE_SIDED_OR_BLOCK_WRAP","QUARTER_TURN_SQUARE_FRAME_ONLY",
            "NO_PAGE_COORDINATE_OR_WRAP_LAYOUT_EQUIVALENCE","NO_NATIVE_APPLICATION_OR_STANDARD_VALIDATION",
            "NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"]),files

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
