"""Restricted native DOCX/ODT visual blocks over the integrated office model."""
import io
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
import importlib.util

def load(name):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(name+".py"))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

prior=load("run-exchange-integrated-office-note-only")
grid=load("reconstruct-exchange-table-grid")
native=grid.native
base,body,ref=prior.base,prior.body,prior.ref
W,W14,O,T,X=base.W,base.W14,base.O,base.T,base.X
TB,D,SVG,A,WP,R,REL,XL=native.TB,native.D,native.SVG,native.A,native.WP,native.R,native.REL,native.XL
PIC="{http://schemas.openxmlformats.org/drawingml/2006/picture}"
CT=body.CT
M=base.M
MODEL="urn:omi:profile:reference-integrated-office-visual-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-office-visual-roundtrip:0.1.0"
KEYS=("paragraphs","notes","bibliography","citations","callOrder","noteCitations")
ERRORS=prior.ERRORS+(native.body.ReviewError,)
TABLE_ID=re.compile(r"tbl[A-Za-z0-9_]{1,48}")
FIG_ID=re.compile(r"fig[1-9][0-9]{0,5}")
ASSET=re.compile(r"media/[A-Za-z0-9_-][A-Za-z0-9_.-]{0,100}\.(?:png|jpg|jpeg)")
MAX_ASSET=2*1024*1024

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict(profile=prior.MODEL,**{k:m[k] for k in KEYS})

def lexical(s):
    if not isinstance(s,str) or len(s)>65536 or any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF or ord(c) in (0xFFFE,0xFFFF) for c in s):
        fail("INVALID_VISUAL_TEXT")
    return s

def positive(v,limit):
    return type(v) is int and 1<=v<=limit

def image_paragraph_id(f):
    return "7F"+format(int(f["id"][3:]),"06X")

def geometry(t):
    if not isinstance(t,dict) or set(t)!={"id","rowCount","columnCount","cells"}:
        fail("INVALID_TABLE")
    h,w=t["rowCount"],t["columnCount"]
    if not positive(h,256) or not positive(w,256) or not isinstance(t["cells"],list) or len(t["cells"])>4096:
        fail("INVALID_TABLE_GRID")
    g=grid.Grid()
    last=(-1,-1)
    try:
        for c in t["cells"]:
            if not isinstance(c,dict) or set(c)!={"row","column","rowSpan","columnSpan","text"}:
                fail("INVALID_TABLE_CELL")
            r,k,rs,cs=(c[x] for x in ("row","column","rowSpan","columnSpan"))
            if type(r) is not int or type(k) is not int or not 0<=r<h or not 0<=k<w or not positive(rs,h-r) or not positive(cs,w-k) or (r,k)<=last:
                fail("INVALID_TABLE_CELL")
            last=(r,k)
            g.place(r,k,rs,cs,lexical(c["text"]))
        return g.finish(h,w),g.occupied
    except grid.GridError as exc:
        fail(str(exc))

