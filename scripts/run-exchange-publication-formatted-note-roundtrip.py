"""Restricted EPUB/IDML direct mark declarations in separate note fixtures."""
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

multi=load("run-exchange-publication-multiparagraph-note-roundtrip")
web=load("run-exchange-web-formatted-note-roundtrip")
pub,body,H=multi.pub,multi.body,multi.H
MARKS=web.office.MARKS
PROFILE="urn:omi:profile:reference-publication-formatted-note-roundtrip:0.1.0"
MAX_RUNS=2048
TAGS=dict(zip(MARKS,("b","i","u","sup","sub")))

def fail(code="UNSUPPORTED_FORMATTED_NOTE"):
    raise body.ReviewError(code)

def validate_marks(marks):
    if not isinstance(marks,list) or marks!=[k for k in MARKS if k in marks] or ("superscript" in marks and "subscript" in marks):
        fail("UNSUPPORTED_NOTE_MARKS")

def plain(model):
    return dict(records=model["records"],notes=[dict(id=n["id"],kind=n["kind"],owner=n["owner"],offset=n["offset"],paragraphs=["".join(r["text"] for r in p) for p in n["paragraphs"]]) for n in model["notes"]])

def validate(model,kind):
    if not isinstance(model,dict) or set(model)!={"records","notes"} or not isinstance(model["notes"],list):
        fail()
    count=0
    for n in model["notes"]:
        if not isinstance(n,dict) or set(n)!={"id","kind","owner","offset","paragraphs"} or not isinstance(n["paragraphs"],list):
            fail()
        for p in n["paragraphs"]:
            if not isinstance(p,list):
                fail()
            prev=None
            for r in p:
                if not isinstance(r,dict) or set(r)!={"text","marks"} or not isinstance(r["text"],str) or not r["text"]:
                    fail("INVALID_NOTE_RUN")
                validate_marks(r["marks"])
                if r["marks"]==prev:
                    fail("NONCANONICAL_ADJACENT_RUNS")
                prev=r["marks"]
                count+=1
                if count>MAX_RUNS:
                    fail("RESOURCE_LIMIT")
    multi.validate(plain(model),kind)
    return model

def attributes(marks):
    result={}
    if "bold" in marks or "italic" in marks:
        result["FontStyle"]=" ".join(k.title() for k in ("bold","italic") if k in marks)
    if "underline" in marks:
        result["Underline"]="true"
    for k in ("superscript","subscript"):
        if k in marks:
            result["Position"]=k.title()
    return result

def marks_of(node):
    attrs=node.attrib
    marks=[]
    font=attrs.get("FontStyle")
    if font is not None:
        if font not in ("Bold","Italic","Bold Italic"):
            fail("UNSUPPORTED_NOTE_MARKS")
        marks.extend(k for k in ("bold","italic") if k.title() in font.split())
    if attrs.get("Underline")=="true":
        marks.append("underline")
    if attrs.get("Position") in ("Superscript","Subscript"):
        marks.append(attrs["Position"].lower())
    if attrs!=attributes(marks):
        fail("UNSUPPORTED_NOTE_MARKS")
    return marks

def xhtml_p(runs):
    p=web.paragraph(runs,"html")
    for n in p.iter():
        n.tag=H+n.tag
    return p

def ranges(parent,runs,marker=False,br=False):
    for i,r in enumerate(runs or [dict(text="",marks=[])]):
        ch=ET.SubElement(parent,"CharacterStyleRange",attributes(r["marks"]))
        c=ET.SubElement(ch,"Content")
        if marker and i==0:
            pi=ET.ProcessingInstruction("ACE","4")
            c.append(pi)
            pi.tail=r["text"]
        else:
            c.text=r["text"]
        if br and i==max(0,len(runs)-1):
            ET.SubElement(ch,"Br")

def replace(node,fmt,kind,paragraphs):
    for child in list(node):
        node.remove(child)
    node.text=None
    for i,p in enumerate(paragraphs):
        if fmt=="epub":
            node.append(xhtml_p(p))
        elif kind=="footnote":
            ranges(ET.SubElement(node,"ParagraphStyleRange"),p)
        else:
            ranges(node,p,marker=i==0,br=i<len(paragraphs)-1)

def read_xhtml(p):
    # Derive selected marks from XHTML element ancestry, not text or CSS.
    if p.tag!=H+"p" or p.attrib or p.tail:
        fail()
    inverse={H+v:k for k,v in TAGS.items()}
    runs=[]
    def emit(text,marks):
        if text:
            if runs and runs[-1]["marks"]==marks:
                runs[-1]["text"]+=text
            else:
                runs.append(dict(text=text,marks=list(marks)))
    def visit(n,marks):
        emit(n.text,marks)
        for c in n:
            if c.tag not in inverse or c.attrib:
                fail("UNSUPPORTED_NOTE_MARKS")
            current=marks+[inverse[c.tag]]
            validate_marks(current)
            visit(c,current)
            emit(c.tail,marks)
    visit(p,[])
    if not pub.same(p,xhtml_p(runs)):
        fail()
    return runs

def read_range(ch,marker=False):
    if ch.tag!="CharacterStyleRange" or ch.text or ch.tail:
        fail()
    marks=marks_of(ch)
    c=ch.find("Content")
    if c is None or c.attrib or c.tail:
        fail()
    if marker:
        if c.text or len(c)!=1 or c[0].tag!=ET.ProcessingInstruction or c[0].text!="ACE 4":
            fail("UNSUPPORTED_ENDNOTE_MARKER")
        text=c[0].tail or ""
    else:
        if len(c):
            fail()
        text=c.text or ""
    if not text and marks:
        fail("EMPTY_FORMATTED_RUN")
    br=ch.find("Br") is not None
    return (dict(text=text,marks=marks) if text else None),br

