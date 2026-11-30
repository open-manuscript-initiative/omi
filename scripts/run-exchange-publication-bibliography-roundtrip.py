"""Bounded EPUB/IDML bibliography hyperlinks; no layout or field refresh."""
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("pub",Path(__file__).with_name("run-exchange-publication-roundtrip.py"))
pub=importlib.util.module_from_spec(spec)
spec.loader.exec_module(pub)
body,H,E,I=pub.body,pub.H,pub.E,pub.I
PROFILE="urn:omi:profile:reference-publication-bibliography-roundtrip:0.1.0"
PREFIX="omi-biblio-"

def fail(code="UNSUPPORTED_PUBLICATION_BIBLIOGRAPHY"):
    raise body.ReviewError(code)

def validate(model):
    if not isinstance(model,dict) or set(model)!={"records","bibliography","citations"}:
        fail()
    rows,entries,calls=model["records"],model["bibliography"],model["citations"]
    if not isinstance(rows,list) or not isinstance(entries,list) or not rows or not entries or not isinstance(calls,list) or len(calls)>128:
        fail("RESOURCE_LIMIT")
    pub.check_rows(rows+entries)
    targets={r["id"] for r in entries}
    owners={r["id"]:(i,r["text"]) for i,r in enumerate(rows)}
    last=(-1,-1)
    total=sum(len(r["text"]) for r in rows+entries)
    for c in calls:
        if not isinstance(c,dict) or set(c)!={"owner","offset","target","label"} or not isinstance(c["owner"],str) or not isinstance(c["target"],str):
            fail()
        if c["owner"] not in owners or c["target"] not in targets:
            fail("UNRESOLVED_CITATION")
        i,text=owners[c["owner"]]
        offset,label=c["offset"],c["label"]
        if type(offset) is not int or not 0<=offset<=len(text) or (i,offset)<last:
            fail("INVALID_CITATION_ORDER")
        if not isinstance(label,str) or not 1<=len(label)<=256 or any(ord(x)<32 or 0xD800<=ord(x)<=0xDFFF or ord(x) in (0xFFFE,0xFFFF) for x in label):
            fail("INVALID_CITATION_LABEL")
        total+=len(label)
        last=(i,offset)
    if total>pub.ref.MAX_TOTAL:
        fail("RESOURCE_LIMIT")
    return model

def story_path(ident):
    return "Stories/Story_"+ident+".xml"

def range_node(root):
    ch=root.find("Story/ParagraphStyleRange/CharacterStyleRange")
    if ch is None:
        fail()
    return ch

def members(model,fmt):
    validate(model)
    rows,entries,calls=model["records"],model["bibliography"],model["citations"]
    if fmt=="epub":
        result=dict(pub.members(rows,fmt))
        root=ET.fromstring(result["EPUB/text.xhtml"])
        main=root.find(H+"body")
        for p,row in zip(list(main),rows):
            cursor=0
            previous=None
            for c in (c for c in calls if c["owner"]==row["id"]):
                chunk=row["text"][cursor:c["offset"]]
                if previous is None:
                    p.text=chunk
                else:
                    previous.tail=chunk
                previous=ET.SubElement(p,H+"a",{E+"type":"biblioref","role":"doc-biblioref","href":"#"+c["target"]})
                previous.text=c["label"]
                cursor=c["offset"]
            if previous is not None:
                previous.tail=row["text"][cursor:]
        section=ET.SubElement(main,H+"section",{E+"type":"bibliography","role":"doc-bibliography"})
        ET.SubElement(section,H+"h2").text="Bibliography"
        ol=ET.SubElement(section,H+"ol")
        for e in entries:
            ET.SubElement(ol,H+"li",{"id":e["id"],E+"type":"biblioentry","role":"doc-biblioentry"}).text=e["text"]
        result["EPUB/text.xhtml"]=pub.xml_bytes(root)
    elif fmt=="idml":
        result=dict(pub.members(rows+entries,fmt))
        design=ET.fromstring(result["designmap.xml"])
        for e in entries:
            path=story_path(e["id"])
            root=ET.fromstring(result[path])
            ch=range_node(root)
            ident=PREFIX+e["id"]
            ch.insert(0,ET.Element("HyperlinkTextDestination",{"Self":ident,"Name":ident}))
            result[path]=pub.xml_bytes(root)
        for row in rows:
            path=story_path(row["id"])
            root=ET.fromstring(result[path])
            ch=range_node(root)
            ch.remove(ch[0])
            cursor=0
            for number,c in enumerate(calls,1):
                if c["owner"]!=row["id"]:
                    continue
                if c["offset"]>cursor:
                    ET.SubElement(ch,"Content").text=row["text"][cursor:c["offset"]]
                source="omi-cite-source-"+str(number)
                node=ET.SubElement(ch,"HyperlinkTextSource",{"Self":source})
                ET.SubElement(node,"Content").text=c["label"]
                link=ET.SubElement(design,"Hyperlink",{"Self":"omi-cite-link-"+str(number),"Source":source})
                ET.SubElement(ET.SubElement(link,"Properties"),"Destination",{"type":"object"}).text=PREFIX+c["target"]
                cursor=c["offset"]
            if cursor<len(row["text"]):
                ET.SubElement(ch,"Content").text=row["text"][cursor:]
            result[path]=pub.xml_bytes(root)
        result["designmap.xml"]=pub.xml_bytes(design)
    else:
        fail("UNSUPPORTED_ROUTE")
    return list(result.items())

