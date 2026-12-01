"""Exact restricted native Office crop and paragraph-aligned image geometry."""
import importlib.util
import json
import re
import sys
import zlib
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("cell_images",Path(__file__).with_name("run-exchange-integrated-office-cell-figures.py"))
images=importlib.util.module_from_spec(spec)
spec.loader.exec_module(images)
visual,rich,base,body,ref=images.visual,images.rich,images.base,images.body,images.ref
headers=visual.load("run-exchange-integrated-web-figure-geometry")
W,T,O,S,X=rich.W,rich.T,rich.O,rich.S,rich.X
A,WP,D,PIC=visual.A,visual.WP,visual.D,visual.PIC
FO="{urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0}"
MODEL="urn:omi:profile:reference-integrated-office-figure-geometry-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-office-figure-geometry-roundtrip:0.1.0"
ERRORS=images.ERRORS+headers.ERRORS
SCALE=100000
EDGES=("left","top","right","bottom")
SHORT=("l","t","r","b")
PARA="OMIGeometryPara_"
GRAPHIC="OMIGeometryGraphic_"

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="figureGeometry"},profile=images.MODEL)

def figures(m):
    return images.primary(primary(m))["figures"]

def uint(raw):
    return int.from_bytes(raw,"big")

def source_dimensions(path,raw):
    try:
        return headers.raster_dimensions(path,raw)
    except headers.ERRORS as exc:
        fail(str(exc))

def png_density(path,raw):
    """Read one metric pHYs chunk before IDAT; no inferred default PPI."""
    if not path.endswith(".png"):
        fail("CROP_REQUIRES_METRIC_PNG_DENSITY")
    pos=8
    found=None
    for _ in range(1024):
        if pos+12>len(raw):
            break
        size=uint(raw[pos:pos+4])
        tag=raw[pos+4:pos+8]
        end=pos+12+size
        if end>len(raw):
            fail("INVALID_PNG_CHUNK")
        if tag==b"IDAT":
            if found is None:
                fail("CROP_REQUIRES_METRIC_PNG_DENSITY")
            return found
        if tag==b"IEND":
            break
        if tag==b"pHYs":
            chunk=raw[pos+8:pos+8+size]
            if found is not None or size!=9 or chunk[8]!=1 or zlib.crc32(raw[pos+4:pos+8+size])!=uint(raw[pos+8+size:end]):
                fail("INVALID_PNG_DENSITY")
            found=(uint(chunk[:4]),uint(chunk[4:8]))
            if not all(1<=n<=100000000 for n in found):
                fail("INVALID_PNG_DENSITY")
        pos=end
    fail("CROP_REQUIRES_METRIC_PNG_DENSITY")

def check_crop(c):
    if not isinstance(c,dict) or set(c)!=set(EDGES) or any(type(v) is not int or not 0<=v<SCALE for v in c.values()):
        fail("INVALID_CROP_INSETS")
    if c["left"]+c["right"]>=SCALE or c["top"]+c["bottom"]>=SCALE:
        fail("EMPTY_CROP_RECTANGLE")
    return c

def source_evidence(f,payloads,c):
    path=f["asset"]
    if path not in payloads:
        fail("MISSING_IMAGE_PART")
    raw=payloads[path]
    w,h=source_dimensions(path,raw)
    if not any(c.values()):
        return w,h,None
    dx,dy=png_density(path,raw)
    return w,h,(Fraction(w*1000000,dx),Fraction(h*1000000,dy))

def clip_um(c,natural):
    if not any(c.values()):
        return [0,0,0,0]
    if natural is None:
        fail("MISSING_CROP_PHYSICAL_BASIS")
    w,h=natural
    values=[Fraction(c[k],SCALE)*v for k,v in zip(EDGES,(w,h,w,h))]
    if any(v.denominator!=1 or not 0<=v<=10000000 for v in values):
        fail("CROP_NOT_EXACTLY_REPRESENTABLE")
    return [int(v) for v in values]

