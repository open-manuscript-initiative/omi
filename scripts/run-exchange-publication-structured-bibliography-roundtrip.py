"""Experimental structured bibliography metadata on EPUB and IDML anchors."""
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

def load(name):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(name+".py"))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

base=load("run-exchange-publication-bibliography-roundtrip")
web=load("run-exchange-web-contributor-bibliography-roundtrip")
pub,body,H,I=base.pub,base.body,base.H,base.I
PROFILE="urn:omi:profile:reference-publication-structured-bibliography-roundtrip:0.1.0"
ATTRIBUTE="data-omi-bibliography"
KEY="omi.bibliography.record.v1"
MAX_METADATA=65536
FORMATS=pub.FORMATS

def fail(code="UNSUPPORTED_PUBLICATION_STRUCTURED_BIBLIOGRAPHY"):
    raise body.ReviewError(code)

def dump(v):
    try:
        return json.dumps(v,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False)
    except (TypeError,ValueError,RecursionError):
        fail("INVALID_BIBLIOGRAPHY_METADATA")

def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result:
            fail("DUPLICATE_METADATA_MEMBER")
        result[k]=v
    return result

def load_record(text):
    if not isinstance(text,str) or not text or len(text)>MAX_METADATA:
        fail("INVALID_BIBLIOGRAPHY_METADATA")
    try:
        v=json.loads(text,object_pairs_hook=unique,parse_constant=lambda _:fail("INVALID_BIBLIOGRAPHY_METADATA"))
    except (ValueError,RecursionError):
        fail("INVALID_BIBLIOGRAPHY_METADATA")
    if not isinstance(v,dict) or set(v)!={"profile","id","textDigest","language","type","contributors","fields"} or v["profile"]!=PROFILE or dump(v)!=text:
        fail("INVALID_BIBLIOGRAPHY_METADATA")
    return v

def projection(model):
    return dict(records=model["records"],citations=model["citations"],bibliography=[
        dict(id=r["id"],text=r["text"]) for r in model["bibliography"]])

def metadata(entry):
    return dict(profile=PROFILE,id=entry["id"],textDigest=pub.ref.digest(entry["text"].encode("utf-8")),
                **{k:entry[k] for k in ("language","type","contributors","fields")})

def validate(model):
    if not isinstance(model,dict) or set(model)!={"records","bibliography","citations"} or not isinstance(model["bibliography"],list):
        fail()
    for r in model["bibliography"]:
        if not isinstance(r,dict) or set(r)!={"id","text","language","type","contributors","fields"}:
            fail()
    base.validate(projection(model))
    # Reuse the structured web profile's record validation, not its rendering.
    # Body language is a placeholder for validation only; no language
    # inference or normalization is asserted for publication body stories.
    try:
        web.validate(dict(paragraphs=[dict(id=r["id"],text="X",language="en") for r in model["records"]],
                          bibliography=[{k:r[k] for k in ("id","language","type","contributors","fields")}
                                        for r in model["bibliography"]],citations=[]))
    except web.body.ReviewError as exc:
        fail(str(exc))
    except (TypeError,KeyError,AttributeError,ValueError):
        fail("INVALID_BIBLIOGRAPHY_METADATA")
    if any(len(dump(metadata(r)))>MAX_METADATA for r in model["bibliography"]):
        fail("RESOURCE_LIMIT")
    return model

def members(model,fmt):
    validate(model)
    result=dict(base.members(projection(model),fmt))
    entries=model["bibliography"]
    if fmt=="epub":
        path="EPUB/text.xhtml"
        root=ET.fromstring(result[path])
        nodes=root.findall(H+"body/"+H+"section/"+H+"ol/"+H+"li")
        for node,e in zip(nodes,entries):
            node.set(ATTRIBUTE,dump(metadata(e)))
        result[path]=pub.xml_bytes(root)
    elif fmt=="idml":
        for e in entries:
            path=base.story_path(e["id"])
            root=ET.fromstring(result[path])
            destination=base.range_node(root)[0]
            label=ET.SubElement(ET.SubElement(destination,"Properties"),"Label")
            ET.SubElement(label,"KeyValuePair",{"Key":KEY,"Value":dump(metadata(e))})
            result[path]=pub.xml_bytes(root)
    else:
        fail("UNSUPPORTED_ROUTE")
    return list(result.items())

