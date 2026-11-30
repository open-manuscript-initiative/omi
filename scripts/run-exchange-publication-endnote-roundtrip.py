"""Synthetic EPUB/IDML endnote round trips, not a native application writer."""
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

pub=load("run-exchange-publication-roundtrip")
end=load("observe-exchange-idml-endnotes")
foot=load("run-exchange-publication-footnote-roundtrip")
body,H,E,I=pub.body,pub.H,pub.E,pub.I
PROFILE="urn:omi:profile:reference-publication-endnote-roundtrip:0.1.0"
END_STORY="fixture-endnotes"
END_PATH="Stories/Story_"+END_STORY+".xml"

def fail(code="UNSUPPORTED_ENDNOTE_FIXTURE"):
    raise body.ReviewError(code)

def check(model):
    if not isinstance(model,dict) or set(model)!={"records","notes"}:
        fail()
    rows=pub.check_rows(model["records"])
    notes=model["notes"]
    if not isinstance(notes,list) or not 1<=len(notes)<=128:
        fail("NOTE_LIMIT")
    owners={r["id"]:r["text"] for r in rows}
    order={r["id"]:i for i,r in enumerate(rows)}
    counts={}
    last=(-1,-1)
    total=0
    for note in notes:
        if not isinstance(note,dict) or set(note)!={"owner","offset","id","text","kind"}:
            fail()
        if note["kind"]!="endnote":
            fail("MIXED_NOTE_MAPPING_UNVERIFIED")
        owner=note["owner"]
        if owner not in owners or type(note["offset"]) is not int or not 0<=note["offset"]<=len(owners[owner]):
            fail("INVALID_NOTE_ANCHOR")
        counts[owner]=counts.get(owner,0)+1
        if note["id"]!=owner+"-e"+str(counts[owner]):
            fail("UNSUPPORTED_NOTE_ID")
        pos=(order[owner],note["offset"])
        if pos<last:
            fail("NOTE_ORDER_INVALID")
        last=pos
        pub.check_rows([dict(id=owner,text=note["text"])])
        total+=len(note["text"])
        if total>pub.ref.MAX_TOTAL:
            fail("RESOURCE_LIMIT")
    return model

def members(model,fmt):
    check(model)
    rows,notes=model["records"],model["notes"]
    result=dict(pub.members(rows,fmt))
    if fmt=="epub":
        root=ET.fromstring(result["EPUB/text.xhtml"])
        main=root.find(H+"body")
        for p,row in zip(list(main),rows):
            cursor=0
            previous=None
            for number,n in enumerate(notes,1):
                if n["owner"]!=row["id"]:
                    continue
                chunk=row["text"][cursor:n["offset"]]
                if previous is None:
                    p.text=chunk
                else:
                    previous.tail=chunk
                previous=ET.SubElement(p,H+"a",{E+"type":"noteref","href":"#"+n["id"]})
                previous.text=str(number)
                cursor=n["offset"]
            if previous is not None:
                previous.tail=row["text"][cursor:]
        section=ET.SubElement(main,H+"section",{E+"type":"endnotes","role":"doc-endnotes"})
        ET.SubElement(section,H+"h2").text="Endnotes"
        ol=ET.SubElement(section,H+"ol")
        for n in notes:
            ET.SubElement(ol,H+"li",{"id":n["id"]}).text=n["text"]
        result["EPUB/text.xhtml"]=pub.xml_bytes(root)
    elif fmt=="idml":
        design=ET.fromstring(result["designmap.xml"])
        design.set("StoryList",design.get("StoryList")+" "+END_STORY)
        ET.SubElement(design,I+"Story",{"src":END_PATH})
        result["designmap.xml"]=pub.xml_bytes(design)
        spread=ET.fromstring(result["Spreads/Spread_fixture.xml"])
        ET.SubElement(spread.find("Spread"),"EndnoteTextFrame",{"Self":"fixture-endnote-frame","ParentStory":END_STORY,"PreviousTextFrame":"n","NextTextFrame":"n"})
        result["Spreads/Spread_fixture.xml"]=pub.xml_bytes(spread)
        target=ET.Element(I+"Story",{"DOMVersion":"20.0"})
        story=ET.SubElement(target,"Story",{"Self":END_STORY,"IsEndnoteStory":"true"})
        for n in notes:
            p=ET.SubElement(story,"ParagraphStyleRange")
            span=ET.SubElement(p,"EndnoteRange",{"Self":"r-"+n["id"],"SourceEndnote":n["id"]})
            content=ET.SubElement(ET.SubElement(span,"CharacterStyleRange"),"Content")
            # Synthetic ACE event retained by the separate native observer.
            marker=ET.ProcessingInstruction("ACE","4")
            content.append(marker)
            marker.tail=n["text"]
            ET.SubElement(ET.SubElement(p,"CharacterStyleRange"),"Br")
        result[END_PATH]=pub.xml_bytes(target)
        for row in rows:
            path="Stories/Story_"+row["id"]+".xml"
            root=ET.fromstring(result[path])
            ch=root.find("Story/ParagraphStyleRange/CharacterStyleRange")
            ch.remove(ch[0])
            cursor=0
            for n in (n for n in notes if n["owner"]==row["id"]):
                if n["offset"]>cursor:
                    ET.SubElement(ch,"Content").text=row["text"][cursor:n["offset"]]
                ET.SubElement(ch,"Endnote",{"Self":n["id"],"EndnoteTextRange":"r-"+n["id"]})
                cursor=n["offset"]
            if cursor<len(row["text"]):
                ET.SubElement(ch,"Content").text=row["text"][cursor:]
            result[path]=pub.xml_bytes(root)
    else:
        fail("UNSUPPORTED_ROUTE")
    return list(result.items())

