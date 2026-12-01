"""Combined JATS/HTML reference document with notes and grouped citations."""
import copy
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("integrated",Path(__file__).with_name("run-exchange-integrated-document.py"))
integrated=importlib.util.module_from_spec(spec)
spec.loader.exec_module(integrated)
notes,bib,body,ref=integrated.notes,integrated.biblio,integrated.body,integrated.ref
web=notes.web
PROFILE="urn:omi:profile:reference-integrated-web-roundtrip:0.1.0"
FORMATS=web.FORMATS
EXT=web.EXT
def fail(code):
    raise body.ReviewError(code)

def serialize(root,fmt):
    return notes.multi.serialize(root,fmt)

def parse(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    return web.parse(data,fmt)

def kind(tag,attrs,fmt):
    if fmt=="jats" and tag=="xref":
        result={"fn":"note","bibr":"citation"}.get(attrs.get("ref-type"))
    elif fmt=="html" and tag=="a":
        result={"doc-noteref":"note","doc-biblioref":"citation"}.get(attrs.get("role"))
    else:
        result=None
    if result is None:
        fail("UNSUPPORTED_INTEGRATED_INLINE")
    return result

def encode(model,fmt):
    integrated.validate(model)
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    nm,bm=integrated.component_models(model)
    root=parse(notes.encode(nm,fmt),fmt)
    try:
        br=parse(bib.encode(bm,fmt),fmt)
    except bib.body.ReviewError as exc:
        fail(str(exc))
    # Preserve exact component-generated definitions and native call markup.
    # Only the shared paragraph body is assembled in mixed occurrence order.
    calls={"note":[copy.deepcopy(n) for p in root.findall("body/p") for n in p],
           "citation":[copy.deepcopy(n) for p in br.findall("body/p") for n in p]}
    if fmt=="jats":
        root.find("back").append(copy.deepcopy(br.find("back/ref-list")))
    else:
        root.find("body").append(copy.deepcopy(br.find("body/section")))
    ordered={}
    for c in model["callOrder"]:
        k,i=c["kind"],c["index"]-1
        row=model["notes" if k=="note" else "citations"][i]
        ordered.setdefault(row["owner"],[]).append((row["offset"],calls[k][i]))
    for p,row in zip(root.findall("body/p"),model["paragraphs"]):
        for n in list(p):
            p.remove(n)
        cursor=0
        prev=None
        for offset,n in ordered.get(row["id"],[]):
            chunk=row["text"][cursor:offset]
            if prev is None:
                p.text=chunk
            else:
                prev.tail=chunk
            n.tail=None
            p.append(n)
            prev=n
            cursor=offset
        if prev is None:
            p.text=row["text"]
        else:
            prev.tail=row["text"][cursor:]
    return serialize(root,fmt)

def split(data,fmt):
    root=parse(data,fmt)
    main=root.find("body")
    if main is None:
        fail("MISSING_DOCUMENT_BODY")
    order=[]
    count={"note":0,"citation":0}
    for p in main.findall("p"):
        for n in p:
            k=kind(n.tag,n.attrib,fmt)
            count[k]+=1
            if len(n) or len(order)>=256:
                fail("UNSUPPORTED_INTEGRATED_INLINE")
            order.append(dict(kind=k,index=count[k]))
    output=[]
    for keep in ("note","citation"):
        node=copy.deepcopy(root)
        main=node.find("body")
        for p in main.findall("p"):
            prev=None
            for n in list(p):
                if kind(n.tag,n.attrib,fmt)==keep:
                    prev=n
                    continue
                # A removed anchor's label is not body text. Its tail is.
                if prev is None:
                    p.text=(p.text or "")+(n.tail or "")
                else:
                    prev.tail=(prev.tail or "")+(n.tail or "")
                p.remove(n)
        if fmt=="jats":
            back=node.find("back")
            if back is None:
                fail("MISSING_REFERENCE_DEFINITIONS")
            remove="ref-list" if keep=="note" else "fn-group"
            for n in back.findall(remove):
                back.remove(n)
        else:
            remove="section" if keep=="note" else "aside"
            for n in main.findall(remove):
                main.remove(n)
        output.append(serialize(node,fmt))
    return order,output

def combine(nm,bm,order):
    if nm["paragraphs"]!=bm["paragraphs"]:
        fail("COMPONENT_BODY_MISMATCH")
    return integrated.validate(dict(profile=integrated.PROFILE,paragraphs=nm["paragraphs"],
        notes=nm["notes"],bibliography=bm["bibliography"],citations=bm["citations"],callOrder=order))

def decode(data,fmt):
    order,(n,b)=split(data,fmt)
    try:
        model=combine(notes.decode(n,fmt),bib.decode(b,fmt),order)
    except bib.body.ReviewError as exc:
        fail(str(exc))
    # Strictly reject anything discarded by the component projection.
    if not web.same(parse(data,fmt),parse(encode(model,fmt),fmt)):
        fail("UNSUPPORTED_COMBINED_NATIVE_STRUCTURE")
    return model

def expected(model,fmt):
    links=[]
    visible=[]
    records={}
    calls={}
    for n in model["notes"]:
        ident=n["kind"][0]+n["id"]
        records[("note",ident)]=("\n" if fmt=="jats" else "").join(
            "".join(r["text"] for r in p) for p in n["paragraphs"])
    for r in model["bibliography"]:
        records[("citation",r["id"])]=bib.base.lexical(r)
    for c in model["callOrder"]:
        k=c["kind"]
        n=model["notes" if k=="note" else "citations"][c["index"]-1]
        targets=[n["kind"][0]+n["id"]] if k=="note" else n["targets"] if fmt=="jats" else n["targets"][:1]
        label=n["id"] if k=="note" else n["label"]
        links.extend((n["owner"],k,t) for t in targets)
        calls.setdefault(n["owner"],[]).append((n["offset"],label))
    for p in model["paragraphs"]:
        text=p["text"]
        cursor=0
        chunks=[]
        for offset,label in calls.get(p["id"],[]):
            chunks.extend((text[cursor:offset],label))
            cursor=offset
        chunks.append(text[cursor:])
        visible.append((p["id"],p["language"],"".join(chunks)))
    return links,records,visible

def observe(data,fmt):
    # Component semantic observers independently verify marks and records.
    # The unmodified combined native source is also checked; projected
    # documents alone cannot prove mixed anchor order or visible text.
    order,(n,b)=split(data,fmt)
    try:
        model=combine(integrated.observe_notes(n,fmt),bib.observe(b,fmt),order)
        if fmt=="jats":
            report=web.refs.observe(data,"jats")
            if "UNRESOLVED_REFERENCE" in report["diagnostics"]:
                fail("UNRESOLVED_COMBINED_REFERENCE")
            links=[(c["sourceId"],"note" if c["kind"]=="note" else "citation",c["targetId"].split(":",1)[1]) for c in report["calls"]]
            records={("note" if r["kind"]=="note" else "citation",r["id"].split(":",1)[1]):r["text"] for r in report["records"]}
            blocks=body.extract(data,"jats")["snapshot"]["blocks"]
        else:
            report=web.html.observe(data)
            if set(report["diagnostics"])&{"UNRESOLVED_FRAGMENT","REFERENCE_ROLE_MISMATCH"}:
                fail("UNRESOLVED_COMBINED_REFERENCE")
            blocks=report["blocks"]
            links=[(blocks[c["sourceBlockIndex"]]["id"],c["kind"],c["targetId"]) for c in report["links"]]
            records={("note" if r["kind"]=="note" else "citation",r["id"]):r["text"] for r in report["items"]}
        visible=[(p["id"],p["language"],p["text"]) for p in blocks]
    except (bib.body.ReviewError,web.refs.body.ReviewError,web.html.body.ReviewError) as exc:
        fail(str(exc))
    if (links,records,visible)!=expected(model,fmt):
        fail("COMBINED_NATIVE_OBSERVATION_MISMATCH")
    return model

def compare(a,b):
    # Compare independently observed fields including cross-kind ordering.
    checks=[]
    for name,key in (("paragraphs","paragraphs"),("formatted-notes","notes"),
                     ("structured-bibliography","bibliography"),("grouped-citations","citations"),
                     ("mixed-occurrence-order","callOrder")):
        checks.append(dict(id=name,outcome="pass" if a[key]==b[key] else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in FORMATS or tf not in FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    model=decode(source,sf)
    intermediate=integrated.dump(model)
    target=encode(integrated.read(intermediate),tf)
    returned=encode(decode(target,tf),sf)
    decode(returned,sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    if a!=model:
        fail("INTEGRATED_DECODER_OBSERVER_MISMATCH")
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":intermediate,"target."+EXT[tf]:target,"returned."+EXT[sf]:returned}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),
                               target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_COMBINED_JATS_HTML_FIXTURE_ONLY","PROFILE_SPECIFIC_NOTE_CLASS",
                             "HTML_SECONDARY_TARGETS_METADATA_ONLY","CITATIONS_INSIDE_NOTES_NOT_SUPPORTED",
                             "NATIVE_STANDARD_VALIDATION_NOT_RUN","NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"])
    return report,files

def main():
    if len(sys.argv)!=5:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        _,sf,tf,src,dest=sys.argv
        with Path(src).open("rb") as f:
            source=f.read(body.MAX_BYTES+1)
        report,files=run(source,sf,tf)
        out=Path(dest)
        out.mkdir()
        for name,raw in files.items():
            with (out/name).open("xb") as f:
                f.write(raw)
        with (out/"report.json").open("xb") as f:
            f.write(integrated.dump(report))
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