def extract(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    parts=pub.read_members(data)
    projected=dict(parts)
    records={}
    def add(ident,raw):
        m=load_record(raw)
        if ident!=m["id"] or ident in records:
            fail("BIBLIOGRAPHY_METADATA_ID_MISMATCH")
        records[ident]=m
    if fmt=="epub":
        path="EPUB/text.xhtml"
        if path not in parts:
            fail("MISSING_PACKAGE_PART")
        root=pub.strict_xml(parts[path])
        for node in root.findall(H+"body/"+H+"section/"+H+"ol/"+H+"li"):
            add(node.get("id"),node.attrib.pop(ATTRIBUTE,None))
        projected[path]=pub.xml_bytes(root)
    else:
        if "designmap.xml" not in parts:
            fail("MISSING_PACKAGE_PART")
        design=pub.strict_xml(parts["designmap.xml"])
        for declaration in design.findall(I+"Story"):
            path=declaration.get("src")
            if path not in parts:
                fail("UNSUPPORTED_STORY_PART")
            root=pub.strict_xml(parts[path])
            story=root.find("Story")
            ch=base.range_node(root)
            if story is None:
                fail()
            if len(ch) and ch[0].tag=="HyperlinkTextDestination":
                dest=ch[0]
                prop=dest.find("Properties")
                pair=dest.find("Properties/Label/KeyValuePair")
                if prop is None or pair is None or pair.get("Key")!=KEY:
                    fail("MISSING_BIBLIOGRAPHY_METADATA")
                add(story.get("Self"),pair.get("Value"))
                # Reject extra nested content before removing the label.
                canonical=ET.Element("Properties")
                ET.SubElement(ET.SubElement(canonical,"Label"),"KeyValuePair",{"Key":KEY,"Value":pair.get("Value")})
                if not pub.same(prop,canonical):
                    fail("UNSUPPORTED_BIBLIOGRAPHY_LABEL")
                dest.remove(prop)
                projected[path]=pub.xml_bytes(root)
    return records,pub.office.archive(projected.items()),parts

def restore(plain,records):
    if list(records)!=[r["id"] for r in plain["bibliography"]]:
        fail("BIBLIOGRAPHY_METADATA_INVENTORY_MISMATCH")
    entries=[]
    for r in plain["bibliography"]:
        m=records[r["id"]]
        if m["textDigest"]!=pub.ref.digest(r["text"].encode("utf-8")):
            fail("BIBLIOGRAPHY_TEXT_DIGEST_MISMATCH")
        entries.append(dict(**r,**{k:m[k] for k in ("language","type","contributors","fields")}))
    return validate(dict(records=plain["records"],citations=plain["citations"],bibliography=entries))

def encode(model,fmt):
    return pub.office.archive(members(model,fmt))

def decode(data,fmt):
    records,package,parts=extract(data,fmt)
    model=restore(base.decode(package,fmt),records)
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

def observe(data,fmt):
    model=decode(data,fmt)
    records,package,_=extract(data,fmt)
    if restore(base.observe(package,fmt),records)!=model:
        fail("BIBLIOGRAPHY_OBSERVATION_MISMATCH")
    return model

def compare(a,b):
    report=base.compare(projection(a),projection(b))
    # Keep the native structured-semantics check indeterminate; metadata
    # preservation is a separate, bounded assertion.
    for ident,key in (("metadata-record-language","language"),("metadata-publication-type","type"),
                      ("metadata-contributor-order-and-roles","contributors"),("metadata-structured-fields","fields")):
        report["checks"].append(dict(id=ident,outcome="pass" if
            [(r["id"],r[key]) for r in a["bibliography"]]==[(r["id"],r[key]) for r in b["bibliography"]] else "fail"))
    ok=all(c["outcome"]!="fail" for c in report["checks"])
    report.update(outcome="indeterminate" if ok else "fail",fixtureOutcome="pass" if ok else "fail")
    return report

def run(source,sf,tf):
    if sf not in FORMATS or tf not in FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    model=decode(source,sf)
    intermediate=dump(model).encode()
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
                diagnostics=["RESTRICTED_PUBLICATION_STRUCTURED_BIBLIOGRAPHY_FIXTURE_ONLY","PROFILE_SPECIFIC_EPUB_AND_IDML_METADATA",
                             "TEXT_DIGEST_NOT_METADATA_AUTHENTICATION","IDENTIFIER_VALIDITY_AND_RESOLUTION_UNVERIFIED",
                             "GROUPED_CITATIONS_UNSUPPORTED","NATIVE_APPLICATION_METADATA_RETENTION_NOT_TESTED",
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