def validate(m):
    if not isinstance(m,dict) or set(m)!={"profile",*KEYS,"tables","figures","blockOrder"} or m["profile"]!=MODEL:
        fail("INVALID_OFFICE_VISUAL_DOCUMENT")
    prior.old.dump(m)
    prior.validate(primary(m))
    if not all(isinstance(m[k],list) for k in ("tables","figures","blockOrder")) or len(m["tables"])+len(m["figures"])>128 or len(m["blockOrder"])>256:
        fail("RESOURCE_LIMIT")
    paragraphs=[p["id"] for p in m["paragraphs"]]
    ids=set(paragraphs)|{r["id"] for r in m["bibliography"]}|{n["kind"][0]+n["id"] for n in m["notes"]}
    slots=cell_count=text_count=0
    for t in m["tables"]:
        g,_=geometry(t)
        ident=t["id"]
        if not isinstance(ident,str) or not TABLE_ID.fullmatch(ident) or ident in ids:
            fail("VISUAL_IDENTITY_COLLISION")
        ids.add(ident)
        slots+=g["rowCount"]*g["columnCount"]
        cell_count+=len(g["cells"])
        text_count+=sum(len(c["text"]) for c in g["cells"])
        if slots>grid.MAX_REPORT_SLOTS or cell_count>4096 or text_count>1000000:
            fail("RESOURCE_LIMIT")
    for f in m["figures"]:
        if not isinstance(f,dict) or set(f)!={"id","asset","alt","widthUm","heightUm"}:
            fail("INVALID_FIGURE")
        ident=f["id"]
        if not isinstance(ident,str) or not FIG_ID.fullmatch(ident) or ident in ids or "p"+image_paragraph_id(f) in ids:
            fail("VISUAL_IDENTITY_COLLISION")
        ids.add(ident)
        ids.add("p"+image_paragraph_id(f))
        path=f["asset"]
        if not isinstance(path,str) or not ASSET.fullmatch(path) or ".." in path:
            fail("INVALID_ASSET_PATH")
        text_count+=len(lexical(f["alt"]))
        if text_count>1000000 or any(not positive(f[k],10000000) for k in ("widthUm","heightUm")):
            fail("INVALID_FIGURE_SIZE")
    expected=paragraphs+[t["id"] for t in m["tables"]]+[f["id"] for f in m["figures"]]
    order=m["blockOrder"]
    if len(order)!=len(expected) or not all(isinstance(k,str) for k in order) or set(order)!=set(expected):
        fail("INVALID_BLOCK_INVENTORY")
    for group in (paragraphs,[t["id"] for t in m["tables"]],[f["id"] for f in m["figures"]]):
        if [k for k in order if k in set(group)]!=group:
            fail("INVALID_BLOCK_ORDER")
    return m

def media_type(path,raw):
    if path.endswith(".png") and raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if path.endswith((".jpg",".jpeg")) and raw.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    fail("ASSET_SIGNATURE_MISMATCH")

def inventory(m,payloads):
    paths=sorted({f["asset"] for f in m["figures"]})
    if len(paths)>64 or len({p.casefold() for p in paths})!=len(paths) or not isinstance(payloads,dict) or set(payloads)!=set(paths):
        fail("INVALID_ASSET_INVENTORY")
    rows=[]
    for p in paths:
        raw=payloads[p]
        if not isinstance(raw,bytes) or not 1<=len(raw)<=MAX_ASSET:
            fail("ASSET_RESOURCE_LIMIT")
        rows.append(dict(path=p,mediaType=media_type(p,raw),byteLength=len(raw),digest=ref.digest(raw),
                         figureIds=[f["id"] for f in m["figures"] if f["asset"]==p]))
    if sum(r["byteLength"] for r in rows)>body.MAX_BYTES:
        fail("ASSET_RESOURCE_LIMIT")
    return rows

def container(root,fmt):
    node=root.find(W+"body" if fmt=="docx" else O+"body/"+O+"text")
    if node is None:
        fail("MISSING_DOCUMENT_BODY")
    return node

