"""Direct cell marks and explicitly associated Office caption paragraphs."""
import copy
import importlib.util
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("visual",Path(__file__).with_name("run-exchange-integrated-office-visual-blocks.py"))
visual=importlib.util.module_from_spec(spec)
spec.loader.exec_module(visual)
marks=visual.load("run-exchange-office-formatted-note-roundtrip")
base,body,ref=visual.base,visual.body,visual.ref
W,W14,O,T,X,TB=visual.W,visual.W14,visual.O,visual.T,visual.X,visual.TB
S=marks.S
MODEL="urn:omi:profile:reference-integrated-office-formatted-visual-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-office-formatted-visual-roundtrip:0.1.0"
ERRORS=visual.ERRORS+(marks.body.ReviewError,marks.office.body.ReviewError)
STYLE_PREFIX="OMIVisual_"
CAPTION_STYLE="OMIVisualCaption"
STYLES="word/styles.xml"
STYLE_REL="rIdOMIVisualStyles"
STYLE_TYPE=visual.R[1:-1]+"/styles"
STYLE_CONTENT="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k not in ("cellMarks","captions")},profile=visual.MODEL)

def text(runs):
    return "".join(r["text"] for r in runs)

def check_runs(runs,marked=False):
    if not isinstance(runs,list):
        fail("INVALID_VISUAL_RUNS")
    prev=None
    for r in runs:
        if not isinstance(r,dict) or set(r)!={"text","marks"}:
            fail("INVALID_VISUAL_RUN")
        visual.lexical(r["text"])
        if not r["text"]:
            fail("EMPTY_VISUAL_RUN")
        try:
            marks.validate_marks(r["marks"])
        except marks.body.ReviewError as exc:
            fail(str(exc))
        if prev==r["marks"]:
            fail("NONCANONICAL_ADJACENT_RUNS")
        prev=r["marks"]
    if marked and not any(r["marks"] for r in runs):
        fail("UNMARKED_CELL_OVERRIDE")
    return len(runs)

def caption_para_id(index):
    return "7E"+format(index,"06X")

def validate(m):
    if not isinstance(m,dict) or set(m)!={"profile",*visual.KEYS,"tables","figures","blockOrder","cellMarks","captions"} or m["profile"]!=MODEL:
        fail("INVALID_FORMATTED_OFFICE_VISUAL_DOCUMENT")
    visual.prior.old.dump(m)
    visual.validate(primary(m))
    if not isinstance(m["cellMarks"],list) or not isinstance(m["captions"],list) or len(m["cellMarks"])>4096 or len(m["captions"])>128:
        fail("RESOURCE_LIMIT")
    cells={(t["id"],c["row"],c["column"]):(i,j,c["text"]) for i,t in enumerate(m["tables"]) for j,c in enumerate(t["cells"])}
    last=(-1,-1)
    count=0
    for r in m["cellMarks"]:
        if not isinstance(r,dict) or set(r)!={"tableId","row","column","runs"} or not isinstance(r["tableId"],str) or any(type(r[k]) is not int for k in ("row","column")):
            fail("INVALID_CELL_MARK_SLOT")
        key=(r["tableId"],r["row"],r["column"])
        if key not in cells:
            fail("UNKNOWN_ANCHOR_CELL")
        i,j,value=cells[key]
        if (i,j)<=last:
            fail("INVALID_CELL_MARK_ORDER")
        last=(i,j)
        count+=check_runs(r["runs"],marked=True)
        if text(r["runs"])!=value:
            fail("CELL_MARK_TEXT_MISMATCH")
    visual_ids={t["id"] for t in m["tables"]}|{f["id"] for f in m["figures"]}
    order={k:i for i,k in enumerate(m["blockOrder"]) if k in visual_ids}
    existing={p["id"] for p in m["paragraphs"]}
    last=-1
    total=0
    for index,c in enumerate(m["captions"],1):
        if not isinstance(c,dict) or set(c)!={"target","runs"} or not isinstance(c["target"],str) or c["target"] not in order or order[c["target"]]<=last:
            fail("INVALID_CAPTION_TARGET_OR_ORDER")
        last=order[c["target"]]
        if "p"+caption_para_id(index) in existing:
            fail("CAPTION_PARAGRAPH_ID_COLLISION")
        count+=check_runs(c["runs"])
        value=text(c["runs"])
        visual.lexical(value)
        total+=len(value)
        if not value:
            fail("EMPTY_CAPTION")
    if count>4096 or total>1000000:
        fail("RESOURCE_LIMIT")
    return m

