"""Restricted structured JATS/HTML bibliography fixture; no metadata lookup."""
import importlib.util
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("plain",Path(__file__).with_name("run-exchange-web-bibliography-roundtrip.py"))
plain=importlib.util.module_from_spec(spec)
spec.loader.exec_module(plain)
web,body,ref,refs,html=plain.web,plain.body,plain.ref,plain.refs,plain.html
FORMATS,EXT=plain.FORMATS,plain.EXT
PROFILE="urn:omi:profile:reference-web-structured-bibliography-roundtrip:0.1.0"
FIELDS=("title","journal","year","publisher","volume","issue","firstPage","lastPage","doi","isbn","issn")
JATS={"journal":"source","year":"year","publisher":"publisher-name","volume":"volume","issue":"issue","firstPage":"fpage","lastPage":"lpage","doi":"pub-id","isbn":"isbn","issn":"issn"}
TYPES=("journal","book")
MAX_AUTHORS=32

def fail(code="UNSUPPORTED_STRUCTURED_BIBLIOGRAPHY"):
    raise body.ReviewError(code)

def value(text):
    if not isinstance(text,str) or not 1<=len(text)<=4096 or text!=text.strip() or any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF or ord(c) in (0xFFFE,0xFFFF) for c in text):
        fail("INVALID_BIBLIOGRAPHIC_FIELD")
    return text

def lexical(entry):
    return "".join(a["family"]+a["given"] for a in entry["authors"])+"".join(entry["fields"][k] for k in FIELDS if k in entry["fields"])

def projection(model):
    return dict(paragraphs=model["paragraphs"],citations=model["citations"],bibliography=[
        dict(id=r["id"],language=r["language"],text=lexical(r)) for r in model["bibliography"]])

def validate(model):
    if not isinstance(model,dict) or set(model)!={"paragraphs","bibliography","citations"} or not isinstance(model["bibliography"],list) or not 1<=len(model["bibliography"])<=128:
        fail()
    for entry in model["bibliography"]:
        if not isinstance(entry,dict) or set(entry)!={"id","language","type","authors","fields"} or entry["type"] not in TYPES:
            fail()
        authors,fields=entry["authors"],entry["fields"]
        if not isinstance(authors,list) or not 1<=len(authors)<=MAX_AUTHORS or not isinstance(fields,dict) or set(fields)-set(FIELDS) or not {"title","year"}<=set(fields):
            fail()
        if entry["type"]=="journal":
            if "journal" not in fields or "isbn" in fields:
                fail("INCOMPATIBLE_BIBLIOGRAPHIC_FIELD")
        elif "publisher" not in fields or set(fields)&{"journal","volume","issue","issn"}:
            fail("INCOMPATIBLE_BIBLIOGRAPHIC_FIELD")
        for a in authors:
            if not isinstance(a,dict) or set(a)!={"family","given"}:
                fail()
            value(a["family"])
            value(a["given"])
        for v in fields.values():
            value(v)
        if not re.fullmatch(r"[0-9]{4}",fields["year"]) or fields["year"]=="0000":
            fail("INVALID_BIBLIOGRAPHIC_YEAR")
        if "lastPage" in fields and "firstPage" not in fields:
            fail("INCOMPLETE_PAGE_RANGE")
        # Identifier strings are intentionally preserved verbatim. This is
        # not a resolver, checksum validator or normalization policy.
    plain.validate(projection(model))
    return model

def nodes(root,fmt):
    return root.findall("back/ref-list/ref") if fmt=="jats" else root.findall("body/section/ol/li")

def serialize(root,fmt):
    data=(b"<!doctype html>" if fmt=="html" else b"")+ET.tostring(root,encoding="utf-8",short_empty_elements=False)
    if len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    return data

def decorate(node,entry,fmt):
    node.text=None
    for c in list(node):
        node.remove(c)
    if fmt=="jats":
        target=ET.SubElement(node,"element-citation",{"publication-type":entry["type"]})
        authors=ET.SubElement(target,"person-group",{"person-group-type":"author"})
        for a in entry["authors"]:
            n=ET.SubElement(authors,"name")
            ET.SubElement(n,"surname").text=a["family"]
            ET.SubElement(n,"given-names").text=a["given"]
        for key in FIELDS:
            if key not in entry["fields"]:
                continue
            tag=("article-title" if entry["type"]=="journal" else "source") if key=="title" else JATS[key]
            ET.SubElement(target,tag,{"pub-id-type":"doi"} if key=="doi" else {}).text=entry["fields"][key]
    else:
        target=ET.SubElement(node,"span",{"data-omi-biblio-type":entry["type"]})
        for a in entry["authors"]:
            n=ET.SubElement(target,"span",{"data-omi-role":"author"})
            for key in ("family","given"):
                ET.SubElement(n,"span",{"data-omi-field":key}).text=a[key]
        for key in FIELDS:
            if key in entry["fields"]:
                ET.SubElement(target,"span",{"data-omi-field":key}).text=entry["fields"][key]

