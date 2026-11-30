"""Bounded grouped citation reference round trips; not a citation formatter."""
import importlib.util
import json
import sys
from pathlib import Path

spec=importlib.util.spec_from_file_location("contributors",Path(__file__).with_name("run-exchange-web-contributor-bibliography-roundtrip.py"))
base=importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
web,body,ref,refs,html=base.web,base.body,base.ref,base.refs,base.html
FORMATS,EXT=base.FORMATS,base.EXT
PROFILE="urn:omi:profile:reference-web-grouped-citation-roundtrip:0.1.0"
ATTRIBUTE="data-omi-citation-targets"
MAX_GROUP=16
MAX_TARGETS=256

def fail(code="UNSUPPORTED_GROUPED_CITATION"):
    raise body.ReviewError(code)

def primary(model):
    return dict(paragraphs=model["paragraphs"],bibliography=model["bibliography"],citations=[
        dict(owner=c["owner"],offset=c["offset"],target=c["targets"][0],label=c["label"]) for c in model["citations"]])

def validate(model):
    if not isinstance(model,dict) or set(model)!={"paragraphs","bibliography","citations"} or not isinstance(model["citations"],list):
        fail()
    if not isinstance(model["bibliography"],list) or len(model["bibliography"])>128 or len(model["citations"])>MAX_TARGETS:
        fail("RESOURCE_LIMIT")
    targets=set()
    for r in model["bibliography"]:
        if not isinstance(r,dict) or not isinstance(r.get("id"),str):
            fail()
        targets.add(r["id"])
    total=0
    for c in model["citations"]:
        if not isinstance(c,dict) or set(c)!={"owner","offset","targets","label"}:
            fail()
        ids=c["targets"]
        if not isinstance(ids,list) or not 1<=len(ids)<=MAX_GROUP or not all(isinstance(x,str) for x in ids):
            fail("INVALID_CITATION_GROUP")
        if len(set(ids))!=len(ids):
            fail("DUPLICATE_GROUP_TARGET")
        if not set(ids)<=targets:
            fail("UNRESOLVED_CITATION")
        total+=len(ids)
        if total>MAX_TARGETS:
            fail("RESOURCE_LIMIT")
    base.validate(primary(model))
    return model

def native_calls(root):
    return [c for p in root.findall("body/p") for c in p]

def ids_from(tag,attrs,fmt):
    if fmt=="jats":
        if tag!="xref" or attrs.get("ref-type")!="bibr":
            fail()
        value=attrs.get("rid","")
    else:
        if tag!="a" or attrs.get("role")!="doc-biblioref" or not attrs.get("href","").startswith("#"):
            fail()
        value=attrs.get(ATTRIBUTE,attrs["href"][1:])
    if not isinstance(value,str):
        fail()
    ids=value.split(" ")
    if not 1<=len(ids)<=MAX_GROUP or any(not x or any(ch.isspace() for ch in x) for x in ids):
        fail("INVALID_CITATION_GROUP")
    if len(set(ids))!=len(ids):
        fail("DUPLICATE_GROUP_TARGET")
    if fmt=="html" and (attrs["href"]!="#"+ids[0] or (ATTRIBUTE in attrs and len(ids)<2)):
        fail("GROUP_PRIMARY_MISMATCH")
    return ids

def encode(model,fmt):
    validate(model)
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    root=web.parse(base.encode(primary(model),fmt),fmt)
    calls=native_calls(root)
    if len(calls)!=len(model["citations"]):
        fail()
    for n,c in zip(calls,model["citations"]):
        if fmt=="jats":
            n.set("rid"," ".join(c["targets"]))
        elif len(c["targets"])>1:
            n.set(ATTRIBUTE," ".join(c["targets"]))
    return base.serialize(root,fmt)

