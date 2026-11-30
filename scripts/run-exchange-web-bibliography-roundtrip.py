"""Restricted plain bibliography and single-target citation JATS/HTML fixtures."""
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("web",Path(__file__).with_name("run-exchange-web-note-roundtrip.py"))
web=importlib.util.module_from_spec(spec)
spec.loader.exec_module(web)
body,ref,refs,html=web.body,web.ref,web.refs,web.html
PROFILE="urn:omi:profile:reference-web-bibliography-roundtrip:0.1.0"
FORMATS,EXT=web.FORMATS,web.EXT

def fail(code="UNSUPPORTED_BIBLIOGRAPHY_FIXTURE"):
    raise body.ReviewError(code)

def validate(model):
    if not isinstance(model,dict) or set(model)!={"paragraphs","bibliography","citations"}:
        fail()
    rows=ref.check_rows(model["paragraphs"])
    entries=model["bibliography"]
    calls=model["citations"]
    if not isinstance(entries,list) or not 1<=len(entries)<=128 or not isinstance(calls,list) or len(calls)>256:
        fail("RESOURCE_LIMIT")
    ref.check_rows(entries)
    owners={r["id"]:(i,r["text"]) for i,r in enumerate(rows)}
    targets={r["id"] for r in entries}
    if set(owners)&targets:
        fail("DUPLICATE_IDENTITY")
    total=0
    for row in rows+entries:
        value=row["text"]
        if not value or any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF or ord(c) in (0xFFFE,0xFFFF) for c in value):
            fail("UNSUPPORTED_FIXTURE_TEXT")
        total+=len(value)
    last=(-1,-1)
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
    if total>ref.MAX_TOTAL:
        fail("RESOURCE_LIMIT")
    return model

def encode(model,fmt):
    validate(model)
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    root=web.parse(ref.encode_native(model["paragraphs"],fmt),fmt)
    main=root.find("body")
    for p,row in zip(main,model["paragraphs"]):
        p.text=None
        previous=None
        cursor=0
        for c in model["citations"]:
            if c["owner"]!=row["id"]:
                continue
            chunk=row["text"][cursor:c["offset"]]
            if previous is None:
                p.text=chunk
            else:
                previous.tail=chunk
            attrs={"ref-type":"bibr","rid":c["target"]} if fmt=="jats" else {"role":"doc-biblioref","href":"#"+c["target"]}
            previous=ET.SubElement(p,"xref" if fmt=="jats" else "a",attrs)
            previous.text=c["label"]
            cursor=c["offset"]
        if previous is None:
            p.text=row["text"]
        else:
            previous.tail=row["text"][cursor:]
    if fmt=="jats":
        container=ET.SubElement(ET.SubElement(root,"back"),"ref-list")
        for r in model["bibliography"]:
            n=ET.SubElement(container,"ref",{"id":r["id"],body.X+"lang":r["language"]})
            ET.SubElement(n,"mixed-citation").text=r["text"]
    else:
        container=ET.SubElement(ET.SubElement(main,"section",{"role":"doc-bibliography"}),"ol")
        for r in model["bibliography"]:
            ET.SubElement(container,"li",{"id":r["id"],"lang":r["language"],"role":"doc-biblioentry"}).text=r["text"]
    data=(b"<!doctype html>" if fmt=="html" else b"")+ET.tostring(root,encoding="utf-8",short_empty_elements=False)
    if len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    return data

def scan_xml(root,fmt):
    rows,entries,calls=[],[],[]
    lang=body.X+"lang" if fmt=="jats" else "lang"
    path="back/ref-list/ref" if fmt=="jats" else "body/section/ol/li"
    for n in root.findall(path):
        value=n.find("mixed-citation") if fmt=="jats" else n
        if value is None or len(value):
            fail()
        entries.append(dict(id=n.get("id"),language=n.get(lang),text=value.text or ""))
    for p in root.findall("body/p"):
        owner=p.get("id")
        text=p.text or ""
        for c in p:
            if fmt=="jats":
                if c.tag!="xref" or c.get("ref-type")!="bibr":
                    fail()
                target=c.get("rid")
            else:
                if c.tag!="a" or c.get("role")!="doc-biblioref" or not c.get("href","").startswith("#"):
                    fail()
                target=c.get("href")[1:]
            if len(c):
                fail()
            calls.append(dict(owner=owner,offset=len(text),target=target,label=c.text or ""))
            text+=c.tail or ""
        rows.append(dict(id=owner,language=p.get(lang),text=text))
    return dict(paragraphs=rows,bibliography=entries,citations=calls)

