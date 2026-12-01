"""Bounded native EPUB raster figures and embedded IDML images."""
import base64
import binascii
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("publication_tables",Path(__file__).with_name("run-exchange-integrated-publication-tables.py"))
previous=importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
base,pub,notes,body,H=previous.base,previous.pub,previous.notes,previous.body,previous.H
MODEL="urn:omi:profile:reference-integrated-publication-figure-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-publication-figure-roundtrip:0.1.0"
ERRORS=previous.ERRORS
ID=re.compile(r"omi-figure-[a-zA-Z0-9]{1,32}\Z")
ASSET=re.compile(r"images/([0-9a-f]{64})\.(png|jpg)\Z")
MAX_BYTES=65536
MAX_TOTAL=262144
OPF="EPUB/book.opf"
PARA,CHAR=previous.PARA,previous.CHAR
PSTYLE,CSTYLE=previous.PSTYLE,previous.CSTYLE

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k not in ("figures","assets")},profile=previous.MODEL)

def dump(m):
    return previous.previous.dump(m)

def media(path,raw):
    match=ASSET.fullmatch(path) if isinstance(path,str) else None
    if not match or not isinstance(raw,bytes) or not 1<=len(raw)<=MAX_BYTES:
        fail("INVALID_FIGURE_ASSET")
    if hashlib.sha256(raw).hexdigest()!=match[1]:
        fail("ASSET_DIGEST_MISMATCH")
    ext=match[2]
    if ext=="png" and raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png","$ID/PNG"
    if ext=="jpg" and raw.startswith(b"\xff\xd8\xff") and raw.endswith(b"\xff\xd9"):
        return "image/jpeg","$ID/JPEG"
    fail("ASSET_SIGNATURE_MISMATCH")

