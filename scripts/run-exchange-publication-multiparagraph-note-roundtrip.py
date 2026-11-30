"""Synthetic multi-paragraph publication notes; separate footnote/endnote profiles."""
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("endnotes",Path(__file__).with_name("run-exchange-publication-endnote-roundtrip.py"))
end=importlib.util.module_from_spec(spec)
spec.loader.exec_module(end)
pub,foot=end.pub,end.foot
body,H,E,I=pub.body,pub.H,pub.E,pub.I
PROFILE="urn:omi:profile:reference-publication-multiparagraph-note-roundtrip:0.1.0"
PLACEHOLDER="OMI note placeholder"
MAX_PARAGRAPHS=16
MAX_TOTAL_PARAGRAPHS=256

def fail(code="UNSUPPORTED_MULTIPARAGRAPH_NOTE"):
    raise body.ReviewError(code)

def adapter(kind):
    if kind=="footnote":
        return foot
    if kind=="endnote":
        return end
    fail("UNSUPPORTED_NOTE_KIND")

def validate(model,kind):
    if not isinstance(model,dict) or set(model)!={"records","notes"} or not isinstance(model["notes"],list):
        fail()
    rows=pub.check_rows(model["records"])
    notes=[]
    count=total=0
    for n in model["notes"]:
        if not isinstance(n,dict) or set(n)!={"id","kind","owner","offset","paragraphs"} or n["kind"]!=kind:
            fail("MIXED_NOTE_MAPPING_UNVERIFIED")
        paras=n["paragraphs"]
        if not isinstance(paras,list) or not 1<=len(paras)<=MAX_PARAGRAPHS:
            fail("NOTE_PARAGRAPH_LIMIT")
        count+=len(paras)
        if count>MAX_TOTAL_PARAGRAPHS:
            fail("NOTE_PARAGRAPH_LIMIT")
        for value in paras:
            if not isinstance(value,str) or "\n" in value or "\t" in value:
                fail("UNSUPPORTED_NOTE_PARAGRAPH_TEXT")
            if value:
                pub.check_rows([dict(id=n["owner"],text=value)])
            total+=len(value)
        if not any(paras):
            fail("EMPTY_NOTE_UNSUPPORTED")
        if sum(map(len,paras))+len(paras)-1>body.MAX_TEXT or total>pub.ref.MAX_TOTAL:
            fail("RESOURCE_LIMIT")
        notes.append(dict(id=n["id"],owner=n["owner"],offset=n["offset"],kind=kind,text=PLACEHOLDER))
    plain=dict(records=rows,notes=notes)
    try:
        adapter(kind).check(plain)
    except foot.body.ReviewError as exc:
        fail(str(exc))
    return plain

def parse(raw,kind):
    return end.parse(raw) if kind=="endnote" else pub.strict_xml(raw)

def containers(parts,fmt,kind):
    """Yield note containers by restricted native identity, retaining roots."""
    if fmt=="epub":
        path="EPUB/text.xhtml"
        if path not in parts:
            fail("MISSING_PACKAGE_PART")
        root=parse(parts[path],kind)
        main=root.find(H+"body")
        if main is None:
            fail()
        if kind=="footnote":
            nodes=main.findall(H+"aside")
        else:
            nodes=main.findall(H+"section/"+H+"ol/"+H+"li")
        for n in nodes:
            yield path,root,n.get("id"),n
    elif fmt=="idml" and kind=="endnote":
        if end.END_PATH not in parts:
            fail("MISSING_ENDNOTE_STORY")
        root=parse(parts[end.END_PATH],kind)
        for n in root.findall("Story/ParagraphStyleRange/EndnoteRange"):
            yield end.END_PATH,root,n.get("SourceEndnote"),n
    elif fmt=="idml":
        if "designmap.xml" not in parts:
            fail("MISSING_PACKAGE_PART")
        design=parse(parts["designmap.xml"],kind)
        for decl in design.findall(I+"Story"):
            path=decl.get("src")
            if path not in parts:
                fail("UNSUPPORTED_STORY_PART")
            root=parse(parts[path],kind)
            story=root.find("Story")
            if story is None:
                fail()
            owner=story.get("Self")
            for i,n in enumerate(story.findall("ParagraphStyleRange/CharacterStyleRange/Footnote"),1):
                yield path,root,owner+"-f"+str(i),n
    else:
        fail("UNSUPPORTED_ROUTE")

