"""Restricted DOCX/ODT reference fixture round trips, not general converters."""
import io
import json
import re
import sys
import zipfile
from pathlib import Path
import importlib.util
from xml.etree import ElementTree as ET

_spec=importlib.util.spec_from_file_location("reference",Path(__file__).with_name("run-exchange-reference-roundtrip.py"))
ref=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ref)
body=ref.body
W,W14,X,O,T=body.W,body.W14,body.X,body.O,body.T
PROFILE="urn:omi:profile:reference-office-paragraph-roundtrip:0.1.0"
FORMATS=("docx","odt")
# Restricted positive Word paragraph ID below 0x80000000, with an
# explicit NCName prefix in the neutral model and ODT XML identity.
ID=re.compile(r"p[1-7][0-9A-F]{7}")
WORD_ID=re.compile(r"[1-7][0-9A-F]{7}")
CT='<Types xmlns="'+body.CT[1:-1]+'"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Override PartName="/word/document.xml" ContentType="'+body.DOCX_TYPE+'"/></Types>'
RELS='<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'
MANIFEST='<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.3"><manifest:file-entry manifest:full-path="/" manifest:media-type="application/vnd.oasis.opendocument.text"/><manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/></manifest:manifest>'
PARTS={"docx":("[Content_Types].xml","_rels/.rels","word/document.xml"),
       "odt":("mimetype","content.xml","META-INF/manifest.xml")}

def fail(code="UNSUPPORTED_FIXTURE_STRUCTURE"):
    raise body.ReviewError(code)

def strict_xml(data):
    # Reject comments, DTDs, PI, CDATA, and raw carriage return normalization.
    if b"<!" in data or b"<?" in data or b"\r" in data:
        fail("UNSUPPORTED_FIXTURE_MARKUP")
    return body.xml(data)

def same(a,b):
    return (a.tag==b.tag and a.attrib==b.attrib and (a.text or "").strip()==(b.text or "").strip()
            and len(a)==len(b) and all(not (x.tail or "").strip() and same(x,y) for x,y in zip(a,b)))

def parts(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_FORMAT")
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    result=body.package(data,PARTS[fmt])
    # Extra package members could contain unsupported content. Never discard them.
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if set(archive.namelist())!=set(PARTS[fmt]):
            fail("UNSUPPORTED_PACKAGE_PART")
        if fmt=="odt":
            first=archive.infolist()[0]
            if first.filename!="mimetype" or first.compress_type!=zipfile.ZIP_STORED or first.extra:
                fail("UNSUPPORTED_ODT_MIMETYPE_ENTRY")
    return result

def children(node,tags,attrs=()):
    ref.attributes(node,attrs)
    ref.whitespace(node)
    if [c.tag for c in node]!=list(tags):
        fail()

def check_rows(rows):
    ref.check_rows(rows)
    for row in rows:
        if not ID.fullmatch(row["id"]):
            fail("UNSUPPORTED_OFFICE_ID")
        # No layout whitespace interpretation or implicit whitespace conversion.
        text=row["text"]
        if not text or text!=text.strip() or "  " in text or "\t" in text or "\n" in text:
            fail("UNSUPPORTED_OFFICE_WHITESPACE")
        if any(not (ord(c) in (9,10,13) or 32<=ord(c)<=0xD7FF or 0xE000<=ord(c)<=0xFFFD or 0x10000<=ord(c)<=0x10FFFF) for c in text):
            fail("UNSUPPORTED_FIXTURE_TEXT")
    return rows

def decode_native(data,fmt):
    p=parts(data,fmt)
    rows=[]
    if fmt=="docx":
        if not same(strict_xml(p["[Content_Types].xml"]),ET.fromstring(CT)) or not same(strict_xml(p["_rels/.rels"]),ET.fromstring(RELS)):
            fail("UNSUPPORTED_PACKAGE_METADATA")
        root=strict_xml(p["word/document.xml"])
        if root.tag!=W+"document":
            fail()
        children(root,[W+"body"])
        container=root[0]
        ref.attributes(container,set())
        ref.whitespace(container)
        for paragraph in container:
            if paragraph.tag!=W+"p":
                fail()
            children(paragraph,[W+"r"],[W14+"paraId"])
            run=paragraph[0]
            children(run,[W+"rPr",W+"t"])
            props,text=run
            children(props,[W+"lang"])
            lang=props[0]
            children(lang,[],[W+"val"])
            ref.attributes(text,{X+"space"})
            if text.get(X+"space")!="preserve":
                fail()
            native_id=paragraph.get(W14+"paraId")
            if not WORD_ID.fullmatch(native_id):
                fail("UNSUPPORTED_OFFICE_ID")
            rows.append(dict(id="p"+native_id,language=lang.get(W+"val"),text=ref.plain(text)))
    else:
        if p["mimetype"]!=body.ODT_TYPE or not same(strict_xml(p["META-INF/manifest.xml"]),ET.fromstring(MANIFEST)):
            fail("UNSUPPORTED_PACKAGE_METADATA")
        root=strict_xml(p["content.xml"])
        if root.tag!=O+"document-content" or root.get(O+"version")!="1.3":
            fail()
        children(root,[O+"body"],[O+"version"])
        children(root[0],[O+"text"])
        container=root[0][0]
        ref.attributes(container,set())
        ref.whitespace(container)
        for paragraph in container:
            if paragraph.tag!=T+"p":
                fail()
            ref.attributes(paragraph,{X+"id",X+"lang"})
            rows.append(dict(id=paragraph.get(X+"id"),language=paragraph.get(X+"lang"),text=ref.plain(paragraph)))
    return check_rows(rows)

def archive(entries):
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_STORED) as z:
        for name,value in entries:
            z.writestr(zipfile.ZipInfo(name,(2020,1,1,0,0,0)),value)
    data=out.getvalue()
    if len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    return data

