"""Grouped publication citations with explicit, anchor-bound metadata."""
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("structured",Path(__file__).with_name("run-exchange-publication-structured-bibliography-roundtrip.py"))
structured=importlib.util.module_from_spec(spec)
spec.loader.exec_module(structured)
base,pub,body,H,I=structured.base,structured.pub,structured.body,structured.H,structured.I
FORMATS=pub.FORMATS
PROFILE="urn:omi:profile:reference-publication-grouped-citation-roundtrip:0.1.0"
ATTRIBUTE="data-omi-citation-group"
KEY="omi.citation.group.v1"
MAX_GROUP=16
MAX_TARGETS=256
MAX_METADATA=4096

def fail(code="UNSUPPORTED_PUBLICATION_CITATION_GROUP"):
    raise body.ReviewError(code)

def primary(model):
    return dict(records=model["records"],bibliography=model["bibliography"],citations=[
        dict(owner=c["owner"],offset=c["offset"],target=c["targets"][0],label=c["label"])
        for c in model["citations"]])

def validate(model):
    if not isinstance(model,dict) or set(model)!={"records","bibliography","citations"} or not isinstance(model["citations"],list) or len(model["citations"])>128:
        fail()
    if not isinstance(model["bibliography"],list):
        fail()
    ids=set()
    for r in model["bibliography"]:
        if not isinstance(r,dict) or not isinstance(r.get("id"),str):
            fail()
        ids.add(r["id"])
    total=0
    for c in model["citations"]:
        if not isinstance(c,dict) or set(c)!={"owner","offset","targets","label"}:
            fail()
        targets=c["targets"]
        if not isinstance(targets,list) or not 1<=len(targets)<=MAX_GROUP or not all(isinstance(x,str) and pub.ID.fullmatch(x) for x in targets):
            fail("INVALID_CITATION_GROUP")
        if len(set(targets))!=len(targets):
            fail("DUPLICATE_GROUP_TARGET")
        if not set(targets)<=ids:
            fail("UNRESOLVED_CITATION")
        total+=len(targets)
        if total>MAX_TARGETS:
            fail("RESOURCE_LIMIT")
    structured.validate(primary(model))
    return model

def metadata(c,i):
    return dict(profile=PROFILE,ordinal=i,owner=c["owner"],offset=c["offset"],
                targets=c["targets"],labelDigest=pub.ref.digest(c["label"].encode("utf-8")))

def load_group(raw):
    if not isinstance(raw,str) or not raw or len(raw)>MAX_METADATA:
        fail("INVALID_GROUP_METADATA")
    try:
        g=json.loads(raw,object_pairs_hook=structured.unique,parse_constant=lambda _:fail("INVALID_GROUP_METADATA"))
    except (ValueError,RecursionError):
        fail("INVALID_GROUP_METADATA")
    if not isinstance(g,dict) or set(g)!={"profile","ordinal","owner","offset","targets","labelDigest"} or g["profile"]!=PROFILE or structured.dump(g)!=raw:
        fail("INVALID_GROUP_METADATA")
    if type(g["ordinal"]) is not int or type(g["offset"]) is not int or not isinstance(g["owner"],str):
        fail("INVALID_GROUP_METADATA")
    targets=g["targets"]
    if not isinstance(targets,list) or not 1<=len(targets)<=MAX_GROUP or not all(isinstance(x,str) and pub.ID.fullmatch(x) for x in targets):
        fail("INVALID_CITATION_GROUP")
    if len(set(targets))!=len(targets):
        fail("DUPLICATE_GROUP_TARGET")
    return g

def group_label(raw):
    prop=ET.Element("Properties")
    ET.SubElement(ET.SubElement(prop,"Label"),"KeyValuePair",{"Key":KEY,"Value":raw})
    return prop

def visit(parts,fmt,action):
    """Walk only body citation sources in their native document order."""
    if fmt=="epub":
        path="EPUB/text.xhtml"
        if path not in parts:
            fail("MISSING_PACKAGE_PART")
        root=pub.strict_xml(parts[path])
        for p in root.findall(H+"body/"+H+"p"):
            for n in p:
                if n.tag!=H+"a":
                    fail()
                action(n)
        parts[path]=pub.xml_bytes(root)
    elif fmt=="idml":
        if "designmap.xml" not in parts:
            fail("MISSING_PACKAGE_PART")
        design=pub.strict_xml(parts["designmap.xml"])
        for declaration in design.findall(I+"Story"):
            path=declaration.get("src")
            if path not in parts:
                fail("UNSUPPORTED_STORY_PART")
            root=pub.strict_xml(parts[path])
            ch=base.range_node(root)
            if len(ch) and ch[0].tag=="HyperlinkTextDestination":
                continue
            for n in ch:
                if n.tag=="HyperlinkTextSource":
                    action(n)
                elif n.tag!="Content":
                    fail()
            parts[path]=pub.xml_bytes(root)
    else:
        fail("UNSUPPORTED_ROUTE")