def replace(node,fmt,kind,values,projected=False):
    for child in list(node):
        node.remove(child)
    node.text=None
    if fmt=="epub":
        if projected and kind=="endnote":
            node.text=values[0]
        else:
            for value in values:
                ET.SubElement(node,H+"p").text=value
    elif kind=="footnote":
        for value in values:
            p=ET.SubElement(node,"ParagraphStyleRange")
            ET.SubElement(ET.SubElement(p,"CharacterStyleRange"),"Content").text=value
    else:
        # Keep a single reciprocal EndnoteRange. In this synthetic profile,
        # explicit Br events separate its successive character ranges.
        for i,value in enumerate(values):
            ch=ET.SubElement(node,"CharacterStyleRange")
            c=ET.SubElement(ch,"Content")
            if i==0:
                marker=ET.ProcessingInstruction("ACE","4")
                c.append(marker)
                marker.tail=value
            else:
                c.text=value
            if i<len(values)-1:
                ET.SubElement(ch,"Br")

def extract(node,fmt,kind):
    if node.text:
        fail()
    values=[]
    if fmt=="epub":
        for p in node:
            if p.tag!=H+"p" or len(p) or p.attrib or p.tail:
                fail()
            values.append(p.text or "")
    elif kind=="footnote":
        for p in node:
            c=p.find("CharacterStyleRange/Content")
            if c is None:
                fail()
            values.append(c.text or "")
    else:
        for i,ch in enumerate(node):
            c=ch.find("Content")
            if c is None:
                fail()
            if i==0:
                if len(c)!=1 or c[0].tag!=ET.ProcessingInstruction or c[0].text!="ACE 4" or c.text:
                    fail("UNSUPPORTED_ENDNOTE_MARKER")
                values.append(c[0].tail or "")
            else:
                values.append(c.text or "")
    if not 1<=len(values)<=MAX_PARAGRAPHS:
        fail("NOTE_PARAGRAPH_LIMIT")
    expected=ET.Element(node.tag,node.attrib)
    replace(expected,fmt,kind,values)
    if not pub.same(node,expected):
        fail()
    return values

def members(model,fmt,kind):
    plain=validate(model,kind)
    try:
        result=dict(adapter(kind).members(plain,fmt))
    except foot.body.ReviewError as exc:
        fail(str(exc))
    values={n["id"]:n["paragraphs"] for n in model["notes"]}
    roots={}
    for path,root,ident,node in containers(result,fmt,kind):
        replace(node,fmt,kind,values[ident])
        roots[path]=root
    for path,root in roots.items():
        result[path]=pub.xml_bytes(root)
    return list(result.items())

def project(data,fmt,kind):
    parts=pub.read_members(data)
    values={}
    roots={}
    for path,root,ident,node in containers(parts,fmt,kind):
        if not ident or ident in values:
            fail("DUPLICATE_NOTE_ID")
        values[ident]=extract(node,fmt,kind)
        replace(node,fmt,kind,[PLACEHOLDER],projected=True)
        roots[path]=root
    projected=dict(parts)
    for path,root in roots.items():
        projected[path]=pub.xml_bytes(root)
    return parts,values,pub.office.archive(list(projected.items()))

def decode(data,fmt,kind):
    if fmt not in pub.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    parts,values,projected=project(data,fmt,kind)
    try:
        plain=adapter(kind).decode(projected,fmt)
    except foot.body.ReviewError as exc:
        fail(str(exc))
    if set(values)!={n["id"] for n in plain["notes"]}:
        fail("NOTE_INVENTORY_MISMATCH")
    model=dict(records=plain["records"],notes=[dict(id=n["id"],owner=n["owner"],offset=n["offset"],kind=kind,paragraphs=values[n["id"]]) for n in plain["notes"]])
    validate(model,kind)
    expected=dict(members(model,fmt,kind))
    if set(expected)!=set(parts):
        fail("UNSUPPORTED_PACKAGE_PART")
    for path,raw in parts.items():
        if path=="mimetype":
            if raw!=expected[path]:
                fail("INVALID_PACKAGE_TYPE")
        elif not pub.same(parse(raw,kind),parse(expected[path],kind)):
            fail()
    return model

