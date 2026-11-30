"""Restricted JATS/HTML note paragraph declarations; not a CSS renderer."""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT=Path(__file__).parent
def load(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/(name+".py"))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

formatted=load("run-exchange-web-formatted-note-roundtrip")
office=load("run-exchange-office-paragraph-note-roundtrip")
web,multi,body,ref=formatted.web,formatted.multi,formatted.body,formatted.ref
FORMATS=web.FORMATS
EXT=web.EXT
PROFILE="urn:omi:profile:reference-web-paragraph-style-note-roundtrip:0.1.0"
FIELDS=office.FIELDS
CSS=("text-align","margin-left","margin-right","text-indent","margin-top","margin-bottom","line-height")
PREFIX="omi-para-v1:"

def fail(code="UNSUPPORTED_NOTE_PARAGRAPH_STYLE"):
    raise body.ReviewError(code)

def check_style(value):
    try:
        return office.check_style(value)
    except office.body.ReviewError as exc:
        fail(str(exc))

def validate(model):
    try:
        office.validate(model)
    except office.body.ReviewError as exc:
        fail(str(exc))
    return model

def attribute(style,fmt):
    check_style(style)
    if not style:
        return {}
    if fmt=="jats":
        # Explicit experimental profile marker; JATS does not declare these
        # presentation properties natively through specific-use.
        return {"specific-use":PREFIX+":".join(str(style[k]) for k in FIELDS)}
    if fmt=="html":
        return {"style":";".join(k+":"+v for k,v in zip(CSS,[style["alignment"],*(office.pt(style[k]) for k in FIELDS[1:])]))}
    fail("UNSUPPORTED_ROUTE")

def read_declaration(attrs,fmt):
    if not attrs:
        return {}
    if fmt=="jats":
        value=attrs.get("specific-use","")
        if set(attrs)!={"specific-use"} or not isinstance(value,str) or not value.startswith(PREFIX):
            fail()
        tokens=value[len(PREFIX):].split(":")
        if len(tokens)!=len(FIELDS) or any(not re.fullmatch(r"-?[0-9]{1,5}",t) for t in tokens[1:]):
            fail("INVALID_NOTE_PARAGRAPH_LENGTH")
        style=dict(zip(FIELDS,[tokens[0],*(int(t) for t in tokens[1:])]))
    elif fmt=="html":
        value=attrs.get("style","")
        if set(attrs)!={"style"} or not isinstance(value,str) or len(value)>512:
            fail()
        declarations=value.split(";")
        if len(declarations)!=len(CSS):
            fail()
        pairs=[d.split(":") for d in declarations]
        if any(len(p)!=2 for p in pairs) or tuple(p[0] for p in pairs)!=CSS:
            fail()
        try:
            style=dict(zip(FIELDS,[pairs[0][1],*(office.odf_length(p[1]) for p in pairs[1:])]))
        except office.body.ReviewError as exc:
            fail(str(exc))
    else:
        fail("UNSUPPORTED_ROUTE")
    check_style(style)
    if attrs!=attribute(style,fmt):
        fail("NONCANONICAL_NOTE_PARAGRAPH_DECLARATION")
    return style

def encode(model,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    validate(model)
    root=web.parse(formatted.encode(office.plain(model),fmt),fmt)
    values={(n["kind"],n["id"]):n["paragraphs"] for n in model["notes"]}
    for key,n in multi.note_nodes(root,fmt):
        for p,value in zip(n,values[key]):
            p.attrib.update(attribute(value["style"],fmt))
    return multi.serialize(root,fmt)

def project(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    root=web.parse(data,fmt)
    values={}
    for key,n in multi.note_nodes(root,fmt):
        if key in values:
            fail("DUPLICATE_NOTE_ID")
        styles=[]
        for p in n:
            if p.tag!="p":
                fail()
            styles.append(read_declaration(p.attrib,fmt))
            p.attrib.clear()
        values[key]=styles
    return values,multi.serialize(root,fmt)

def combine(lexical,values):
    try:
        return office.combine(lexical,values)
    except office.body.ReviewError as exc:
        fail(str(exc))

def decode(data,fmt):
    values,projected=project(data,fmt)
    model=combine(formatted.decode(projected,fmt),values)
    validate(model)
    if not web.same(web.parse(data,fmt),web.parse(encode(model,fmt),fmt)):
        fail()
    return model

def observe(data,fmt):
    # Original native note inventory and text/anchors, not the projection.
    original=web.observe(data,fmt)
    values,projected=project(data,fmt)
    lexical=formatted.observe(projected,fmt)
    if web.observe(projected,fmt)!=original:
        fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
    if fmt=="html":
        # Read original HTML declarations independently with the balanced
        # lexical parser, and independently reconcile native mark ancestry.
        parser=web.html.RestrictedParser()
        parser.feed(data.decode("utf-8"))
        parser.close()
        root=next(n for n in parser.root.children if isinstance(n,web.html.Node) and n.tag=="html")
        main=next(n for n in root.children if isinstance(n,web.html.Node) and n.tag=="body")
        direct={}
        marks={}
        for item in main.children:
            if not isinstance(item,web.html.Node) or item.tag!="aside":
                continue
            kind=item.attrs.get("role","")[4:]
            ident=item.attrs.get("id","")
            if kind not in web.KINDS or not ident.startswith(kind[0]):
                fail("NOTE_CLASS_UNAVAILABLE")
            key=(kind,ident[1:])
            if key in direct:
                fail("DUPLICATE_NOTE_ID")
            direct[key]=[]
            marks[key]=[]
            for p in item.children:
                if not isinstance(p,web.html.Node) or p.tag!="p":
                    fail()
                direct[key].append(read_declaration(p.attrs,fmt))
                p.attrs={}
                marks[key].append(formatted.html_runs(p))
        if direct!=values or marks!={(n["kind"],n["id"]):n["paragraphs"] for n in lexical["notes"]}:
            fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
    else:
        # Original native XML mark walk; exclude only the profile marker.
        marks={}
        for key,n in multi.note_nodes(web.parse(data,fmt),fmt):
            if key in marks:
                fail("DUPLICATE_NOTE_ID")
            marks[key]=[]
            for p in n:
                p.attrib.clear()
                marks[key].append(formatted.jats_runs(p))
        if marks!={(n["kind"],n["id"]):n["paragraphs"] for n in lexical["notes"]}:
            fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
    return combine(lexical,values)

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
                diagnostics=["RESTRICTED_PARAGRAPH_DECLARATIONS_ONLY","PROFILE_SPECIFIC_JATS_PARAGRAPH_METADATA",
                             "FIXED_LINE_HEIGHT_ONLY","CSS_CASCADE_AND_RENDERING_UNVERIFIED",
                             "NATIVE_STANDARD_VALIDATION_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED","NOT_CANONICAL_OMI"])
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