def crop_from_clip(values,natural):
    if not any(values):
        return dict.fromkeys(EDGES,0)
    if natural is None:
        fail("MISSING_CROP_PHYSICAL_BASIS")
    w,h=natural
    result=[Fraction(v*SCALE,size) for v,size in zip(values,(w,h,w,h))]
    if any(v.denominator!=1 for v in result):
        fail("CROP_NOT_EXACTLY_REPRESENTABLE")
    return check_crop(dict(zip(EDGES,map(int,result))))

def validate(m):
    if not isinstance(m,dict) or set(m)!={"profile",*visual.KEYS,"tables","figures","blockOrder","cellMarks","captions","cellBlocks","visualCalls","visualNotes","cellFigures","figureGeometry"} or m["profile"]!=MODEL:
        fail("INVALID_OFFICE_FIGURE_GEOMETRY_MODEL")
    images.references.dump(m)
    images.validate(primary(m))
    rows=m["figureGeometry"]
    if not isinstance(rows,list) or len(rows)>128:
        fail("INVALID_GEOMETRY_INVENTORY")
    order={f["id"]:i for i,f in enumerate(figures(m))}
    last=-1
    for g in rows:
        if not isinstance(g,dict) or set(g)!={"figureId","crop","alignment"} or not isinstance(g["figureId"],str) or g["figureId"] not in order or order[g["figureId"]]<=last:
            fail("INVALID_GEOMETRY_IDENTITY_OR_ORDER")
        last=order[g["figureId"]]
        check_crop(g["crop"])
        if g["alignment"] not in ("left","center","right"):
            fail("INVALID_IMAGE_ALIGNMENT")
    return m

def evidence(m,payloads):
    visual.inventory(images.primary(primary(m)),payloads)
    lookup={f["id"]:f for f in figures(m)}
    result=[]
    for g in m["figureGeometry"]:
        f=lookup[g["figureId"]]
        c=g["crop"]
        w,h,natural=source_evidence(f,payloads,c)
        clip=clip_um(c,natural)
        x=Fraction(w*(SCALE-c["left"]-c["right"])*25400,SCALE*f["widthUm"])
        y=Fraction(h*(SCALE-c["top"]-c["bottom"])*25400,SCALE*f["heightUm"])
        def rational(v):
            return dict(numerator=v.numerator,denominator=v.denominator)
        result.append(dict(figureId=f["id"],pixelWidth=w,pixelHeight=h,
                           sourceSizeUm=[rational(v) for v in natural] if natural else None,
                           clipUm=dict(zip(EDGES,clip)),effectivePpi=dict(x=rational(x),y=rational(y))))
    return result

def nodes(root,fmt):
    p_tag=W+"p" if fmt=="docx" else T+"p"
    seen=set()
    for p in visual.container(root,fmt).iter(p_tag):
        ident=rich.visual_owner(p,fmt)
        if ident is not None:
            if ident in seen:
                fail("DUPLICATE_IMAGE_ID")
            seen.add(ident)
            yield ident,p

def fill_node(p):
    n=p.find(W+"r/"+W+"drawing/"+WP+"inline/"+A+"graphic/"+A+"graphicData/"+PIC+"pic/"+PIC+"blipFill")
    if n is None:
        fail("MISSING_NATIVE_IMAGE_FILL")
    return n

def frame_node(p):
    n=p.find(D+"frame")
    if n is None:
        fail("MISSING_NATIVE_IMAGE_FRAME")
    return n

def word_alignment(value):
    p=ET.Element(W+"pPr")
    ET.SubElement(p,W+"jc",{W+"val":value})
    return p

def word_crop(c):
    return ET.Element(A+"srcRect",{s:str(c[k]) for k,s in zip(EDGES,SHORT)})

def paragraph_style(ident,alignment):
    n=ET.Element(S+"style",{S+"name":PARA+ident,S+"family":"paragraph"})
    ET.SubElement(n,S+"paragraph-properties",{FO+"text-align":alignment})
    return n

def graphic_style(ident,clip):
    n=ET.Element(S+"style",{S+"name":GRAPHIC+ident,S+"family":"graphic"})
    l,t,r,b=clip
    ET.SubElement(n,S+"graphic-properties",{FO+"clip":"rect("+" ".join(visual.mm(v) for v in (t,r,b,l))+")"})
    return n