def visual_style_name(combo):
    return STYLE_PREFIX+"_".join(combo)

def visual_style(combo):
    n=marks.style_node(combo)
    n.set(S+"name",visual_style_name(combo))
    return n

def caption_style():
    n=ET.Element(S+"style",{S+"name":CAPTION_STYLE,S+"family":"paragraph"})
    return n

def word_styles():
    n=ET.Element(W+"styles")
    style=ET.SubElement(n,W+"style",{W+"type":"paragraph",W+"styleId":"Caption"})
    ET.SubElement(style,W+"name",{W+"val":"caption"})
    return n

def rich_paragraph(runs,fmt):
    p=marks.paragraph(fmt,runs)
    if fmt=="odt":
        for n in p.findall(T+"span"):
            n.set(T+"style-name",n.get(T+"style-name").replace("OMINote_",STYLE_PREFIX,1))
    return p

def read_rich(p,fmt,styles):
    clone=copy.deepcopy(p)
    if fmt=="odt":
        translated={}
        for n in clone:
            name=n.get(T+"style-name")
            if name not in styles:
                fail("UNRESOLVED_VISUAL_STYLE")
            k=marks.style_name(styles[name])
            translated[k]=styles[name]
            n.set(T+"style-name",k)
    else:
        translated={}
    try:
        return marks.read_runs(clone,fmt,translated)
    except marks.body.ReviewError as exc:
        fail(str(exc))

def native_cells(root,fmt):
    main=visual.container(root,fmt)
    for table in main.findall(W+"tbl" if fmt=="docx" else TB+"table"):
        ident=table.get(X+"id")
        for r,tr in enumerate(table.findall(W+"tr" if fmt=="docx" else TB+"table-row")):
            col=0
            for tc in tr:
                if fmt=="docx":
                    if tc.tag!=W+"tc":
                        fail("UNSUPPORTED_TABLE_CELL")
                    pr=tc.find(W+"tcPr")
                    gs=pr.find(W+"gridSpan") if pr is not None else None
                    vm=pr.find(W+"vMerge") if pr is not None else None
                    span=gs.get(W+"val","") if gs is not None else "1"
                    if not re.fullmatch(r"[1-9][0-9]{0,2}",span) or int(span)>256:
                        fail("INVALID_GRID_SPAN")
                    if vm is None or vm.get(W+"val")=="restart":
                        yield (ident,r,col),tc,tc.find(W+"p")
                    col+=int(span)
                else:
                    if tc.tag==TB+"table-cell":
                        yield (ident,r,col),tc,tc.find(T+"p")
                    elif tc.tag!=TB+"covered-table-cell":
                        fail("UNSUPPORTED_TABLE_CELL")
                    col+=1

def marked_paragraph(p,fmt):
    if p is None:
        fail("MISSING_CELL_PARAGRAPH")
    if fmt=="docx":
        return any(r.find(W+"rPr") is not None for r in p)
    return bool(len(p))

def caption_node(c,fmt,index):
    p=rich_paragraph(c["runs"],fmt)
    p.set(X+"id","caption-"+c["target"])
    if fmt=="docx":
        p.set(W14+"paraId",caption_para_id(index))
        pr=ET.Element(W+"pPr")
        ET.SubElement(pr,W+"pStyle",{W+"val":"Caption"})
        p.insert(0,pr)
    else:
        p.set(T+"style-name",CAPTION_STYLE)
    return p

def visual_owner(n,fmt):
    if n.tag==(W+"tbl" if fmt=="docx" else TB+"table"):
        return n.get(X+"id")
    if fmt=="docx":
        p=n.find(W+"r/"+W+"drawing/"+visual.WP+"inline/"+visual.WP+"docPr")
        return p.get("name") if p is not None else None
    p=n.find(visual.D+"frame")
    return p.get(X+"id") if p is not None else None

