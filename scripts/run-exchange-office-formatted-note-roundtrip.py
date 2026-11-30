"""Restricted direct inline marks in multi-paragraph office notes."""
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("multi",Path(__file__).with_name("run-exchange-office-multiparagraph-note-roundtrip.py"))
multi=importlib.util.module_from_spec(spec)
spec.loader.exec_module(multi)
base,body,office,ref=multi.base,multi.body,multi.office,multi.ref
W,T,O,X=multi.W,multi.T,multi.O,multi.X
S="{urn:oasis:names:tc:opendocument:xmlns:style:1.0}"
F="{urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0}"
PROFILE="urn:omi:profile:reference-office-formatted-note-roundtrip:0.1.0"
MARKS=("bold","italic","underline","superscript","subscript")
PROPS={"bold":(F+"font-weight","bold"),"italic":(F+"font-style","italic"),
       "underline":(S+"text-underline-style","solid"),
       "superscript":(S+"text-position","super 58%"),"subscript":(S+"text-position","sub 58%")}
MAX_RUNS=2048

def fail(code="UNSUPPORTED_FORMATTED_NOTE"):
    raise body.ReviewError(code)

def validate_marks(marks):
    if not isinstance(marks,list) or marks!=[k for k in MARKS if k in marks] or ("superscript" in marks and "subscript" in marks):
        fail("UNSUPPORTED_NOTE_MARKS")
    return marks

def plain(model,observed=False):
    return dict(paragraphs=model["paragraphs"],notes=[
        dict(kind=n["kind"],id=n["id"],owner=n["owner"],offset=n["offset"],
             paragraphs=["".join(r["text"] for r in p) for p in n["paragraphs"]]) for n in model["notes"]])

def validate(model):
    if not isinstance(model,dict) or set(model)!={"paragraphs","notes"} or not isinstance(model["notes"],list):
        fail()
    count=0
    for n in model["notes"]:
        if not isinstance(n,dict) or set(n)!={"kind","id","owner","offset","paragraphs"} or not isinstance(n["paragraphs"],list):
            fail()
        for p in n["paragraphs"]:
            if not isinstance(p,list):
                fail()
            prev=None
            for r in p:
                if not isinstance(r,dict) or set(r)!={"text","marks"} or not isinstance(r["text"],str) or not r["text"]:
                    fail("INVALID_NOTE_RUN")
                marks=validate_marks(r["marks"])
                if marks==prev:
                    fail("NONCANONICAL_ADJACENT_RUNS")
                prev=marks
                count+=1
                if count>MAX_RUNS:
                    fail("RESOURCE_LIMIT")
    multi.validate(plain(model))
    return model

def style_name(marks):
    return "OMINote_"+"_".join(marks)

def style_node(marks):
    n=ET.Element(S+"style",{S+"name":style_name(marks),S+"family":"text"})
    ET.SubElement(n,S+"text-properties",dict(PROPS[k] for k in marks))
    return n

def paragraph(fmt,runs):
    if fmt=="docx":
        p=ET.Element(W+"p")
        if not runs:
            return multi.paragraph(fmt,"")
        for item in runs:
            r=ET.SubElement(p,W+"r")
            marks=item["marks"]
            if marks:
                props=ET.SubElement(r,W+"rPr")
                for k,tag in (("bold","b"),("italic","i"),("underline","u")):
                    if k in marks:
                        ET.SubElement(props,W+tag,{W+"val":"single"} if k=="underline" else {})
                for k in ("superscript","subscript"):
                    if k in marks:
                        ET.SubElement(props,W+"vertAlign",{W+"val":k})
            ET.SubElement(r,W+"t",{X+"space":"preserve"}).text=item["text"]
        return p
    p=ET.Element(T+"p")
    last=None
    for item in runs:
        if item["marks"]:
            last=ET.SubElement(p,T+"span",{T+"style-name":style_name(item["marks"])})
            last.text=item["text"]
        elif last is None:
            p.text=item["text"]
        else:
            last.tail=item["text"]
    return p

def style_inventory(root):
    styles=root.findall(O+"automatic-styles")
    if len(styles)>1:
        fail("DUPLICATE_STYLE_CONTAINER")
    inventory={}
    for n in styles[0] if styles else []:
        name=n.get(S+"name")
        props=n.find(S+"text-properties")
        if n.tag!=S+"style" or n.get(S+"family")!="text" or not name or name in inventory or props is None:
            fail("UNSUPPORTED_NOTE_STYLE")
        marks=[k for k in MARKS if props.get(PROPS[k][0])==PROPS[k][1]]
        validate_marks(marks)
        if not marks or not base.same(n,style_node(marks)):
            fail("UNSUPPORTED_NOTE_STYLE")
        inventory[name]=marks
    return inventory