def project(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    root=web.parse(data,fmt)
    groups=[]
    for n in native_calls(root):
        ids=ids_from(n.tag,n.attrib,fmt)
        groups.append(ids)
        if len(groups)>MAX_TARGETS or sum(map(len,groups))>MAX_TARGETS:
            fail("RESOURCE_LIMIT")
        if fmt=="jats":
            n.set("rid",ids[0])
        else:
            n.attrib.pop(ATTRIBUTE,None)
    return groups,base.serialize(root,fmt)

def restore(model,groups):
    if len(model["citations"])!=len(groups):
        fail("CITATION_OBSERVATION_MISMATCH")
    calls=[]
    for c,ids in zip(model["citations"],groups):
        if c["target"]!=ids[0]:
            fail("GROUP_PRIMARY_MISMATCH")
        calls.append(dict(owner=c["owner"],offset=c["offset"],targets=ids,label=c["label"]))
    return validate(dict(paragraphs=model["paragraphs"],bibliography=model["bibliography"],citations=calls))

def decode(data,fmt):
    groups,projected=project(data,fmt)
    model=restore(base.decode(projected,fmt),groups)
    if not web.same(web.parse(data,fmt),web.parse(encode(model,fmt),fmt)):
        fail()
    return model

def html_groups(data):
    parser=html.RestrictedParser()
    parser.feed(data.decode("utf-8"))
    parser.close()
    root=next(n for n in parser.root.children if isinstance(n,html.Node) and n.tag=="html")
    main=next(n for n in root.children if isinstance(n,html.Node) and n.tag=="body")
    return [(p.attrs.get("id"),ids_from(n.tag,n.attrs,"html")) for p in main.children
            if isinstance(p,html.Node) and p.tag=="p" for n in p.children if isinstance(n,html.Node)]

def observe(data,fmt):
    groups,projected=project(data,fmt)
    model=restore(base.observe(projected,fmt),groups)
    expected=[(c["owner"],target) for c in model["citations"] for target in c["targets"]]
    if fmt=="jats":
        original=refs.observe(data,"jats")
        links=[(c["sourceId"],c["targetId"].split(":",1)[1]) for c in original["calls"] if c["kind"]=="bibliography"]
        if "UNRESOLVED_REFERENCE" in original["diagnostics"] or links!=expected:
            fail("CITATION_OBSERVATION_MISMATCH")
        if body.extract(data,"jats")["snapshot"]["blocks"]!=body.extract(projected,"jats")["snapshot"]["blocks"]:
            fail("CITATION_TEXT_EVIDENCE_MISMATCH")
    else:
        original=html.observe(data)
        normalized=html.observe(projected)
        if any(d in original["diagnostics"] for d in ("UNRESOLVED_FRAGMENT","REFERENCE_ROLE_MISMATCH")):
            fail("UNRESOLVED_CITATION")
        if original["blocks"]!=normalized["blocks"] or original["items"]!=normalized["items"] or original["links"]!=normalized["links"]:
            fail("CITATION_OBSERVATION_MISMATCH")
        if html_groups(data)!=[(c["owner"],c["targets"]) for c in model["citations"]]:
            fail("CITATION_GROUP_EVIDENCE_MISMATCH")
    return model

def compare(a,b):
    result=base.compare(primary(a),primary(b))
    def select(m,keys):
        return [tuple(c[k] for k in keys) for c in m["citations"]]
    for name,keys in (("citation-group-target-order",("owner","targets")),
                      ("citation-group-boundaries",("owner","offset","targets"))):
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
                targetCount=sum(len(c["targets"]) for c in model["citations"]),
                forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_GROUPED_CITATION_FIXTURE_ONLY","HTML_SECONDARY_TARGETS_METADATA_ONLY",
                             "CITATION_STYLE_AND_RENDERING_UNVERIFIED","NATIVE_STANDARD_VALIDATION_NOT_RUN",
                             "STUDIO_ADAPTER_NOT_TESTED","NOT_CANONICAL_OMI"])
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
