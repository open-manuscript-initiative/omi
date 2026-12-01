"""Restricted JATS/HTML integrated note-internal bibliography anchors."""
import copy
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("combined",Path(__file__).with_name("run-exchange-integrated-web-roundtrip.py"))
base=importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
integrated,notes,bib,body,ref=base.integrated,base.notes,base.bib,base.body,base.ref
PROFILE="urn:omi:profile:reference-integrated-web-note-citations:0.1.0"
MODEL="urn:omi:profile:reference-integrated-note-citation-document:0.1.0"
ERRORS=(body.ReviewError,bib.body.ReviewError,integrated.body.ReviewError)

def fail(code):
    raise body.ReviewError(code)

def primary(model):
    return dict(profile=integrated.PROFILE,**{k:model[k] for k in
                ("paragraphs","notes","bibliography","citations","callOrder")})

def identity(note):
    return note["kind"][0]+note["id"]

def validate(model):
    if not isinstance(model,dict) or set(model)!={"profile","paragraphs","notes","bibliography","citations","callOrder","noteCitations"} or model["profile"]!=MODEL:
        fail("INVALID_NOTE_CITATION_MODEL")
    integrated.validate(primary(model))
    integrated.dump(model)
    calls=model["noteCitations"]
    if not isinstance(calls,list) or len(calls)>256 or len(calls)+len(model["callOrder"])>256:
        fail("RESOURCE_LIMIT")
    lookup={identity(n):(i,n) for i,n in enumerate(model["notes"])}
    targets={r["id"] for r in model["bibliography"]}
    total=sum(len(c["targets"]) for c in model["citations"])
    labels=0
    last=(-1,-1,-1)
    for c in calls:
        if not isinstance(c,dict) or set(c)!={"noteId","paragraph","offset","targets","label"} or not isinstance(c["noteId"],str) or c["noteId"] not in lookup:
            fail("INVALID_NOTE_CITATION_OWNER")
        i,n=lookup[c["noteId"]]
        p,offset=c["paragraph"],c["offset"]
        if type(p) is not int or not 1<=p<=len(n["paragraphs"]) or type(offset) is not int or not 0<=offset<=sum(len(r["text"]) for r in n["paragraphs"][p-1]):
            fail("INVALID_NOTE_CITATION_OFFSET")
        point=(i,p,offset)
        if point<last:
            fail("INVALID_NOTE_CITATION_ORDER")
        last=point
        ids=c["targets"]
        if not isinstance(ids,list) or not 1<=len(ids)<=16 or not all(isinstance(t,str) and t in targets for t in ids) or len(set(ids))!=len(ids):
            fail("INVALID_NOTE_CITATION_TARGETS")
        label=c["label"]
        if not isinstance(label,str) or not 1<=len(label)<=256 or any(ord(x)<32 or 0xD800<=ord(x)<=0xDFFF or ord(x) in (0xFFFE,0xFFFF) for x in label):
            fail("INVALID_NOTE_CITATION_LABEL")
        total+=len(ids)
        labels+=len(label)
        if total>256 or labels>ref.MAX_TOTAL:
            fail("RESOURCE_LIMIT")
    return model

def anchor(c,fmt):
    ids=c["targets"]
    if fmt=="jats":
        node=ET.Element("xref",{"ref-type":"bibr","rid":" ".join(ids)})
    else:
        node=ET.Element("a",{"role":"doc-biblioref","href":"#"+ids[0]})
        if len(ids)>1:
            node.set(bib.ATTRIBUTE," ".join(ids))
    node.text=c["label"]
    return node

def emit(p,text,marks,fmt):
    if not text:
        return
    if not marks:
        if len(p):
            p[-1].tail=(p[-1].tail or "")+text
        else:
            p.text=(p.text or "")+text
        return
    node=p
    for mark in marks:
        node=ET.SubElement(node,notes.TAGS[fmt][mark])
    node.text=text

def paragraph(runs,calls,fmt):
    # Citation labels are unformatted native anchors; a formatted text
    # run crossing a call is split into two equivalent marked fragments.
    p=ET.Element("p")
    boundaries=[]
    cursor=0
    for r in runs:
        end=cursor+len(r["text"])
        boundaries.append((cursor,end,r))
        cursor=end
    def segment(start,end):
        for a,b,r in boundaries:
            lo,hi=max(a,start),min(b,end)
            if lo<hi:
                emit(p,r["text"][lo-a:hi-a],r["marks"],fmt)
    cursor=0
    for c in calls:
        segment(cursor,c["offset"])
        p.append(anchor(c,fmt))
        cursor=c["offset"]
    segment(cursor,sum(len(r["text"]) for r in runs))
    return p

def encode(model,fmt):
    validate(model)
    root=base.parse(base.encode(primary(model),fmt),fmt)
    lookup={}
    for c in model["noteCitations"]:
        lookup.setdefault((c["noteId"],c["paragraph"]),[]).append(c)
    values={identity(n):n["paragraphs"] for n in model["notes"]}
    for (kind,ident),node in notes.multi.note_nodes(root,fmt):
        key=kind[0]+ident
        for i,runs in enumerate(values[key],1):
            calls=lookup.get((key,i))
            if calls:
                node.remove(node[i-1])
                node.insert(i-1,paragraph(runs,calls,fmt))
    return base.serialize(root,fmt)

