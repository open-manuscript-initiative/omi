"""Restricted EPUB/IDML paragraph declarations in separate note fixtures."""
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

formatted=load("run-exchange-publication-formatted-note-roundtrip")
web=load("run-exchange-web-paragraph-note-roundtrip")
multi,pub,body,H=formatted.multi,formatted.pub,formatted.body,formatted.H
PROFILE="urn:omi:profile:reference-publication-paragraph-style-note-roundtrip:0.1.0"
ALIGN={"left":"LeftAlign","center":"CenterAlign","right":"RightAlign","justify":"LeftJustified"}
LENGTHS={"left":"LeftIndent","right":"RightIndent","firstLine":"FirstLineIndent","before":"SpaceBefore","after":"SpaceAfter"}

def fail(code="UNSUPPORTED_NOTE_PARAGRAPH_STYLE"):
    raise body.ReviewError(code)

def check_style(style):
    try:
        return web.check_style(style)
    except web.body.ReviewError as exc:
        fail(str(exc))

def plain(model):
    return dict(records=model["records"],notes=[dict(id=n["id"],kind=n["kind"],owner=n["owner"],offset=n["offset"],paragraphs=[p["runs"] for p in n["paragraphs"]]) for n in model["notes"]])

def validate(model,kind):
    if not isinstance(model,dict) or set(model)!={"records","notes"} or not isinstance(model["notes"],list):
        fail()
    for n in model["notes"]:
        if not isinstance(n,dict) or set(n)!={"id","kind","owner","offset","paragraphs"} or not isinstance(n["paragraphs"],list):
            fail()
        for p in n["paragraphs"]:
            if not isinstance(p,dict) or set(p)!={"runs","style"}:
                fail()
            check_style(p["style"])
    formatted.validate(plain(model),kind)
    return model

def number(twips):
    return web.office.pt(twips)[:-2]

def idml_attributes(style):
    return {"Justification":ALIGN[style["alignment"]],**{v:number(style[k]) for k,v in LENGTHS.items()}} if style else {}

def leading(style):
    props=ET.Element("Properties")
    ET.SubElement(props,"Leading",{"type":"unit"}).text=number(style["lineHeight"])
    return props

def apply_idml(node,style):
    if style:
        node.attrib.update(idml_attributes(style))
        node.insert(0,leading(style))

def read_idml(node):
    keys=set(LENGTHS.values())|{"Justification"}
    attrs={k:v for k,v in node.attrib.items() if k in keys}
    props=node.findall("Properties")
    if not attrs and not props:
        return {}
    if set(attrs)!=keys or len(props)!=1 or node[0] is not props[0]:
        fail()
    lead=props[0].find("Leading")
    if lead is None:
        fail()
    def length(value):
        try:
            return web.office.odf_length(value+"pt")
        except web.office.body.ReviewError as exc:
            fail(str(exc))
    style=dict(alignment=next((k for k,v in ALIGN.items() if v==attrs["Justification"]),None),
               **{k:length(v) for k,v in ((k,attrs[v]) for k,v in LENGTHS.items())},
               lineHeight=length(lead.text or ""))
    check_style(style)
    if attrs!=idml_attributes(style) or not pub.same(props[0],leading(style)) or props[0].tail:
        fail()
    for k in keys:
        del node.attrib[k]
    node.remove(props[0])
    return style

def endnote_groups(node):
    current=[]
    groups=[]
    for ch in node:
        if ch.tag!="CharacterStyleRange":
            fail()
        current.append(ch)
        if ch.find("Br") is not None:
            groups.append(current)
            current=[]
    if not current:
        fail("UNSUPPORTED_ENDNOTE_PARAGRAPH_BOUNDARY")
    groups.append(current)
    return groups

def decorate(node,fmt,kind,paragraphs):
    if fmt=="epub":
        for p,value in zip(node,paragraphs):
            try:
                p.attrib.update(web.attribute(value["style"],"html"))
            except web.body.ReviewError as exc:
                fail(str(exc))
    elif kind=="footnote":
        for p,value in zip(node,paragraphs):
            apply_idml(p,value["style"])
    else:
        groups=endnote_groups(node)
        if len(groups)!=len(paragraphs):
            fail()
        for group,value in zip(groups,paragraphs):
            for ch in group:
                apply_idml(ch,value["style"])

def extract(node,fmt,kind):
    if fmt=="epub":
        styles=[]
        for p in node:
            if p.tag!=H+"p":
                fail()
            try:
                styles.append(web.read_declaration(p.attrib,"html"))
            except web.body.ReviewError as exc:
                fail(str(exc))
            p.attrib.clear()
        return styles
    if kind=="footnote":
        styles=[]
        for p in node:
            if p.tag!="ParagraphStyleRange":
                fail()
            styles.append(read_idml(p))
        return styles
    styles=[]
    for group in endnote_groups(node):
        declarations=[read_idml(ch) for ch in group]
        if any(s!=declarations[0] for s in declarations[1:]):
            fail("INCONSISTENT_ENDNOTE_PARAGRAPH_DECLARATIONS")
        styles.append(declarations[0])
    return styles