def observe(data,fmt,kind):
    # The placeholder projection is used only to reuse the existing anchor
    # walk. Check the original artifact independently below.
    parts,values,projected=project(data,fmt,kind)
    try:
        plain=adapter(kind).observe(projected,fmt)
    except foot.body.ReviewError as exc:
        fail(str(exc))
    if set(values)!={n["id"] for n in plain["notes"]}:
        fail("NOTE_INVENTORY_MISMATCH")
    if fmt=="epub":
        try:
            report=pub.epub.observe(data)
        except pub.epub.body.ReviewError as exc:
            fail(str(exc))
        doc=next(d for d in report["documents"] if d["id"]=="text")
        links=[l["fragment"] for l in doc["links"] if l["role"]=="noteref" and l["path"]=="EPUB/text.xhtml"]
        if links!=[n["id"] for n in plain["notes"]] or "UNRESOLVED_XHTML_FRAGMENT" in report["diagnostics"]:
            fail("NOTE_RELATIONSHIP_MISMATCH")
        root=parse(parts["EPUB/text.xhtml"],kind)
        blocks={b["id"]:b for b in doc["blocks"] if b["id"]}
        for row in plain["records"]:
            p=root.find(H+"body/"+H+"p[@id='"+row["id"]+"']")
            if p is None or blocks.get(row["id"],{}).get("text")!="".join(p.itertext()):
                fail("NOTE_TEXT_EVIDENCE_MISMATCH")
        if kind=="endnote":
            for ident,paras in values.items():
                if blocks.get(ident,{}).get("text")!="".join(paras):
                    fail("NOTE_TEXT_EVIDENCE_MISMATCH")
        # EPUB observer emits all p blocks in native order, including empty p.
        paragraphs=[b["text"] for b in doc["blocks"] if b["tag"]=="p" and not b["id"]]
        if paragraphs!=[p for n in plain["notes"] for p in values[n["id"]]]:
            fail("NOTE_PARAGRAPH_EVIDENCE_MISMATCH")
    elif kind=="footnote":
        try:
            report=foot.observe(data,fmt)
        except foot.body.ReviewError as exc:
            fail(str(exc))
        if report["records"]!=plain["records"] or report["notes"]!=[dict(id=n["id"],owner=n["owner"],offset=n["offset"],kind=kind,text="".join(values[n["id"]])) for n in plain["notes"]]:
            fail("NOTE_TEXT_EVIDENCE_MISMATCH")
    else:
        try:
            report=end.end.observe(data)
        except end.end.body.ReviewError as exc:
            fail(str(exc))
        expected=[dict(sourceId=n["id"],rangeId="r-"+n["id"],sourceStoryId=n["owner"],targetStoryId=end.END_STORY) for n in plain["notes"]]
        if report["reciprocalLinks"]!=expected or len(report["sources"])!=len(expected) or len(report["ranges"])!=len(expected):
            fail("ENDNOTE_RELATIONSHIP_MISMATCH")
        if report["frames"]!=[dict(id="fixture-endnote-frame",spreadId="fixture-spread",storyId=end.END_STORY,previous=None,next=None)]:
            fail("ENDNOTE_FRAME_MISMATCH")
        for row,n in zip(report["ranges"],plain["notes"]):
            text="\n".join(values[n["id"]])
            if row["sourceEndnoteId"]!=n["id"] or row["textDigest"]!=pub.ref.digest(text.encode()) or not row["lexicalComplete"] or row["aceMarkers"]!=["4"]:
                fail("ENDNOTE_TEXT_EVIDENCE_MISMATCH")
    model=dict(records=plain["records"],notes=[dict(id=n["id"],owner=n["owner"],offset=n["offset"],kind=kind,paragraphs=values[n["id"]]) for n in plain["notes"]])
    validate(model,kind)
    return model

def compare(a,b):
    def flat(model):
        return dict(records=model["records"],notes=[dict(id=n["id"],owner=n["owner"],offset=n["offset"],kind=n["kind"],text="\n".join(n["paragraphs"])) for n in model["notes"]])
    result=foot.compare(flat(a),flat(b))
    result["checks"][-1]["id"]="complete-note-semantics"
    def groups(model):
        return [(n["id"],n["kind"],n["paragraphs"]) for n in model["notes"]]
    result["checks"].insert(4,dict(id="note-paragraph-boundaries",outcome="pass" if groups(a)==groups(b) else "fail"))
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
                noteParagraphCount=sum(len(n["paragraphs"]) for n in model["notes"]),
                forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(intermediate),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
                diagnostics=["SYNTHETIC_MULTIPARAGRAPH_NOTE_FIXTURE_ONLY","POSITIONAL_NOTE_IDS_ONLY",
                             "MIXED_NOTE_MAPPING_UNVERIFIED","NATIVE_NUMBERING_AND_LAYOUT_UNVERIFIED",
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
