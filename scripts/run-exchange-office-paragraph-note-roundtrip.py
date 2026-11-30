"""Restricted paragraph declarations in formatted DOCX/ODT note fixtures."""
import importlib.util
import json
import sys
import re
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("formatted",Path(__file__).with_name("run-exchange-office-formatted-note-roundtrip.py"))
formatted=importlib.util.module_from_spec(spec)
spec.loader.exec_module(formatted)
multi,base,body,office,ref=formatted.multi,formatted.base,formatted.body,formatted.office,formatted.ref
W,T,O,S,F=formatted.W,formatted.T,formatted.O,formatted.S,formatted.F
PROFILE="urn:omi:profile:reference-office-paragraph-style-note-roundtrip:0.1.0"
FIELDS=("alignment","left","right","firstLine","before","after","lineHeight")
ALIGN={"left":"left","center":"center","right":"right","justify":"both"}
MAX_TWIPS=14400

def fail(code="UNSUPPORTED_NOTE_PARAGRAPH_STYLE"):
    raise body.ReviewError(code)

def check_style(value):
    if not isinstance(value,dict):
        fail()
    if not value:
        return value
    if set(value)!=set(FIELDS) or value["alignment"] not in ALIGN:
        fail()
    for k in FIELDS[1:]:
        v=value[k]
        minimum=-MAX_TWIPS if k=="firstLine" else 1 if k=="lineHeight" else 0
        if type(v) is not int or not minimum<=v<=MAX_TWIPS:
            fail("INVALID_NOTE_PARAGRAPH_LENGTH")
    return value

def plain(model):
    return dict(paragraphs=model["paragraphs"],notes=[
        dict(kind=n["kind"],id=n["id"],owner=n["owner"],offset=n["offset"],
             paragraphs=[p["runs"] for p in n["paragraphs"]]) for n in model["notes"]])

def validate(model):
    if not isinstance(model,dict) or set(model)!={"paragraphs","notes"} or not isinstance(model["notes"],list):
        fail()
    for n in model["notes"]:
        if not isinstance(n,dict) or set(n)!={"kind","id","owner","offset","paragraphs"} or not isinstance(n["paragraphs"],list):
            fail()
        for p in n["paragraphs"]:
            if not isinstance(p,dict) or set(p)!={"runs","style"}:
                fail()
            check_style(p["style"])
    formatted.validate(plain(model))
    return model

def name(style):
    return "OMIPara_"+ref.digest(json.dumps(style,sort_keys=True,separators=(",",":")).encode()).split(":")[1][:24]

def pt(twips):
    return format(Decimal(twips)/20,"f")+"pt"

def odf_length(value):
    if not isinstance(value,str) or not re.fullmatch(r"-?[0-9]{1,5}(?:\.[0-9]{1,2})?pt",value):
        fail("UNSUPPORTED_NOTE_PARAGRAPH_UNIT")
    amount=Decimal(value[:-2])*20
    if amount!=amount.to_integral_value():
        fail("NONINTEGRAL_TWIP")
    return int(amount)

def word_props(style):
    n=ET.Element(W+"pPr")
    ET.SubElement(n,W+"spacing",{W+"before":str(style["before"]),W+"after":str(style["after"]),W+"line":str(style["lineHeight"]),W+"lineRule":"exact"})
    indent={W+"left":str(style["left"]),W+"right":str(style["right"])}
    first=style["firstLine"]
    indent[W+("hanging" if first<0 else "firstLine")]=str(abs(first))
    ET.SubElement(n,W+"ind",indent)
    ET.SubElement(n,W+"jc",{W+"val":ALIGN[style["alignment"]]})
    return n

def odf_style(style):
    n=ET.Element(S+"style",{S+"name":name(style),S+"family":"paragraph"})
    ET.SubElement(n,S+"paragraph-properties",{F+"text-align":style["alignment"],F+"margin-left":pt(style["left"]),F+"margin-right":pt(style["right"]),F+"text-indent":pt(style["firstLine"]),F+"margin-top":pt(style["before"]),F+"margin-bottom":pt(style["after"]),F+"line-height":pt(style["lineHeight"])})
    return n

def integer(value):
    if not isinstance(value,str) or not re.fullmatch(r"[0-9]{1,5}",value):
        fail("INVALID_NOTE_PARAGRAPH_LENGTH")
    return int(value)

def read_word(n):
    spacing,indent,jc=(n.find(W+k) for k in ("spacing","ind","jc"))
    if spacing is None or indent is None or jc is None:
        fail()
    if spacing.get(W+"lineRule")!="exact":
        fail("UNSUPPORTED_NOTE_LINE_RULE")
    if (W+"firstLine" in indent.attrib)==(W+"hanging" in indent.attrib):
        fail()
    style=dict(alignment=next((k for k,v in ALIGN.items() if v==jc.get(W+"val")),None),
               left=integer(indent.get(W+"left")),right=integer(indent.get(W+"right")),
               firstLine=-integer(indent.get(W+"hanging")) if W+"hanging" in indent.attrib else integer(indent.get(W+"firstLine")),
               before=integer(spacing.get(W+"before")),after=integer(spacing.get(W+"after")),lineHeight=integer(spacing.get(W+"line")))
    check_style(style)
    if not base.same(n,word_props(style)):
        fail()
    return style