def members(m,fmt,payloads):
    validate(m)
    observed={r["figureId"]:r for r in evidence(m,payloads)}
    parts=images.members(primary(m),fmt,payloads)
    root=base.parse(parts[base.path(fmt)])
    values={g["figureId"]:g for g in m["figureGeometry"]}
    seen=set()
    for ident,p in nodes(root,fmt):
        if ident not in values:
            continue
        seen.add(ident)
        g=values[ident]
        if fmt=="docx":
            p.insert(0,word_alignment(g["alignment"]))
            fill_node(p).insert(1,word_crop(g["crop"]))
        else:
            p.set(T+"style-name",PARA+ident)
            frame_node(p).set(D+"style-name",GRAPHIC+ident)
    if seen!=set(values):
        fail("UNRESOLVED_GEOMETRY_IMAGE")
    if fmt=="odt" and values:
        auto=root.find(O+"automatic-styles")
        if auto is None:
            auto=ET.Element(O+"automatic-styles")
            root.insert(0,auto)
        for g in m["figureGeometry"]:
            ident=g["figureId"]
            auto.append(paragraph_style(ident,g["alignment"]))
            auto.append(graphic_style(ident,[observed[ident]["clipUm"][k] for k in EDGES]))
    parts[base.path(fmt)]=base.base.xml(root)
    return parts

def encode(m,fmt,payloads):
    if fmt not in base.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    try:
        return base.office.archive(members(m,fmt,payloads).items())
    except ERRORS as exc:
        fail(str(exc))

def parse_clip(n,ident):
    prop=n.find(S+"graphic-properties")
    raw=prop.get(FO+"clip","") if prop is not None else ""
    if not raw.startswith("rect(") or not raw.endswith(")"):
        fail("INVALID_NATIVE_CLIP")
    vals=raw[5:-1].split(" ")
    if len(vals)!=4:
        fail("INVALID_NATIVE_CLIP")
    t,r,b,l=(visual.parse_mm(v) for v in vals)
    result=[l,t,r,b]
    if not base.base.same(n,graphic_style(ident,result)):
        fail("INVALID_NATIVE_GRAPHIC_STYLE")
    return result

def project(data,fmt):
    parts=visual.read_parts(data,fmt)
    projected=dict(parts)
    if base.path(fmt) not in parts:
        fail("MISSING_DOCUMENT_BODY")
    root=base.parse(parts[base.path(fmt)])
    styles={}
    if fmt=="odt":
        auto=root.find(O+"automatic-styles")
        if auto is not None:
            for n in list(auto):
                name=n.get(S+"name","")
                if name.startswith((PARA,GRAPHIC)):
                    if name in styles:
                        fail("DUPLICATE_GEOMETRY_STYLE")
                    styles[name]=n
                    auto.remove(n)
            if not len(auto):
                root.remove(auto)
    rows={}
    for ident,p in nodes(root,fmt):
        if fmt=="docx":
            pr=p.find(W+"pPr")
            fill=fill_node(p)
            crop=fill.find(A+"srcRect")
            if pr is None and crop is None:
                continue
            if pr is None or crop is None or set(crop.attrib)!=set(SHORT):
                fail("INVALID_NATIVE_GEOMETRY")
            jc=pr.find(W+"jc")
            alignment=jc.get(W+"val") if jc is not None else None
            if alignment not in ("left","center","right") or not base.base.same(pr,word_alignment(alignment)):
                fail("INVALID_NATIVE_ALIGNMENT")
            if any(not re.fullmatch(r"0|[1-9][0-9]{0,4}",v) for v in crop.attrib.values()):
                fail("INVALID_NATIVE_CROP")
            c=check_crop({k:int(crop.get(s)) for k,s in zip(EDGES,SHORT)})
            if not base.base.same(crop,word_crop(c)):
                fail("INVALID_NATIVE_CROP")
            p.remove(pr)
            fill.remove(crop)
        else:
            frame=frame_node(p)
            pn=p.get(T+"style-name")
            gn=frame.get(D+"style-name")
            if pn is None and gn is None:
                continue
            if pn!=PARA+ident or gn!=GRAPHIC+ident or pn not in styles or gn not in styles:
                fail("INVALID_GEOMETRY_STYLE_BINDING")
            ps,gs=styles.pop(pn),styles.pop(gn)
            prop=ps.find(S+"paragraph-properties")
            alignment=prop.get(FO+"text-align") if prop is not None else None
            if alignment not in ("left","center","right") or not base.base.same(ps,paragraph_style(ident,alignment)):
                fail("INVALID_NATIVE_ALIGNMENT")
            clip=parse_clip(gs,ident)
            f=visual.read_figure(p,fmt,{})
            path=f["asset"]
            if not isinstance(path,str) or not visual.ASSET.fullmatch(path) or ".." in path:
                fail("INVALID_ASSET_PATH")
            name=visual.part_path(path,fmt)
            if name not in parts:
                fail("MISSING_IMAGE_PART")
            raw=parts[name]
            w,h=source_dimensions(path,raw)
            natural=None
            if any(clip):
                dx,dy=png_density(path,raw)
                natural=(Fraction(w*1000000,dx),Fraction(h*1000000,dy))
            c=crop_from_clip(clip,natural)
            p.attrib.pop(T+"style-name")
            frame.attrib.pop(D+"style-name")
        rows[ident]=dict(figureId=ident,crop=c,alignment=alignment)
    if styles:
        fail("ORPHAN_GEOMETRY_STYLE")
    projected[base.path(fmt)]=base.base.xml(root)
    return parts,base.office.archive(projected.items()),rows

