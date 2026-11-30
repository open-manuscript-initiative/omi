"""Restricted DOCX/ODT note fixtures: explicit notes and Unicode offsets."""
import importlib.util
import json
import re
import sys
import io
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT=Path(__file__).parent
def load(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/(name+".py"))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

office=load("run-exchange-office-roundtrip")
refs=load("observe-exchange-references")
ref,body=office.ref,office.body
W,W14,X,O,T=office.W,office.W14,office.X,office.O,office.T
KINDS=("footnote","endnote")
PROFILE="urn:omi:profile:reference-office-note-roundtrip:0.1.0"
RELS_PATH="word/_rels/document.xml.rels"
NOTE_ID=re.compile(r"[1-9][0-9]{0,3}")

def fail(code="UNSUPPORTED_NOTE_FIXTURE"):
    raise body.ReviewError(code)

def xml(node):
    return ET.tostring(node,encoding="utf-8")

def check(model):
    if not isinstance(model,dict) or set(model)!={"paragraphs","notes"}:
        fail()
    rows=office.check_rows(model["paragraphs"])
    notes=model["notes"]
    if not isinstance(notes,list) or not 1<=len(notes)<=128:
        fail("NOTE_LIMIT")
    owners={r["id"]:r["text"] for r in rows}
    keys=set()
    total=0
    last=(-1,-1)
    order={r["id"]:i for i,r in enumerate(rows)}
    for n in notes:
        if not isinstance(n,dict) or set(n)!={"kind","id","owner","offset","text"}:
            fail()
        if n["kind"] not in KINDS or not isinstance(n["id"],str) or not NOTE_ID.fullmatch(n["id"]) or n["owner"] not in owners:
            fail("INVALID_NOTE_ID_OR_OWNER")
        key=(n["kind"],n["id"])
        if key in keys:
            fail("DUPLICATE_NOTE_REFERENCE")
        keys.add(key)
        if type(n["offset"]) is not int or not 0<=n["offset"]<=len(owners[n["owner"]]):
            fail("INVALID_NOTE_OFFSET")
        pos=(order[n["owner"]],n["offset"])
        if pos<last:
            fail("NOTE_ORDER_INVALID")
        last=pos
        text=n["text"]
        if not isinstance(text,str) or not text or len(text)>body.MAX_TEXT or text!=text.strip() or "  " in text or any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF or ord(c) in (0xFFFE,0xFFFF) for c in text):
            fail("UNSUPPORTED_NOTE_TEXT")
        total+=len(text)
        if total>ref.MAX_TOTAL:
            fail("RESOURCE_LIMIT")
    return model

def word_run(p,language,value):
    r=ET.SubElement(p,W+"r")
    ET.SubElement(ET.SubElement(r,W+"rPr"),W+"lang",{W+"val":language})
    ET.SubElement(r,W+"t",{X+"space":"preserve"}).text=value

