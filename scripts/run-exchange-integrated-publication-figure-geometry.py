"""Restricted native EPUB/IDML figure geometry with exact unit conversion."""
import importlib.util
import json
import re
import sys
import zlib
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("captions",Path(__file__).with_name("run-exchange-integrated-publication-formatted-captions.py"))
previous=importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
base,pub,notes,body,H=previous.base,previous.pub,previous.notes,previous.body,previous.H
figures=previous.figures
ERRORS=previous.ERRORS
MODEL="urn:omi:profile:reference-integrated-publication-figure-geometry-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-publication-figure-geometry-roundtrip:0.1.0"
PPM=1000000
MAX_UM=10000000
POINT=Fraction(72,25400)
ALIGN={"left":"LeftAlign","center":"CenterAlign","right":"RightAlign"}
EDGES=("left","top","right","bottom")

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="figureGeometry"},profile=previous.MODEL)

def uint(raw):
    return int.from_bytes(raw,"big")

def raster_dimensions(path,raw):
    mime,_=figures.media(path,raw)
    if mime=="image/png":
        if len(raw)<33 or raw[8:16]!=b"\x00\x00\x00\x0dIHDR" or zlib.crc32(raw[12:29])!=uint(raw[29:33]):
            fail("INVALID_PNG_HEADER")
        w,h=uint(raw[16:20]),uint(raw[20:24])
    else:
        pos=2
        w=h=0
        for _ in range(1024):
            if pos>=len(raw) or raw[pos]!=255:
                break
            while pos<len(raw) and raw[pos]==255:
                pos+=1
            if pos>=len(raw):
                break
            marker=raw[pos]
            pos+=1
            if marker in (0xDA,0xD9,0x00,0xD8) or pos+2>len(raw):
                break
            size=uint(raw[pos:pos+2])
            if size<2 or pos+size>len(raw):
                break
            if marker in (0xC0,0xC1,0xC2):
                segment=raw[pos+2:pos+size]
                if len(segment)<6 or segment[0] not in (8,12) or segment[5] not in (1,3,4) or len(segment)!=6+3*segment[5]:
                    fail("INVALID_JPEG_HEADER")
                w,h=uint(segment[3:5]),uint(segment[1:3])
                break
            if 0xC0<=marker<=0xCF and marker not in (0xC4,0xC8,0xCC):
                fail("UNSUPPORTED_JPEG_FRAME")
            pos+=size
    if not 1<=w<=100000 or not 1<=h<=100000 or w*h>1000000000:
        fail("RASTER_DIMENSION_LIMIT")
    return w,h

def integer(x,lo,hi):
    return type(x) is int and lo<=x<=hi

def exact_integer(x):
    x=Fraction(x)
    if x.denominator!=1:
        fail("NONINTEGRAL_GEOMETRY")
    return x.numerator

def decimal(value):
    """Finite canonical decimal; reject rather than silently round."""
    v=Fraction(value)
    sign="-" if v<0 else ""
    v=abs(v)
    for digits in range(12):
        scaled=v*10**digits
        if scaled.denominator==1:
            raw=str(scaled.numerator).zfill(digits+1)
            return sign+(raw if not digits else raw[:-digits]+"."+raw[-digits:])
    fail("GEOMETRY_NOT_EXACTLY_REPRESENTABLE")

def number(value):
    if not isinstance(value,str) or not re.fullmatch(r"-?(?:0|[1-9][0-9]{0,8})(?:\.[0-9]{1,11})?",value):
        fail("INVALID_GEOMETRY_NUMBER")
    x=Fraction(value)
    if decimal(x)!=value:
        fail("NONCANONICAL_GEOMETRY_NUMBER")
    return x

def mm(um):
    return decimal(Fraction(um,1000))+"mm"

def pt(um):
    return decimal(um*POINT)

def read_mm(value):
    if not isinstance(value,str) or not value.endswith("mm"):
        fail("INVALID_MM")
    return exact_integer(number(value[:-2])*1000)

def read_pt(value):
    return exact_integer(number(value)/POINT)

