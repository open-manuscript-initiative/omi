"""Synthetic EPUB/IDML package round trips; no layout or native conformance claim."""
import io
import json
import re
import sys
import zipfile
import importlib.util
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT=Path(__file__).parent
def load(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/(name+".py"))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

office=load("run-exchange-office-roundtrip")
ref=office.ref
body=office.body
epub=load("observe-exchange-epub")
idml=load("observe-exchange-idml")
H,P,D,C,E=epub.H,epub.P,epub.D,epub.C,epub.E
I=idml.P
PROFILE="urn:omi:profile:reference-publication-text-roundtrip:0.1.0"
FORMATS=("epub","idml")
MAX_ROWS=32
ID=re.compile(r"u[0-9a-f]{6}")
EPUB_PARTS=("mimetype","META-INF/container.xml","EPUB/book.opf","EPUB/text.xhtml","EPUB/nav.xhtml")
TITLE="OMI exchange fixture"

def fail(code="UNSUPPORTED_FIXTURE_STRUCTURE"):
    raise body.ReviewError(code)

def check_rows(rows):
    if not isinstance(rows,list) or not 1<=len(rows)<=MAX_ROWS:
        fail("RESOURCE_LIMIT")
    seen=set()
    total=0
    for row in rows:
        if not isinstance(row,dict) or set(row)!={"id","text"} or not all(isinstance(v,str) for v in row.values()):
            fail("INVALID_INTERMEDIATE")
        ident,text=row["id"],row["text"]
        if not ID.fullmatch(ident) or ident in seen:
            fail("INVALID_OR_DUPLICATE_STORY_ID")
        seen.add(ident)
        if not text or len(text)>body.MAX_TEXT or any(not (ord(c)==9 or ord(c)==10 or 32<=ord(c)<=0xD7FF or 0xE000<=ord(c)<=0xFFFD or 0x10000<=ord(c)<=0x10FFFF) for c in text):
            fail("UNSUPPORTED_FIXTURE_TEXT")
        total+=len(text)
        if total>ref.MAX_TOTAL:
            fail("RESOURCE_LIMIT")
    return rows

def xml_bytes(node):
    return ET.tostring(node,encoding="utf-8",short_empty_elements=False)

def epub_members(rows):
    container=ET.Element(C+"container",{"version":"1.0"})
    ET.SubElement(ET.SubElement(container,C+"rootfiles"),C+"rootfile",{"full-path":"EPUB/book.opf","media-type":"application/oebps-package+xml"})
    package=ET.Element(P+"package",{"version":"3.0","unique-identifier":"uid"})
    meta=ET.SubElement(package,P+"metadata")
    ET.SubElement(meta,D+"identifier",{"id":"uid"}).text="urn:omi:fixture:publication-text"
    ET.SubElement(meta,D+"title").text=TITLE
    ET.SubElement(meta,D+"language").text="en"
    ET.SubElement(meta,P+"meta",{"property":"dcterms:modified"}).text="2020-01-01T00:00:00Z"
    manifest=ET.SubElement(package,P+"manifest")
    ET.SubElement(manifest,P+"item",{"id":"text","href":"text.xhtml","media-type":"application/xhtml+xml"})
    ET.SubElement(manifest,P+"item",{"id":"nav","href":"nav.xhtml","media-type":"application/xhtml+xml","properties":"nav"})
    ET.SubElement(ET.SubElement(package,P+"spine"),P+"itemref",{"idref":"text"})
    def document():
        root=ET.Element(H+"html",{body.X+"lang":"en","lang":"en"})
        ET.SubElement(ET.SubElement(root,H+"head"),H+"title").text=TITLE
        return root,ET.SubElement(root,H+"body")
    text,main=document()
    for row in rows:
        ET.SubElement(main,H+"p",{"id":row["id"]}).text=row["text"]
    nav,main=document()
    toc=ET.SubElement(main,H+"nav",{E+"type":"toc"})
    ET.SubElement(toc,H+"h1").text=TITLE
    ET.SubElement(ET.SubElement(ET.SubElement(toc,H+"ol"),H+"li"),H+"a",{"href":"text.xhtml"}).text=TITLE
    return [("mimetype",b"application/epub+zip"),("META-INF/container.xml",xml_bytes(container)),
            ("EPUB/book.opf",xml_bytes(package)),("EPUB/text.xhtml",xml_bytes(text)),("EPUB/nav.xhtml",xml_bytes(nav))]