def members(model,fmt):
    validate(model)
    result=dict(structured.members(primary(model),fmt))
    calls=model["citations"]
    i=0
    def add(n):
        nonlocal i
        if i>=len(calls):
            fail("GROUP_INVENTORY_MISMATCH")
        raw=structured.dump(metadata(calls[i],i+1))
        if len(raw)>MAX_METADATA:
            fail("RESOURCE_LIMIT")
        if fmt=="epub":
            n.set(ATTRIBUTE,raw)
        else:
            n.insert(0,group_label(raw))
        i+=1
    visit(result,fmt,add)
    if i!=len(calls):
        fail("GROUP_INVENTORY_MISMATCH")
    return list(result.items())

def extract(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    parts=pub.read_members(data)
    projected=dict(parts)
    groups=[]
    total=0
    def take(n):
        nonlocal total
        if fmt=="epub":
            raw=n.attrib.pop(ATTRIBUTE,None)
        else:
            prop=n.find("Properties")
            pair=n.find("Properties/Label/KeyValuePair")
            if prop is None or pair is None or pair.get("Key")!=KEY:
                fail("MISSING_GROUP_METADATA")
            raw=pair.get("Value")
            if raw is None or not pub.same(prop,group_label(raw)):
                fail("UNSUPPORTED_GROUP_LABEL")
            n.remove(prop)
        g=load_group(raw)
        groups.append(g)
        total+=len(g["targets"])
        if len(groups)>128 or total>MAX_TARGETS:
            fail("RESOURCE_LIMIT")
    visit(projected,fmt,take)
    return groups,pub.office.archive(projected.items()),parts

def restore(model,groups):
    if len(model["citations"])!=len(groups):
        fail("GROUP_INVENTORY_MISMATCH")
    calls=[]
    for i,(c,g) in enumerate(zip(model["citations"],groups),1):
        if (g["ordinal"],g["owner"],g["offset"],g["targets"][0],g["labelDigest"])!=(
                i,c["owner"],c["offset"],c["target"],pub.ref.digest(c["label"].encode("utf-8"))):
            fail("GROUP_ANCHOR_BINDING_MISMATCH")
        calls.append(dict(owner=c["owner"],offset=c["offset"],targets=g["targets"],label=c["label"]))
    return validate(dict(records=model["records"],bibliography=model["bibliography"],citations=calls))

def encode(model,fmt):
    return pub.office.archive(members(model,fmt))

def decode(data,fmt):
    groups,package,parts=extract(data,fmt)
    model=restore(structured.decode(package,fmt),groups)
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
    # Reconcile the original group source inventory with native primary
    # hyperlink, bibliography and lexical observations in the base profile.
    model=decode(data,fmt)
    groups,package,_=extract(data,fmt)
    observed=restore(structured.observe(package,fmt),groups)
    if observed!=model:
        fail("GROUP_OBSERVATION_MISMATCH")
    return observed

def compare(a,b):
    report=structured.compare(primary(a),primary(b))
    for ident,keys in (("citation-group-target-order",("owner","targets")),
                       ("citation-group-boundaries",("owner","offset","targets")),
                       ("citation-group-labels",("owner","offset","label"))):
        report["checks"].append(dict(id=ident,outcome="pass" if
            [tuple(c[k] for k in keys) for c in a["citations"]]==[tuple(c[k] for k in keys) for c in b["citations"]] else "fail"))
    ok=all(c["outcome"]!="fail" for c in report["checks"])
    report.update(outcome="indeterminate" if ok else "fail",fixtureOutcome="pass" if ok else "fail")
    return report

def run(source,sf,tf):
    if sf not in FORMATS or tf not in FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    model=decode(source,sf)
    intermediate=structured.dump(model).encode()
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
                targetCount=sum(len(c["targets"]) for c in model["citations"]),
                forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(intermediate),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
                diagnostics=["RESTRICTED_PUBLICATION_GROUPED_CITATION_FIXTURE_ONLY","SECONDARY_TARGETS_METADATA_ONLY",
                             "GROUP_METADATA_NOT_NATIVE_MULTI_TARGET_HYPERLINK","LABEL_DIGEST_NOT_METADATA_AUTHENTICATION",
                             "LOCATORS_AFFIXES_AND_STYLE_RENDERING_UNVERIFIED","NATIVE_APPLICATION_METADATA_RETENTION_NOT_TESTED",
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