def binary(value):
    if not isinstance(value,str) or not 1<=len(value)<=4*((MAX_BYTES+2)//3):
        fail("ASSET_SIZE_LIMIT")
    try:
        raw=base64.b64decode(value,validate=True)
    except (ValueError,binascii.Error):
        fail("INVALID_ASSET_BASE64")
    if base64.b64encode(raw).decode("ascii")!=value:
        fail("NONCANONICAL_ASSET_BASE64")
    return raw

def lexical(s):
    return isinstance(s,str) and len(s)<=4096 and all(32<=ord(c)<=0xD7FF or 0xE000<=ord(c)<=0xFFFD or 0x10000<=ord(c)<=0x10FFFF for c in s)

def validate(m):
    if not isinstance(m,dict) or set(m)!={"profile","records","notes","bibliography","citations","callOrder","noteCitations","tables","figures","assets"} or m["profile"]!=MODEL:
        fail("INVALID_PUBLICATION_FIGURE_MODEL")
    previous.validate(primary(m))
    figures,assets=m["figures"],m["assets"]
    if not isinstance(figures,list) or len(figures)>32 or not isinstance(assets,dict) or len(assets)>32:
        fail("FIGURE_LIMIT")
    owners={r["id"]:i for i,r in enumerate(m["records"])}
    ids={r["id"] for r in m["records"]+m["notes"]+m["bibliography"]+m["tables"]}
    counts={}
    for t in m["tables"]:
        counts[t["after"]]=counts.get(t["after"],0)+1
    sizes={}
    for path,value in assets.items():
        raw=binary(value)
        media(path,raw)
        sizes[path]=len(raw)
    used=set()
    last=(-1,-1)
    total=0
    for f in figures:
        if not isinstance(f,dict) or set(f)!={"id","after","afterTables","asset","alt","caption"}:
            fail("INVALID_FIGURE")
        ident,owner,index,path=f["id"],f["after"],f["afterTables"],f["asset"]
        if not isinstance(ident,str) or not ID.fullmatch(ident) or ident in ids:
            fail("INVALID_FIGURE_ID")
        ids.add(ident)
        if not isinstance(owner,str) or owner not in owners or type(index) is not int or not 0<=index<=counts.get(owner,0):
            fail("INVALID_FIGURE_POSITION")
        point=(owners[owner],index)
        if point<last:
            fail("INVALID_FIGURE_ORDER")
        last=point
        if not isinstance(path,str) or path not in assets or not lexical(f["alt"]) or not lexical(f["caption"]):
            fail("INVALID_FIGURE_CONTENT")
        used.add(path)
        total+=sizes[path]  # repeated IDML embeds also count against the budget
    if used!=set(assets) or total>MAX_TOTAL:
        fail("ASSET_INVENTORY_OR_SIZE")
    dump(m)
    return m

def epub_figure(f):
    n=ET.Element(H+"figure",{"id":f["id"]})
    ET.SubElement(n,H+"img",{"src":f["asset"],"alt":f["alt"]})
    ET.SubElement(n,H+"figcaption").text=f["caption"]
    return n

def idml_figure(f,value):
    ident=f["id"]
    _,kind=media(f["asset"],binary(value))
    p=ET.Element(PARA,PSTYLE)
    ch=ET.SubElement(p,CHAR,CSTYLE)
    rect=ET.SubElement(ch,"Rectangle",dict(Self=ident,ContentType="GraphicType",ItemTransform="1 0 0 1 0 0"))
    props=ET.SubElement(rect,"Properties")
    geometry=ET.SubElement(props,"PathGeometry")
    gp=ET.SubElement(geometry,"GeometryPathType",PathOpen="false")
    points=ET.SubElement(gp,"PathPointArray")
    for point in ("0 0","72 0","72 72","0 72"):
        ET.SubElement(points,"PathPointType",dict(Anchor=point,LeftDirection=point,RightDirection=point))
    ET.SubElement(rect,"AnchoredObjectSetting",AnchoredPosition="InlinePosition")
    ET.SubElement(rect,"ObjectExportOption",AltTextSourceType="SourceCustom",CustomAltText=f["alt"])
    image=ET.SubElement(rect,"Image",dict(Self=ident+"-image",ImageTypeName=kind,ItemTransform="1 0 0 1 0 0"))
    ip=ET.SubElement(image,"Properties")
    ET.SubElement(ip,"GraphicBounds",Left="0",Top="0",Right="72",Bottom="72")
    ET.SubElement(image,"Link",dict(Self=ident+"-link",StoredState="Embedded",LinkResourceFormat=kind,
                                  LinkResourceURI="file:"+f["asset"]))
    ET.SubElement(image,"Contents").text=value
    ET.SubElement(ch,"Content").text=f["caption"]
    return p

def groups(m):
    out={}
    for f in m["figures"]:
        out.setdefault(f["after"],{}).setdefault(f["afterTables"],[]).append(f)
    return out

def insert(container,anchors,lookup,make):
    # All anchors are existing nodes, so equal-boundary figure order is stable.
    for index,anchor in enumerate(anchors):
        for offset,f in enumerate(lookup.get(index,[]),1):
            container.insert(list(container).index(anchor)+offset,make(f))

def members(m,fmt):
    validate(m)
    if fmt not in pub.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    parts=previous.members(primary(m),fmt)
    grouped=groups(m)
    if fmt=="epub":
        root=notes.parse(parts[base.TEXT])
        main=root.find(H+"body")
        owners={}
        current=None
        for n in main:
            if n.tag==H+"p":
                current=n.get("id")
                owners[current]=[n]
            elif n.tag==H+"table" and current is not None:
                owners[current].append(n)
            else:
                current=None
        for owner,lookup in grouped.items():
            insert(main,owners[owner],lookup,epub_figure)
        parts[base.TEXT]=pub.xml_bytes(root)
        opf=notes.parse(parts[OPF])
        manifest=opf.find(pub.P+"manifest")
        for i,path in enumerate(sorted(m["assets"]),1):
            raw=binary(m["assets"][path])
            kind,_=media(path,raw)
            ET.SubElement(manifest,pub.P+"item",id="omi-raster-"+str(i),href=path,**{"media-type":kind})
            parts["EPUB/"+path]=raw
        parts[OPF]=pub.xml_bytes(opf)
    else:
        for owner,lookup in grouped.items():
            path=base.story_path(owner)
            root=notes.parse(parts[path])
            story=root.find("Story")
            anchors=list(story)
            insert(story,anchors,lookup,lambda f:idml_figure(f,m["assets"][f["asset"]]))
            parts[path]=pub.xml_bytes(root)
    return parts

def encode(m,fmt):
    return pub.office.archive(members(m,fmt).items())

def read_epub(n,owner,index,parts):
    image=n.find(H+"img")
    caption=n.find(H+"figcaption")
    if image is None or caption is None or len(caption):
        fail("INVALID_NATIVE_FIGURE")
    path=image.get("src")
    if not isinstance(path,str) or not ASSET.fullmatch(path) or "EPUB/"+path not in parts:
        fail("UNRESOLVED_ASSET")
    raw=parts["EPUB/"+path]
    media(path,raw)
    return dict(id=n.get("id"),after=owner,afterTables=index,asset=path,alt=image.get("alt"),caption=caption.text or ""),base64.b64encode(raw).decode("ascii")

def read_idml(p,rect,owner,index):
    image=rect.find("Image")
    alt=rect.find("ObjectExportOption")
    caption=p.find(CHAR+"/Content")
    if image is None or alt is None or caption is None or len(caption):
        fail("INVALID_NATIVE_FIGURE")
    link=image.find("Link")
    value=image.findtext("Contents")
    if link is None or link.get("StoredState")!="Embedded":
        fail("UNSUPPORTED_EXTERNAL_LINK")
    uri=link.get("LinkResourceURI","")
    if not uri.startswith("file:"):
        fail("UNSUPPORTED_EXTERNAL_LINK")
    path=uri[5:]
    media(path,binary(value))
    return dict(id=rect.get("Self"),after=owner,afterTables=index,asset=path,alt=alt.get("CustomAltText"),caption=caption.text or ""),value

def project(data,fmt):
    if fmt not in pub.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    parts=pub.read_members(data)
    result=dict(parts)
    figures=[]
    assets={}
    total=0
    def add(f,value):
        nonlocal total
        path=f["asset"]
        if path in assets and assets[path]!=value:
            fail("CONFLICTING_ASSET")
        assets[path]=value
        total+=len(binary(value))
        figures.append(f)
        if len(figures)>32 or total>MAX_TOTAL:
            fail("FIGURE_LIMIT")
    if fmt=="epub":
        root=notes.parse(parts[base.TEXT])
        main=root.find(H+"body")
        owner=None
        index=0
        for n in list(main):
            if n.tag==H+"p":
                owner=n.get("id")
                index=0
            elif n.tag==H+"table":
                index+=1
            elif n.tag==H+"figure":
                if owner is None:
                    fail("INVALID_FIGURE_POSITION")
                add(*read_epub(n,owner,index,parts))
                main.remove(n)
            else:
                owner=None
        result[base.TEXT]=pub.xml_bytes(root)
        opf=notes.parse(parts[OPF])
        manifest=opf.find(pub.P+"manifest")
        for n in list(manifest):
            if n.get("href") in assets:
                manifest.remove(n)
        result[OPF]=pub.xml_bytes(opf)
        for path in assets:
            result.pop("EPUB/"+path)
    else:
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
            index=0
            for p in list(story):
                if p.tag!=PARA:
                    continue
                if p.find(CHAR+"/Table") is not None:
                    index+=1
                rect=p.find(CHAR+"/Rectangle")
                if rect is not None:
                    add(*read_idml(p,rect,story.get("Self"),index))
                    story.remove(p)
            result[path]=pub.xml_bytes(root)
    return parts,pub.office.archive(result.items()),figures,assets

def reconstruct(m,figures,assets):
    return validate(dict(m,profile=MODEL,figures=figures,assets=assets))

def decode(data,fmt):
    try:
        parts,projected,figures,assets=project(data,fmt)
        m=reconstruct(previous.decode(projected,fmt),figures,assets)
        expected=members(m,fmt)
        if set(parts)!=set(expected):
            fail("UNSUPPORTED_PACKAGE_PART")
        for path,raw in parts.items():
            if path=="mimetype" or path.startswith("EPUB/images/"):
                if raw!=expected[path]:
                    fail("ASSET_OR_PACKAGE_MISMATCH")
            elif not pub.same(notes.parse(raw),notes.parse(expected[path])):
                fail("UNSUPPORTED_PUBLICATION_FIGURE_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))
    except (KeyError,TypeError,AttributeError,IndexError,ValueError,RecursionError):
        fail("INVALID_PUBLICATION_FIGURE_STRUCTURE")

def observe(data,fmt):
    m=decode(data,fmt)
    _,projected,figures,assets=project(data,fmt)
    if reconstruct(previous.observe(projected,fmt),figures,assets)!=m:
        fail("FIGURE_OBSERVATION_MISMATCH")
    return m

def compare(a,b):
    checks=previous.compare(primary(a),primary(b))["checks"]
    for k in ("figures","assets"):
        checks.append(dict(id=k,outcome="pass" if a[k]==b[k] else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in pub.FORMATS or tf not in pub.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    m=decode(source,sf)
    raw=dump(m)
    target=encode(json.loads(raw),tf)
    returned=encode(decode(target,tf),sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    f,r,rt=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":raw,"target."+tf:target,"returned."+sf:returned}
    inventory=[dict(path=p,sha256=hashlib.sha256(binary(v)).hexdigest(),bytes=len(binary(v))) for p,v in sorted(m["assets"].items())]
    return dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
        fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (f,r,rt)) else "fail",
        sourceFormat=sf,targetFormat=tf,forward=f,backward=r,roundTrip=rt,figureCount=len(m["figures"]),assetInventory=inventory,
        artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(raw),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
        diagnostics=["RESTRICTED_NATIVE_EMBEDDED_RASTER_FIGURES","EXACT_ASSET_BYTES_SIGNATURE_CHECK_ONLY","FIGURE_SCAN_SHARED_WITH_DECODER",
            "FIXED_IDML_FRAME_NOT_LAYOUT_EQUIVALENCE","CAPTION_PLAIN_TEXT_IN_SAME_IDML_RANGE","NO_EXTERNAL_LINK_RESOLUTION",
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
            f.write(dump(report))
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
