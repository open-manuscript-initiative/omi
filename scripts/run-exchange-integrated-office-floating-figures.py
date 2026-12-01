"""Restricted page-relative floating Office pictures and native wrapping."""
import importlib.util
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("geometry",Path(__file__).with_name("run-exchange-integrated-office-figure-geometry.py"))
geo=importlib.util.module_from_spec(spec)
spec.loader.exec_module(geo)
images,visual,rich,base,body,ref=geo.images,geo.visual,geo.rich,geo.base,geo.body,geo.ref
W,T,O,S=geo.W,geo.T,geo.O,geo.S
A,WP,D,PIC,SVG=geo.A,geo.WP,geo.D,geo.PIC,visual.SVG
MODEL="urn:omi:profile:reference-integrated-office-floating-figure-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-office-floating-figure-roundtrip:0.1.0"
ERRORS=geo.ERRORS
PREFIX="OMIFloating_"
WRAPS={"both":"parallel","left":"left","right":"right","top-bottom":"none"}
MAX_POSITION=1000000

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="floatingFigures"},profile=geo.MODEL)

def validate(m):
    if not isinstance(m,dict) or set(m)!={"profile",*visual.KEYS,"tables","figures","blockOrder","cellMarks","captions","cellBlocks","visualCalls","visualNotes","cellFigures","figureGeometry","floatingFigures"} or m["profile"]!=MODEL:
        fail("INVALID_FLOATING_FIGURE_MODEL")
    images.references.dump(m)
    geo.validate(primary(m))
    rows=m["floatingFigures"]
    if not isinstance(rows,list) or len(rows)>128:
        fail("INVALID_FLOATING_INVENTORY")
    order={f["id"]:i for i,f in enumerate(m["figures"])}
    geometry={g["figureId"] for g in m["figureGeometry"]}
    last=-1
    for r in rows:
        if not isinstance(r,dict) or set(r)!={"figureId","xUm","yUm","rotation","wrap","distanceUm"}:
            fail("INVALID_FLOATING_FIGURE")
        ident=r["figureId"]
        if not isinstance(ident,str) or ident not in order or ident in geometry or order[ident]<=last:
            fail("INVALID_FLOATING_IDENTITY_OR_ORDER")
        last=order[ident]
        if any(type(r[k]) is not int or not 0<=r[k]<=MAX_POSITION for k in ("xUm","yUm","distanceUm")):
            fail("INVALID_FLOATING_POSITION")
        if type(r["rotation"]) is not int or r["rotation"] not in (0,180) or r["wrap"] not in WRAPS:
            fail("UNSUPPORTED_ROTATION_OR_WRAP")
    return m

def word_drawing(p):
    n=p.find(W+"r/"+W+"drawing")
    if n is None:
        fail("MISSING_DRAWING")
    return n

def transform(n):
    v=n.find(A+"graphic/"+A+"graphicData/"+PIC+"pic/"+PIC+"spPr/"+A+"xfrm")
    if v is None:
        fail("MISSING_PICTURE_TRANSFORM")
    return v

def word_anchor(inline,r):
    n=ET.Element(WP+"anchor",{"distT":str(r["distanceUm"]*36),"distB":str(r["distanceUm"]*36),
          "distL":str(r["distanceUm"]*36),"distR":str(r["distanceUm"]*36),"simplePos":"0",
          "relativeHeight":"0","behindDoc":"0","locked":"0","layoutInCell":"1","allowOverlap":"1"})
    ET.SubElement(n,WP+"simplePos",{"x":"0","y":"0"})
    for axis,k in (("H","xUm"),("V","yUm")):
        pos=ET.SubElement(n,WP+"position"+axis,{"relativeFrom":"page"})
        ET.SubElement(pos,WP+"posOffset").text=str(r[k]*36)
    extent=inline.find(WP+"extent")
    if extent is None:
        fail("MISSING_PICTURE_EXTENT")
    n.append(extent)
    ET.SubElement(n,WP+"effectExtent",dict.fromkeys(("l","t","r","b"),"0"))
    if r["wrap"]=="top-bottom":
        ET.SubElement(n,WP+"wrapTopAndBottom")
    else:
        ET.SubElement(n,WP+"wrapSquare",{"wrapText":"bothSides" if r["wrap"]=="both" else r["wrap"]})
    for ch in inline:
        if ch is not extent:
            n.append(ch)
    if r["rotation"]:
        transform(n).set("rot",str(r["rotation"]*60000))
    return n

def odt_style(r):
    n=ET.Element(S+"style",{S+"name":PREFIX+r["figureId"],S+"family":"graphic"})
    ET.SubElement(n,S+"graphic-properties",{
        S+"horizontal-pos":"from-left",S+"horizontal-rel":"page",
        S+"vertical-pos":"from-top",S+"vertical-rel":"page",S+"wrap":WRAPS[r["wrap"]],
        S+"wrap-contour":"false",**{geo.FO+"margin-"+k:visual.mm(r["distanceUm"]) for k in ("left","right","top","bottom")}})
    return n