def parse(raw):
    try:
        return end.parse(raw)
    except end.body.ReviewError as exc:
        fail(str(exc))

def scan(data,fmt):
    # Native lexical walk; relationship verification is separately performed
    # using the EPUB observer or IDML endnote observer below.
    parts=pub.read_members(data)
    rows,notes=[],[]
    if fmt=="epub":
        if set(parts)!=set(pub.EPUB_PARTS):
            fail("UNSUPPORTED_PACKAGE_PART")
        root=pub.strict_xml(parts["EPUB/text.xhtml"])
        main=root.find(H+"body")
        if main is None:
            fail()
        definitions={}
        for li in main.findall(H+"section/"+H+"ol/"+H+"li"):
            ident=li.get("id")
            if not ident or ident in definitions:
                fail("DUPLICATE_NOTE_ID")
            definitions[ident]=li.text or ""
        for p in main.findall(H+"p"):
            owner=p.get("id")
            plain=p.text or ""
            for a in p:
                target=a.get("href","")[1:]
                if a.tag!=H+"a" or a.get(E+"type")!="noteref" or target not in definitions:
                    fail("UNRESOLVED_NOTE")
                notes.append(dict(id=target,owner=owner,offset=len(plain),kind="endnote",text=definitions[target]))
                plain+=a.tail or ""
            rows.append(dict(id=owner,text=plain))
    elif fmt=="idml":
        if END_PATH not in parts or "designmap.xml" not in parts:
            fail("MISSING_ENDNOTE_STORY")
        target=parse(parts[END_PATH])
        definitions={}
        for span in target.findall("Story/ParagraphStyleRange/EndnoteRange"):
            ident=span.get("SourceEndnote")
            content=span.find("CharacterStyleRange/Content")
            if not ident or ident in definitions or content is None:
                fail("INVALID_ENDNOTE_RANGE")
            definitions[ident]=(span.get("Self"),"".join([content.text or "",*(c.tail or "" for c in content)]))
        design=parse(parts["designmap.xml"])
        for declaration in design.findall(I+"Story"):
            path=declaration.get("src")
            if path==END_PATH:
                continue
            if path not in parts:
                fail("UNSUPPORTED_STORY_PART")
            story=parse(parts[path]).find("Story")
            if story is None:
                fail()
            owner=story.get("Self")
            ch=story.find("ParagraphStyleRange/CharacterStyleRange")
            if ch is None:
                fail()
            plain=""
            for n in ch:
                if n.tag=="Content":
                    plain+=n.text or ""
                elif n.tag=="Endnote":
                    ident=n.get("Self")
                    if ident not in definitions or definitions[ident][0]!=n.get("EndnoteTextRange"):
                        fail("UNRESOLVED_NOTE")
                    notes.append(dict(id=ident,owner=owner,offset=len(plain),kind="endnote",text=definitions[ident][1]))
                else:
                    fail()
            rows.append(dict(id=owner,text=plain))
    else:
        fail("UNSUPPORTED_ROUTE")
    return check(dict(records=rows,notes=notes)),parts

