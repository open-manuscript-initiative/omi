"""Restricted DOCX/ODT bibliography citations within formatted notes."""
import copy
import importlib.util
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("combined",Path(__file__).with_name("run-exchange-integrated-office-roundtrip.py"))
base=importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
notes,bib,body,ref=base.notes,base.bib,base.body,base.ref
W,T,M=base.W,base.T,base.M
MODEL="urn:omi:profile:reference-integrated-office-note-citation-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-office-note-citations:0.1.0"
SIDE="omi-note-citation-groups.xml"
NS="{urn:omi:profile:office-note-citation-groups:0.1.0}"
ERRORS=base.ERRORS+(notes.multi.body.ReviewError,bib.contributors.body.ReviewError)

def fail(code):
    raise body.ReviewError(code)

def identity(n):
    return n["kind"][0]+n["id"]

def primary(model):
    return dict(profile=base.MODEL,**{k:model[k] for k in ("paragraphs","notes","bibliography","citations","callOrder")})

def dump(model):
    raw=json.dumps(model,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode()
    if len(raw)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    return raw

def validate(model):
    if not isinstance(model,dict) or set(model)!={"profile","paragraphs","notes","bibliography","citations","callOrder","noteCitations"} or model["profile"]!=MODEL:
        fail("INVALID_NOTE_CITATION_MODEL")
    base.validate(primary(model))
    calls=model["noteCitations"]
    if not isinstance(calls,list) or len(calls)+len(model["callOrder"])>256:
        fail("RESOURCE_LIMIT")
    lookup={identity(n):(i,n) for i,n in enumerate(model["notes"])}
    targets={r["id"] for r in model["bibliography"]}
    total=sum(len(c["targets"]) for c in model["citations"])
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
        if total>256:
            fail("RESOURCE_LIMIT")
    dump(model)
    return model

def context(calls):
    root=ET.Element(NS+"groups",{"profile":PROFILE})
    for i,c in enumerate(calls,1):
        n=ET.SubElement(root,NS+"group",{"ordinal":str(i),"noteId":c["noteId"],
                    "paragraph":str(c["paragraph"]),"offset":str(c["offset"])})
        for target in c["targets"]:
            ET.SubElement(n,NS+"target",{"id":target})
    return root

def read_context(raw):
    root=base.parse(raw)
    if root.tag!=NS+"groups" or root.attrib!={"profile":PROFILE} or len(root)>256:
        fail("INVALID_NOTE_GROUP_CONTEXT")
    rows={}
    total=0
    for i,n in enumerate(root,1):
        if (n.tag!=NS+"group" or set(n.attrib)!={"ordinal","noteId","paragraph","offset"} or
            n.get("ordinal")!=str(i) or not re.fullmatch(r"[fe][0-9]{1,9}",n.get("noteId","")) or
            not re.fullmatch(r"[1-9][0-9]{0,3}",n.get("paragraph","")) or
            not re.fullmatch(r"0|[1-9][0-9]{0,6}",n.get("offset",""))):
            fail("INVALID_NOTE_GROUP_CONTEXT")
        targets=[t.get("id") for t in n]
        if (not 1<=len(targets)<=16 or any(t.tag!=NS+"target" or set(t.attrib)!={"id"} for t in n) or
            not all(isinstance(t,str) and bib.base.TAG.fullmatch(t) for t in targets) or len(set(targets))!=len(targets)):
            fail("INVALID_NOTE_GROUP_CONTEXT")
        total+=len(targets)
        if total>256:
            fail("RESOURCE_LIMIT")
        rows.setdefault((n.get("noteId"),int(n.get("paragraph"))),[]).append(
            dict(offset=int(n.get("offset")),targets=targets))
    return rows

def append_text(p,text,marks,fmt):
    if not text:
        return
    chunk=notes.paragraph(fmt,[dict(text=text,marks=marks)])
    if fmt=="odt" and chunk.text:
        if len(p):
            p[-1].tail=(p[-1].tail or "")+chunk.text
        else:
            p.text=(p.text or "")+chunk.text
    p.extend(list(chunk))

def paragraph(runs,calls,fmt,language,marks):
    p=ET.Element(W+"p" if fmt=="docx" else T+"p")
    boundaries=[]
    end=0
    for r in runs:
        boundaries.append((end,end+len(r["text"]),r))
        end+=len(r["text"])
    def segment(start,stop):
        for a,b,r in boundaries:
            lo,hi=max(a,start),min(b,stop)
            if lo<hi:
                append_text(p,r["text"][lo-a:hi-a],r["marks"],fmt)
    cursor=0
    for c in calls:
        segment(cursor,c["offset"])
        if fmt=="docx":
            field=ET.SubElement(p,W+"fldSimple",{W+"instr":bib.instruction(c["targets"])})
            bib.base.word_run(field,language,c["label"])
        else:
            for i,target in enumerate(c["targets"]):
                n=ET.SubElement(p,T+"bibliography-mark",marks[target])
                n.text=c["label"] if i==0 else None
        cursor=c["offset"]
    segment(cursor,end)
    return p

def members(model,fmt):
    validate(model)
    result=base.members(primary(model),fmt)
    lookup={}
    for c in model["noteCitations"]:
        lookup.setdefault((c["noteId"],c["paragraph"]),[]).append(c)
    values={identity(n):n for n in model["notes"]}
    langs={p["id"]:p["language"] for p in model["paragraphs"]}
    marks={}
    if fmt=="odt":
        root=base.parse(result["content.xml"])
        for p in base.paragraphs(root,fmt):
            for n in p.findall(T+"bibliography-mark"):
                marks[n.get(T+"identifier")]=dict(n.attrib)
    roots={}
    for path,root,(kind,ident),container in notes.multi.note_nodes(result,fmt):
        key=kind[0]+ident
        n=values[key]
        for i,runs in enumerate(n["paragraphs"],1):
            calls=lookup.get((key,i))
            if calls:
                container.remove(container[i-1])
                container.insert(i-1,paragraph(runs,calls,fmt,langs[n["owner"]],marks))
        roots[path]=root
    for path,root in roots.items():
        result[path]=bib.base.xml(root)
    if fmt=="odt":
        result[SIDE]=bib.base.xml(context(model["noteCitations"]))
        manifest=base.parse(result[base.MANIFEST])
        ET.SubElement(manifest,M+"file-entry",{M+"full-path":SIDE,M+"media-type":"text/xml"})
        result[base.MANIFEST]=bib.base.xml(manifest)
    return result

def encode(model,fmt):
    if fmt not in base.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    return base.office.archive(members(model,fmt).items())

def read(data,fmt):
    if fmt=="docx":
        return base.read(data,fmt)
    if fmt!="odt":
        fail("UNSUPPORTED_ROUTE")
    # Use the established bounded ZIP reader and exact package inventory.
    import io
    import zipfile
    required=bib.base.PARTS["odt"]+base.SIDES+(SIDE,)
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    parts=body.package(data,required)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if set(z.namelist())!=set(required):
            fail("UNSUPPORTED_PACKAGE_PART")
        i=z.infolist()[0]
        if i.filename!="mimetype" or i.compress_type!=zipfile.ZIP_STORED or i.extra:
            fail("UNSUPPORTED_ODT_MIMETYPE_ENTRY")
    return {k:parts[k] for k in required}

def scan(p,fmt,key,ordinal,styles,groups):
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
    if fmt=="odt":
        text(p.text,[])
    children=list(p)
    i=0
    while i<len(children):
        n=children[i]
        if fmt=="docx" and n.tag==W+"fldSimple":
            ids=bib.parse_instruction(n.get(W+"instr"))
            t=n.find(W+"r/"+W+"t")
            if t is None:
                fail("INVALID_NOTE_CITATION_FIELD")
            label=t.text or ""
            batch=[n]
        elif fmt=="odt" and n.tag==T+"bibliography-mark":
            if len(calls)>=len(groups):
                fail("NOTE_GROUP_INVENTORY_MISMATCH")
            group=groups[len(calls)]
            ids=group["targets"]
            batch=children[i:i+len(ids)]
            if (group["offset"]!=offset or len(batch)!=len(ids) or
                any(x.tag!=T+"bibliography-mark" or len(x) for x in batch) or
                [x.get(T+"identifier") for x in batch]!=ids or
                any(x.tail for x in batch[:-1]) or any(x.text for x in batch[1:])):
                fail("NONCONTIGUOUS_OR_MISMATCHED_NOTE_GROUP")
            label=n.text or ""
        else:
            wrapper=ET.Element(W+"p" if fmt=="docx" else T+"p")
            clone=copy.deepcopy(n)
            clone.tail=None
            wrapper.append(clone)
            for r in notes.read_runs(wrapper,fmt,styles):
                text(r["text"],r["marks"])
            if fmt=="odt":
                text(n.tail,[])
            i+=1
            continue
        calls.append(dict(noteId=key,paragraph=ordinal,offset=offset,targets=ids,label=label))
        if len(calls)>256:
            fail("RESOURCE_LIMIT")
        if fmt=="odt":
            text(batch[-1].tail,[])
        i+=len(batch)
    if fmt=="odt" and len(calls)!=len(groups):
        fail("NOTE_GROUP_INVENTORY_MISMATCH")
    return runs,calls

def project(data,fmt):
    parts=read(data,fmt)
    projected=dict(parts)
    groups=read_context(parts[SIDE]) if fmt=="odt" else {}
    styles=notes.style_inventory(base.parse(parts["content.xml"])) if fmt=="odt" else {}
    roots={}
    calls=[]
    for path,root,(kind,ident),container in notes.multi.note_nodes(parts,fmt):
        key=kind[0]+ident
        for i,p in enumerate(list(container),1):
            runs,found=scan(p,fmt,key,i,styles,groups.pop((key,i),[]))
            calls.extend(found)
            if len(calls)>256:
                fail("RESOURCE_LIMIT")
            if found:
                container.remove(p)
                container.insert(i-1,notes.paragraph(fmt,runs))
        roots[path]=root
    if groups:
        fail("ORPHAN_NOTE_GROUP_CONTEXT")
    for path,root in roots.items():
        projected[path]=bib.base.xml(root)
    if fmt=="odt":
        projected.pop(SIDE)
        manifest=base.parse(projected[base.MANIFEST])
        found=[n for n in manifest if n.get(M+"full-path")==SIDE]
        if len(found)!=1 or found[0].get(M+"media-type")!="text/xml":
            fail("INVALID_NOTE_GROUP_MANIFEST")
        manifest.remove(found[0])
        projected[base.MANIFEST]=bib.base.xml(manifest)
    return parts,base.office.archive(projected.items()),calls

def reconstruct(model,calls):
    # Word stores footnotes/endnotes in distinct parts. Stable sort by
    # actual note call order, then paragraph/offset, retaining tie order.
    order={identity(n):i for i,n in enumerate(model["notes"])}
    if any(c["noteId"] not in order for c in calls):
        fail("INVALID_NOTE_CITATION_OWNER")
    calls=sorted(calls,key=lambda c:(order[c["noteId"]],c["paragraph"],c["offset"]))
    return validate(dict(model,profile=MODEL,noteCitations=calls))

def decode(data,fmt):
    try:
        parts,projected,calls=project(data,fmt)
        model=reconstruct(base.decode(projected,fmt),calls)
        expected=members(model,fmt)
        if set(expected)!=set(parts):
            fail("UNSUPPORTED_PACKAGE_PART")
        for path,raw in parts.items():
            value=expected[path]
            if isinstance(value,str):
                value=value.encode()
            if path=="mimetype":
                if value!=raw:
                    fail("INVALID_PACKAGE_TYPE")
            elif not bib.base.same(base.parse(raw),base.parse(value)):
                fail("UNSUPPORTED_NOTE_CITATION_STRUCTURE")
        return model
    except ERRORS as exc:
        fail(str(exc))

def observe(data,fmt):
    decoded=decode(data,fmt)
    try:
        _,projected,calls=project(data,fmt)
        model=reconstruct(base.observe(projected,fmt),calls)
    except ERRORS as exc:
        fail(str(exc))
    if model!=decoded:
        fail("NOTE_CITATION_OBSERVATION_MISMATCH")
    return model

def reading_order(model):
    groups={}
    for i,c in enumerate(model["noteCitations"],1):
        groups.setdefault(c["noteId"],[]).append(i)
    order=[]
    for c in model["callOrder"]:
        if c["kind"]=="citation":
            order.append(dict(scope="body",index=c["index"]))
        else:
            key=identity(model["notes"][c["index"]-1])
            order.extend(dict(scope="note",index=i) for i in groups.get(key,[]))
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
    intermediate=dump(model)
    target=encode(json.loads(intermediate),tf)
    returned=encode(decode(target,tf),sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":intermediate,"target."+tf:target,"returned."+sf:returned}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,forward=forward,backward=backward,roundTrip=roundtrip,
                noteCitationCount=len(model["noteCitations"]),logicalCitationOrder=reading_order(model),
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),
                               target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_OFFICE_NOTE_INTERNAL_CITATIONS","ODT_NOTE_GROUP_CONTEXT_REQUIRED",
                             "BODY_CITATIONS_MUST_COVER_ALL_RECORDS","WORD_CACHED_LABEL_LANGUAGE_INHERITED_FROM_OWNER",
                             "COMPONENT_OBSERVERS_ON_PROJECTED_PACKAGES","LOGICAL_ORDER_NOT_CSL_NOTE_NUMBERING",
                             "NATIVE_FIELD_REFRESH_NOT_TESTED","NATIVE_STANDARD_VALIDATION_NOT_RUN",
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
        for name,value in files.items():
            with (out/name).open("xb") as f:
                f.write(value)
        with (out/"report.json").open("xb") as f:
            f.write(dump(report))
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
