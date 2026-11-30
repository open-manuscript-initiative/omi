"""Separate, bounded multi-paragraph office note fixture profile."""
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("notes",Path(__file__).with_name("run-exchange-office-note-roundtrip.py"))
base=importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
body,office,ref=base.body,base.office,base.ref
W,T,O,X=base.W,base.T,base.O,base.X
PROFILE="urn:omi:profile:reference-office-multiparagraph-note-roundtrip:0.1.0"
MAX_PARAGRAPHS=16
MAX_TOTAL_PARAGRAPHS=256
PLACEHOLDER="OMI note placeholder"

def fail(code="UNSUPPORTED_MULTIPARAGRAPH_NOTE"):
    raise body.ReviewError(code)

def validate(model):
    if not isinstance(model,dict) or set(model)!={"paragraphs","notes"} or not isinstance(model["notes"],list):
        fail()
    projected=[]
    total=0
    count=0
    for note in model["notes"]:
        if not isinstance(note,dict) or set(note)!={"kind","id","owner","offset","paragraphs"}:
            fail()
        paras=note["paragraphs"]
        if not isinstance(paras,list) or not 1<=len(paras)<=MAX_PARAGRAPHS:
            fail("NOTE_PARAGRAPH_LIMIT")
        count+=len(paras)
        if count>MAX_TOTAL_PARAGRAPHS:
            fail("NOTE_PARAGRAPH_LIMIT")
        for text in paras:
            if not isinstance(text,str) or len(text)>body.MAX_TEXT or text!=text.strip() or "  " in text or any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF or ord(c) in (0xFFFE,0xFFFF) for c in text):
                fail("UNSUPPORTED_NOTE_PARAGRAPH_TEXT")
            total+=len(text)
        # Existing observer bounds each note's joined lexical text.
        if sum(map(len,paras))+len(paras)-1>body.MAX_TEXT or total>ref.MAX_TOTAL:
            fail("RESOURCE_LIMIT")
        projected.append(dict(kind=note["kind"],id=note["id"],owner=note["owner"],offset=note["offset"],text=PLACEHOLDER))
    plain=dict(paragraphs=model["paragraphs"],notes=projected)
    base.check(plain)
    return plain

def note_nodes(parts,fmt):
    """Yield (native key, note container) from direct native note structures."""
    if fmt=="docx":
        for kind in base.KINDS:
            path="word/"+kind+"s.xml"
            root=office.strict_xml(parts[path])
            for n in root:
                yield path,root,(kind,n.get(W+"id")),n
    elif fmt=="odt":
        path="content.xml"
        root=office.strict_xml(parts[path])
        for p in root.findall(O+"body/"+O+"text/"+T+"p"):
            for n in p.findall(T+"note"):
                kind=n.get(T+"note-class")
                native=n.get(T+"id","")
                container=n.find(T+"note-body")
                if kind not in base.KINDS or not native.startswith(kind[0]) or container is None:
                    fail()
                yield path,root,(kind,native[1:]),container
    else:
        fail("UNSUPPORTED_ROUTE")

def paragraph(fmt,text):
    if fmt=="docx":
        p=ET.Element(W+"p")
        ET.SubElement(ET.SubElement(p,W+"r"),W+"t",{X+"space":"preserve"}).text=text
    else:
        p=ET.Element(T+"p")
        p.text=text
    return p

def extract_paragraphs(container,fmt):
    values=[]
    for p in container:
        if fmt=="docx":
            t=p.find(W+"r/"+W+"t")
            if t is None:
                fail()
            text=t.text or ""
        else:
            text=p.text or ""
        # Full structure, including run properties and children, must be
        # exactly representable. Never flatten formatting or nested notes.
        if not base.same(p,paragraph(fmt,text)) or (p.tail or ""):
            fail()
        values.append(text)
    if not values:
        fail("NOTE_PARAGRAPH_LIMIT")
    return values

def replace_paragraphs(container,fmt,values):
    for p in list(container):
        container.remove(p)
    for text in values:
        container.append(paragraph(fmt,text))

def members(model,fmt):
    plain=validate(model)
    result=dict(base.members(plain,fmt))
    values={(n["kind"],n["id"]):n["paragraphs"] for n in model["notes"]}
    roots={}
    for path,root,key,container in note_nodes(result,fmt):
        replace_paragraphs(container,fmt,values[key])
        roots[path]=root
    for path,root in roots.items():
        result[path]=base.xml(root)
    return list(result.items())