def dimensions(g):
    c=g["cropPpm"]
    w,h=g["frameWidthUm"],g["frameHeightUm"]
    iw=exact_integer(Fraction(w*PPM,PPM-c["left"]-c["right"]))
    ih=exact_integer(Fraction(h*PPM,PPM-c["top"]-c["bottom"]))
    l=exact_integer(Fraction(iw*c["left"],PPM))
    t=exact_integer(Fraction(ih*c["top"],PPM))
    if not (1<=w<=iw<=MAX_UM and 1<=h<=ih<=MAX_UM and 0<=l<=iw-w and 0<=t<=ih-h):
        fail("INVALID_IMAGE_EXTENT")
    for x in (w,h,iw,ih,l,t):
        pt(x)
    return w,h,iw,ih,l,t

def infer(ident,w,h,iw,ih,l,t,alignment,rotation):
    if not (1<=w<=iw<=MAX_UM and 1<=h<=ih<=MAX_UM and 0<=l<=iw-w and 0<=t<=ih-h):
        fail("INVALID_IMAGE_EXTENT")
    c=dict(zip(EDGES,[exact_integer(Fraction(v*PPM,s)) for v,s in
        ((l,iw),(t,ih),(iw-w-l,iw),(ih-h-t,ih))]))
    g=dict(figureId=ident,frameWidthUm=w,frameHeightUm=h,cropPpm=c,alignment=alignment,rotation=rotation)
    dimensions(g)
    return g

def figure_map(m):
    return {f["id"]:f for f in list(m["figures"])+[v["figure"] for v in m["cellFigures"]]}

def evidence(m):
    lookup=figure_map(m)
    result=[]
    for g in m["figureGeometry"]:
        f=lookup[g["figureId"]]
        path=f["asset"]
        w,h=raster_dimensions(path,figures.binary(m["assets"][path]))
        _,_,iw,ih,_,_=dimensions(g)
        def rational(n,d):
            q=Fraction(n,d)
            return dict(numerator=q.numerator,denominator=q.denominator)
        result.append(dict(figureId=f["id"],pixelWidth=w,pixelHeight=h,
                           effectivePpi=dict(x=rational(w*25400,iw),y=rational(h*25400,ih))))
    return result

def validate(m):
    if not isinstance(m,dict) or m.get("profile")!=MODEL or "figureGeometry" not in m:
        fail("INVALID_PUBLICATION_GEOMETRY_MODEL")
    previous.validate(primary(m))
    rows=m["figureGeometry"]
    if not isinstance(rows,list) or len(rows)>32:
        fail("GEOMETRY_LIMIT")
    lookup=figure_map(m)
    last=""
    for g in rows:
        if not isinstance(g,dict) or set(g)!={"figureId","frameWidthUm","frameHeightUm","cropPpm","alignment","rotation"}:
            fail("INVALID_GEOMETRY")
        ident=g["figureId"]
        if not isinstance(ident,str) or ident not in lookup or ident<=last:
            fail("INVALID_GEOMETRY_ID_OR_ORDER")
        last=ident
        if any(not integer(g[k],1,MAX_UM) for k in ("frameWidthUm","frameHeightUm")):
            fail("INVALID_FRAME_SIZE")
        if not isinstance(g["alignment"],str) or g["alignment"] not in ALIGN or type(g["rotation"]) is not int or g["rotation"] not in (0,180):
            fail("UNSUPPORTED_ALIGNMENT_OR_ROTATION")
        c=g["cropPpm"]
        if not isinstance(c,dict) or set(c)!=set(EDGES) or any(not integer(v,0,PPM-1) for v in c.values()):
            fail("INVALID_CROP_INSETS")
        if c["left"]+c["right"]>=PPM or c["top"]+c["bottom"]>=PPM:
            fail("EMPTY_CROP")
        dimensions(g)
    evidence(m)
    figures.dump(m)
    return m

def locations(parts,fmt):
    if fmt=="epub":
        root=notes.parse(parts[base.TEXT])
        yield base.TEXT,root,[(n.get("id"),n,n) for n in root.iter(H+"figure")]
    elif fmt=="idml":
        paths,_=base.inventory(parts,fmt)
        for path in paths:
            root=notes.parse(parts[path])
            parents={child:parent for parent in root.iter() for child in parent}
            rows=[]
            for n in root.iter("Rectangle"):
                ident=n.get("Self","")
                if figures.ID.fullmatch(ident):
                    rows.append((ident,n,parents[parents[n]]))
            yield path,root,rows
    else:
        fail("UNSUPPORTED_ROUTE")