def members(model,fmt,kind):
    validate(model,kind)
    result=dict(formatted.members(plain(model),fmt,kind))
    values={n["id"]:n["paragraphs"] for n in model["notes"]}
    roots={}
    for path,root,ident,node in multi.containers(result,fmt,kind):
        decorate(node,fmt,kind,values[ident])
        roots[path]=root
    for path,root in roots.items():
        result[path]=pub.xml_bytes(root)
    return list(result.items())

def project(data,fmt,kind):
    if fmt not in pub.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    parts=pub.read_members(data)
    values={}
    roots={}
    for path,root,ident,node in multi.containers(parts,fmt,kind):
        if not ident or ident in values:
            fail("DUPLICATE_NOTE_ID")
        values[ident]=extract(node,fmt,kind)
        roots[path]=root
    projected=dict(parts)
    for path,root in roots.items():
        projected[path]=pub.xml_bytes(root)
    return parts,values,pub.office.archive(list(projected.items()))

def combine(lexical,values):
    if set(values)!={n["id"] for n in lexical["notes"]}:
        fail("NOTE_INVENTORY_MISMATCH")
    notes=[]
    for n in lexical["notes"]:
        styles=values[n["id"]]
        if len(styles)!=len(n["paragraphs"]):
            fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
        notes.append(dict(id=n["id"],kind=n["kind"],owner=n["owner"],offset=n["offset"],paragraphs=[dict(runs=r,style=s) for r,s in zip(n["paragraphs"],styles)]))
    return dict(records=lexical["records"],notes=notes)

def decode(data,fmt,kind):
    parts,values,projected=project(data,fmt,kind)
    model=combine(formatted.decode(projected,fmt,kind),values)
    validate(model,kind)
    expected=dict(members(model,fmt,kind))
    if set(parts)!=set(expected):
        fail("UNSUPPORTED_PACKAGE_PART")
    for path,raw in parts.items():
        if path=="mimetype":
            if raw!=expected[path]:
                fail("INVALID_PACKAGE_TYPE")
        elif not pub.same(multi.parse(raw,kind),multi.parse(expected[path],kind)):
            fail()
    return model

def observe(data,fmt,kind):
    # Read declarations from original native elements; the projection only
    # removes paragraph properties. Verify original lexical/relationship
    # evidence separately rather than trusting the rewritten package.
    _,values,projected=project(data,fmt,kind)
    lexical=formatted.observe(projected,fmt,kind)
    model=combine(lexical,values)
    validate(model,kind)
    if fmt=="epub":
        try:
            original=pub.epub.observe(data)
            projected_report=pub.epub.observe(projected)
        except pub.epub.body.ReviewError as exc:
            fail(str(exc))
        def inventory(report):
            return [(d["id"],d["blocks"],d["links"]) for d in report["documents"]]
        if inventory(original)!=inventory(projected_report):
            fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
    elif kind=="footnote":
        try:
            original=multi.foot.observe(data,fmt)
            projected_report=multi.foot.observe(projected,fmt)
        except multi.foot.body.ReviewError as exc:
            fail(str(exc))
        if original!=projected_report:
            fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
    else:
        try:
            original=multi.end.end.observe(data)
            projected_report=multi.end.end.observe(projected)
        except multi.end.end.body.ReviewError as exc:
            fail(str(exc))
        for key in ("stories","sources","ranges","reciprocalLinks","frames"):
            if original[key]!=projected_report[key]:
                fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
    return model

def compare(a,b):
    result=formatted.compare(plain(a),plain(b))
    def styles(model):
        return [(n["id"],n["kind"],[p["style"] for p in n["paragraphs"]]) for n in model["notes"]]
    result["checks"].insert(6,dict(id="note-paragraph-declarations",outcome="pass" if styles(a)==styles(b) else "fail"))
    failed=any(c["outcome"]=="fail" for c in result["checks"])
    result["fixtureOutcome"]="fail" if failed else "pass"
    result["outcome"]="fail" if failed else "indeterminate"
    return result

def run(source,sf,tf,kind):
    if sf not in pub.FORMATS or tf not in pub.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    model=decode(source,sf,kind)
    intermediate=json.dumps(model,sort_keys=True,ensure_ascii=True,separators=(",",":")).encode()
    if len(intermediate)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    target=pub.office.archive(members(json.loads(intermediate),tf,kind))
    returned=pub.office.archive(members(decode(target,tf,kind),sf,kind))
    decode(returned,sf,kind)
    a,b,c=observe(source,sf,kind),observe(target,tf,kind),observe(returned,sf,kind)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    report=dict(profile=PROFILE,noteKind=kind,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["fixtureOutcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,noteCount=len(model["notes"]),
                forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(intermediate),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
                diagnostics=["SYNTHETIC_PARAGRAPH_DECLARATIONS_ONLY","FIXED_LEADING_DECLARATION_ONLY",
                             "POSITIONAL_NOTE_IDS_ONLY","MIXED_NOTE_MAPPING_UNVERIFIED","EFFECTIVE_LAYOUT_UNVERIFIED",
                             "NATIVE_STANDARD_VALIDATION_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED"])
    return report,{"intermediate.json":intermediate,"target."+tf:target,"returned."+sf:returned}

def main():
    if len(sys.argv)!=6:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        _,sf,tf,kind,src,dest=sys.argv
        with Path(src).open("rb") as stream:
            source=stream.read(body.MAX_BYTES+1)
        report,files=run(source,sf,tf,kind)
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