def read_entry(node,fmt):
    if len(node)!=1 or node.text:
        fail()
    target=node[0]
    kind=target.get("publication-type" if fmt=="jats" else "data-omi-biblio-type")
    if kind not in TYPES:
        fail()
    authors=[]
    fields={}
    if fmt=="jats":
        if target.tag!="element-citation" or not len(target) or target[0].tag!="person-group":
            fail()
        for n in target[0]:
            if n.tag!="name" or [c.tag for c in n]!=["surname","given-names"]:
                fail()
            authors.append(dict(family=n[0].text or "",given=n[1].text or ""))
        mapping={v:k for k,v in JATS.items()}
        mapping["article-title"]="title"
        if kind=="book":
            mapping["source"]="title"
        for n in list(target)[1:]:
            key=mapping.get(n.tag)
            if key is None or key in fields:
                fail("DUPLICATE_OR_UNKNOWN_BIBLIOGRAPHIC_FIELD")
            fields[key]=n.text or ""
    else:
        if target.tag!="span":
            fail()
        for n in target:
            if n.get("data-omi-role")=="author":
                if [c.get("data-omi-field") for c in n]!=["family","given"]:
                    fail()
                authors.append(dict(family=n[0].text or "",given=n[1].text or ""))
            else:
                key=n.get("data-omi-field")
                if key not in FIELDS or key in fields:
                    fail("DUPLICATE_OR_UNKNOWN_BIBLIOGRAPHIC_FIELD")
                fields[key]=n.text or ""
    entry=dict(id=node.get("id"),language=node.get(body.X+"lang" if fmt=="jats" else "lang"),type=kind,authors=authors,fields=fields)
    expected=ET.Element(node.tag,node.attrib)
    decorate(expected,entry,fmt)
    if not web.same(node,expected):
        fail()
    return entry

def encode(model,fmt):
    validate(model)
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    root=web.parse(plain.encode(projection(model),fmt),fmt)
    for n,r in zip(nodes(root,fmt),model["bibliography"]):
        decorate(n,r,fmt)
    return serialize(root,fmt)

def project(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    root=web.parse(data,fmt)
    entries=[]
    for n in nodes(root,fmt):
        entry=read_entry(n,fmt)
        entries.append(entry)
        for c in list(n):
            n.remove(c)
        if fmt=="jats":
            ET.SubElement(n,"mixed-citation").text=lexical(entry)
        else:
            n.text=lexical(entry)
    return entries,serialize(root,fmt)

def decode(data,fmt):
    entries,projected=project(data,fmt)
    model=plain.decode(projected,fmt)
    model["bibliography"]=entries
    validate(model)
    if not web.same(web.parse(data,fmt),web.parse(encode(model,fmt),fmt)):
        fail()
    return model

def observe(data,fmt):
    # Original native inventory (not only the rewritten projection) checks
    # lexical content, identity, language and all citation occurrences.
    entries,projected=project(data,fmt)
    observed=plain.observe(projected,fmt)
    try:
        if fmt=="jats":
            report=refs.observe(data,"jats")
            rows=[dict(id=r["id"].split(":",1)[1],text=r["text"],language=r["language"]) for r in report["records"] if r["kind"]=="bibliography"]
            links=[(c["sourceId"],c["targetId"].split(":",1)[1]) for c in report["calls"] if c["kind"]=="bibliography"]
            if "UNRESOLVED_REFERENCE" in report["diagnostics"]:
                fail("UNRESOLVED_CITATION")
            original_blocks=body.extract(data,"jats")["snapshot"]["blocks"]
            projected_blocks=body.extract(projected,"jats")["snapshot"]["blocks"]
        else:
            report=html.observe(data)
            rows=[dict(id=r["id"],text=r["text"],language=r["language"]) for r in report["items"] if r["kind"]=="bibliography"]
            links=[(report["blocks"][c["sourceBlockIndex"]]["id"],c["targetId"]) for c in report["links"] if c["kind"]=="citation" and c["sourceBlockIndex"] is not None]
            if any(d in report["diagnostics"] for d in ("UNRESOLVED_FRAGMENT","REFERENCE_ROLE_MISMATCH")):
                fail("UNRESOLVED_CITATION")
            original_blocks=report["blocks"]
            projected_blocks=html.observe(projected)["blocks"]
    except (refs.body.ReviewError,html.body.ReviewError) as exc:
        fail(str(exc))
    if rows!=observed["bibliography"] or links!=[(c["owner"],c["target"]) for c in observed["citations"]] or original_blocks!=projected_blocks:
        fail("STRUCTURED_BIBLIOGRAPHY_EVIDENCE_MISMATCH")
    observed["bibliography"]=entries
    return validate(observed)

def compare(a,b):
    result=plain.compare(projection(a),projection(b))
    def select(model,keys):
        return [(r["id"],*(r[k] for k in keys)) for r in model["bibliography"]]
    for name,keys in (("bibliography-publication-type",("type",)),("bibliography-author-order",("authors",)),("bibliography-structured-fields",("fields",))):
        result["checks"].append(dict(id=name,outcome="pass" if select(a,keys)==select(b,keys) else "fail"))
    result["outcome"]="pass" if all(c["outcome"]=="pass" for c in result["checks"]) else "fail"
    return result

def run(source,sf,tf):
    if sf not in FORMATS or tf not in FORMATS or sf==tf:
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
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,bibliographyCount=len(model["bibliography"]),citationCount=len(model["citations"]),
                forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_STRUCTURED_BIBLIOGRAPHY_FIXTURE_ONLY","PROFILE_SPECIFIC_HTML_FIELDS",
                             "IDENTIFIER_VALIDITY_AND_RESOLUTION_UNVERIFIED","CITATION_STYLE_AND_RENDERING_UNVERIFIED",
                             "NATIVE_STANDARD_VALIDATION_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED","NOT_CANONICAL_OMI"])
    return report,{"intermediate.json":intermediate,"target."+EXT[tf]:target,"returned."+EXT[sf]:returned}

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