def extract(node,fmt,kind):
    if node.text:
        fail()
    paras=[]
    if fmt=="epub":
        paras=[read_xhtml(p) for p in node]
    elif kind=="footnote":
        for p in node:
            if p.tag!="ParagraphStyleRange" or p.attrib or p.text or p.tail:
                fail()
            current=[]
            for ch in p:
                r,br=read_range(ch)
                if br:
                    fail()
                if r:
                    current.append(r)
            paras.append(current)
    else:
        current=[]
        for i,ch in enumerate(node):
            r,br=read_range(ch,marker=i==0)
            if r:
                current.append(r)
            if br:
                paras.append(current)
                current=[]
        paras.append(current)
    if not 1<=len(paras)<=multi.MAX_PARAGRAPHS:
        fail("NOTE_PARAGRAPH_LIMIT")
    expected=ET.Element(node.tag,node.attrib)
    replace(expected,fmt,kind,paras)
    if not pub.same(node,expected):
        fail()
    return paras

def members(model,fmt,kind):
    validate(model,kind)
    result=dict(multi.members(plain(model),fmt,kind))
    values={n["id"]:n["paragraphs"] for n in model["notes"]}
    roots={}
    for path,root,ident,node in multi.containers(result,fmt,kind):
        replace(node,fmt,kind,values[ident])
        roots[path]=root
    for path,root in roots.items():
        result[path]=pub.xml_bytes(root)
    return list(result.items())

def project(data,fmt,kind):
    parts=pub.read_members(data)
    values={}
    roots={}
    for path,root,ident,node in multi.containers(parts,fmt,kind):
        if not ident or ident in values:
            fail("DUPLICATE_NOTE_ID")
        values[ident]=extract(node,fmt,kind)
        multi.replace(node,fmt,kind,["".join(r["text"] for r in p) for p in values[ident]])
        roots[path]=root
    projected=dict(parts)
    for path,root in roots.items():
        projected[path]=pub.xml_bytes(root)
    return parts,values,pub.office.archive(list(projected.items()))

def combine(lexical,values,kind):
    if set(values)!={n["id"] for n in lexical["notes"]}:
        fail("NOTE_INVENTORY_MISMATCH")
    model=dict(records=lexical["records"],notes=[dict(id=n["id"],kind=kind,owner=n["owner"],offset=n["offset"],paragraphs=values[n["id"]]) for n in lexical["notes"]])
    if plain(model)!=lexical:
        fail("NOTE_MARK_EVIDENCE_MISMATCH")
    validate(model,kind)
    return model

def decode(data,fmt,kind):
    if fmt not in pub.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    parts,values,projected=project(data,fmt,kind)
    model=combine(multi.decode(projected,fmt,kind),values,kind)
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
    # Read declared ranges from original native elements and reconcile the
    # lexical projection with independent observers of the original bytes.
    parts,values,projected=project(data,fmt,kind)
    lexical=multi.observe(projected,fmt,kind)
    model=combine(lexical,values,kind)
    if fmt=="epub":
        try:
            original=pub.epub.observe(data)
            projected_report=pub.epub.observe(projected)
        except pub.epub.body.ReviewError as exc:
            fail(str(exc))
        # Formatting is not part of this lexical observer's block/link data.
        def inventory(report):
            return [(d["id"],d["blocks"],d["links"]) for d in report["documents"]]
        if inventory(original)!=inventory(projected_report):
            fail("NOTE_MARK_EVIDENCE_MISMATCH")
    elif kind=="footnote":
        try:
            original=multi.foot.observe(data,fmt)
        except multi.foot.body.ReviewError as exc:
            fail(str(exc))
        expected=dict(records=lexical["records"],notes=[dict(id=n["id"],kind=kind,owner=n["owner"],offset=n["offset"],text="".join(n["paragraphs"])) for n in lexical["notes"]])
        if original!=expected:
            fail("NOTE_MARK_EVIDENCE_MISMATCH")
    else:
        try:
            original=multi.end.end.observe(data)
            projected_report=multi.end.end.observe(projected)
        except multi.end.end.body.ReviewError as exc:
            fail(str(exc))
        for key in ("stories","sources","ranges","reciprocalLinks","frames"):
            if original[key]!=projected_report[key]:
                fail("NOTE_MARK_EVIDENCE_MISMATCH")
    return model

def compare(a,b):
    result=multi.compare(plain(a),plain(b))
    def mark_ranges(model):
        out=[]
        for n in model["notes"]:
            for index,p in enumerate(n["paragraphs"]):
                offset=0
                for r in p:
                    end=offset+len(r["text"])
                    if r["marks"]:
                        out.append((n["id"],n["kind"],index,offset,end,r["marks"]))
                    offset=end
        return out
    result["checks"].insert(5,dict(id="note-inline-mark-ranges",outcome="pass" if mark_ranges(a)==mark_ranges(b) else "fail"))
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
                diagnostics=["SYNTHETIC_DIRECT_MARK_FIXTURE_ONLY","POSITIONAL_NOTE_IDS_ONLY",
                             "MIXED_NOTE_MAPPING_UNVERIFIED","FONT_STYLE_RESOLUTION_AND_RENDERING_UNVERIFIED",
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
