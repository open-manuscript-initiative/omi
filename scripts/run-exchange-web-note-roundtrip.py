"""Restricted JATS/HTML note round trips with explicit profile-specific note class."""
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT=Path(__file__).parent
spec=importlib.util.spec_from_file_location("office_notes",ROOT/"run-exchange-office-note-roundtrip.py")
office_notes=importlib.util.module_from_spec(spec)
spec.loader.exec_module(office_notes)
body,ref,refs=office_notes.body,office_notes.ref,office_notes.refs
html=ref.html
FORMATS=("jats","html")
PROFILE="urn:omi:profile:reference-web-note-roundtrip:0.1.0"
KINDS=office_notes.KINDS
EXT={"jats":"xml","html":"html"}
def fail(code="UNSUPPORTED_NOTE_FIXTURE"):
    raise body.ReviewError(code)

def native_id(n):
    return n["kind"][0]+n["id"]

def encode(model,fmt):
    office_notes.check(model)
    if fmt=="jats":
        root=ET.Element("article",{body.X+"lang":"en","dtd-version":"1.4"})
        root.append(ET.fromstring("<front><article-meta><title-group><article-title>OMI exchange fixture</article-title></title-group></article-meta></front>"))
        lang=body.X+"lang"
        prefix=b""
    elif fmt=="html":
        root=ET.Element("html",{"lang":"en"})
        ET.SubElement(ET.SubElement(root,"head"),"title").text=ref.TITLE
        lang="lang"
        prefix=b"<!doctype html>"
    else:
        fail("UNSUPPORTED_ROUTE")
    main=ET.SubElement(root,"body")
    for row in model["paragraphs"]:
        p=ET.SubElement(main,"p",{"id":row["id"],lang:row["language"]})
        cursor=0
        previous=None
        for note in (n for n in model["notes"] if n["owner"]==row["id"]):
            chunk=row["text"][cursor:note["offset"]]
            if previous is None:
                p.text=chunk
            else:
                previous.tail=chunk
            attrs={"ref-type":"fn","rid":native_id(note)} if fmt=="jats" else {"role":"doc-noteref","href":"#"+native_id(note)}
            previous=ET.SubElement(p,"xref" if fmt=="jats" else "a",attrs)
            previous.text=note["id"]
            cursor=note["offset"]
        if previous is None:
            p.text=row["text"]
        else:
            previous.tail=row["text"][cursor:]
    if fmt=="jats":
        container=ET.SubElement(ET.SubElement(root,"back"),"fn-group")
    else:
        container=main
    for note in model["notes"]:
        # JATS fn does not intrinsically distinguish footnotes and endnotes.
        # This marker belongs to this experimental mapping profile only.
        attrs={"id":native_id(note),"specific-use":"omi-"+note["kind"]} if fmt=="jats" else {"id":native_id(note),"role":"doc-"+note["kind"]}
        n=ET.SubElement(container,"fn" if fmt=="jats" else "aside",attrs)
        ET.SubElement(n,"p").text=note["text"]
    data=prefix+ET.tostring(root,encoding="utf-8",short_empty_elements=False)
    if len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    return data

def parse(data,fmt):
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    if fmt=="html":
        prefix=b"<!doctype html>"
        if not data.startswith(prefix):
            fail()
        data=data[len(prefix):]
    if b"<!" in data or b"<?" in data or b"\r" in data:
        fail("UNSUPPORTED_FIXTURE_MARKUP")
    return body.xml(data)

def same(a,b):
    return (a.tag==b.tag and a.attrib==b.attrib and (a.text or "")==(b.text or "") and
            len(a)==len(b) and all((x.tail or "")==(y.tail or "") and same(x,y) for x,y in zip(a,b)))