def idml_members(rows):
    # This intentionally small synthetic IDML package has one story/range per
    # lexical record and a fixed, non-rendered spread/frame fixture.
    design=ET.Element("Document",{"DOMVersion":"20.0","StoryList":" ".join(r["id"] for r in rows)})
    ET.SubElement(design,I+"Spread",{"src":"Spreads/Spread_fixture.xml"})
    spread=ET.Element(I+"Spread",{"DOMVersion":"20.0"})
    inner=ET.SubElement(spread,"Spread",{"Self":"fixture-spread","PageCount":"1"})
    ET.SubElement(inner,"Page",{"Self":"fixture-page","Name":"1","GeometricBounds":"0 0 842 595"})
    stories=[]
    for i,row in enumerate(rows):
        ident=row["id"]
        path="Stories/Story_"+ident+".xml"
        ET.SubElement(design,I+"Story",{"src":path})
        ET.SubElement(inner,"TextFrame",{"Self":"fixture-frame-"+str(i+1),"ParentStory":ident,
                      "PreviousTextFrame":"n","NextTextFrame":"n"})
        wrapper=ET.Element(I+"Story",{"DOMVersion":"20.0"})
        story=ET.SubElement(wrapper,"Story",{"Self":ident})
        p=ET.SubElement(story,"ParagraphStyleRange")
        ch=ET.SubElement(p,"CharacterStyleRange")
        ET.SubElement(ch,"Content").text=row["text"]
        stories.append((path,xml_bytes(wrapper)))
    return [("mimetype",idml.MIME),("designmap.xml",xml_bytes(design)),
            ("Spreads/Spread_fixture.xml",xml_bytes(spread)),*stories]

def members(rows,fmt):
    check_rows(rows)
    if fmt=="epub":
        return epub_members(rows)
    if fmt=="idml":
        return idml_members(rows)
    fail("UNSUPPORTED_FORMAT")

def strict_xml(data):
    return office.strict_xml(data)

def same(a,b):
    # Exact meaningful values, including whitespace within lexical content.
    # Structural indentation is not accepted in this narrow fixture.
    return (a.tag==b.tag and a.attrib==b.attrib and (a.text or "")==(b.text or "")
            and len(a)==len(b) and all((x.tail or "")==(y.tail or "") and same(x,y) for x,y in zip(a,b)))

def read_members(data):
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    body.package(data,["mimetype"])
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names=z.namelist()
        first=z.infolist()[0]
        if first.filename!="mimetype" or first.compress_type!=zipfile.ZIP_STORED or first.extra:
            fail("UNSUPPORTED_MIMETYPE_ENTRY")
    return body.package(data,names)