def restore(old,rows,payloads):
    m=dict(old,profile=MODEL,figureGeometry=[])
    ordered=[rows[f["id"]] for f in figures(m) if f["id"] in rows]
    if len(ordered)!=len(rows):
        fail("UNRESOLVED_GEOMETRY_ID")
    m["figureGeometry"]=ordered
    validate(m)
    evidence(m,payloads)
    return m

def decode(data,fmt):
    try:
        parts,projected,rows=project(data,fmt)
        old,payloads=images.decode(projected,fmt)
        m=restore(old,rows,payloads)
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
                fail("UNSUPPORTED_OFFICE_GEOMETRY_STRUCTURE")
        return m,payloads
    except ERRORS as exc:
        fail(str(exc))

def observe(data,fmt):
    m,payloads=decode(data,fmt)
    try:
        _,projected,rows=project(data,fmt)
        old,actual=images.observe(projected,fmt)
        result=restore(old,rows,actual)
        if visual.native.observe(data,fmt)["media"]!=visual.native.observe(projected,fmt)["media"]:
            fail("NATIVE_MEDIA_GEOMETRY_EVIDENCE_MISMATCH")
    except ERRORS as exc:
        fail(str(exc))
    if result!=m or actual!=payloads:
        fail("OFFICE_GEOMETRY_OBSERVATION_MISMATCH")
    return m,payloads

def compare(a,b):
    am,ap=a
    bm,bp=b
    checks=images.compare((primary(am),ap),(primary(bm),bp))["checks"]
    for k,equal in (("native-figure-geometry",am["figureGeometry"]==bm["figureGeometry"]),
                    ("raster-dimensions-and-theoretical-ppi",evidence(am,ap)==evidence(bm,bp))):
        checks.append(dict(id=k,outcome="pass" if equal else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in base.FORMATS or tf not in base.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    m,payloads=decode(source,sf)
    inventory=visual.inventory(images.primary(primary(m)),payloads)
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
                assetInventory=inventory,geometryEvidence=evidence(m,payloads),
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_NATIVE_STRETCH_CROP_AND_PARAGRAPH_ALIGNMENT",
                             "NONZERO_CROP_REQUIRES_METRIC_PNG_PHYS",
                             "EXACT_INTEGER_CROP_CONVERSION_ONLY","NO_ASSUMED_SOURCE_DENSITY",
                             "RASTER_HEADER_ONLY_NO_IMAGE_DECODE","THEORETICAL_PPI_NOT_RENDERED_RESOLUTION",
                             "GEOMETRY_SCAN_SHARED_WITH_DECODER","ORIGINAL_MEDIA_DIGEST_EVIDENCE",
                             "NO_FLOATING_ANCHORS_ROTATION_WRAP_OR_EXIF_ORIENTATION",
                             "NATIVE_STANDARD_APPLICATION_VALIDATION_NOT_RUN",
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