def read_runs(p,fmt,styles):
    runs=[]
    if fmt=="docx":
        for r in p:
            t=r.find(W+"t")
            if r.tag!=W+"r" or t is None:
                fail()
            props=r.find(W+"rPr")
            marks=[]
            if props is not None:
                for n in props:
                    if n.tag in (W+"b",W+"i") and not n.attrib:
                        marks.append("bold" if n.tag==W+"b" else "italic")
                    elif n.tag==W+"u" and n.attrib=={W+"val":"single"}:
                        marks.append("underline")
                    elif n.tag==W+"vertAlign" and n.get(W+"val") in ("superscript","subscript"):
                        marks.append(n.get(W+"val"))
                    else:
                        fail("UNSUPPORTED_NOTE_MARKS")
            validate_marks(marks)
            if t.text:
                runs.append(dict(text=t.text,marks=marks))
            elif marks:
                fail("EMPTY_FORMATTED_RUN")
    else:
        if p.text:
            runs.append(dict(text=p.text,marks=[]))
        for span in p:
            name=span.get(T+"style-name")
            if span.tag!=T+"span" or name not in styles or not span.text:
                fail("UNRESOLVED_NOTE_STYLE")
            runs.append(dict(text=span.text,marks=styles[name]))
            if span.tail:
                runs.append(dict(text=span.tail,marks=[]))
    if not base.same(p,paragraph(fmt,runs)) or p.tail:
        fail()
    return runs

def replace(container,fmt,paragraphs):
    for p in list(container):
        container.remove(p)
    for runs in paragraphs:
        container.append(paragraph(fmt,runs))

def members(model,fmt):
    validate(model)
    result=dict(multi.members(plain(model),fmt))
    values={(n["kind"],n["id"]):n["paragraphs"] for n in model["notes"]}
    roots={}
    for path,root,key,container in multi.note_nodes(result,fmt):
        replace(container,fmt,values[key])
        roots[path]=root
    if fmt=="odt":
        path="content.xml"
        root=roots[path]
        combos={tuple(r["marks"]) for n in model["notes"] for p in n["paragraphs"] for r in p if r["marks"]}
        if combos:
            auto=ET.Element(O+"automatic-styles")
            for marks in sorted(combos,key=lambda m:style_name(m)):
                auto.append(style_node(marks))
            root.insert(0,auto)
    for path,root in roots.items():
        result[path]=base.xml(root)
    return list(result.items())

def decode(data,fmt):
    if fmt not in office.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    parts=base.read(data,fmt)
    values={}
    roots={}
    styles=style_inventory(office.strict_xml(parts["content.xml"])) if fmt=="odt" else {}
    for path,root,key,container in multi.note_nodes(parts,fmt):
        if key in values:
            fail("DUPLICATE_NOTE_ID")
        values[key]=[read_runs(p,fmt,styles) for p in container]
        multi.replace_paragraphs(container,fmt,["".join(r["text"] for r in p) for p in values[key]])
        roots[path]=root
    if fmt=="odt":
        root=roots.get("content.xml")
        if root is not None:
            for n in root.findall(O+"automatic-styles"):
                root.remove(n)
    projected=dict(parts)
    for path,root in roots.items():
        projected[path]=base.xml(root)
    lexical=multi.decode(office.archive(list(projected.items())),fmt)
    model=dict(paragraphs=lexical["paragraphs"],notes=[dict(kind=n["kind"],id=n["id"],owner=n["owner"],offset=n["offset"],paragraphs=values[(n["kind"],n["id"])]) for n in lexical["notes"]])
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
    # Independent existing reference/body observers establish the lexical
    # paragraph and anchor inventory from the original native bytes.
    lexical=multi.observe(data,fmt)
    parts=base.read(data,fmt)
    styles=style_inventory(office.strict_xml(parts["content.xml"])) if fmt=="odt" else {}
    marks={}
    for _,_,key,container in multi.note_nodes(parts,fmt):
        if key in marks:
            fail("DUPLICATE_NOTE_ID")
        # Record character-range declarations from actual XML, never infer
        # them from a style name or from the conversion intermediate.
        marks[key]=[read_runs(p,fmt,styles) for p in container]
    result=dict(paragraphs=lexical["paragraphs"],notes=[dict(kind=n["kind"],id=n["id"],owner=n["owner"],offset=n["offset"],paragraphs=marks[(n["kind"],n["id"])]) for n in lexical["notes"]])
    if plain(result)!=lexical:
        fail("NOTE_MARK_EVIDENCE_MISMATCH")
    return result

def compare(a,b):
    result=multi.compare(plain(a),plain(b))
    def ranges(model):
        output=[]
        for n in model["notes"]:
            for index,p in enumerate(n["paragraphs"]):
                offset=0
                for r in p:
                    end=offset+len(r["text"])
                    if r["marks"]:
                        output.append((n["kind"],n["id"],index,offset,end,r["marks"]))
                    offset=end
        return output
    result["checks"].append(dict(id="note-inline-mark-ranges",outcome="pass" if ranges(a)==ranges(b) else "fail"))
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
                diagnostics=["RESTRICTED_DIRECT_MARK_FIXTURE_ONLY","EFFECTIVE_STYLE_AND_RENDERING_UNVERIFIED",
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