def table_node(t,fmt):
    g,occupied=geometry(t)
    h,w=g["rowCount"],g["columnCount"]
    if fmt=="docx":
        n=ET.Element(W+"tbl",{X+"id":t["id"]})
        props=ET.SubElement(n,W+"tblPr")
        ET.SubElement(props,W+"tblW",{W+"w":str(w*1440),W+"type":"dxa"})
        declared=ET.SubElement(n,W+"tblGrid")
        for _ in range(w):
            ET.SubElement(declared,W+"gridCol",{W+"w":"1440"})
        for r in range(h):
            tr=ET.SubElement(n,W+"tr")
            c=0
            while c<w:
                a=g["cells"][occupied[r,c]]
                tc=ET.SubElement(tr,W+"tc")
                pr=ET.SubElement(tc,W+"tcPr")
                ET.SubElement(pr,W+"tcW",{W+"w":str(a["columnSpan"]*1440),W+"type":"dxa"})
                if a["columnSpan"]>1:
                    ET.SubElement(pr,W+"gridSpan",{W+"val":str(a["columnSpan"])})
                if a["rowSpan"]>1:
                    ET.SubElement(pr,W+"vMerge",{W+"val":"restart" if r==a["row"] else "continue"})
                p=ET.SubElement(tc,W+"p")
                if r==a["row"] and a["text"]:
                    ET.SubElement(ET.SubElement(p,W+"r"),W+"t",{X+"space":"preserve"}).text=a["text"]
                c+=a["columnSpan"]
        return n
    n=ET.Element(TB+"table",{TB+"name":t["id"],X+"id":t["id"]})
    for _ in range(w):
        ET.SubElement(n,TB+"table-column")
    for r in range(h):
        tr=ET.SubElement(n,TB+"table-row")
        for c in range(w):
            a=g["cells"][occupied[r,c]]
            if (r,c)!=(a["row"],a["column"]):
                ET.SubElement(tr,TB+"covered-table-cell")
                continue
            attrs={O+"value-type":"string"}
            for key,attr in (("rowSpan","number-rows-spanned"),("columnSpan","number-columns-spanned")):
                if a[key]>1:
                    attrs[TB+attr]=str(a[key])
            ET.SubElement(ET.SubElement(tr,TB+"table-cell",attrs),T+"p").text=a["text"]
    return n