def members(model,fmt):
    check(model)
    rows,notes=model["paragraphs"],model["notes"]
    if fmt=="docx":
        ct=ET.fromstring(office.CT)
        rels=ET.Element(refs.REL+"Relationships")
        note_parts=[]
        for kind in KINDS:
            name=kind+"s.xml"
            ET.SubElement(ct,body.CT+"Override",{"PartName":"/word/"+name,"ContentType":"application/vnd.openxmlformats-officedocument.wordprocessingml."+kind+"s+xml"})
            ET.SubElement(rels,refs.REL+"Relationship",{"Id":"r-"+kind,"Type":refs.REL_TYPE+kind+"s","Target":name})
            root=ET.Element(W+kind+"s")
            for n in sorted((n for n in notes if n["kind"]==kind),key=lambda n:int(n["id"])):
                note=ET.SubElement(root,W+kind,{W+"id":n["id"]})
                p=ET.SubElement(note,W+"p")
                ET.SubElement(ET.SubElement(p,W+"r"),W+"t",{X+"space":"preserve"}).text=n["text"]
            note_parts.append(("word/"+name,xml(root)))
        root=ET.Element(W+"document")
        main=ET.SubElement(root,W+"body")
        for row in rows:
            p=ET.SubElement(main,W+"p",{W14+"paraId":row["id"][1:]})
            cursor=0
            for n in (n for n in notes if n["owner"]==row["id"]):
                if n["offset"]>cursor:
                    word_run(p,row["language"],row["text"][cursor:n["offset"]])
                ET.SubElement(ET.SubElement(p,W+"r"),W+n["kind"]+"Reference",{W+"id":n["id"]})
                cursor=n["offset"]
            if cursor<len(row["text"]):
                word_run(p,row["language"],row["text"][cursor:])
        return [("[Content_Types].xml",xml(ct)),("_rels/.rels",office.RELS),("word/document.xml",xml(root)),
                (RELS_PATH,xml(rels)),*note_parts]
    if fmt=="odt":
        root=ET.Element(O+"document-content",{O+"version":"1.3"})
        main=ET.SubElement(ET.SubElement(root,O+"body"),O+"text")
        for row in rows:
            p=ET.SubElement(main,T+"p",{X+"id":row["id"],X+"lang":row["language"]})
            cursor=0
            previous=None
            for n in (n for n in notes if n["owner"]==row["id"]):
                value=row["text"][cursor:n["offset"]]
                if previous is None:
                    p.text=value
                else:
                    previous.tail=value
                note=ET.SubElement(p,T+"note",{T+"id":n["kind"][0]+n["id"],T+"note-class":n["kind"]})
                ET.SubElement(note,T+"note-citation").text=n["id"]
                ET.SubElement(ET.SubElement(note,T+"note-body"),T+"p").text=n["text"]
                previous=note
                cursor=n["offset"]
            if previous is None:
                p.text=row["text"]
            else:
                previous.tail=row["text"][cursor:]
        return [("mimetype",body.ODT_TYPE),("content.xml",xml(root)),("META-INF/manifest.xml",office.MANIFEST)]
    fail("UNSUPPORTED_ROUTE")

def read(data,fmt):
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    required=office.PARTS[fmt]+((RELS_PATH,"word/footnotes.xml","word/endnotes.xml") if fmt=="docx" else ())
    parts=body.package(data,required)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if set(z.namelist())!=set(required):
            fail("UNSUPPORTED_PACKAGE_PART")
        if fmt=="odt":
            i=z.infolist()[0]
            if i.filename!="mimetype" or i.compress_type!=zipfile.ZIP_STORED or i.extra:
                fail("UNSUPPORTED_ODT_MIMETYPE_ENTRY")
    return parts

def same(a,b):
    # Compare every element/attribute/text/tail; no unexamined inline content.
    return (a.tag==b.tag and a.attrib==b.attrib and (a.text or "")==(b.text or "") and
            len(a)==len(b) and all((x.tail or "")==(y.tail or "") and same(x,y) for x,y in zip(a,b)))

def decode(data,fmt):
    if fmt not in office.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    parts=read(data,fmt)
    rows,notes=[],[]
    if fmt=="docx":
        values={}
        for kind in KINDS:
            for n in office.strict_xml(parts["word/"+kind+"s.xml"]):
                key=(kind,n.get(W+"id"))
                if key in values:
                    fail("DUPLICATE_NOTE_ID")
                text=n.find(W+"p/"+W+"r/"+W+"t")
                if text is None:
                    fail()
                values[key]=text.text or ""
        root=office.strict_xml(parts["word/document.xml"])
        main=root.find(W+"body")
        if main is None:
            fail()
        for p in main:
            ident=p.get(W14+"paraId","")
            chunks=[]
            language=None
            offset=0
            for r in p:
                value=r.find(W+"t")
                if value is not None:
                    l=r.find(W+"rPr/"+W+"lang")
                    if l is None or (language is not None and language!=l.get(W+"val")):
                        fail("UNSUPPORTED_NOTE_LANGUAGE")
                    language=l.get(W+"val")
                    chunks.append(value.text or "")
                    offset+=len(chunks[-1])
                else:
                    if len(r)!=1:
                        fail()
                    kind=next((k for k in KINDS if r[0].tag==W+k+"Reference"),None)
                    key=(kind,r[0].get(W+"id"))
                    if key not in values:
                        fail("UNRESOLVED_NOTE")
                    notes.append(dict(kind=kind,id=key[1],owner="p"+ident,offset=offset,text=values[key]))
            rows.append(dict(id="p"+ident,language=language,text="".join(chunks)))
    else:
        root=office.strict_xml(parts["content.xml"])
        main=root.find(O+"body/"+O+"text")
        if main is None:
            fail()
        for p in main:
            ident=p.get(X+"id")
            chunks=[p.text or ""]
            offset=len(chunks[0])
            for n in p:
                kind=n.get(T+"note-class")
                native=n.get(T+"id","")
                value=n.find(T+"note-body/"+T+"p")
                if kind not in KINDS or not native.startswith(kind[0]) or value is None:
                    fail()
                notes.append(dict(kind=kind,id=native[1:],owner=ident,offset=offset,text=value.text or ""))
                chunks.append(n.tail or "")
                offset+=len(chunks[-1])
            rows.append(dict(id=ident,language=p.get(X+"lang"),text="".join(chunks)))
    model=check(dict(paragraphs=rows,notes=notes))
    expected=dict(members(model,fmt))
    # Reject orphan notes, unknown metadata, relationships, formatting and
    # alternate structure instead of silently dropping them.
    for path,raw in parts.items():
        value=expected[path]
        if isinstance(value,str):
            value=value.encode()
        if path=="mimetype":
            if raw!=value:
                fail("INVALID_PACKAGE_TYPE")
        elif not same(office.strict_xml(raw),ET.fromstring(value)):
            fail()
    return model