def scan_paragraph(p,fmt,key,ordinal):
    if p.tag!="p" or p.attrib or p.tail:
        fail("UNSUPPORTED_NOTE_PARAGRAPH")
    runs,calls=[],[]
    offset=0
    def text(value,marks):
        nonlocal offset
        if not value:
            return
        if runs and runs[-1]["marks"]==marks:
            runs[-1]["text"]+=value
        else:
            runs.append(dict(text=value,marks=list(marks)))
        offset+=len(value)
    text(p.text,[])
    for n in p:
        if n.tag==("xref" if fmt=="jats" else "a"):
            if len(n):
                fail("UNSUPPORTED_NOTE_CITATION_CONTENT")
            try:
                targets=bib.ids_from(n.tag,n.attrib,fmt)
            except bib.body.ReviewError as exc:
                fail(str(exc))
            calls.append(dict(noteId=key,paragraph=ordinal,offset=offset,
                              targets=targets,label=n.text or ""))
            if len(calls)>256:
                fail("RESOURCE_LIMIT")
        else:
            # Delegate each original marked fragment to the previous
            # strict mark reader. No arbitrary nested anchors are flattened.
            wrapper=ET.Element("p")
            clone=copy.deepcopy(n)
            clone.tail=None
            wrapper.append(clone)
            for r in notes.read_runs(wrapper,fmt):
                text(r["text"],r["marks"])
        text(n.tail,[])
    return runs,calls

def project(data,fmt):
    root=base.parse(data,fmt)
    observed=[]
    for (kind,ident),node in notes.multi.note_nodes(root,fmt):
        key=kind[0]+ident
        for i,p in enumerate(list(node),1):
            runs,calls=scan_paragraph(p,fmt,key,i)
            observed.extend(calls)
            if len(observed)>256:
                fail("RESOURCE_LIMIT")
            if calls:
                node.remove(p)
                node.insert(i-1,notes.paragraph(runs,fmt))
    return base.serialize(root,fmt),observed

def reconstruct(model,calls):
    result=dict(model,profile=MODEL,noteCitations=calls)
    return validate(result)

def decode(data,fmt):
    projected,calls=project(data,fmt)
    model=reconstruct(base.decode(projected,fmt),calls)
    if not base.web.same(base.parse(data,fmt),base.parse(encode(model,fmt),fmt)):
        fail("UNSUPPORTED_NOTE_CITATION_STRUCTURE")
    return model

def observe(data,fmt):
    decoded=decode(data,fmt)
    projected,calls=project(data,fmt)
    # The previous independent observers validate the projected body,
    # formatted note text and bibliography. Note citation evidence is
    # derived from original native elements, not the projected artifacts.
    model=reconstruct(base.observe(projected,fmt),calls)
    if model!=decoded:
        fail("NOTE_CITATION_OBSERVATION_MISMATCH")
    return model

def reading_order(model):
    """Expand each note at its body call; keep scoped citation identities."""
    validate(model)
    grouped={}
    for i,c in enumerate(model["noteCitations"],1):
        grouped.setdefault(c["noteId"],[]).append(i)
    order=[]
    for c in model["callOrder"]:
        if c["kind"]=="citation":
            order.append(dict(scope="body",index=c["index"]))
        else:
            key=identity(model["notes"][c["index"]-1])
            order.extend(dict(scope="note",index=i) for i in grouped.get(key,[]))
    return order

def compare(a,b):
    checks=base.compare(primary(a),primary(b))["checks"]
    checks.extend(dict(id=k,outcome="pass" if equal else "fail") for k,equal in (
        ("note-citations",a["noteCitations"]==b["noteCitations"]),
        ("logical-citation-reading-order",reading_order(a)==reading_order(b))))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in base.FORMATS or tf not in base.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    model=decode(source,sf)
    intermediate=integrated.dump(model)
    target=encode(integrated.read(intermediate),tf)
    returned=encode(decode(target,tf),sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":intermediate,"target."+base.EXT[tf]:target,"returned."+base.EXT[sf]:returned}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,forward=forward,backward=backward,roundTrip=roundtrip,
                noteCitationCount=len(model["noteCitations"]),logicalCitationOrder=reading_order(model),
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),
                               target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_NOTE_INTERNAL_CITATIONS","CITATION_LABELS_UNFORMATTED",
                             "HTML_SECONDARY_TARGETS_METADATA_ONLY","BASE_OBSERVERS_ON_PROJECTED_DOCUMENT",
                             "LOGICAL_ORDER_NOT_CSL_NOTE_NUMBERING","NO_NATIVE_STANDARD_VALIDATION",
                             "NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"])
    return report,files

def main():
    if len(sys.argv)!=5:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        _,sf,tf,src,dest=sys.argv
        with Path(src).open("rb") as f:
            raw=f.read(body.MAX_BYTES+1)
        report,files=run(raw,sf,tf)
        out=Path(dest)
        out.mkdir()
        for name,data in files.items():
            with (out/name).open("xb") as f:
                f.write(data)
        with (out/"report.json").open("xb") as f:
            f.write(integrated.dump(report))
        print(json.dumps(report,ensure_ascii=True))
        return 0 if report["fixtureOutcome"]=="pass" else 1
    except ERRORS as exc:
        print(json.dumps({"code":str(exc)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