def mm(um):
    return str(um//1000)+"."+str(um%1000).zfill(3)+"mm"

def parse_mm(value):
    if not isinstance(value,str) or not re.fullmatch(r"[0-9]{1,5}\.[0-9]{3}mm",value):
        fail("INVALID_IMAGE_SIZE")
    a,b=value[:-2].split(".")
    return int(a)*1000+int(b)

def figure_node(f,fmt,rid=None):
    if fmt=="docx":
        p=ET.Element(W+"p",{W14+"paraId":image_paragraph_id(f)})
        inline=ET.SubElement(ET.SubElement(ET.SubElement(p,W+"r"),W+"drawing"),WP+"inline")
        size={"cx":str(f["widthUm"]*36),"cy":str(f["heightUm"]*36)}
        ET.SubElement(inline,WP+"extent",size)
        ET.SubElement(inline,WP+"docPr",{"id":f["id"][3:],"name":f["id"],"descr":f["alt"]})
        graphic=ET.SubElement(ET.SubElement(inline,A+"graphic"),A+"graphicData",{"uri":PIC[1:-1]})
        pic=ET.SubElement(graphic,PIC+"pic")
        nv=ET.SubElement(pic,PIC+"nvPicPr")
        ET.SubElement(nv,PIC+"cNvPr",{"id":"0","name":f["asset"].split("/")[-1]})
        ET.SubElement(nv,PIC+"cNvPicPr")
        fill=ET.SubElement(pic,PIC+"blipFill")
        ET.SubElement(fill,A+"blip",{R+"embed":rid})
        ET.SubElement(ET.SubElement(fill,A+"stretch"),A+"fillRect")
        shape=ET.SubElement(pic,PIC+"spPr")
        transform=ET.SubElement(shape,A+"xfrm")
        ET.SubElement(transform,A+"off",{"x":"0","y":"0"})
        ET.SubElement(transform,A+"ext",size)
        ET.SubElement(ET.SubElement(shape,A+"prstGeom",{"prst":"rect"}),A+"avLst")
        return p
    p=ET.Element(T+"p",{X+"id":"imagepara-"+f["id"]})
    frame=ET.SubElement(p,D+"frame",{D+"name":f["id"],X+"id":f["id"],T+"anchor-type":"as-char",
                                     SVG+"width":mm(f["widthUm"]),SVG+"height":mm(f["heightUm"])})
    ET.SubElement(frame,D+"image",{XL+"href":"Pictures/"+f["asset"].split("/")[-1],XL+"type":"simple",XL+"show":"embed",XL+"actuate":"onLoad"})
    ET.SubElement(frame,SVG+"desc").text=f["alt"]
    return p

def part_path(path,fmt):
    return ("word/media/" if fmt=="docx" else "Pictures/")+path.split("/")[-1]

def members(m,fmt,payloads):
    validate(m)
    records=inventory(m,payloads)
    parts=prior.members(primary(m),fmt)
    root=base.parse(parts[base.path(fmt)])
    main=container(root,fmt)
    nodes={("p"+p.get(W14+"paraId","") if fmt=="docx" else p.get(X+"id")):p for p in main}
    for p in list(main):
        main.remove(p)
    nodes.update((t["id"],table_node(t,fmt)) for t in m["tables"])
    rid={r["path"]:"rIdOMIImage"+str(i) for i,r in enumerate(records,1)}
    nodes.update((f["id"],figure_node(f,fmt,rid[f["asset"]])) for f in m["figures"])
    for ident in m["blockOrder"]:
        main.append(nodes[ident])
    parts[base.path(fmt)]=base.base.xml(root)
    if fmt=="docx":
        rels=base.parse(parts[base.RELS])
        types=base.parse(parts[base.CT])
        extensions={}
        for r in records:
            p=r["path"]
            ET.SubElement(rels,REL+"Relationship",{"Id":rid[p],"Type":R[1:-1]+"/image","Target":p})
            extensions[p.rsplit(".",1)[-1]]=r["mediaType"]
        for ext,kind in sorted(extensions.items()):
            ET.SubElement(types,CT+"Default",{"Extension":ext,"ContentType":kind})
        parts[base.RELS]=base.base.xml(rels)
        parts[base.CT]=base.base.xml(types)
    else:
        manifest=base.parse(parts[base.MANIFEST])
        for r in records:
            ET.SubElement(manifest,M+"file-entry",{M+"full-path":part_path(r["path"],fmt),M+"media-type":r["mediaType"]})
        parts[base.MANIFEST]=base.base.xml(manifest)
    parts.update((part_path(p,fmt),payloads[p]) for p in sorted(payloads))
    return parts

def encode(m,fmt,payloads):
    if fmt not in base.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    try:
        return base.office.archive(members(m,fmt,payloads).items())
    except ERRORS as exc:
        fail(str(exc))

def read_parts(data,fmt):
    if fmt not in base.FORMATS or not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        fail("INVALID_PACKAGE")
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            names=z.namelist()
            if len(names)>body.MAX_ENTRIES:
                fail("RESOURCE_LIMIT")
            if fmt=="odt":
                i=z.infolist()[0] if names else None
                if i is None or i.filename!="mimetype" or i.compress_type!=zipfile.ZIP_STORED or i.extra:
                    fail("UNSUPPORTED_ODT_MIMETYPE_ENTRY")
        return body.package(data,names)
    except (zipfile.BadZipFile,RuntimeError,NotImplementedError,OSError,EOFError):
        fail("INVALID_ARCHIVE")

def read_figure(p,fmt,rels):
    if fmt=="docx":
        inline=p.find(W+"r/"+W+"drawing/"+WP+"inline")
        if inline is None:
            fail("UNSUPPORTED_DRAWING")
        prop=inline.find(WP+"docPr")
        size=inline.find(WP+"extent")
        blip=inline.find(A+"graphic/"+A+"graphicData/"+PIC+"pic/"+PIC+"blipFill/"+A+"blip")
        if prop is None or size is None or blip is None:
            fail("UNSUPPORTED_DRAWING")
        rid=blip.get(R+"embed")
        rel=rels.get(rid)
        if rel is None or rel.get("Type")!=R[1:-1]+"/image" or rel.get("TargetMode","Internal")!="Internal":
            fail("UNRESOLVED_IMAGE_RELATIONSHIP")
        values=[]
        for key in ("cx","cy"):
            v=size.get(key,"")
            if not re.fullmatch(r"[1-9][0-9]{0,8}",v) or int(v)%36:
                fail("INVALID_IMAGE_SIZE")
            values.append(int(v)//36)
        return dict(id=prop.get("name"),asset=rel.get("Target"),alt=prop.get("descr"),widthUm=values[0],heightUm=values[1])
    frame=p.find(D+"frame")
    image=frame.find(D+"image") if frame is not None else None
    if image is None:
        fail("UNSUPPORTED_DRAWING")
    path=image.get(XL+"href","")
    if not path.startswith("Pictures/"):
        fail("UNSUPPORTED_ASSET_REFERENCE")
    return dict(id=frame.get(X+"id"),asset="media/"+path[len("Pictures/"):],alt=frame.findtext(SVG+"desc",""),
                widthUm=parse_mm(frame.get(SVG+"width")),heightUm=parse_mm(frame.get(SVG+"height")))

def project(data,fmt):
    parts=read_parts(data,fmt)
    projected=dict(parts)
    if base.path(fmt) not in parts:
        fail("MISSING_DOCUMENT_BODY")
    root=base.parse(parts[base.path(fmt)])
    main=container(root,fmt)
    rels={}
    if fmt=="docx":
        if base.RELS not in parts or base.CT not in parts:
            fail("MISSING_PACKAGE_PART")
        relationships=base.parse(parts[base.RELS])
        for n in relationships:
            key=n.get("Id")
            if not key or key in rels:
                fail("DUPLICATE_RELATIONSHIP")
            rels[key]=n
    # Native observer reconstructs actual Word/ODF grid geometry. The
    # full package equality below rejects unsupported or lost structures.
    evidence=native.observe(data,fmt)
    tables=[]
    try:
        for t in evidence["tables"]:
            g=(grid.word_grid if fmt=="docx" else grid.odt_grid)(t)
            tables.append(dict(id=t["nativeId"],**g))
    except grid.GridError as exc:
        fail(str(exc))
    figures=[]
    order=[]
    seen_tables=[]
    for n in list(main):
        if n.tag==(W+"tbl" if fmt=="docx" else TB+"table"):
            ident=n.get(X+"id")
            seen_tables.append(ident)
            order.append(ident)
            main.remove(n)
        elif n.tag==(W+"p" if fmt=="docx" else T+"p"):
            if n.find(".//"+(W+"drawing" if fmt=="docx" else D+"frame")) is not None:
                f=read_figure(n,fmt,rels)
                figures.append(f)
                order.append(f["id"])
                main.remove(n)
            else:
                order.append("p"+n.get(W14+"paraId","") if fmt=="docx" else n.get(X+"id"))
        else:
            fail("UNSUPPORTED_OFFICE_BLOCK")
    if seen_tables!=[t["id"] for t in tables]:
        fail("UNSUPPORTED_TABLE_HIERARCHY")
    payloads={}
    for f in figures:
        p=f["asset"]
        if not isinstance(p,str) or not ASSET.fullmatch(p) or ".." in p:
            fail("INVALID_ASSET_PATH")
        name=part_path(p,fmt)
        if name not in parts:
            fail("MISSING_IMAGE_PART")
        payloads[p]=parts[name]
        projected.pop(name,None)
    if fmt=="docx":
        paths=set(payloads)
        for n in list(relationships):
            if n.get("Type")==R[1:-1]+"/image" and n.get("Target") in paths:
                relationships.remove(n)
        types=base.parse(parts[base.CT])
        extensions={p.rsplit(".",1)[-1] for p in paths}
        for n in list(types):
            if n.tag==CT+"Default" and n.get("Extension") in extensions:
                types.remove(n)
        projected[base.RELS]=base.base.xml(relationships)
        projected[base.CT]=base.base.xml(types)
    else:
        if base.MANIFEST not in parts:
            fail("MISSING_PACKAGE_PART")
        manifest=base.parse(parts[base.MANIFEST])
        paths={part_path(p,fmt) for p in payloads}
        for n in list(manifest):
            if n.get(M+"full-path") in paths:
                manifest.remove(n)
        projected[base.MANIFEST]=base.base.xml(manifest)
    projected[base.path(fmt)]=base.base.xml(root)
    return parts,base.office.archive(projected.items()),dict(tables=tables,figures=figures,blockOrder=order),payloads,evidence

def reconstruct(m,visual):
    return validate(dict(m,profile=MODEL,**visual))

def decode(data,fmt):
    try:
        parts,projected,visual,payloads,_=project(data,fmt)
        m=reconstruct(prior.decode(projected,fmt),visual)
        expected=members(m,fmt,payloads)
        if set(expected)!=set(parts):
            fail("UNSUPPORTED_PACKAGE_PART")
        binaries={part_path(p,fmt) for p in payloads}
        for name,raw in parts.items():
            value=expected[name]
            if isinstance(value,str):
                value=value.encode()
            if name=="mimetype" or name in binaries:
                if raw!=value:
                    fail("PACKAGE_BYTE_MISMATCH")
            elif not base.base.same(base.parse(raw),base.parse(value)):
                fail("UNSUPPORTED_OFFICE_VISUAL_STRUCTURE")
        return m,payloads
    except ERRORS as exc:
        fail(str(exc))

def observe(data,fmt):
    m,payloads=decode(data,fmt)
    try:
        _,projected,visual,actual,evidence=project(data,fmt)
        result=reconstruct(prior.observe(projected,fmt),visual)
        records=inventory(m,payloads)
        rid={r["path"]:"rIdOMIImage"+str(i) for i,r in enumerate(records,1)}
        expected=[]
        for f in m["figures"]:
            digest=ref.digest(payloads[f["asset"]])
            if fmt=="docx":
                expected.append(dict(nativeId=f["id"][3:],relationshipId=rid[f["asset"]],target=f["asset"],digest=digest,alternativeText=f["alt"]))
            else:
                expected.append(dict(nativeId=f["id"],target=part_path(f["asset"],fmt),digest=digest,alternativeText=f["alt"],title=""))
        if evidence["media"]!=expected:
            fail("NATIVE_MEDIA_EVIDENCE_MISMATCH")
    except ERRORS as exc:
        fail(str(exc))
    if result!=m or actual!=payloads:
        fail("OFFICE_VISUAL_OBSERVATION_MISMATCH")
    return m,payloads

def compare(a,b):
    am,ap=a
    bm,bp=b
    checks=prior.compare(primary(am),primary(bm))["checks"]
    for k,equal in (("tables",am["tables"]==bm["tables"]),
                    ("figures",am["figures"]==bm["figures"]),
                    ("block-order",am["blockOrder"]==bm["blockOrder"]),
                    ("asset-inventory",inventory(am,ap)==inventory(bm,bp)),
                    ("asset-bytes",ap==bp)):
        checks.append(dict(id=k,outcome="pass" if equal else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in base.FORMATS or tf not in base.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    m,payloads=decode(source,sf)
    intermediate=prior.old.dump(dict(document=m,assets=inventory(m,payloads)))
    target=encode(json.loads(intermediate)["document"],tf,payloads)
    tm,tp=decode(target,tf)
    returned=encode(tm,sf,tp)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":intermediate,"target."+tf:target,"returned."+sf:returned}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,forward=forward,backward=backward,roundTrip=roundtrip,
                assetInventory=inventory(m,payloads),artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),
                               target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_NATIVE_OFFICE_VISUAL_BLOCKS","PROFILE_SPECIFIC_TABLE_XML_ID",
                             "PLAIN_SINGLE_PARAGRAPH_CELLS_NO_HEADER_SEMANTICS","FIXED_WORD_GRID_WIDTHS_NOT_LAYOUT_EVIDENCE",
                             "INLINE_TOP_LEVEL_IMAGES_ONLY","NO_CAPTIONS_OR_CELL_LOCAL_CALLS","SIGNATURE_CHECK_NOT_IMAGE_DECODE",
                             "NATIVE_GRID_SCAN_SHARED_WITH_DECODER","BASE_OBSERVERS_ON_PROJECTED_PACKAGES",
                             "NATIVE_STANDARD_VALIDATION_NOT_RUN","NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"])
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
            f.write(prior.old.dump(report))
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