def observe(data,fmt):
    """Existing note inventory/call observer plus separate lexical anchor walk."""
    try:
        report=refs.observe(data,fmt)
    except refs.body.ReviewError as exc:
        fail(str(exc))
    if "UNRESOLVED_REFERENCE" in report["diagnostics"]:
        fail("UNRESOLVED_NOTE")
    records={}
    for n in report["records"]:
        kind,ident=n["id"].split(":",1)
        if fmt=="odt":
            if not ident.startswith(kind[0]):
                fail()
            ident=ident[1:]
        records[(kind,ident)]=n["text"]
    calls=[]
    for c in report["calls"]:
        kind,ident=c["targetId"].split(":",1)
        calls.append((("p"+c["sourceId"]) if fmt=="docx" else c["sourceId"],kind,ident if fmt=="docx" else ident[1:]))
    rows,anchors=[],[]
    if fmt=="docx":
        root=body.xml(body.package(data,["word/document.xml"])["word/document.xml"])
        for p in root.findall(W+"body/"+W+"p"):
            ident="p"+p.get(W14+"paraId","")
            texts=[]
            languages=[]
            offset=0
            for run in p.findall(W+"r"):
                for node in run:
                    if node.tag==W+"t":
                        value=node.text or ""
                        texts.append(value)
                        offset+=len(value)
                    for kind in KINDS:
                        if node.tag==W+kind+"Reference":
                            anchors.append((ident,kind,node.get(W+"id"),offset))
                lang=run.find(W+"rPr/"+W+"lang")
                if lang is not None:
                    languages.append(lang.get(W+"val"))
            rows.append(dict(id=ident,kind="paragraph",text="".join(texts),language=languages[0] if languages and len(set(languages))==1 else "und"))
    else:
        root=body.xml(body.package(data,["content.xml"])["content.xml"])
        for p in root.findall(O+"body/"+O+"text/"+T+"p"):
            ident=p.get(X+"id")
            texts=[p.text or ""]
            offset=len(texts[0])
            for node in p:
                if node.tag==T+"note":
                    anchors.append((ident,node.get(T+"note-class"),node.get(T+"id","")[1:],offset))
                texts.append(node.tail or "")
                offset+=len(texts[-1])
            rows.append(dict(id=ident,kind="paragraph",text="".join(texts),language=p.get(X+"lang","und")))
    if sorted(calls)!=sorted(a[:3] for a in anchors) or set(records)!={(a[1],a[2]) for a in anchors}:
        fail("NOTE_OBSERVATION_MISMATCH")
    return dict(paragraphs=rows,notes=[dict(owner=o,kind=k,id=i,offset=p,text=records[(k,i)]) for o,k,i,p in anchors])

def compare(a,b):
    def select(data,group,keys):
        return [tuple(n[k] for k in keys) for n in data[group]]
    checks=[]
    for name,group,keys in (
        ("paragraph-identity-order","paragraphs",("id",)),("paragraph-text","paragraphs",("id","text")),
        ("declared-language","paragraphs",("id","language")),("note-identity-type","notes",("kind","id")),
        ("note-text","notes",("kind","id","text")),("note-anchor-order","notes",("kind","id","owner","offset"))):
        checks.append(dict(id=name,outcome="pass" if select(a,group,keys)==select(b,group,keys) else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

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
                forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_NOTE_FIXTURE_ONLY","NOTE_FORMATTING_AND_NUMBERING_NOT_VERIFIED",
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