def scan(parts,fmt):
    rows,entries,calls=[],[],[]
    if fmt=="epub":
        if set(parts)!=set(pub.EPUB_PARTS):
            fail("UNSUPPORTED_PACKAGE_PART")
        root=pub.strict_xml(parts["EPUB/text.xhtml"])
        main=root.find(H+"body")
        if main is None:
            fail()
        for p in main.findall(H+"p"):
            owner=p.get("id")
            text=p.text or ""
            for a in p:
                target=a.get("href","")
                if a.tag!=H+"a" or a.get(E+"type")!="biblioref" or not target.startswith("#") or len(a):
                    fail()
                calls.append(dict(owner=owner,offset=len(text),target=target[1:],label=a.text or ""))
                text+=a.tail or ""
            rows.append(dict(id=owner,text=text))
        for n in main.findall(H+"section/"+H+"ol/"+H+"li"):
            entries.append(dict(id=n.get("id"),text=n.text or ""))
    elif fmt=="idml":
        if "designmap.xml" not in parts:
            fail("MISSING_PACKAGE_PART")
        design=pub.strict_xml(parts["designmap.xml"])
        links={}
        for link in design.findall("Hyperlink"):
            source=link.get("Source")
            dest=link.findtext("Properties/Destination") or ""
            if not source or source in links or not dest.startswith(PREFIX):
                fail("INVALID_HYPERLINK_RELATIONSHIP")
            links[source]=dest[len(PREFIX):]
        seen=set()
        found_bibliography=False
        for declaration in design.findall(I+"Story"):
            path=declaration.get("src")
            if path not in parts:
                fail("UNSUPPORTED_STORY_PART")
            root=pub.strict_xml(parts[path])
            story=root.find("Story")
            if story is None:
                fail()
            ident=story.get("Self")
            ch=range_node(root)
            if len(ch) and ch[0].tag=="HyperlinkTextDestination":
                found_bibliography=True
                if ch[0].get("Self")!=PREFIX+ident or len(ch)!=2 or ch[1].tag!="Content":
                    fail("INVALID_BIBLIOGRAPHY_DESTINATION")
                entries.append(dict(id=ident,text=ch[1].text or ""))
                continue
            if found_bibliography:
                fail("INVALID_STORY_ORDER")
            text=""
            for n in ch:
                if n.tag=="Content":
                    text+=n.text or ""
                elif n.tag=="HyperlinkTextSource":
                    source=n.get("Self")
                    label=n.find("Content")
                    if source not in links or source in seen or label is None:
                        fail("UNRESOLVED_CITATION")
                    seen.add(source)
                    calls.append(dict(owner=ident,offset=len(text),target=links[source],label=label.text or ""))
                else:
                    fail()
            rows.append(dict(id=ident,text=text))
        if seen!=set(links):
            fail("ORPHAN_HYPERLINK")
    else:
        fail("UNSUPPORTED_ROUTE")
    return validate(dict(records=rows,bibliography=entries,citations=calls))

def encode(model,fmt):
    return pub.office.archive(members(model,fmt))

