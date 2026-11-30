"""Synthetic EPUB/IDML footnote fixtures, not a native endnote writer."""
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("pub",Path(__file__).with_name("run-exchange-publication-roundtrip.py"))
pub=importlib.util.module_from_spec(spec)
spec.loader.exec_module(pub)
body,H,E,I=pub.body,pub.H,pub.E,pub.I
PROFILE="urn:omi:profile:reference-publication-footnote-roundtrip:0.1.0"

def fail(code="UNSUPPORTED_FOOTNOTE_FIXTURE"):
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
        if note["kind"]!="footnote":
            fail("ENDNOTE_MAPPING_UNVERIFIED")
        owner=note["owner"]
        if owner not in owners or type(note["offset"]) is not int or not 0<=note["offset"]<=len(owners[owner]):
            fail("INVALID_NOTE_ANCHOR")
        counts[owner]=counts.get(owner,0)+1
        if note["id"]!=owner+"-f"+str(counts[owner]):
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
            for n in (n for n in notes if n["owner"]==row["id"]):
                chunk=row["text"][cursor:n["offset"]]
                if previous is None:
                    p.text=chunk
                else:
                    previous.tail=chunk
                previous=ET.SubElement(p,H+"a",{E+"type":"noteref","href":"#"+n["id"]})
                previous.text=str(notes.index(n)+1)
                cursor=n["offset"]
            if previous is not None:
                previous.tail=row["text"][cursor:]
        for n in notes:
            aside=ET.SubElement(main,H+"aside",{"id":n["id"],E+"type":"footnote"})
            ET.SubElement(aside,H+"p").text=n["text"]
        result["EPUB/text.xhtml"]=pub.xml_bytes(root)
    elif fmt=="idml":
        for row in rows:
            path="Stories/Story_"+row["id"]+".xml"
            root=ET.fromstring(result[path])
            ch=root.find("Story/ParagraphStyleRange/CharacterStyleRange")
            ch.remove(ch[0])
            cursor=0
            for n in (n for n in notes if n["owner"]==row["id"]):
                if n["offset"]>cursor:
                    ET.SubElement(ch,"Content").text=row["text"][cursor:n["offset"]]
                foot=ET.SubElement(ch,"Footnote")
                nested=ET.SubElement(ET.SubElement(foot,"ParagraphStyleRange"),"CharacterStyleRange")
                ET.SubElement(nested,"Content").text=n["text"]
                cursor=n["offset"]
            if cursor<len(row["text"]):
                ET.SubElement(ch,"Content").text=row["text"][cursor:]
            result[path]=pub.xml_bytes(root)
    else:
        fail("UNSUPPORTED_ROUTE")
    return list(result.items())

def reject_endnotes(root,fmt):
    if fmt=="idml" and any(n.tag in ("Endnote","EndnoteRange","EndnoteTextFrame","EndnoteOption") or n.get("IsEndnoteStory")=="true" for n in root.iter()):
        fail("ENDNOTE_MAPPING_UNVERIFIED")
    if fmt=="epub" and any(set(n.get(E+"type","").split()) & {"endnote","endnotes","rearnote","rearnotes"} for n in root.iter()):
        fail("ENDNOTE_MAPPING_UNVERIFIED")

def decode(data,fmt):
    if fmt not in pub.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    parts=pub.read_members(data)
    rows,notes=[],[]
    if fmt=="epub":
        if set(parts)!=set(pub.EPUB_PARTS):
            fail("UNSUPPORTED_PACKAGE_PART")
        root=pub.strict_xml(parts["EPUB/text.xhtml"])
        reject_endnotes(root,fmt)
        main=root.find(H+"body")
        if main is None:
            fail()
        definitions={}
        for n in main.findall(H+"aside"):
            ident=n.get("id")
            p=n.find(H+"p")
            if ident in definitions or n.get(E+"type")!="footnote" or p is None:
                fail()
            definitions[ident]=p.text or ""
        for p in main.findall(H+"p"):
            owner=p.get("id")
            chunks=[p.text or ""]
            offset=len(chunks[0])
            for a in p:
                target=a.get("href","")[1:]
                if a.tag!=H+"a" or a.get(E+"type")!="noteref" or target not in definitions:
                    fail("UNRESOLVED_NOTE")
                notes.append(dict(id=target,owner=owner,offset=offset,kind="footnote",text=definitions[target]))
                chunks.append(a.tail or "")
                offset+=len(chunks[-1])
            rows.append(dict(id=owner,text="".join(chunks)))
    else:
        if "designmap.xml" not in parts:
            fail("MISSING_PACKAGE_PART")
        design=pub.strict_xml(parts["designmap.xml"])
        reject_endnotes(design,fmt)
        for path,raw in parts.items():
            if path!="mimetype":
                reject_endnotes(pub.strict_xml(raw),fmt)
        for declaration in design.findall(I+"Story"):
            path=declaration.get("src")
            if path not in parts:
                fail("UNSUPPORTED_STORY_PART")
            root=pub.strict_xml(parts[path])
            story=root.find("Story")
            if story is None:
                fail()
            owner=story.get("Self")
            ch=story.find("ParagraphStyleRange/CharacterStyleRange")
            if ch is None:
                fail()
            chunks=[]
            offset=count=0
            for node in ch:
                if node.tag=="Content":
                    chunks.append(node.text or "")
                    offset+=len(chunks[-1])
                elif node.tag=="Footnote":
                    content=node.find("ParagraphStyleRange/CharacterStyleRange/Content")
                    if content is None:
                        fail()
                    count+=1
                    notes.append(dict(id=owner+"-f"+str(count),owner=owner,offset=offset,kind="footnote",text=content.text or ""))
                else:
                    fail()
            rows.append(dict(id=owner,text="".join(chunks)))
    model=check(dict(records=rows,notes=notes))
    expected=dict(members(model,fmt))
    if set(expected)!=set(parts):
        fail("UNSUPPORTED_PACKAGE_PART")
    for path,raw in parts.items():
        if path=="mimetype":
            if raw!=expected[path]:
                fail("INVALID_PACKAGE_TYPE")
        elif not pub.same(pub.strict_xml(raw),ET.fromstring(expected[path])):
            fail()
    return model

