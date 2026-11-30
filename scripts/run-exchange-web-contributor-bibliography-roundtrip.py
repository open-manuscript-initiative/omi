"""Restricted chapter, edited collection and contributor-role JATS/HTML fixture."""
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
PROFILE="urn:omi:profile:reference-web-contributor-bibliography-roundtrip:0.1.0"
FIELDS=("title","journal","containerTitle","year","publisher","publisherPlace","volume","issue","firstPage","lastPage","doi","isbn","issn")
JATS={"journal":"source","containerTitle":"source","year":"year","publisher":"publisher-name","publisherPlace":"publisher-loc","volume":"volume","issue":"issue","firstPage":"fpage","lastPage":"lpage","doi":"pub-id","isbn":"isbn","issn":"issn"}
TYPES=("journal","book","chapter","collection")
ROLES=("author","editor","translator")
MAX_CONTRIBUTORS=32

def fail(code="UNSUPPORTED_CONTRIBUTOR_BIBLIOGRAPHY"):
    raise body.ReviewError(code)

def value(text):
    if not isinstance(text,str) or not 1<=len(text)<=4096 or text!=text.strip() or any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF or ord(c) in (0xFFFE,0xFFFF) for c in text):
        fail("INVALID_BIBLIOGRAPHIC_FIELD")
    return text

def lexical(entry):
    return "".join(a["family"]+a["given"] if a["kind"]=="person" else a["literal"] for a in entry["contributors"])+"".join(entry["fields"][k] for k in FIELDS if k in entry["fields"])

def projection(model):
    return dict(paragraphs=model["paragraphs"],citations=model["citations"],bibliography=[
        dict(id=r["id"],language=r["language"],text=lexical(r)) for r in model["bibliography"]])

def validate(model):
    if not isinstance(model,dict) or set(model)!={"paragraphs","bibliography","citations"} or not isinstance(model["bibliography"],list) or not 1<=len(model["bibliography"])<=128:
        fail()
    for entry in model["bibliography"]:
        if not isinstance(entry,dict) or set(entry)!={"id","language","type","contributors","fields"} or entry["type"] not in TYPES:
            fail()
        contributors,fields=entry["contributors"],entry["fields"]
        if not isinstance(contributors,list) or not 1<=len(contributors)<=MAX_CONTRIBUTORS or not isinstance(fields,dict) or set(fields)-set(FIELDS) or not {"title","year"}<=set(fields):
            fail()
        kind=entry["type"]
        if kind=="journal":
            if "journal" not in fields or set(fields)&{"isbn","containerTitle"}:
                fail("INCOMPATIBLE_BIBLIOGRAPHIC_FIELD")
        elif "publisher" not in fields or set(fields)&{"journal","issue","issn"} or ("containerTitle" in fields)!=(kind=="chapter"):
            fail("INCOMPATIBLE_BIBLIOGRAPHIC_FIELD")
        for a in contributors:
            if not isinstance(a,dict) or a.get("role") not in ROLES:
                fail()
            if a.get("kind")=="person" and set(a)=={"role","kind","family","given"}:
                value(a["family"])
                value(a["given"])
            elif a.get("kind")=="organization" and set(a)=={"role","kind","literal"}:
                value(a["literal"])
            else:
                fail()
        roles=[a["role"] for a in contributors]
        if roles!=sorted(roles,key=ROLES.index):
            fail("NONCANONICAL_CONTRIBUTOR_ROLE_ORDER")
        if kind=="collection":
            if "author" in roles or "editor" not in roles:
                fail("INVALID_COLLECTION_CONTRIBUTORS")
        elif "author" not in roles:
            fail("MISSING_AUTHOR")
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
    kind=entry["type"]
    if fmt=="jats":
        target=ET.SubElement(node,"element-citation",{"publication-type":"journal" if kind=="journal" else "book"})
        for role in ROLES:
            members=[a for a in entry["contributors"] if a["role"]==role]
            if not members:
                continue
            group=ET.SubElement(target,"person-group",{"person-group-type":role})
            for a in members:
                if a["kind"]=="organization":
                    ET.SubElement(group,"collab").text=a["literal"]
                else:
                    n=ET.SubElement(group,"name")
                    ET.SubElement(n,"surname").text=a["family"]
                    ET.SubElement(n,"given-names").text=a["given"]
        for key in FIELDS:
            if key not in entry["fields"]:
                continue
            tag={"journal":"article-title","chapter":"part-title","book":"source","collection":"source"}[kind] if key=="title" else JATS[key]
            ET.SubElement(target,tag,{"pub-id-type":"doi"} if key=="doi" else {}).text=entry["fields"][key]
    else:
        target=ET.SubElement(node,"span",{"data-omi-biblio-type":kind})
        for a in entry["contributors"]:
            n=ET.SubElement(target,"span",{"data-omi-role":a["role"],"data-omi-kind":a["kind"]})
            for key in (("family","given") if a["kind"]=="person" else ("literal",)):
                ET.SubElement(n,"span",{"data-omi-field":key}).text=a[key]
        for key in FIELDS:
            if key in entry["fields"]:
                ET.SubElement(target,"span",{"data-omi-field":key}).text=entry["fields"][key]

