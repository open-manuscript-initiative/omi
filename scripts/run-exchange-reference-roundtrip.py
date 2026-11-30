"""Actual bounded JATS/HTML fixture conversion via a neutral paragraph model.

This is an experimental reference adapter, not Studio or canonical OMI.
Only flat paragraphs with explicit IDs and language are accepted.
"""
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT=Path(__file__).parent

def load(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/(name+".py"))
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

body=load("extract-exchange-body")
html=load("observe-exchange-html")
PROFILE="urn:omi:profile:reference-paragraph-roundtrip:0.1.0"
FORMATS=("jats","html")
TITLE="OMI exchange fixture"
ID=re.compile(r"[A-Za-z_][A-Za-z0-9_.-]{0,127}")
LANG=re.compile(r"[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8}){0,7}")
MAX_TOTAL=500000

def fail(code="UNSUPPORTED_FIXTURE_STRUCTURE"):
    raise body.ReviewError(code)

def whitespace(node):
    if (node.text or "").strip() or any((c.tail or "").strip() for c in node):
        fail()

def attributes(node,expected):
    if set(node.attrib)!=set(expected):
        fail()

def plain(node):
    if len(node):
        fail()
    return node.text or ""

def check_rows(rows):
    if not isinstance(rows,list) or not 1<=len(rows)<=256:
        fail("RESOURCE_LIMIT")
    seen=set()
    total=0
    for row in rows:
        if not isinstance(row,dict) or set(row)!={"id","language","text"} or not all(isinstance(v,str) for v in row.values()):
            fail("INVALID_INTERMEDIATE")
        ident,lang,text=row["id"],row["language"],row["text"]
        if not ID.fullmatch(ident) or not LANG.fullmatch(lang) or lang.lower()=="und":
            fail("INVALID_FIXTURE_ID_OR_LANGUAGE")
        if ident in seen:
            fail("DUPLICATE_IDENTITY")
        seen.add(ident)
        if "\r" in text or any(ord(c)<32 and c not in "\t\n" for c in text) or len(text)>body.MAX_TEXT:
            fail("UNSUPPORTED_FIXTURE_TEXT")
        total+=len(text)
        if total>MAX_TOTAL:
            fail("RESOURCE_LIMIT")
    return rows