def decode(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    root=parse(data,fmt)
    main=root.find("body")
    if main is None:
        fail()
    definitions=root.findall("back/fn-group/fn") if fmt=="jats" else main.findall("aside")
    records={}
    for n in definitions:
        marker=n.get("specific-use","") if fmt=="jats" else n.get("role","")
        prefix="omi-" if fmt=="jats" else "doc-"
        kind=next((k for k in KINDS if marker==prefix+k),None)
        ident=n.get("id","")
        if kind is None or not ident.startswith(kind[0]) or n.find("p") is None:
            fail("NOTE_CLASS_UNAVAILABLE")
        if ident in records:
            fail("DUPLICATE_NOTE_ID")
        records[ident]=dict(kind=kind,id=ident[1:],text=n.find("p").text or "")
    rows,notes=[],[]
    for p in main.findall("p"):
        chunks=[p.text or ""]
        offset=len(chunks[0])
        for call in p:
            ident=call.get("rid","") if fmt=="jats" else call.get("href","")[1:]
            if ident not in records:
                fail("UNRESOLVED_NOTE")
            notes.append(dict(**records[ident],owner=p.get("id"),offset=offset))
            chunks.append(call.tail or "")
            offset+=len(chunks[-1])
        rows.append(dict(id=p.get("id"),language=p.get(body.X+"lang" if fmt=="jats" else "lang"),text="".join(chunks)))
    model=office_notes.check(dict(paragraphs=rows,notes=notes))
    if not same(root,parse(encode(model,fmt),fmt)):
        fail()
    return model

def observe(data,fmt):
    """Native reference inventory plus a separate traversal of visible anchors."""
    rows,anchors,records=[],[],{}
    try:
        if fmt=="html":
            report=html.observe(data)
            if any(c in report["diagnostics"] for c in ("UNRESOLVED_FRAGMENT","REFERENCE_ROLE_MISMATCH")):
                fail("UNRESOLVED_NOTE")
            parser=html.RestrictedParser()
            parser.feed(data.decode("utf-8"))
            parser.close()
            root=next(n for n in parser.root.children if isinstance(n,html.Node) and n.tag=="html")
            main=next(n for n in root.children if isinstance(n,html.Node) and n.tag=="body")
            types={n.attrs["id"]:n.attrs.get("role","")[4:] for n in main.children if isinstance(n,html.Node) and n.tag=="aside"}
            for item in report["items"]:
                records[item["id"]]=(types[item["id"]],item["text"])
            blocks={b["id"]:b for b in report["blocks"]}
            calls=[(report["blocks"][l["sourceBlockIndex"]]["id"],l["targetId"]) for l in report["links"] if l["kind"]=="note"]
            for p in main.children:
                if not isinstance(p,html.Node) or p.tag!="p":
                    continue
                ident=p.attrs["id"]
                chunks=[]
                visible=[]
                offset=0
                for c in p.children:
                    if isinstance(c,str):
                        chunks.append(c);visible.append(c);offset+=len(c)
                    elif c.tag=="a" and c.attrs.get("role")=="doc-noteref":
                        anchors.append((ident,c.attrs["href"][1:],offset))
                        visible.extend(x for x in c.children if isinstance(x,str))
                    else:
                        fail()
                b=blocks[ident]
                if b["text"]!="".join(visible):
                    fail("NOTE_OBSERVATION_MISMATCH")
                rows.append(dict(id=ident,kind=b["kind"],language=b["language"],text="".join(chunks)))
        elif fmt=="jats":
            report=refs.observe(data,"jats")
            if "UNRESOLVED_REFERENCE" in report["diagnostics"]:
                fail("UNRESOLVED_NOTE")
            root=body.xml(data)
            types={n.get("id"):n.get("specific-use","")[4:] for n in root.findall("back/fn-group/fn")}
            for item in report["records"]:
                ident=item["id"].split(":",1)[1]
                records[ident]=(types[ident],item["text"])
            calls=[(c["sourceId"],c["targetId"].split(":",1)[1]) for c in report["calls"] if c["kind"]=="note"]
            blocks={b["id"]:b for b in body.extract(data,"jats")["snapshot"]["blocks"]}
            for p in root.findall("body/p"):
                ident=p.get("id")
                chunks=[p.text or ""]
                visible=chunks.copy()
                offset=len(chunks[0])
                for n in p:
                    if n.tag!="xref" or n.get("ref-type")!="fn":
                        fail()
                    anchors.append((ident,n.get("rid"),offset))
                    visible.append(n.text or "")
                    chunks.append(n.tail or "")
                    visible.append(chunks[-1])
                    offset+=len(chunks[-1])
                b=blocks[ident]
                if b["text"]!="".join(visible):
                    fail("NOTE_OBSERVATION_MISMATCH")
                rows.append(dict(id=ident,kind=b["kind"],language=b["language"],text="".join(chunks)))
        else:
            fail("UNSUPPORTED_ROUTE")
    except (html.body.ReviewError,refs.body.ReviewError) as error:
        fail(str(error))
    if sorted(calls)!=sorted((o,i) for o,i,_ in anchors) or set(records)!={i for _,i,_ in anchors}:
        fail("NOTE_OBSERVATION_MISMATCH")
    notes=[]
    for owner,ident,offset in anchors:
        kind,value=records[ident]
        if kind not in KINDS or not ident.startswith(kind[0]):
            fail("NOTE_CLASS_UNAVAILABLE")
        notes.append(dict(owner=owner,kind=kind,id=ident[1:],offset=offset,text=value))
    return dict(paragraphs=rows,notes=notes)

def run(source,sf,tf):
    if sf not in FORMATS or tf not in FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    model=decode(source,sf)
    intermediate=json.dumps(model,ensure_ascii=True,sort_keys=True,separators=(",",":")).encode()
    if len(intermediate)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    target=encode(json.loads(intermediate),tf)
    returned=encode(decode(target,tf),sf)
    decode(returned,sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=(office_notes.compare(a,b),office_notes.compare(b,c),office_notes.compare(a,c))
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,noteCount=len(model["notes"]),
                forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_NOTE_FIXTURE_ONLY","PROFILE_SPECIFIC_JATS_NOTE_CLASS",
                             "NOTE_FORMATTING_AND_NUMBERING_NOT_VERIFIED","NATIVE_STANDARD_VALIDATION_NOT_RUN",
                             "STUDIO_ADAPTER_NOT_TESTED","NOT_CANONICAL_OMI"])
    return report,{"intermediate.json":intermediate,"target."+EXT[tf]:target,"returned."+EXT[sf]:returned}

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
    except body.ReviewError as error:
        print(json.dumps({"code":str(error)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