def decode(data,fmt):
    if fmt not in office.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    parts=base.read(data,fmt)
    values={}
    roots={}
    for path,root,key,container in note_nodes(parts,fmt):
        if key in values:
            fail("DUPLICATE_NOTE_ID")
        values[key]=extract_paragraphs(container,fmt)
        replace_paragraphs(container,fmt,[PLACEHOLDER])
        roots[path]=root
    projected=dict(parts)
    for path,root in roots.items():
        projected[path]=base.xml(root)
    # Retain exact package/member order for the ODT mimetype preflight.
    plain=base.decode(office.archive(list(projected.items())),fmt)
    notes=[]
    for n in plain["notes"]:
        key=(n["kind"],n["id"])
        if key not in values:
            fail("UNRESOLVED_NOTE")
        notes.append(dict(kind=n["kind"],id=n["id"],owner=n["owner"],offset=n["offset"],paragraphs=values[key]))
    model=dict(paragraphs=plain["paragraphs"],notes=notes)
    validate(model)
    expected=dict(members(model,fmt))
    if set(expected)!=set(parts):
        fail("UNSUPPORTED_PACKAGE_PART")
    for path,raw in parts.items():
        value=expected[path]
        if isinstance(value,str):
            value=value.encode()
        if path=="mimetype":
            if raw!=value:
                fail("INVALID_PACKAGE_TYPE")
        elif not base.same(office.strict_xml(raw),ET.fromstring(value)):
            fail()
    return model

def observe(data,fmt):
    # The existing independent observer reads calls, ownership, anchor order
    # and joined note text from the ORIGINAL bytes, not a projected package.
    flat=base.observe(data,fmt)
    parts=base.read(data,fmt)
    grouped={}
    # Separate direct native walk measures explicit paragraph boundaries.
    for path,root,key,container in note_nodes(parts,fmt):
        if key in grouped:
            fail("DUPLICATE_NOTE_ID")
        tag=W+"p" if fmt=="docx" else T+"p"
        paragraphs=[]
        for p in container.findall(tag):
            if fmt=="docx":
                paragraphs.append("".join(t.text or "" for t in p.iter(W+"t")))
            else:
                paragraphs.append("".join(p.itertext()))
        grouped[key]=paragraphs
    notes=[]
    for n in flat["notes"]:
        key=(n["kind"],n["id"])
        if key not in grouped or "\n".join(grouped[key])!=n["text"]:
            fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
        notes.append(dict(kind=n["kind"],id=n["id"],owner=n["owner"],offset=n["offset"],paragraphs=grouped[key]))
    if set(grouped)!={(n["kind"],n["id"]) for n in notes}:
        fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
    return dict(paragraphs=flat["paragraphs"],notes=notes)

def compare(a,b):
    def flat(model):
        return dict(paragraphs=model["paragraphs"],notes=[dict(kind=n["kind"],id=n["id"],owner=n["owner"],offset=n["offset"],text="\n".join(n["paragraphs"])) for n in model["notes"]])
    result=base.compare(flat(a),flat(b))
    def groups(model):
        return [(n["kind"],n["id"],n["paragraphs"]) for n in model["notes"]]
    result["checks"].append(dict(id="note-paragraph-boundaries",outcome="pass" if groups(a)==groups(b) else "fail"))
    result["outcome"]="pass" if all(c["outcome"]=="pass" for c in result["checks"]) else "fail"
    return result

def run(source,sf,tf):
    if sf not in office.FORMATS or tf not in office.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    model=decode(source,sf)
    intermediate=json.dumps(model,ensure_ascii=True,sort_keys=True,separators=(",",":")).encode()
    if len(intermediate)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    target=office.archive(members(json.loads(intermediate),tf))
    returned=office.archive(members(decode(target,tf),sf))
    decode(returned,sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,noteCount=len(model["notes"]),
                noteParagraphCount=sum(len(n["paragraphs"]) for n in model["notes"]),
                forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_MULTIPARAGRAPH_NOTE_FIXTURE_ONLY","NOTE_FORMATTING_AND_NUMBERING_NOT_VERIFIED",
                             "NATIVE_STANDARD_VALIDATION_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED","NOT_CANONICAL_OMI"])
    return report,{"intermediate.json":intermediate,"target."+tf:target,"returned."+sf:returned}

def main():
    if len(sys.argv)!=5:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        _,sf,tf,src,dest=sys.argv
        with Path(src).open("rb") as stream:
            source=stream.read(body.MAX_BYTES+1)
        report,files=run(source,sf,tf)
        out=Path(dest)
        out.mkdir()
        for name,data in files.items():
            with (out/name).open("xb") as stream:
                stream.write(data)
        with (out/"report.json").open("x",encoding="utf-8") as stream:
            json.dump(report,stream,ensure_ascii=True,indent=2)
        print(json.dumps(report,ensure_ascii=True))
        return 0 if report["fixtureOutcome"]=="pass" else 1
    except body.ReviewError as exc:
        print(json.dumps({"code":str(exc)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