def members(m,fmt,payloads):
    validate(m)
    parts=visual.members(primary(m),fmt,payloads)
    root=base.parse(parts[base.path(fmt)])
    main=visual.container(root,fmt)
    values={(r["tableId"],r["row"],r["column"]):r["runs"] for r in m["cellMarks"]}
    for key,tc,p in native_cells(root,fmt):
        if key in values:
            i=list(tc).index(p)
            tc.remove(p)
            tc.insert(i,rich_paragraph(values[key],fmt))
    captions={c["target"]:(i,c) for i,c in enumerate(m["captions"],1)}
    for n in list(main):
        owner=visual_owner(n,fmt)
        if owner in captions:
            i,c=captions[owner]
            main.insert(list(main).index(n)+1,caption_node(c,fmt,i))
    if fmt=="odt":
        combos={tuple(r["marks"]) for item in m["cellMarks"]+m["captions"] for r in item["runs"] if r["marks"]}
        if combos or captions:
            auto=root.find(O+"automatic-styles")
            if auto is None:
                auto=ET.Element(O+"automatic-styles")
                root.insert(0,auto)
            for combo in sorted(combos,key=visual_style_name):
                auto.append(visual_style(combo))
            if captions:
                auto.append(caption_style())
    elif captions:
        if STYLES in parts:
            fail("STYLE_PART_COLLISION")
        rels=base.parse(parts[base.RELS])
        ET.SubElement(rels,visual.REL+"Relationship",{"Id":STYLE_REL,"Type":STYLE_TYPE,"Target":"styles.xml"})
        types=base.parse(parts[base.CT])
        ET.SubElement(types,visual.CT+"Override",{"PartName":"/"+STYLES,"ContentType":STYLE_CONTENT})
        parts[base.RELS]=base.base.xml(rels)
        parts[base.CT]=base.base.xml(types)
        parts[STYLES]=base.base.xml(word_styles())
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
    styles={}
    if fmt=="odt":
        auto=root.find(O+"automatic-styles")
        if auto is not None:
            for n in list(auto):
                name=n.get(S+"name","")
                if name==CAPTION_STYLE:
                    if not base.base.same(n,caption_style()):
                        fail("INVALID_CAPTION_STYLE")
                    auto.remove(n)
                elif name.startswith(STYLE_PREFIX):
                    combo=name[len(STYLE_PREFIX):].split("_")
                    try:
                        marks.validate_marks(combo)
                    except marks.body.ReviewError as exc:
                        fail(str(exc))
                    if name in styles or not base.base.same(n,visual_style(combo)):
                        fail("INVALID_VISUAL_STYLE")
                    styles[name]=combo
                    auto.remove(n)
            if not len(auto):
                root.remove(auto)
    cell_marks=[]
    for key,tc,p in native_cells(root,fmt):
        if not marked_paragraph(p,fmt):
            continue
        runs=read_rich(p,fmt,styles)
        cell_marks.append(dict(tableId=key[0],row=key[1],column=key[2],runs=runs))
        # Restore the exact previous plain cell paragraph shape, not the
        # empty-run convention used by the formatted note profile.
        plain=ET.Element(W+"p" if fmt=="docx" else T+"p")
        value=text(runs)
        if fmt=="docx" and value:
            ET.SubElement(ET.SubElement(plain,W+"r"),W+"t",{X+"space":"preserve"}).text=value
        elif fmt=="odt":
            plain.text=value
        i=list(tc).index(p)
        tc.remove(p)
        tc.insert(i,plain)
    captions=[]
    for n in list(main):
        ident=n.get(X+"id","")
        if not ident.startswith("caption-"):
            continue
        target=ident[len("caption-"):]
        clone=copy.deepcopy(n)
        clone.attrib.clear()
        if fmt=="docx":
            pr=clone.find(W+"pPr")
            if pr is None:
                fail("MISSING_CAPTION_STYLE")
            clone.remove(pr)
        runs=read_rich(clone,fmt,styles)
        c=dict(target=target,runs=runs)
        if not base.base.same(n,caption_node(c,fmt,len(captions)+1)):
            fail("UNSUPPORTED_CAPTION_STRUCTURE")
        captions.append(c)
        main.remove(n)
    if fmt=="docx" and captions:
        if STYLES not in parts or not base.base.same(base.parse(parts[STYLES]),word_styles()):
            fail("INVALID_CAPTION_STYLE_PART")
        projected.pop(STYLES)
        rels=base.parse(parts[base.RELS])
        types=base.parse(parts[base.CT])
        for root_,pred in ((rels,lambda n:n.get("Id")==STYLE_REL),
                           (types,lambda n:n.get("PartName")=="/"+STYLES)):
            found=[n for n in root_ if pred(n)]
            if len(found)!=1:
                fail("INVALID_CAPTION_STYLE_DECLARATION")
            root_.remove(found[0])
        projected[base.RELS]=base.base.xml(rels)
        projected[base.CT]=base.base.xml(types)
    projected[base.path(fmt)]=base.base.xml(root)
    return parts,base.office.archive(projected.items()),cell_marks,captions