def styles(raw,keys):
    if not isinstance(raw,str) or len(raw)>1024:
        fail("INVALID_GEOMETRY_STYLE")
    result={}
    for pair in raw.split(";"):
        k,sep,v=pair.partition(":")
        if not sep or k in result or not v:
            fail("INVALID_GEOMETRY_STYLE")
        result[k]=v
    if set(result)!=set(keys):
        fail("UNSUPPORTED_GEOMETRY_STYLE")
    return result

def css(d):
    return ";".join(k+":"+v for k,v in d.items())

def viewport(g):
    w,h,iw,ih,l,t=dimensions(g)
    return dict(display="inline-block",position="relative",overflow="hidden",width=mm(w),height=mm(h),
                transform="rotate("+str(g["rotation"])+"deg)",**{"vertical-align":"middle"})

def image_style(g):
    _,_,iw,ih,l,t=dimensions(g)
    return dict(position="absolute",width=mm(iw),height=mm(ih),left=mm(-l),top=mm(-t))

def path_points(n):
    p=n.find("Properties/PathGeometry/GeometryPathType/PathPointArray")
    if p is None or len(p)!=4:
        fail("INVALID_NATIVE_FRAME_PATH")
    return p

def graphic(n):
    im=n.find("Image")
    bounds=im.find("Properties/GraphicBounds") if im is not None else None
    if bounds is None:
        fail("MISSING_IMAGE_BOUNDS")
    return im,bounds

def set_idml(n,p,w,h,iw,ih,l,t,alignment,rotation):
    for point,(x,y) in zip(path_points(n),((0,0),(w,0),(w,h),(0,h))):
        value=pt(x)+" "+pt(y)
        point.attrib.update(Anchor=value,LeftDirection=value,RightDirection=value)
    n.set("ItemTransform","1 0 0 1 0 0" if rotation==0 else "-1 0 0 -1 "+pt(w)+" "+pt(h))
    im,bounds=graphic(n)
    im.set("ItemTransform","1 0 0 1 "+pt(-l)+" "+pt(-t))
    bounds.attrib.update(Left="0",Top="0",Right=pt(iw),Bottom=pt(ih))
    if alignment is None:
        p.attrib.pop("Justification",None)
    else:
        p.set("Justification",ALIGN[alignment])

def apply(n,p,fmt,g):
    if fmt=="epub":
        image=n.find(H+"img")
        if image is None:
            fail("MISSING_NATIVE_IMAGE")
        n.set("style","text-align:"+g["alignment"])
        index=list(n).index(image)
        n.remove(image)
        wrapper=ET.Element(H+"span",{"style":css(viewport(g))})
        image.set("style",css(image_style(g)))
        wrapper.append(image)
        n.insert(index,wrapper)
    else:
        set_idml(n,p,*dimensions(g),g["alignment"],g["rotation"])

def members(m,fmt):
    validate(m)
    parts=previous.members(primary(m),fmt)
    values={g["figureId"]:g for g in m["figureGeometry"]}
    seen=set()
    for path,root,rows in locations(parts,fmt):
        changed=False
        for ident,n,p in rows:
            if ident in values:
                if ident in seen:
                    fail("DUPLICATE_GEOMETRY_FIGURE")
                apply(n,p,fmt,values[ident])
                seen.add(ident)
                changed=True
        if changed:
            parts[path]=pub.xml_bytes(root)
    if seen!=set(values):
        fail("MISSING_GEOMETRY_FIGURE")
    return parts

def encode(m,fmt):
    return pub.office.archive(members(m,fmt).items())