def odt_place(frame,f,r):
    frame.set(T+"anchor-type","paragraph")
    frame.set(D+"style-name",PREFIX+r["figureId"])
    if r["rotation"]==180:
        frame.set(D+"transform","matrix(-1 0 0 -1 0 0) translate("+visual.mm(r["xUm"]+f["widthUm"])+" "+visual.mm(r["yUm"]+f["heightUm"])+")")
    else:
        frame.set(SVG+"x",visual.mm(r["xUm"]))
        frame.set(SVG+"y",visual.mm(r["yUm"]))

def members(m,fmt,payloads):
    validate(m)
    parts=geo.members(primary(m),fmt,payloads)
    root=base.parse(parts[base.path(fmt)])
    lookup={r["figureId"]:r for r in m["floatingFigures"]}
    figures={f["id"]:f for f in m["figures"]}
    seen=set()
    for p in visual.container(root,fmt):
        ident=rich.visual_owner(p,fmt)
        if ident not in lookup:
            continue
        r=lookup[ident]
        seen.add(ident)
        if fmt=="docx":
            drawing=word_drawing(p)
            inline=drawing.find(WP+"inline")
            if inline is None:
                fail("MISSING_INLINE_PICTURE")
            anchor=word_anchor(inline,r)
            drawing.remove(inline)
            drawing.append(anchor)
        else:
            odt_place(geo.frame_node(p),figures[ident],r)
    if seen!=set(lookup):
        fail("UNRESOLVED_FLOATING_FIGURE")
    if fmt=="odt" and lookup:
        auto=root.find(O+"automatic-styles")
        if auto is None:
            auto=ET.Element(O+"automatic-styles")
            root.insert(0,auto)
        for r in m["floatingFigures"]:
            auto.append(odt_style(r))
    parts[base.path(fmt)]=base.base.xml(root)
    return parts

def encode(m,fmt,payloads):
    if fmt not in base.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    try:
        return base.office.archive(members(m,fmt,payloads).items())
    except ERRORS as exc:
        fail(str(exc))

def emu(value):
    if not isinstance(value,str) or not re.fullmatch(r"0|[1-9][0-9]{0,8}",value) or int(value)%36:
        fail("INVALID_FLOATING_EMU")
    return int(value)//36

def read_word(drawing,anchor):
    prop=anchor.find(WP+"docPr")
    if prop is None:
        fail("MISSING_FLOATING_ID")
    ident=prop.get("name")
    values={}
    for axis,k in (("H","xUm"),("V","yUm")):
        pos=anchor.find(WP+"position"+axis)
        if pos is None or pos.get("relativeFrom")!="page":
            fail("UNSUPPORTED_FLOATING_REFERENCE")
        values[k]=emu(pos.findtext(WP+"posOffset"))
    distance=emu(anchor.get("distL"))
    if any(emu(anchor.get("dist"+k))!=distance for k in ("T","B","R")):
        fail("UNSUPPORTED_ASYMMETRIC_WRAP_DISTANCE")
    square=anchor.find(WP+"wrapSquare")
    top=anchor.find(WP+"wrapTopAndBottom")
    if square is not None and top is None:
        wrap={"bothSides":"both","left":"left","right":"right"}.get(square.get("wrapText"))
    elif top is not None and square is None:
        wrap="top-bottom"
    else:
        fail("UNSUPPORTED_NATIVE_WRAP")
    if wrap is None:
        fail("UNSUPPORTED_NATIVE_WRAP")
    xfrm=transform(anchor)
    rotation={"0":0,"10800000":180}.get(xfrm.attrib.pop("rot","0"))
    if rotation is None:
        fail("UNSUPPORTED_NATIVE_ROTATION")
    inline=ET.Element(WP+"inline")
    for ch in anchor:
        if ch.tag in (WP+"extent",WP+"docPr",A+"graphic"):
            inline.append(ch)
    drawing.remove(anchor)
    drawing.append(inline)
    return dict(figureId=ident,**values,rotation=rotation,wrap=wrap,distanceUm=distance)