def decode_native(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_FORMAT")
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    try:
        text=data.decode("utf-8-sig")
    except UnicodeError:
        fail("UNSUPPORTED_XML_ENCODING")
    # Reject syntax whose lexical treatment could differ between XML and HTML.
    # No comments, PI, CDATA, external declarations, or CR normalization.
    if "\r" in text:
        fail("UNSUPPORTED_FIXTURE_TEXT")
    if fmt=="html":
        if not text.startswith("<!doctype html>"):
            fail()
        text=text[len("<!doctype html>"):]
    if "<!" in text or "<?" in text:
        fail("UNSUPPORTED_FIXTURE_MARKUP")
    root=body.xml(text.encode())
    if fmt=="html":
        if root.tag!="html" or [c.tag for c in root]!=["head","body"]:
            fail()
        attributes(root,{"lang"})
        head,container=root
        attributes(head,set())
        if [c.tag for c in head]!=["title"]:
            fail()
        whitespace(head)
        attributes(head[0],set())
        if plain(head[0])!=TITLE:
            fail()
        lang_key="lang"
    else:
        if root.tag!="article" or [c.tag for c in root]!=["front","body"]:
            fail()
        attributes(root,{body.X+"lang","dtd-version"})
        if root.get("dtd-version")!="1.4":
            fail()
        front,container=root
        # The reference fixture intentionally fixes metadata; no DTD claim.
        expected=ET.fromstring("<front><article-meta><title-group><article-title>"+TITLE+"</article-title></title-group></article-meta></front>")
        def same(a,b):
            return a.tag==b.tag and a.attrib==b.attrib and (a.text or "").strip()==(b.text or "").strip() and len(a)==len(b) and all(
                not (x.tail or "").strip() and same(x,y) for x,y in zip(a,b))
        if not same(front,expected):
            fail()
        lang_key=body.X+"lang"
    whitespace(root)
    attributes(container,set())
    whitespace(container)
    if root.get(lang_key)!="en":
        fail("UNSUPPORTED_FIXTURE_ROOT_LANGUAGE")
    rows=[]
    for p in container:
        if p.tag!="p":
            fail()
        attributes(p,{"id",lang_key})
        rows.append(dict(id=p.get("id"),language=p.get(lang_key),text=plain(p)))
    return check_rows(rows)

def encode_native(rows,fmt):
    check_rows(rows)
    if fmt=="html":
        root=ET.Element("html",{"lang":"en"})
        ET.SubElement(ET.SubElement(root,"head"),"title").text=TITLE
        lang_key="lang"
        prefix=b"<!doctype html>"
    elif fmt=="jats":
        root=ET.Element("article",{body.X+"lang":"en","dtd-version":"1.4"})
        root.append(ET.fromstring("<front><article-meta><title-group><article-title>"+TITLE+"</article-title></title-group></article-meta></front>"))
        lang_key=body.X+"lang"
        prefix=b""
    else:
        fail("UNSUPPORTED_FORMAT")
    container=ET.SubElement(root,"body")
    for row in rows:
        p=ET.SubElement(container,"p",{"id":row["id"],lang_key:row["language"]})
        p.text=row["text"]
    data=prefix+ET.tostring(root,encoding="utf-8",short_empty_elements=False)
    if len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    return data

def observe(data,fmt):
    # Independent semantic extraction: do not compare the converter's own
    # intermediate rows to themselves. These observers have a broader scope.
    if fmt=="jats":
        blocks=body.extract(data,fmt)["snapshot"]["blocks"]
    elif fmt=="html":
        try:
            blocks=html.observe(data)["blocks"]
        except html.body.ReviewError as exc:
            fail(str(exc))
    else:
        fail("UNSUPPORTED_FORMAT")
    return [dict(id=b["id"],kind=b["kind"],text=b["text"],language=b["language"]) for b in blocks]

def compare_observations(a,b):
    # Compare ordered identity and explicit properties, not position alone.
    def project(rows,keys):
        return [tuple(row[k] for k in keys) for row in rows]
    checks=[]
    for feature,keys in (("identity-order",("id",)),("kind",("id","kind")),
                         ("text",("id","text")),("language",("id","language"))):
        checks.append(dict(id=feature,outcome="pass" if project(a,keys)==project(b,keys) else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def digest(data):
    return "sha256:"+hashlib.sha256(data).hexdigest()

def run(source,source_format,target_format):
    if source_format not in FORMATS or target_format not in FORMATS or source_format==target_format:
        fail("UNSUPPORTED_ROUTE")
    rows=decode_native(source,source_format)
    intermediate=json.dumps(dict(profile="urn:omi:profile:reference-paragraph-fixture:0.1.0",paragraphs=rows),
                            ensure_ascii=True,separators=(",",":"),sort_keys=True).encode()
    if len(intermediate)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    target=encode_native(json.loads(intermediate)["paragraphs"],target_format)
    # The return leg must actually decode the produced target bytes.
    returned=encode_native(decode_native(target,target_format),source_format)
    a=observe(source,source_format)
    b=observe(target,target_format)
    c=observe(returned,source_format)
    forward=compare_observations(a,b)
    backward=compare_observations(b,c)
    roundtrip=compare_observations(a,c)
    verdict="pass" if all(r["outcome"]=="pass" for r in (forward,backward,roundtrip)) else "fail"
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome=verdict,sourceFormat=source_format,targetFormat=target_format,
                artifacts=dict(source=digest(source),intermediate=digest(intermediate),target=digest(target),returned=digest(returned)),
                paragraphCount=len(rows),forward=forward,backward=backward,roundTrip=roundtrip,
                diagnostics=["RESTRICTED_PARAGRAPH_FIXTURE_ONLY","NOT_CANONICAL_OMI",
                             "NATIVE_STANDARD_VALIDATION_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED"])
    return report,{"intermediate.json":intermediate,"target."+("xml" if target_format=="jats" else "html"):target,
                   "returned."+("xml" if source_format=="jats" else "html"):returned}

def main():
    if len(sys.argv)!=5:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        _,sf,tf,src,dest=sys.argv
        with Path(src).open("rb") as stream:
            source=stream.read(body.MAX_BYTES+1)
        report,artifacts=run(source,sf,tf)
        # Exclusive new output directory: never overwrite original or a run.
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