def decode(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    root=web.parse(data,fmt)
    model=validate(scan_xml(root,fmt))
    if not web.same(root,web.parse(encode(model,fmt),fmt)):
        fail()
    return model

def observe(data,fmt):
    # Reconcile the independent native inventory with a separate anchor/label
    # walk. Repeated occurrences are retained, not collapsed to endpoint sets.
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    try:
        if fmt=="jats":
            report=refs.observe(data,"jats")
            if "UNRESOLVED_REFERENCE" in report["diagnostics"]:
                fail("UNRESOLVED_CITATION")
            entries=[dict(id=r["id"].split(":",1)[1],text=r["text"],language=r["language"]) for r in report["records"] if r["kind"]=="bibliography"]
            links=[(c["sourceId"],c["targetId"].split(":",1)[1]) for c in report["calls"] if c["kind"]=="bibliography"]
            blocks=body.extract(data,"jats")["snapshot"]["blocks"]
            model=scan_xml(web.parse(data,fmt),fmt)
        else:
            report=html.observe(data)
            if any(d in report["diagnostics"] for d in ("UNRESOLVED_FRAGMENT","REFERENCE_ROLE_MISMATCH")):
                fail("UNRESOLVED_CITATION")
            entries=[dict(id=r["id"],text=r["text"],language=r["language"]) for r in report["items"] if r["kind"]=="bibliography"]
            links=[(report["blocks"][c["sourceBlockIndex"]]["id"],c["targetId"]) for c in report["links"] if c["kind"]=="citation" and c["sourceBlockIndex"] is not None]
            blocks=report["blocks"]
            parser=html.RestrictedParser()
            parser.feed(data.decode("utf-8"))
            parser.close()
            root=next(n for n in parser.root.children if isinstance(n,html.Node) and n.tag=="html")
            main=next(n for n in root.children if isinstance(n,html.Node) and n.tag=="body")
            rows,calls=[],[]
            for p in main.children:
                if not isinstance(p,html.Node) or p.tag!="p":
                    continue
                text=""
                owner=p.attrs.get("id")
                for c in p.children:
                    if isinstance(c,str):
                        text+=c
                    else:
                        if c.tag!="a" or c.attrs.get("role")!="doc-biblioref" or not c.attrs.get("href","").startswith("#") or any(not isinstance(x,str) for x in c.children):
                            fail()
                        calls.append(dict(owner=owner,offset=len(text),target=c.attrs["href"][1:],label="".join(c.children)))
                rows.append(dict(id=owner,language=p.attrs.get("lang"),text=text))
            model=dict(paragraphs=rows,bibliography=entries,citations=calls)
    except (refs.body.ReviewError,html.body.ReviewError) as exc:
        fail(str(exc))
    validate(model)
    if entries!=model["bibliography"] or links!=[(c["owner"],c["target"]) for c in model["citations"]]:
        fail("CITATION_OBSERVATION_MISMATCH")
    expected=[]
    for row in model["paragraphs"]:
        visible=[]
        cursor=0
        for c in model["citations"]:
            if c["owner"]==row["id"]:
                visible.extend((row["text"][cursor:c["offset"]],c["label"]))
                cursor=c["offset"]
        visible.append(row["text"][cursor:])
        expected.append((row["id"],row["language"],"".join(visible)))
    if [(b["id"],b["language"],b["text"]) for b in blocks]!=expected:
        fail("CITATION_TEXT_EVIDENCE_MISMATCH")
    return model

def compare(a,b):
    def select(m,group,keys):
        return [tuple(n[k] for k in keys) for n in m[group]]
    checks=[]
    for name,group,keys in (
        ("paragraph-order","paragraphs",("id",)),
        ("paragraph-text","paragraphs",("id","text")),
        ("paragraph-language","paragraphs",("id","language")),
        ("bibliography-order","bibliography",("id",)),
        ("bibliography-text","bibliography",("id","text")),
        ("bibliography-language","bibliography",("id","language")),
        ("citation-target-order","citations",("owner","target")),
        ("citation-anchor-order","citations",("owner","offset","target")),
        ("citation-labels","citations",("owner","target","label"))):
        checks.append(dict(id=name,outcome="pass" if select(a,group,keys)==select(b,group,keys) else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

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
                diagnostics=["RESTRICTED_PLAIN_BIBLIOGRAPHY_FIXTURE_ONLY","STRUCTURED_METADATA_AND_GROUPED_CITATIONS_UNVERIFIED",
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