def encode_native(rows,fmt):
    check_rows(rows)
    if fmt=="docx":
        root=ET.Element(W+"document")
        container=ET.SubElement(root,W+"body")
        for row in rows:
            p=ET.SubElement(container,W+"p",{W14+"paraId":row["id"][1:]})
            run=ET.SubElement(p,W+"r")
            ET.SubElement(ET.SubElement(run,W+"rPr"),W+"lang",{W+"val":row["language"]})
            ET.SubElement(run,W+"t",{X+"space":"preserve"}).text=row["text"]
        return archive([("[Content_Types].xml",CT),("_rels/.rels",RELS),("word/document.xml",ET.tostring(root,encoding="utf-8"))])
    if fmt=="odt":
        root=ET.Element(O+"document-content",{O+"version":"1.3"})
        container=ET.SubElement(ET.SubElement(root,O+"body"),O+"text")
        for row in rows:
            ET.SubElement(container,T+"p",{X+"id":row["id"],X+"lang":row["language"]}).text=row["text"]
        return archive([("mimetype",body.ODT_TYPE),("content.xml",ET.tostring(root,encoding="utf-8")),("META-INF/manifest.xml",MANIFEST)])
    fail("UNSUPPORTED_FORMAT")

def observe(data,fmt):
    # Independent existing body extraction, augmented only with direct
    # Word run-language evidence. Never compare the converter's own rows.
    blocks=body.extract(data,fmt)["snapshot"]["blocks"]
    if fmt=="docx":
        root=body.xml(body.package(data,["word/document.xml"])["word/document.xml"])
        languages={}
        for p in root.findall(W+"body/"+W+"p"):
            ident=p.get(W14+"paraId")
            if ident in languages:
                fail("DUPLICATE_IDENTITY")
            runs=p.findall(W+"r")
            values=[r.find(W+"rPr/"+W+"lang") for r in runs]
            codes=[n.get(W+"val") if n is not None else None for n in values]
            languages[ident]=codes[0] if codes and codes[0] and all(c==codes[0] for c in codes) else "und"
        for b in blocks:
            b["language"]=languages.get(b["id"],"und")
            # Apply the published, reversible identity mapping independently
            # of the converter. An unexpected native ID is not a match.
            if not WORD_ID.fullmatch(b["id"]):
                fail("UNSUPPORTED_OFFICE_ID")
            b["id"]="p"+b["id"]
    return [dict(id=b["id"],kind=b["kind"],text=b["text"],language=b["language"]) for b in blocks]

def run(source,sf,tf):
    if sf not in FORMATS or tf not in FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    rows=decode_native(source,sf)
    intermediate=json.dumps(dict(profile="urn:omi:profile:reference-office-paragraph-fixture:0.1.0",paragraphs=rows),ensure_ascii=True,sort_keys=True,separators=(",",":")).encode()
    if len(intermediate)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    target=encode_native(json.loads(intermediate)["paragraphs"],tf)
    returned=encode_native(decode_native(target,tf),sf)
    # Verify both emitted packages are still in the explicitly supported subset.
    decode_native(returned,sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=ref.compare_observations(a,b),ref.compare_observations(b,c),ref.compare_observations(a,c)
    verdict="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail"
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",fixtureOutcome=verdict,
                sourceFormat=sf,targetFormat=tf,paragraphCount=len(rows),forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_OFFICE_PARAGRAPH_FIXTURE_ONLY","NOT_CANONICAL_OMI","NATIVE_STANDARD_VALIDATION_NOT_RUN",
                             "STUDIO_ADAPTER_NOT_TESTED","EFFECTIVE_LANGUAGE_AND_RENDERING_NOT_VERIFIED"])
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
    except body.ReviewError as exc:
        print(json.dumps({"code":str(exc)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
