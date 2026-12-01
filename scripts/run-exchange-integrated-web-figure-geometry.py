"""Explicit figure geometry declarations and bounded raster header evidence."""
import importlib.util
import json
import sys
import zlib
from fractions import Fraction
from pathlib import Path

spec=importlib.util.spec_from_file_location("cell_figures",Path(__file__).with_name("run-exchange-integrated-web-cell-figures.py"))
figures=importlib.util.module_from_spec(spec)
spec.loader.exec_module(figures)
assets,visual,base,body=figures.assets,figures.visual,figures.base,figures.body
MODEL="urn:omi:profile:reference-integrated-web-figure-geometry-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-web-figure-geometry-roundtrip:0.1.0"
ATTR={"jats":"{urn:omi:reference:figure-geometry:0.1.0}geometry","html":"data-omi-geometry"}
ERRORS=figures.ERRORS
PPM=1000000
MAX_PIXELS=100000
MAX_AREA=1000000000

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="figureGeometry"},profile=figures.MODEL)

def integer(value,lo,hi):
    return type(value) is int and lo<=value<=hi

def dimensions(w,h):
    if not integer(w,1,MAX_PIXELS) or not integer(h,1,MAX_PIXELS) or w*h>MAX_AREA:
        fail("IMAGE_DIMENSION_LIMIT")
    return w,h

def uint(raw,order="big"):
    return int.from_bytes(raw,order)

def raster_dimensions(path,raw):
    """Read bounded header dimensions only; never decompress image pixels."""
    kind=assets.media_type(path,raw)
    if kind=="image/png":
        if len(raw)<33 or raw[8:16]!=b"\x00\x00\x00\x0dIHDR" or zlib.crc32(raw[12:29])!=uint(raw[29:33]):
            fail("INVALID_PNG_HEADER")
        return dimensions(uint(raw[16:20]),uint(raw[20:24]))
    if kind=="image/jpeg":
        pos=2
        # Supported SOF types: baseline, extended sequential, progressive.
        # Reject other SOF types and missing dimensions before scan data.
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
                return dimensions(uint(segment[3:5]),uint(segment[1:3]))
            if 0xC0<=marker<=0xCF and marker not in (0xC4,0xC8,0xCC):
                fail("UNSUPPORTED_JPEG_FRAME")
            pos+=size
        fail("MISSING_JPEG_DIMENSIONS")
    # Only the first WebP image/canvas chunk is examined. RIFF size and
    # chunk bounds must agree, but later image data are not decoded.
    if len(raw)<20 or uint(raw[4:8],"little")+8!=len(raw):
        fail("INVALID_WEBP_HEADER")
    tag=raw[12:16]
    size=uint(raw[16:20],"little")
    if 20+size+(size%2)>len(raw):
        fail("INVALID_WEBP_HEADER")
    chunk=raw[20:20+size]
    if tag==b"VP8X" and size==10:
        return dimensions(uint(chunk[4:7],"little")+1,uint(chunk[7:10],"little")+1)
    if tag==b"VP8 " and size>=10 and not (chunk[0]&1) and chunk[3:6]==b"\x9d\x01\x2a":
        return dimensions(uint(chunk[6:8],"little")&0x3fff,uint(chunk[8:10],"little")&0x3fff)
    if tag==b"VP8L" and size>=5 and chunk[0]==0x2f:
        packed=uint(chunk[1:5],"little")
        if packed>>29:
            fail("INVALID_WEBP_HEADER")
        return dimensions((packed&0x3fff)+1,((packed>>14)&0x3fff)+1)
    fail("UNSUPPORTED_WEBP_HEADER")

def validate(m):
    if not isinstance(m,dict) or set(m)!={"profile",*visual.KEYS,"tables","figures","blockOrder","visualMarks","cellBlocks","visualCalls","visualNotes","cellFigures","figureGeometry"} or m["profile"]!=MODEL:
        fail("INVALID_FIGURE_GEOMETRY_DOCUMENT")
    assets.dump(m)
    figures.validate(primary(m))
    rows=m["figureGeometry"]
    if not isinstance(rows,list) or len(rows)>128:
        fail("INVALID_GEOMETRY_INVENTORY")
    order={f["id"]:i for i,f in enumerate(figures.asset_figures(m))}
    last=-1
    for g in rows:
        if not isinstance(g,dict) or set(g)!={"figureId","pixelWidth","pixelHeight","frameWidthUm","frameHeightUm","cropPpm","fit","alignment","declaredPpi"}:
            fail("INVALID_FIGURE_GEOMETRY")
        ident=g["figureId"]
        if not isinstance(ident,str) or ident not in order or order[ident]<=last:
            fail("INVALID_GEOMETRY_IDENTITY_OR_ORDER")
        last=order[ident]
        dimensions(g["pixelWidth"],g["pixelHeight"])
        if any(not integer(g[k],1,10000000) for k in ("frameWidthUm","frameHeightUm")):
            fail("INVALID_FRAME_SIZE")
        c=g["cropPpm"]
        if not isinstance(c,dict) or set(c)!={"x","y","width","height"} or not all(integer(c[k],0,PPM) for k in c):
            fail("INVALID_CROP")
        if not c["width"] or not c["height"] or c["x"]+c["width"]>PPM or c["y"]+c["height"]>PPM:
            fail("INVALID_CROP")
        if g["fit"] not in ("contain","cover","stretch") or g["alignment"] not in ("left","center","right"):
            fail("INVALID_FIT_OR_ALIGNMENT")
        dpi=g["declaredPpi"]
        if dpi is not None and (not isinstance(dpi,dict) or set(dpi)!={"x","y"} or not all(integer(v,1,100000) for v in dpi.values())):
            fail("INVALID_DECLARED_PPI")
    return m