def observe(data,fmt):
    # Independent existing observers provide body text and links/story order.
    # A separate native walk observes footnote contents and code-point anchors.
    try:
        if fmt=="epub":
            report=pub.epub.observe(data)
            doc=next(d for d in report["documents"] if d["id"]=="text")
            root=pub.body.xml(pub.body.package(data,["EPUB/text.xhtml"])["EPUB/text.xhtml"])
            main=root.find(H+"body")
            reject_endnotes(root,fmt)
            definitions={n.get("id"):"".join(n.itertext()) for n in main.findall(H+"aside")}
            rows,notes=[],[]
            for p in main.findall(H+"p"):
                owner=p.get("id")
                observed=next(b for b in doc["blocks"] if b["id"]==owner)
                plain=p.text or ""
                visible=plain
                for a in p:
                    ident=a.get("href","")[1:]
                    if ident not in definitions:
                        fail("UNRESOLVED_NOTE")
                    notes.append(dict(id=ident,owner=owner,offset=len(plain),kind="footnote",text=definitions[ident]))
                    tail=a.tail or ""
                    visible+="".join(a.itertext())+tail
                    plain+=tail
                if visible!=observed["text"]:
                    fail("OBSERVATION_MISMATCH")
                rows.append(dict(id=owner,text=plain))
            links=[l["fragment"] for l in doc["links"] if l["role"]=="noteref" and l["path"]=="EPUB/text.xhtml"]
            if links!=[n["id"] for n in notes] or set(definitions)!={n["id"] for n in notes}:
                fail("OBSERVATION_MISMATCH")
        elif fmt=="idml":
            report=pub.idml.observe(data)
            rows,notes=[],[]
            for story in report["stories"]:
                owner=story["id"]
                root=pub.body.xml(pub.body.package(data,[story["path"]])[story["path"]])
                reject_endnotes(root,fmt)
                count=0
                offset=0
                for ch in root.findall("Story/ParagraphStyleRange/CharacterStyleRange"):
                    for node in ch:
                        if node.tag=="Content":
                            offset+=len(node.text or "")
                        elif node.tag=="Footnote":
                            count+=1
                            value="".join(t.text or "" for t in node.iter("Content"))
                            notes.append(dict(id=owner+"-f"+str(count),owner=owner,offset=offset,kind="footnote",text=value))
                value="".join(c["text"] for p in story["paragraphs"] for c in p["ranges"])
                rows.append(dict(id=owner,text=value))
        else:
            fail("UNSUPPORTED_ROUTE")
    except (pub.epub.body.ReviewError,pub.idml.body.ReviewError) as error:
        fail(str(error))
    return check(dict(records=rows,notes=notes))

def compare(a,b):
    fields=(("record-order","records",("id",)),("text","records",("id","text")),
            ("note-text","notes",("id","kind","text")),("note-anchor-order","notes",("id","owner","offset")))
    checks=[dict(id=name,outcome="pass" if [tuple(r[k] for k in keys) for r in a[group]]==[tuple(r[k] for k in keys) for r in b[group]] else "fail") for name,group,keys in fields]
    checks.extend(dict(id=k,outcome="indeterminate") for k in ("language","layout","native-note-numbering","endnotes"))
    failed=any(c["outcome"]=="fail" for c in checks)
    return dict(outcome="fail" if failed else "indeterminate",fixtureOutcome="fail" if failed else "pass",checks=checks)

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
                diagnostics=["SYNTHETIC_FOOTNOTE_FIXTURE_ONLY","POSITIONAL_NOTE_IDS_ONLY","ENDNOTE_MAPPING_UNVERIFIED",
                             "NATIVE_NOTE_NUMBERING_NOT_VERIFIED","NATIVE_STANDARD_VALIDATION_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED"])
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