def odf_inventory(root):
    containers=root.findall(O+"automatic-styles")
    if len(containers)>1:
        fail()
    auto=containers[0] if containers else None
    inventory={}
    if auto is not None:
        for n in list(auto):
            if n.get(S+"family")!="paragraph":
                continue
            props=n.find(S+"paragraph-properties")
            ident=n.get(S+"name")
            if props is None or not ident or ident in inventory:
                fail()
            style=dict(alignment=props.get(F+"text-align"),left=odf_length(props.get(F+"margin-left")),
                       right=odf_length(props.get(F+"margin-right")),firstLine=odf_length(props.get(F+"text-indent")),
                       before=odf_length(props.get(F+"margin-top")),after=odf_length(props.get(F+"margin-bottom")),
                       lineHeight=odf_length(props.get(F+"line-height")))
            check_style(style)
            # Names are a restricted fixture convention; decode declarations
            # first, then verify the name and exact supported structure.
            if not base.same(n,odf_style(style)):
                fail()
            inventory[ident]=style
            auto.remove(n)
        if not len(auto):
            root.remove(auto)
    return inventory

def members(model,fmt):
    validate(model)
    result=dict(formatted.members(plain(model),fmt))
    values={(n["kind"],n["id"]):n["paragraphs"] for n in model["notes"]}
    roots={}
    for path,root,key,container in multi.note_nodes(result,fmt):
        for p,value in zip(container,values[key]):
            style=value["style"]
            if not style:
                continue
            if fmt=="docx":
                p.insert(0,word_props(style))
            else:
                p.set(T+"style-name",name(style))
        roots[path]=root
    if fmt=="odt":
        root=roots["content.xml"]
        styles={name(p["style"]):p["style"] for n in model["notes"] for p in n["paragraphs"] if p["style"]}
        if styles:
            auto=root.find(O+"automatic-styles")
            if auto is None:
                auto=ET.Element(O+"automatic-styles")
                root.insert(0,auto)
            for k in sorted(styles):
                auto.append(odf_style(styles[k]))
    for path,root in roots.items():
        result[path]=base.xml(root)
    return list(result.items())

def project(data,fmt):
    parts=base.read(data,fmt)
    values={}
    roots={}
    inventory=None
    used=set()
    for path,root,key,container in multi.note_nodes(parts,fmt):
        if key in values:
            fail("DUPLICATE_NOTE_ID")
        if fmt=="odt" and inventory is None:
            inventory=odf_inventory(root)
        styles=[]
        for p in container:
            style={}
            if fmt=="docx":
                props=p.findall(W+"pPr")
                if props:
                    if len(props)!=1 or p[0] is not props[0]:
                        fail()
                    style=read_word(props[0])
                    p.remove(props[0])
            else:
                ident=p.attrib.pop(T+"style-name",None)
                if ident is not None:
                    if ident not in inventory:
                        fail("UNRESOLVED_NOTE_PARAGRAPH_STYLE")
                    style=inventory[ident]
                    used.add(ident)
            styles.append(style)
        values[key]=styles
        roots[path]=root
    if fmt=="odt" and set(inventory or {})!=used:
        fail("UNUSED_NOTE_PARAGRAPH_STYLE")
    projected=dict(parts)
    for path,root in roots.items():
        projected[path]=base.xml(root)
    return parts,values,office.archive(list(projected.items()))

def combine(lexical,values):
    if set(values)!={(n["kind"],n["id"]) for n in lexical["notes"]}:
        fail("NOTE_INVENTORY_MISMATCH")
    notes=[]
    for n in lexical["notes"]:
        styles=values[n["kind"],n["id"]]
        if len(styles)!=len(n["paragraphs"]):
            fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
        notes.append(dict(kind=n["kind"],id=n["id"],owner=n["owner"],offset=n["offset"],paragraphs=[dict(runs=r,style=s) for r,s in zip(n["paragraphs"],styles)]))
    return dict(paragraphs=lexical["paragraphs"],notes=notes)

def decode(data,fmt):
    if fmt not in office.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    parts,values,projected=project(data,fmt)
    model=combine(formatted.decode(projected,fmt),values)
    validate(model)
    expected=dict(members(model,fmt))
    if set(parts)!=set(expected):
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
    # The original bytes establish text and anchor evidence independently.
    original=multi.observe(data,fmt)
    _,values,projected=project(data,fmt)
    lexical=formatted.observe(projected,fmt)
    if formatted.plain(lexical)!=original:
        fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
    return combine(lexical,values)

def compare(a,b):
    result=formatted.compare(plain(a),plain(b))
    def styles(model):
        return [(n["kind"],n["id"],[p["style"] for p in n["paragraphs"]]) for n in model["notes"]]
    result["checks"].append(dict(id="note-paragraph-declarations",outcome="pass" if styles(a)==styles(b) else "fail"))
    result["outcome"]="pass" if all(c["outcome"]=="pass" for c in result["checks"]) else "fail"
    return result

def run(source,sf,tf):
    if sf not in office.FORMATS or tf not in office.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    model=decode(source,sf)
    intermediate=json.dumps(model,sort_keys=True,ensure_ascii=True,separators=(",",":")).encode()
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
                diagnostics=["RESTRICTED_PARAGRAPH_DECLARATIONS_ONLY","FIXED_LINE_HEIGHT_ONLY","EFFECTIVE_STYLE_AND_RENDERING_UNVERIFIED",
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
