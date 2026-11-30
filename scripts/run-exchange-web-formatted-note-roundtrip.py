"""Restricted direct inline marks in multi-paragraph JATS/HTML notes."""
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

multi=load("run-exchange-web-multiparagraph-note-roundtrip")
office=load("run-exchange-office-formatted-note-roundtrip")
web,body,ref=multi.web,multi.body,multi.ref
PROFILE="urn:omi:profile:reference-web-formatted-note-roundtrip:0.1.0"
FORMATS=web.FORMATS
EXT=web.EXT
TAGS={"jats":dict(zip(office.MARKS,("bold","italic","underline","sup","sub"))),
      "html":dict(zip(office.MARKS,("b","i","u","sup","sub")))}

def fail(code="UNSUPPORTED_FORMATTED_NOTE"):
    raise body.ReviewError(code)

def validate(model):
    try:
        office.validate(model)
    except office.body.ReviewError as exc:
        fail(str(exc))
    return model

def paragraph(runs,fmt):
    p=ET.Element("p")
    last=None
    for run in runs:
        marks=run["marks"]
        if not marks:
            if last is None:
                p.text=run["text"]
            else:
                last.tail=run["text"]
            continue
        parent=p
        for mark in marks:
            parent=ET.SubElement(parent,TAGS[fmt][mark])
        parent.text=run["text"]
        last=p[-1]
    return p

def read_runs(p,fmt):
    if p.tag!="p" or p.attrib or p.tail:
        fail()
    tags={v:k for k,v in TAGS[fmt].items()}
    runs=[]
    if p.text:
        runs.append(dict(text=p.text,marks=[]))
    for node in p:
        current=node
        marks=[]
        while True:
            if current.tag not in tags or current.attrib:
                fail("UNSUPPORTED_NOTE_MARKS")
            marks.append(tags[current.tag])
            if not len(current):
                break
            if len(current)!=1 or current.text or current[0].tail:
                fail()
            current=current[0]
        if not current.text:
            fail("EMPTY_FORMATTED_RUN")
        try:
            office.validate_marks(marks)
        except office.body.ReviewError as exc:
            fail(str(exc))
        runs.append(dict(text=current.text,marks=marks))
        if node.tail:
            runs.append(dict(text=node.tail,marks=[]))
    if not web.same(p,paragraph(runs,fmt)):
        fail()
    return runs

def encode(model,fmt):
    validate(model)
    root=web.parse(multi.encode(office.plain(model),fmt),fmt)
    values={(n["kind"],n["id"]):n["paragraphs"] for n in model["notes"]}
    for key,n in multi.note_nodes(root,fmt):
        for p in list(n):
            n.remove(p)
        for runs in values[key]:
            n.append(paragraph(runs,fmt))
    return multi.serialize(root,fmt)

def decode(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    root=web.parse(data,fmt)
    values={}
    for key,n in multi.note_nodes(root,fmt):
        if key in values:
            fail("DUPLICATE_NOTE_ID")
        if n.text or not 1<=len(n)<=multi.multi.MAX_PARAGRAPHS:
            fail()
        values[key]=[read_runs(p,fmt) for p in n]
        multi.replace_paragraphs(n,["".join(r["text"] for r in p) for p in values[key]])
    plain=multi.decode(multi.serialize(root,fmt),fmt)
    model=dict(paragraphs=plain["paragraphs"],notes=[
        dict(kind=n["kind"],id=n["id"],owner=n["owner"],offset=n["offset"],paragraphs=values[(n["kind"],n["id"])]) for n in plain["notes"]])
    validate(model)
    if not web.same(web.parse(data,fmt),web.parse(encode(model,fmt),fmt)):
        fail()
    return model

def html_runs(p):
    # Independent balanced HTML parser walk, deriving marks from tag
    # ancestry; no intermediate or converter-produced markup is consulted.
    tags={v:k for k,v in TAGS["html"].items()}
    runs=[]
    def visit(node,marks):
        for c in node.children:
            if isinstance(c,str):
                if not c:
                    continue
                if runs and runs[-1]["marks"]==marks:
                    runs[-1]["text"]+=c
                else:
                    runs.append(dict(text=c,marks=list(marks)))
            else:
                if c.tag not in tags or c.attrs:
                    fail("UNSUPPORTED_NOTE_MARKS")
                next_marks=marks+[tags[c.tag]]
                try:
                    office.validate_marks(next_marks)
                except office.body.ReviewError as exc:
                    fail(str(exc))
                visit(c,next_marks)
    if p.tag!="p" or p.attrs:
        fail()
    visit(p,[])
    return runs

def jats_runs(p):
    # Separate lexical traversal of the native JATS mark hierarchy.
    tags={v:k for k,v in TAGS["jats"].items()}
    runs=[]
    def emit(text,marks):
        if text:
            if runs and runs[-1]["marks"]==marks:
                runs[-1]["text"]+=text
            else:
                runs.append(dict(text=text,marks=list(marks)))
    def visit(node,marks):
        emit(node.text,marks)
        for child in node:
            if child.tag not in tags or child.attrib:
                fail("UNSUPPORTED_NOTE_MARKS")
            next_marks=marks+[tags[child.tag]]
            try:
                office.validate_marks(next_marks)
            except office.body.ReviewError as exc:
                fail(str(exc))
            visit(child,next_marks)
            emit(child.tail,marks)
    if p.tag!="p" or p.attrib or p.tail:
        fail()
    visit(p,[])
    return runs

def observe(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    flat=web.observe(data,fmt)
    grouped={}
    if fmt=="html":
        parser=web.html.RestrictedParser()
        parser.feed(data.decode("utf-8"))
        parser.close()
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
            if key in grouped or any(not isinstance(p,web.html.Node) for p in item.children):
                fail()
            grouped[key]=[html_runs(p) for p in item.children]
    else:
        for key,n in multi.note_nodes(web.parse(data,fmt),fmt):
            if key in grouped or n.text:
                fail()
            grouped[key]=[jats_runs(p) for p in n]
    notes=[]
    separator="\n" if fmt=="jats" else ""
    for n in flat["notes"]:
        key=(n["kind"],n["id"])
        if key not in grouped or separator.join("".join(r["text"] for r in p) for p in grouped[key])!=n["text"]:
            fail("NOTE_MARK_EVIDENCE_MISMATCH")
        notes.append(dict(kind=n["kind"],id=n["id"],owner=n["owner"],offset=n["offset"],paragraphs=grouped[key]))
    if set(grouped)!={(n["kind"],n["id"]) for n in notes}:
        fail("NOTE_MARK_EVIDENCE_MISMATCH")
    return dict(paragraphs=flat["paragraphs"],notes=notes)

def compare(a,b):
    return office.compare(a,b)

def run(source,sf,tf):
    if sf not in FORMATS or tf not in FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    model=decode(source,sf)
    intermediate=json.dumps(model,sort_keys=True,ensure_ascii=True,separators=(",",":")).encode()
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
                forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_DIRECT_MARK_FIXTURE_ONLY","PROFILE_SPECIFIC_JATS_NOTE_CLASS",
                             "CSS_AND_EFFECTIVE_RENDERING_UNVERIFIED","NATIVE_STANDARD_VALIDATION_NOT_RUN",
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