def reconstruct(m,rows,captions):
    return validate(dict(m,profile=MODEL,cellMarks=rows,captions=captions))

def decode(data,fmt):
    try:
        parts,projected,rows,captions=project(data,fmt)
        old,payloads=visual.decode(projected,fmt)
        m=reconstruct(old,rows,captions)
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
                fail("UNSUPPORTED_FORMATTED_VISUAL_STRUCTURE")
        return m,payloads
    except ERRORS as exc:
        fail(str(exc))

def observe(data,fmt):
    m,payloads=decode(data,fmt)
    try:
        _,projected,rows,captions=project(data,fmt)
        old,actual=visual.observe(projected,fmt)
        result=reconstruct(old,rows,captions)
        evidence=visual.native.observe(data,fmt)
        baseline=visual.native.observe(projected,fmt)
        if evidence["tables"]!=baseline["tables"] or evidence["media"]!=baseline["media"]:
            fail("VISUAL_LEXICAL_EVIDENCE_MISMATCH")
        if fmt=="docx":
            expected=[dict(nativeId=caption_para_id(i),text=text(c["runs"]),association="unresolved-style-candidate")
                      for i,c in enumerate(captions,1)]
            if evidence["captions"]!=expected:
                fail("CAPTION_TEXT_EVIDENCE_MISMATCH")
    except ERRORS as exc:
        fail(str(exc))
    if result!=m or actual!=payloads:
        fail("FORMATTED_VISUAL_OBSERVATION_MISMATCH")
    return m,payloads

def compare(a,b):
    am,ap=a
    bm,bp=b
    checks=visual.compare((primary(am),ap),(primary(bm),bp))["checks"]
    for k in ("cellMarks","captions"):
        checks.append(dict(id=k,outcome="pass" if am[k]==bm[k] else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in base.FORMATS or tf not in base.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    m,payloads=decode(source,sf)
    intermediate=visual.prior.old.dump(dict(document=m,assets=visual.inventory(m,payloads)))
    target=encode(json.loads(intermediate)["document"],tf,payloads)
    tm,tp=decode(target,tf)
    returned=encode(tm,sf,tp)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":intermediate,"target."+tf:target,"returned."+sf:returned}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,forward=forward,backward=backward,roundTrip=roundtrip,
                assetInventory=visual.inventory(m,payloads),
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_DIRECT_CELL_MARKS","EXPLICIT_PROFILE_CAPTION_BINDING",
                             "CAPTIONS_IMMEDIATELY_AFTER_OWNER","CAPTION_STYLE_NOT_AUTOMATIC_NUMBERING",
                             "ODT_VISUAL_STYLES_SEPARATE_FROM_NOTE_STYLES","NATIVE_LEXICAL_MEDIA_EVIDENCE",
                             "MARK_AND_CAPTION_ASSOCIATION_SCAN_SHARED_WITH_DECODER",
                             "NO_NESTED_OR_MULTIPARAGRAPH_CELLS_OR_CELL_LOCAL_CALLS",
                             "NO_EFFECTIVE_STYLE_OR_NATIVE_APPLICATION_VALIDATION","NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"])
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
            f.write(visual.prior.old.dump(report))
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