def read_entry(node,fmt):
    if len(node)!=1 or node.text:
        fail()
    target=node[0]
    contributors=[]
    fields={}
    if fmt=="jats":
        publication=target.get("publication-type")
        if target.tag!="element-citation" or publication not in ("journal","book"):
            fail()
        groups=[n for n in target if n.tag=="person-group"]
        if publication=="journal":
            kind="journal"
        elif target.find("part-title") is not None:
            kind="chapter"
        elif not any(g.get("person-group-type")=="author" for g in groups):
            kind="collection"
        else:
            kind="book"
        mapping={v:k for k,v in JATS.items()}
        mapping["source"]={"journal":"journal","chapter":"containerTitle","book":"title","collection":"title"}[kind]
        if kind=="journal":
            mapping["article-title"]="title"
        elif kind=="chapter":
            mapping["part-title"]="title"
        for n in target:
            if n.tag=="person-group":
                role=n.get("person-group-type")
                if role not in ROLES or not len(n):
                    fail()
                for a in n:
                    if a.tag=="collab":
                        contributors.append(dict(role=role,kind="organization",literal=a.text or ""))
                    elif a.tag=="name" and [c.tag for c in a]==["surname","given-names"]:
                        contributors.append(dict(role=role,kind="person",family=a[0].text or "",given=a[1].text or ""))
                    else:
                        fail()
            else:
                key=mapping.get(n.tag)
                if key is None or key in fields:
                    fail("DUPLICATE_OR_UNKNOWN_BIBLIOGRAPHIC_FIELD")
                fields[key]=n.text or ""
    else:
        kind=target.get("data-omi-biblio-type")
        if target.tag!="span" or kind not in TYPES:
            fail()
        for n in target:
            role=n.get("data-omi-role")
            if role is not None:
                member=n.get("data-omi-kind")
                keys=("family","given") if member=="person" else ("literal",) if member=="organization" else ()
                if role not in ROLES or not keys or tuple(c.get("data-omi-field") for c in n)!=keys:
                    fail()
                contributors.append(dict(role=role,kind=member,**{key:c.text or "" for key,c in zip(keys,n)}))
            else:
                key=n.get("data-omi-field")
                if key not in FIELDS or key in fields:
                    fail("DUPLICATE_OR_UNKNOWN_BIBLIOGRAPHIC_FIELD")
                fields[key]=n.text or ""
    entry=dict(id=node.get("id"),language=node.get(body.X+"lang" if fmt=="jats" else "lang"),type=kind,contributors=contributors,fields=fields)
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
    for name,keys in (("bibliography-publication-type",("type",)),("bibliography-contributor-order-and-roles",("contributors",)),("bibliography-structured-fields",("fields",))):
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
                diagnostics=["RESTRICTED_CONTRIBUTOR_BIBLIOGRAPHY_FIXTURE_ONLY","PROFILE_SPECIFIC_HTML_FIELDS",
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