def read_odt(p,frame,style):
    ident=frame.get(geo.X+"id")
    prop=style.find(S+"graphic-properties")
    if prop is None:
        fail("MISSING_FLOATING_STYLE_PROPERTIES")
    wrap={v:k for k,v in WRAPS.items()}.get(prop.get(S+"wrap"))
    if wrap is None:
        fail("UNSUPPORTED_NATIVE_WRAP")
    distances=[visual.parse_mm(prop.get(geo.FO+"margin-"+k)) for k in ("left","right","top","bottom")]
    if len(set(distances))!=1:
        fail("UNSUPPORTED_ASYMMETRIC_WRAP_DISTANCE")
    raw=frame.attrib.pop(D+"transform",None)
    if raw is None:
        rotation=0
        x=visual.parse_mm(frame.attrib.pop(SVG+"x",None))
        y=visual.parse_mm(frame.attrib.pop(SVG+"y",None))
    else:
        match=re.fullmatch(r"matrix\(-1 0 0 -1 0 0\) translate\(([0-9]{1,5}\.[0-9]{3}mm) ([0-9]{1,5}\.[0-9]{3}mm)\)",raw)
        if not match:
            fail("UNSUPPORTED_NATIVE_ROTATION")
        rotation=180
        x=visual.parse_mm(match[1])-visual.parse_mm(frame.get(SVG+"width"))
        y=visual.parse_mm(match[2])-visual.parse_mm(frame.get(SVG+"height"))
    r=dict(figureId=ident,xUm=x,yUm=y,rotation=rotation,wrap=wrap,distanceUm=distances[0])
    if not base.base.same(style,odt_style(r)):
        fail("UNSUPPORTED_FLOATING_STYLE")
    frame.attrib.pop(D+"style-name")
    frame.set(T+"anchor-type","as-char")
    return r

def project(data,fmt):
    parts=visual.read_parts(data,fmt)
    projected=dict(parts)
    root=base.parse(parts[base.path(fmt)])
    styles={}
    if fmt=="odt":
        auto=root.find(O+"automatic-styles")
        if auto is not None:
            for n in list(auto):
                name=n.get(S+"name","")
                if name.startswith(PREFIX):
                    if name in styles:
                        fail("DUPLICATE_FLOATING_STYLE")
                    styles[name]=n
                    auto.remove(n)
            if not len(auto):
                root.remove(auto)
    rows=[]
    for p in visual.container(root,fmt):
        if fmt=="docx":
            drawing=p.find(W+"r/"+W+"drawing")
            anchor=drawing.find(WP+"anchor") if drawing is not None else None
            if anchor is not None:
                rows.append(read_word(drawing,anchor))
        else:
            frame=p.find(D+"frame")
            if frame is None:
                continue
            name=frame.get(D+"style-name","")
            if not name.startswith(PREFIX):
                continue
            if frame.get(T+"anchor-type")!="paragraph" or name!=PREFIX+frame.get(geo.X+"id","") or name not in styles:
                fail("INVALID_FLOATING_STYLE_BINDING")
            rows.append(read_odt(p,frame,styles.pop(name)))
    if styles:
        fail("ORPHAN_FLOATING_STYLE")
    projected[base.path(fmt)]=base.base.xml(root)
    return parts,base.office.archive(projected.items()),rows

def restore(old,rows):
    return validate(dict(old,profile=MODEL,floatingFigures=rows))

def decode(data,fmt):
    try:
        parts,projected,rows=project(data,fmt)
        old,payloads=geo.decode(projected,fmt)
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
                fail("UNSUPPORTED_FLOATING_STRUCTURE")
        return m,payloads
    except ERRORS as exc:
        fail(str(exc))

def observe(data,fmt):
    m,payloads=decode(data,fmt)
    _,projected,rows=project(data,fmt)
    old,actual=geo.observe(projected,fmt)
    if restore(old,rows)!=m or actual!=payloads:
        fail("FLOATING_OBSERVATION_MISMATCH")
    if visual.native.observe(data,fmt)["media"]!=visual.native.observe(projected,fmt)["media"]:
        fail("FLOATING_MEDIA_EVIDENCE_MISMATCH")
    return m,payloads

def compare(a,b):
    am,ap=a
    bm,bp=b
    checks=geo.compare((primary(am),ap),(primary(bm),bp))["checks"]
    checks.append(dict(id="floating-figure-declarations",outcome="pass" if am["floatingFigures"]==bm["floatingFigures"] else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in base.FORMATS or tf not in base.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    m,payloads=decode(source,sf)
    inventory=visual.inventory(images.primary(geo.primary(primary(m))),payloads)
    intermediate=images.references.dump(dict(document=m,assets=inventory))
    target=encode(json.loads(intermediate)["document"],tf,payloads)
    tm,tp=decode(target,tf)
    returned=encode(tm,sf,tp)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":intermediate,"target."+tf:target,"returned."+sf:returned}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,forward=forward,backward=backward,roundTrip=roundtrip,
                assetInventory=inventory,floatingCount=len(m["floatingFigures"]),
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["TOP_LEVEL_DEDICATED_IMAGE_PARAGRAPH_ONLY","PAGE_RELATIVE_POSITION",
                             "RESTRICTED_RECTANGULAR_WRAP","SYMMETRIC_WRAP_DISTANCE","ROTATION_ZERO_OR_HALF_TURN",
                             "FLOATING_AND_CROP_DECLARATIONS_MUTUALLY_EXCLUSIVE_PER_OCCURRENCE",
                             "FLOATING_SCAN_SHARED_WITH_DECODER","ORIGINAL_NATIVE_MEDIA_EVIDENCE",
                             "NO_RENDERED_LAYOUT_OR_APPLICATION_VALIDATION","NATIVE_STANDARD_VALIDATION_NOT_RUN",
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
            f.write(images.references.dump(report))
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
