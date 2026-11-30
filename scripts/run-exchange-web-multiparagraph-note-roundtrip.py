"""Separate bounded multi-paragraph JATS/HTML note fixture profile."""
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT=Path(__file__).parent
def load(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/(name+".py"))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

web=load("run-exchange-web-note-roundtrip")
multi=load("run-exchange-office-multiparagraph-note-roundtrip")
body,ref=web.body,web.ref
FORMATS=web.FORMATS
EXT=web.EXT
PROFILE="urn:omi:profile:reference-web-multiparagraph-note-roundtrip:0.1.0"

def fail(code="UNSUPPORTED_MULTIPARAGRAPH_NOTE"):
    raise body.ReviewError(code)

def validate(model):
    try:
        return multi.validate(model)
    except multi.body.ReviewError as exc:
        fail(str(exc))

def note_nodes(root,fmt):
    if fmt=="jats":
        nodes=root.findall("back/fn-group/fn")
    else:
        nodes=root.findall("body/aside")
    for n in nodes:
        ident=n.get("id","")
        marker=n.get("specific-use","") if fmt=="jats" else n.get("role","")
        prefix="omi-" if fmt=="jats" else "doc-"
        kind=next((k for k in web.KINDS if marker==prefix+k),None)
        if kind is None or not ident.startswith(kind[0]):
            fail("NOTE_CLASS_UNAVAILABLE")
        yield (kind,ident[1:]),n

def serialize(root,fmt):
    data=(b"<!doctype html>" if fmt=="html" else b"")+ET.tostring(root,encoding="utf-8",short_empty_elements=False)
    if len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    return data

def replace_paragraphs(node,values):
    for p in list(node):
        node.remove(p)
    for value in values:
        ET.SubElement(node,"p").text=value

def encode(model,fmt):
    plain=validate(model)
    root=web.parse(web.encode(plain,fmt),fmt)
    values={(n["kind"],n["id"]):n["paragraphs"] for n in model["notes"]}
    for key,n in note_nodes(root,fmt):
        replace_paragraphs(n,values[key])
    return serialize(root,fmt)

def decode(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    root=web.parse(data,fmt)
    values={}
    for key,n in note_nodes(root,fmt):
        if key in values:
            fail("DUPLICATE_NOTE_ID")
        if not len(n) or len(n)>multi.MAX_PARAGRAPHS:
            fail("NOTE_PARAGRAPH_LIMIT")
        if n.text or any(p.tag!="p" or p.attrib or len(p) or p.tail for p in n):
            fail()
        values[key]=[p.text or "" for p in n]
        replace_paragraphs(n,[multi.PLACEHOLDER])
    plain=web.decode(serialize(root,fmt),fmt)
    notes=[]
    for n in plain["notes"]:
        key=(n["kind"],n["id"])
        if key not in values:
            fail("UNRESOLVED_NOTE")
        notes.append(dict(kind=n["kind"],id=n["id"],owner=n["owner"],offset=n["offset"],paragraphs=values[key]))
    model=dict(paragraphs=plain["paragraphs"],notes=notes)
    validate(model)
    # Compare against the original, not the projected placeholder document.
    if not web.same(web.parse(data,fmt),web.parse(encode(model,fmt),fmt)):
        fail()
    return model

def observe(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    flat=web.observe(data,fmt)
    # Observe the actual native paragraph hierarchy separately. The HTML
    # lexical observer concatenates the item text without block separators;
    # the JATS native reference observer joins direct paragraphs with LF.
    # Neither projection alone is sufficient evidence of paragraph boundaries.
    grouped={}
    if fmt=="html":
        parser=web.html.RestrictedParser()
        try:
            parser.feed(data.decode("utf-8"))
            parser.close()
        except (UnicodeError,web.html.body.ReviewError):
            fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
        root=next(n for n in parser.root.children if isinstance(n,web.html.Node) and n.tag=="html")
        main=next(n for n in root.children if isinstance(n,web.html.Node) and n.tag=="body")
        for item in main.children:
            if not isinstance(item,web.html.Node) or item.tag!="aside":
                continue
            kind=item.attrs.get("role","")[4:]
            ident=item.attrs.get("id","")
            if kind not in web.KINDS or not ident.startswith(kind[0]):
                fail("NOTE_CLASS_UNAVAILABLE")
            key=(kind,ident[1:])
            if key in grouped:
                fail("DUPLICATE_NOTE_ID")
            paras=[]
            for p in item.children:
                if not isinstance(p,web.html.Node) or p.tag!="p" or p.attrs or any(not isinstance(c,str) for c in p.children):
                    fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
                paras.append("".join(p.children))
            grouped[key]=paras
    else:
        for key,n in note_nodes(web.parse(data,fmt),fmt):
            if key in grouped:
                fail("DUPLICATE_NOTE_ID")
            if n.text or any(p.tag!="p" or p.attrib or len(p) or p.tail for p in n):
                fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
            grouped[key]=[p.text or "" for p in n]
    notes=[]
    separator="\n" if fmt=="jats" else ""
    for n in flat["notes"]:
        key=(n["kind"],n["id"])
        if key not in grouped or separator.join(grouped[key])!=n["text"]:
            fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
        notes.append(dict(kind=n["kind"],id=n["id"],owner=n["owner"],offset=n["offset"],paragraphs=grouped[key]))
    if set(grouped)!={(n["kind"],n["id"]) for n in notes}:
        fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
    return dict(paragraphs=flat["paragraphs"],notes=notes)

def compare(a,b):
    return multi.compare(a,b)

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
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,noteCount=len(model["notes"]),
                noteParagraphCount=sum(len(n["paragraphs"]) for n in model["notes"]),
                forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_MULTIPARAGRAPH_NOTE_FIXTURE_ONLY","PROFILE_SPECIFIC_JATS_NOTE_CLASS",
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
    except body.ReviewError as exc:
        print(json.dumps({"code":str(exc)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