def decode_native(data,fmt):
    parts=read_members(data)
    rows=[]
    if fmt=="epub":
        if set(parts)!=set(EPUB_PARTS):
            fail("UNSUPPORTED_PACKAGE_PART")
        root=strict_xml(parts["EPUB/text.xhtml"])
        main=root.find(H+"body")
        if main is None:
            fail()
        for p in main:
            if p.tag!=H+"p" or len(p) or set(p.attrib)!={"id"}:
                fail()
            rows.append(dict(id=p.get("id"),text=p.text or ""))
    elif fmt=="idml":
        if "designmap.xml" not in parts:
            fail("MISSING_PACKAGE_PART")
        root=strict_xml(parts["designmap.xml"])
        for declaration in root.findall(I+"Story"):
            path=declaration.get("src","")
            match=re.fullmatch(r"Stories/Story_(u[0-9a-f]{6})\.xml",path)
            if not match or path not in parts:
                fail("UNSUPPORTED_STORY_PART")
            wrapper=strict_xml(parts[path])
            story=wrapper.find("Story")
            if story is None or story.get("Self")!=match[1]:
                fail("UNSUPPORTED_STORY_PART")
            content=story.find("ParagraphStyleRange/CharacterStyleRange/Content")
            if content is None or len(content):
                fail()
            rows.append(dict(id=match[1],text=content.text or ""))
    else:
        fail("UNSUPPORTED_FORMAT")
    # Compare every selected package member to the restricted template.
    # Extra metadata, resources, styles, notes and layout are not flattened.
    expected=dict(members(rows,fmt))
    if set(parts)!=set(expected):
        fail("UNSUPPORTED_PACKAGE_PART")
    for path,raw in parts.items():
        if path=="mimetype":
            if raw!=expected[path]:
                fail("INVALID_PACKAGE_TYPE")
        elif not same(strict_xml(raw),ET.fromstring(expected[path])):
            fail("UNSUPPORTED_FIXTURE_STRUCTURE")
    return rows

def encode_native(rows,fmt):
    return office.archive(members(rows,fmt))

def observe(data,fmt):
    # Read actual native artifacts with the independent existing observers.
    try:
        if fmt=="epub":
            result=epub.observe(data)
            docs={d["id"]:d for d in result["documents"]}
            rows=[dict(id=b["id"],text=b["text"]) for s in result["spine"]
                  if s["linear"]=="yes" for b in docs[s["idref"]]["blocks"] if b["tag"]=="p"]
        elif fmt=="idml":
            result=idml.observe(data)
            rows=[]
            for story in result["stories"]:
                if len(story["paragraphs"])!=1:
                    fail("UNSUPPORTED_OBSERVED_STORY")
                rows.append(dict(id=story["id"],text="".join(c["text"] for c in story["paragraphs"][0]["ranges"])))
        else:
            fail("UNSUPPORTED_FORMAT")
    except (epub.body.ReviewError,idml.body.ReviewError) as error:
        fail(str(error))
    return check_rows(rows)

def compare(a,b):
    checks=[dict(id="identity-order",outcome="pass" if [r["id"] for r in a]==[r["id"] for r in b] else "fail"),
            dict(id="text",outcome="pass" if a==b else "fail"),
            dict(id="language",outcome="indeterminate"),
            dict(id="layout",outcome="indeterminate")]
    failed=any(c["outcome"]=="fail" for c in checks)
    return dict(outcome="fail" if failed else "indeterminate",fixtureOutcome="fail" if failed else "pass",checks=checks)

def run(source,sf,tf):
    if sf not in FORMATS or tf not in FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    rows=decode_native(source,sf)
    intermediate=json.dumps(dict(profile="urn:omi:profile:reference-publication-text-fixture:0.1.0",records=rows),
                            ensure_ascii=True,sort_keys=True,separators=(",",":")).encode()
    if len(intermediate)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    target=encode_native(json.loads(intermediate)["records"],tf)
    returned=encode_native(decode_native(target,tf),sf)
    decode_native(returned,sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["fixtureOutcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,recordCount=len(rows),forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_PUBLICATION_TEXT_FIXTURE_ONLY","NOT_CANONICAL_OMI","LANGUAGE_AND_LAYOUT_NOT_VERIFIED",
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
        report,artifacts=run(source,sf,tf)
        out=Path(dest)
        out.mkdir()
        for name,data in artifacts.items():
            with (out/name).open("xb") as stream:
                stream.write(data)
        with (out/"report.json").open("x",encoding="utf-8") as stream:
            json.dump(report,stream,ensure_ascii=True,indent=2)
        print(json.dumps(report,ensure_ascii=True))
        return 0 if report["fixtureOutcome"]=="pass" else 1
    except body.ReviewError as error:
        print(json.dumps({"code":str(error)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