def read_epub(ident,n):
    wrapper=n.find(H+"span")
    if wrapper is None and "style" not in n.attrib:
        return None
    if wrapper is None or len(wrapper)!=1 or wrapper[0].tag!=H+"img":
        fail("INVALID_NATIVE_VIEWPORT")
    s=styles(wrapper.get("style"),("display","position","overflow","width","height","transform","vertical-align"))
    im=wrapper[0]
    v=styles(im.get("style"),("position","width","height","left","top"))
    align=styles(n.get("style"),("text-align",))["text-align"]
    rot={"rotate(0deg)":0,"rotate(180deg)":180}.get(s["transform"])
    if align not in ALIGN or rot is None:
        fail("INVALID_NATIVE_ALIGNMENT_OR_ROTATION")
    g=infer(ident,read_mm(s["width"]),read_mm(s["height"]),read_mm(v["width"]),read_mm(v["height"]),
            -read_mm(v["left"]),-read_mm(v["top"]),align,rot)
    if wrapper.get("style")!=css(viewport(g)) or im.get("style")!=css(image_style(g)):
        fail("NONCANONICAL_NATIVE_VIEWPORT")
    index=list(n).index(wrapper)
    n.remove(wrapper)
    n.attrib.pop("style")
    im.attrib.pop("style")
    n.insert(index,im)
    return g

def pair(raw):
    if not isinstance(raw,str) or len(raw.split(" "))!=2:
        fail("INVALID_POINT_PAIR")
    return tuple(read_pt(v) for v in raw.split(" "))

def read_idml(ident,n,p):
    align=p.get("Justification")
    if align is None:
        return None
    alignment=next((k for k,v in ALIGN.items() if v==align),None)
    points=path_points(n)
    w,h=pair(points[2].get("Anchor"))
    transform=n.get("ItemTransform")
    if transform=="1 0 0 1 0 0":
        rot=0
    elif transform=="-1 0 0 -1 "+pt(w)+" "+pt(h):
        rot=180
    else:
        fail("UNSUPPORTED_NATIVE_ROTATION")
    im,bounds=graphic(n)
    offset=im.get("ItemTransform","").split(" ")
    if len(offset)!=6 or offset[:4]!=["1","0","0","1"] or alignment is None:
        fail("UNSUPPORTED_NATIVE_IMAGE_TRANSFORM")
    g=infer(ident,w,h,read_pt(bounds.get("Right")),read_pt(bounds.get("Bottom")),
            -read_pt(offset[4]),-read_pt(offset[5]),alignment,rot)
    # The canonical original package comparison also checks every point,
    # image bound and transform, not just the values used to infer geometry.
    set_idml(n,p,25400,25400,25400,25400,0,0,None,0)
    return g

def project(data,fmt):
    parts=pub.read_members(data)
    result=dict(parts)
    found=[]
    for path,root,rows in locations(parts,fmt):
        changed=False
        for ident,n,p in rows:
            g=read_epub(ident,n) if fmt=="epub" else read_idml(ident,n,p)
            if g is not None:
                found.append(g)
                if len(found)>32:
                    fail("GEOMETRY_LIMIT")
                changed=True
        if changed:
            result[path]=pub.xml_bytes(root)
    found.sort(key=lambda g:g["figureId"])
    return parts,pub.office.archive(result.items()),found

def reconstruct(m,rows):
    return validate(dict(m,profile=MODEL,figureGeometry=rows))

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
                fail("UNSUPPORTED_NATIVE_GEOMETRY_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))
    except (KeyError,TypeError,AttributeError,IndexError,ValueError,RecursionError):
        fail("INVALID_NATIVE_GEOMETRY_STRUCTURE")

def observe(data,fmt):
    m=decode(data,fmt)
    _,projected,rows=project(data,fmt)
    if reconstruct(previous.observe(projected,fmt),rows)!=m:
        fail("GEOMETRY_OBSERVATION_MISMATCH")
    return m

def compare(a,b):
    checks=previous.compare(primary(a),primary(b))["checks"]
    for k,equal in (("native-figure-geometry",a["figureGeometry"]==b["figureGeometry"]),
                    ("theoretical-effective-ppi",evidence(a)==evidence(b))):
        checks.append(dict(id=k,outcome="pass" if equal else "fail"))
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
        sourceFormat=sf,targetFormat=tf,forward=f,backward=r,roundTrip=rt,geometryCount=len(m["figureGeometry"]),
        effectivePpi=evidence(m),artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(raw),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
        diagnostics=["RESTRICTED_NATIVE_RECTANGULAR_GEOMETRY","EXACT_UNIT_SUBSET","STRETCH_ONLY","ROTATION_0_OR_180",
            "THEORETICAL_PPI_FROM_RASTER_HEADERS_ONLY","NO_NATIVE_APPLICATION_OR_RENDERED_LAYOUT_VALIDATION",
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