def decode(data,fmt):
    parts=pub.read_members(data)
    model=scan(parts,fmt)
    expected=dict(members(model,fmt))
    if set(expected)!=set(parts):
        fail("UNSUPPORTED_PACKAGE_PART")
    for path,raw in parts.items():
        if path=="mimetype":
            if raw!=expected[path]:
                fail("INVALID_PACKAGE_TYPE")
        elif not pub.same(pub.strict_xml(raw),pub.strict_xml(expected[path])):
            fail()
    return model

def visible(row,calls):
    result=[]
    cursor=0
    for c in calls:
        if c["owner"]==row["id"]:
            result.extend((row["text"][cursor:c["offset"]],c["label"]))
            cursor=c["offset"]
    return "".join(result)+row["text"][cursor:]

def observe(data,fmt):
    parts=pub.read_members(data)
    model=scan(parts,fmt)
    if fmt=="epub":
        report=pub.epub.observe(data)
        doc=next(d for d in report["documents"] if d["id"]=="text")
        if "UNRESOLVED_XHTML_FRAGMENT" in report["diagnostics"]:
            fail("UNRESOLVED_CITATION")
        links=[(l["fragment"],l["text"]) for l in doc["links"] if l["role"]=="biblioref" and l["path"]=="EPUB/text.xhtml"]
        if links!=[(c["target"],c["label"]) for c in model["citations"]]:
            fail("BIBLIOGRAPHY_LINK_EVIDENCE_MISMATCH")
        blocks={b["id"]:b["text"] for b in doc["blocks"] if b["id"]}
        if any(blocks.get(r["id"])!=visible(r,model["citations"]) for r in model["records"]) or any(blocks.get(r["id"])!=r["text"] for r in model["bibliography"]):
            fail("BIBLIOGRAPHY_TEXT_EVIDENCE_MISMATCH")
    else:
        # Existing observer skips hyperlink wrappers. Reconcile its native
        # body and bibliography text with the explicit source/target scan.
        report=pub.idml.observe(data)
        expected=model["records"]+model["bibliography"]
        observed=[dict(id=s["id"],text="".join(c["text"] for p in s["paragraphs"] for c in p["ranges"])) for s in report["stories"]]
        if observed!=expected or [f["storyId"] for f in report["frames"] if f["kind"]=="TextFrame"]!=[r["id"] for r in expected]:
            fail("BIBLIOGRAPHY_STORY_EVIDENCE_MISMATCH")
        if any(d in report["diagnostics"] for d in ("STORY_LIST_MISMATCH","UNRESOLVED_FRAME_STORY","INCONSISTENT_TEXT_FRAME_THREAD")):
            fail("BIBLIOGRAPHY_STORY_EVIDENCE_MISMATCH")
    return model

def compare(a,b):
    checks=[]
    for name,group,keys in (
        ("record-order","records",("id",)),("record-text","records",("id","text")),
        ("bibliography-order","bibliography",("id",)),("bibliography-text","bibliography",("id","text")),
        ("citation-target-order","citations",("owner","target")),
        ("citation-anchor-order","citations",("owner","offset","target")),
        ("citation-labels","citations",("owner","target","label"))):
        checks.append(dict(id=name,outcome="pass" if [tuple(r[k] for k in keys) for r in a[group]]==[tuple(r[k] for k in keys) for r in b[group]] else "fail"))
    checks.extend(dict(id=k,outcome="indeterminate") for k in ("language","layout","native-hyperlink-behavior","structured-bibliography"))
    ok=all(c["outcome"]!="fail" for c in checks)
    return dict(outcome="indeterminate" if ok else "fail",fixtureOutcome="pass" if ok else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in pub.FORMATS or tf not in pub.FORMATS or sf==tf:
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
                fixtureOutcome="pass" if all(x["fixtureOutcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,bibliographyCount=len(model["bibliography"]),citationCount=len(model["citations"]),
                forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(intermediate),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
                diagnostics=["RESTRICTED_PUBLICATION_BIBLIOGRAPHY_FIXTURE_ONLY","IDML_BIBLIOGRAPHY_ROLE_PROFILE_CONVENTION",
                             "STRUCTURED_FIELDS_AND_GROUPED_CITATIONS_UNSUPPORTED","NATIVE_HYPERLINK_BEHAVIOR_NOT_TESTED",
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