def verify_asset_metadata(m,payloads):
    lookup={f["id"]:f["asset"] for f in figures.asset_figures(m)}
    cache={}
    for g in m["figureGeometry"]:
        p=lookup[g["figureId"]]
        if p not in cache:
            cache[p]=raster_dimensions(p,payloads[p])
        if cache[p]!=(g["pixelWidth"],g["pixelHeight"]):
            fail("RASTER_DIMENSION_MISMATCH")

def effective(g):
    # Theoretical density of the declared crop in a physical frame,
    # assuming raw encoded axes, no orientation or subsequent transform.
    c=g["cropPpm"]
    x=Fraction(g["pixelWidth"]*c["width"]*25400,PPM*g["frameWidthUm"])
    y=Fraction(g["pixelHeight"]*c["height"]*25400,PPM*g["frameHeightUm"])
    if g["fit"]=="contain":
        x=y=max(x,y)
    elif g["fit"]=="cover":
        x=y=min(x,y)
    return dict(figureId=g["figureId"],x=dict(numerator=x.numerator,denominator=x.denominator),
                y=dict(numerator=y.numerator,denominator=y.denominator))

def nodes(root,fmt):
    tag="fig" if fmt=="jats" else "figure"
    image="graphic" if fmt=="jats" else "img"
    for n in root.iter(tag):
        img=n.find(image)
        if img is None:
            fail("MISSING_GEOMETRY_IMAGE")
        yield n.get("id"),img

def encode(m,fmt):
    validate(m)
    root=base.parse(figures.encode(primary(m),fmt),fmt)
    values={g["figureId"]:g for g in m["figureGeometry"]}
    for ident,img in nodes(root,fmt):
        if ident in values:
            img.set(ATTR[fmt],assets.dump(values[ident]).decode("ascii"))
    return visual.serialize(root,fmt)

def project(data,fmt):
    root=base.parse(data,fmt)
    rows={}
    for ident,img in nodes(root,fmt):
        raw=img.attrib.pop(ATTR[fmt],None)
        if raw is None:
            continue
        if not raw.isascii() or len(raw)>4096:
            fail("INVALID_GEOMETRY_DECLARATION")
        value=assets.load(raw.encode("ascii"))
        if not isinstance(value,dict) or value.get("figureId")!=ident or ident in rows or assets.dump(value)!=raw.encode("ascii"):
            fail("INVALID_GEOMETRY_DECLARATION")
        rows[ident]=value
    projected=visual.serialize(root,fmt)
    model=figures.decode(projected,fmt)
    ordered=[rows[f["id"]] for f in figures.asset_figures(model) if f["id"] in rows]
    if len(ordered)!=len(rows):
        fail("UNRESOLVED_GEOMETRY_IDENTITY")
    return projected,ordered

def reconstruct(m,rows):
    return validate(dict(m,profile=MODEL,figureGeometry=rows))

def decode(data,fmt):
    try:
        projected,rows=project(data,fmt)
        m=reconstruct(figures.decode(projected,fmt),rows)
        if not base.web.same(base.parse(data,fmt),base.parse(encode(m,fmt),fmt)):
            fail("UNSUPPORTED_GEOMETRY_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))

def observe(data,fmt):
    m=decode(data,fmt)
    try:
        projected,rows=project(data,fmt)
        result=reconstruct(figures.observe(projected,fmt),rows)
    except ERRORS as exc:
        fail(str(exc))
    if m!=result:
        fail("GEOMETRY_OBSERVATION_MISMATCH")
    return result

def compare(a,b):
    checks=figures.compare(primary(a),primary(b))["checks"]
    for k,equal in (("figure-geometry-declarations",a["figureGeometry"]==b["figureGeometry"]),
                    ("theoretical-effective-ppi",[effective(g) for g in a["figureGeometry"]]==[effective(g) for g in b["figureGeometry"]])):
        checks.append(dict(id=k,outcome="pass" if equal else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

class Codec:
    validate=staticmethod(validate)
    encode=staticmethod(encode)
    decode=staticmethod(decode)
    observe=staticmethod(observe)
    compare=staticmethod(compare)
    asset_figures=staticmethod(figures.asset_figures)
    verify_asset_metadata=staticmethod(verify_asset_metadata)

def pack(document,fmt,payloads):
    return assets.pack(document,fmt,payloads,codec=Codec)

def unpack(raw,fmt):
    return assets.unpack(raw,fmt,codec=Codec)

def run(source,sf,tf):
    try:
        report,files=assets.run(source,sf,tf,codec=Codec)
    except ERRORS as exc:
        fail(str(exc))
    m=assets.load(files["intermediate.json"])["document"]
    report["profile"]=PROFILE
    report["geometryCount"]=len(m["figureGeometry"])
    report["effectivePpi"]=[effective(g) for g in m["figureGeometry"]]
    report["diagnostics"].remove("PLAIN_CELL_AND_CAPTION_TEXT_ONLY")
    report["diagnostics"].extend(["PROFILE_SPECIFIC_GEOMETRY_ATTRIBUTES_NOT_NATIVE_LAYOUT",
                                  "RASTER_HEADER_DIMENSIONS_ONLY","DECLARED_SOURCE_PPI_NOT_MEASURED",
                                  "THEORETICAL_EFFECTIVE_PPI_NOT_RENDERED_RESOLUTION",
                                  "RAW_ENCODED_AXES_NO_EXIF_ORIENTATION","NO_COLOR_PROFILE_OR_IMAGE_DECODE",
                                  "GEOMETRY_SCAN_SHARED_WITH_DECODER","NO_EFFECTIVE_LAYOUT"])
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