def decode(data,fmt):
    model,parts=scan(data,fmt)
    expected=dict(members(model,fmt))
    if set(expected)!=set(parts):
        fail("UNSUPPORTED_PACKAGE_PART")
    for path,raw in parts.items():
        if path=="mimetype":
            if raw!=expected[path]:
                fail("INVALID_PACKAGE_TYPE")
        elif not pub.same(parse(raw),parse(expected[path])):
            fail()
    return model

def observe(data,fmt):
    model,parts=scan(data,fmt)
    notes=model["notes"]
    if fmt=="idml":
        try:
            report=end.observe(data)
        except end.body.ReviewError as exc:
            fail(str(exc))
        # A partial observer may report additional uncertainty; require the
        # exact intended relationships, frame and text digests in this fixture.
        expected=[dict(sourceId=n["id"],rangeId="r-"+n["id"],sourceStoryId=n["owner"],targetStoryId=END_STORY) for n in notes]
        if report["reciprocalLinks"]!=expected or len(report["sources"])!=len(notes) or len(report["ranges"])!=len(notes):
            fail("ENDNOTE_RELATIONSHIP_MISMATCH")
        frames=[f for f in report["frames"] if f["storyId"]==END_STORY]
        if frames!=[dict(id="fixture-endnote-frame",spreadId="fixture-spread",storyId=END_STORY,previous=None,next=None)]:
            fail("ENDNOTE_FRAME_MISMATCH")
        for row,n in zip(report["ranges"],notes):
            if row["sourceEndnoteId"]!=n["id"] or row["textDigest"]!=pub.ref.digest(n["text"].encode()) or not row["lexicalComplete"] or row["aceMarkers"]!=["4"]:
                fail("ENDNOTE_TEXT_EVIDENCE_MISMATCH")
    else:
        try:
            report=pub.epub.observe(data)
        except pub.epub.body.ReviewError as exc:
            fail(str(exc))
        doc=next(d for d in report["documents"] if d["id"]=="text")
        links=[l["fragment"] for l in doc["links"] if l["role"]=="noteref" and l["path"]=="EPUB/text.xhtml"]
        if links!=[n["id"] for n in notes] or "UNRESOLVED_XHTML_FRAGMENT" in report["diagnostics"]:
            fail("ENDNOTE_RELATIONSHIP_MISMATCH")
        blocks={b["id"]:b for b in doc["blocks"] if b["id"]}
        for n in notes:
            if blocks.get(n["id"],{}).get("text")!=n["text"]:
                fail("ENDNOTE_TEXT_EVIDENCE_MISMATCH")
        for row in model["records"]:
            p=ET.fromstring(parts["EPUB/text.xhtml"]).find(H+"body/"+H+"p[@id='"+row["id"]+"']")
            if blocks.get(row["id"],{}).get("text")!="".join(p.itertext()):
                fail("ENDNOTE_TEXT_EVIDENCE_MISMATCH")
    return model

def compare(a,b):
    result=foot.compare(a,b)
    # The footnote-only comparison names its fourth unknown 'endnotes'.
    # Here only selected endnote relationships are checked, not native
    # placement, formatting, numbering or complete semantics.
    result["checks"][-1]["id"]="complete-endnote-semantics"
    return result

def run(source,sf,tf):
    if sf not in pub.FORMATS or tf not in pub.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    model=decode(source,sf)
    intermediate=json.dumps(model,sort_keys=True,ensure_ascii=True,separators=(",",":")).encode()
    if len(intermediate)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    target=pub.office.archive(members(json.loads(intermediate),tf))
    returned=pub.office.archive(members(decode(target,tf),sf))
    decode(returned,sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["fixtureOutcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,noteCount=len(model["notes"]),
                forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(intermediate),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
                diagnostics=["SYNTHETIC_ENDNOTE_FIXTURE_ONLY","POSITIONAL_NOTE_IDS_ONLY","NATIVE_NUMBERING_AND_LAYOUT_UNVERIFIED",
                             "NATIVE_STANDARD_VALIDATION_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED"])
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
