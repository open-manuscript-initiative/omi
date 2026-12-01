"""Restricted EPUB/IDML note-internal grouped bibliography references."""
import copy
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("combined",Path(__file__).with_name("run-exchange-integrated-publication-roundtrip.py"))
base=importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
notes,bib,pub,body,H,E=base.notes,base.bib,base.pub,base.body,base.H,base.E
formatted,para=notes.formatted,notes.para
PROFILE="urn:omi:profile:reference-integrated-publication-note-citations:0.1.0"
MODEL="urn:omi:profile:reference-integrated-publication-note-citation-document:0.1.0"
ATTRIBUTE="data-omi-note-citation-group"
KEY="omi.note.citation.group.v1"
SOURCE="omi-note-cite-source-"
LINK="omi-note-cite-link-"
ERRORS=base.ERRORS+(formatted.body.ReviewError,para.body.ReviewError,bib.structured.body.ReviewError)

def fail(code):
    raise body.ReviewError(code)

def primary(model):
    return dict(profile=base.MODEL,**{k:model[k] for k in ("records","notes","bibliography","citations","callOrder")})

def dump(model):
    raw=json.dumps(model,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode()
    if len(raw)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    return raw

def validate(model):
    if not isinstance(model,dict) or set(model)!={"profile","records","notes","bibliography","citations","callOrder","noteCitations"} or model["profile"]!=MODEL:
        fail("INVALID_NOTE_CITATION_MODEL")
    base.validate(primary(model))
    calls=model["noteCitations"]
    if not isinstance(calls,list) or len(calls)+len(model["citations"])>128 or len(calls)+len(model["callOrder"])>256:
        fail("RESOURCE_LIMIT")
    owners={n["id"]:(i,n) for i,n in enumerate(model["notes"])}
    targets={r["id"] for r in model["bibliography"]}
    total=sum(len(c["targets"]) for c in model["citations"])
    last=(-1,-1,-1)
    for c in calls:
        if not isinstance(c,dict) or set(c)!={"noteId","paragraph","offset","targets","label"} or not isinstance(c["noteId"],str) or c["noteId"] not in owners:
            fail("INVALID_NOTE_CITATION_OWNER")
        i,n=owners[c["noteId"]]
        p,offset=c["paragraph"],c["offset"]
        if type(p) is not int or not 1<=p<=len(n["paragraphs"]) or type(offset) is not int or not 0<=offset<=sum(len(r["text"]) for r in n["paragraphs"][p-1]["runs"]):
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

def metadata(c,i):
    return dict(profile=PROFILE,ordinal=i,noteId=c["noteId"],paragraph=c["paragraph"],offset=c["offset"],
                targets=c["targets"],labelDigest=pub.ref.digest(c["label"].encode("utf-8")))

def metadata_text(c,i):
    raw=bib.structured.dump(metadata(c,i))
    if len(raw)>bib.MAX_METADATA:
        fail("RESOURCE_LIMIT")
    return raw

def link_node(c,i):
    link=ET.Element("Hyperlink",{"Self":LINK+str(i),"Source":SOURCE+str(i)})
    ET.SubElement(ET.SubElement(link,"Properties"),"Destination",{"type":"object"}).text=bib.base.PREFIX+c["targets"][0]
    return link

def anchor(c,i,fmt):
    raw=metadata_text(c,i)
    if fmt=="epub":
        n=ET.Element(H+"a",{E+"type":"biblioref","role":"doc-biblioref","href":"#"+c["targets"][0],ATTRIBUTE:raw})
        n.text=c["label"]
    else:
        n=ET.Element("HyperlinkTextSource",{"Self":SOURCE+str(i)})
        prop=ET.SubElement(n,"Properties")
        ET.SubElement(ET.SubElement(prop,"Label"),"KeyValuePair",{"Key":KEY,"Value":raw})
        ET.SubElement(n,"Content").text=c["label"]
    return n

def note_roots(parts,fmt):
    """Use one root per package member; never mistake bibliography li for notes."""
    if fmt=="epub":
        root=notes.parse(parts[base.TEXT])
        main=root.find(H+"body")
        if main is None:
            fail("MISSING_DOCUMENT_BODY")
        rows=[(n.get("id"),"footnote",n) for n in main.findall(H+"aside")]
        for s in main.findall(H+"section"):
            if s.get(E+"type")=="endnotes":
                rows.extend((n.get("id"),"endnote",n) for n in s.findall(H+"ol/"+H+"li"))
        yield base.TEXT,root,rows
        return
    paths,_=base.inventory(parts,fmt)
    for path in paths:
        root=notes.parse(parts[path])
        story=root.find("Story")
        owner=story.get("Self")
        rows=[(owner+"-f"+str(i),"footnote",n) for i,n in enumerate(
            story.findall("ParagraphStyleRange/CharacterStyleRange/Footnote"),1)]
        yield path,root,rows
    root=notes.parse(parts[base.END])
    yield base.END,root,[(n.get("SourceEndnote"),"endnote",n) for n in root.findall("Story/ParagraphStyleRange/EndnoteRange")]

def fragments(runs,calls):
    bounds=[]
    end=0
    for r in runs:
        bounds.append((end,end+len(r["text"]),r))
        end+=len(r["text"])
    def segment(start,stop):
        for a,b,r in bounds:
            lo,hi=max(a,start),min(b,stop)
            if lo<hi:
                yield "text",dict(text=r["text"][lo-a:hi-a],marks=r["marks"])
    cursor=0
    for i,c in calls:
        yield from segment(cursor,c["offset"])
        yield "citation",(i,c)
        cursor=c["offset"]
    yield from segment(cursor,end)

def emit_xhtml(p,r):
    chunk=formatted.xhtml_p([r])
    if chunk.text:
        if len(p):
            p[-1].tail=(p[-1].tail or "")+chunk.text
        else:
            p.text=(p.text or "")+chunk.text
    p.extend(list(chunk))

def replace(node,fmt,kind,paragraphs,groups):
    # Reuse original paragraph declarations; citation labels are unmarked.
    for ch in list(node):
        node.remove(ch)
    node.text=None
    for i,p in enumerate(paragraphs,1):
        calls=groups.get(i,[])
        runs=p["runs"]
        if fmt=="epub":
            if not calls:
                node.append(formatted.xhtml_p(runs))
                continue
            parent=ET.SubElement(node,H+"p")
            for typ,value in fragments(runs,calls):
                if typ=="text":
                    emit_xhtml(parent,value)
                else:
                    ordinal,c=value
                    parent.append(anchor(c,ordinal,fmt))
        else:
            parent=ET.SubElement(node,"ParagraphStyleRange") if kind=="footnote" else node
            marker=kind=="endnote" and i==1
            br=kind=="endnote" and i<len(paragraphs)
            if not calls:
                formatted.ranges(parent,runs,marker=marker,br=br)
                continue
            # A leading ACE-only range retains the reciprocal endnote
            # marker independently of a possible leading citation.
            if marker:
                formatted.ranges(parent,[],marker=True)
            for typ,value in fragments(runs,calls):
                if typ=="text":
                    formatted.ranges(parent,[value])
                else:
                    ordinal,c=value
                    ch=ET.SubElement(parent,"CharacterStyleRange")
                    ch.append(anchor(c,ordinal,fmt))
            if br:
                ET.SubElement(parent[-1],"Br")
    para.decorate(node,fmt,kind,paragraphs)

def members(model,fmt):
    validate(model)
    result=base.members(primary(model),fmt)
    values={n["id"]:n for n in model["notes"]}
    groups={}
    for i,c in enumerate(model["noteCitations"],1):
        groups.setdefault(c["noteId"],{}).setdefault(c["paragraph"],[]).append((i,c))
    for path,root,rows in note_roots(result,fmt):
        for ident,kind,node in rows:
            if ident in groups:
                replace(node,fmt,kind,values[ident]["paragraphs"],groups[ident])
        result[path]=pub.xml_bytes(root)
    if fmt=="idml":
        design=notes.parse(result[base.DESIGN])
        design.extend(link_node(c,i) for i,c in enumerate(model["noteCitations"],1))
        result[base.DESIGN]=pub.xml_bytes(design)
    return result

def encode(model,fmt):
    if fmt not in pub.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    return pub.office.archive(members(model,fmt).items())

def take(n,fmt,ident,paragraph,offset,links):
    if fmt=="epub":
        raw=n.get(ATTRIBUTE)
        label=n.text or ""
        href=n.get("href","")
        if len(n) or not href.startswith("#"):
            fail("INVALID_NOTE_HYPERLINK")
        target=href[1:]
        source=None
    else:
        pair=n.find("Properties/Label/KeyValuePair")
        source=n.get("Self")
        if pair is None or pair.get("Key")!=KEY or source not in links:
            fail("UNRESOLVED_NOTE_HYPERLINK")
        raw=pair.get("Value")
        label=n.findtext("Content") or ""
        target=links.pop(source)
    if not isinstance(raw,str) or not raw or len(raw)>bib.MAX_METADATA:
        fail("INVALID_NOTE_GROUP_METADATA")
    try:
        g=json.loads(raw,object_pairs_hook=bib.structured.unique,parse_constant=lambda _:fail("INVALID_NOTE_GROUP_METADATA"))
    except (ValueError,RecursionError):
        fail("INVALID_NOTE_GROUP_METADATA")
    if not isinstance(g,dict) or set(g)!={"profile","ordinal","noteId","paragraph","offset","targets","labelDigest"}:
        fail("INVALID_NOTE_GROUP_METADATA")
    ids=g["targets"]
    i=g["ordinal"]
    if (type(i) is not int or not 1<=i<=128 or not isinstance(ids,list) or not 1<=len(ids)<=16 or
        not all(isinstance(t,str) and pub.ID.fullmatch(t) for t in ids) or len(set(ids))!=len(ids)):
        fail("INVALID_NOTE_GROUP_METADATA")
    call=dict(noteId=ident,paragraph=paragraph,offset=offset,targets=ids,label=label)
    if target!=ids[0] or raw!=metadata_text(call,i) or not pub.same(n,anchor(call,i,fmt)):
        fail("NOTE_GROUP_ANCHOR_BINDING_MISMATCH")
    return i,call

def scan_note(node,fmt,kind,ident,links):
    clone=copy.deepcopy(node)
    styles=para.extract(clone,fmt,kind)
    found=[]
    paras=[]
    if fmt=="epub" or kind=="footnote":
        groups=[list(p) for p in clone]
    else:
        groups=para.endnote_groups(clone)
    for i,group in enumerate(groups,1):
        runs=[]
        offset=0
        def emit(value,marks):
            nonlocal offset
            if value:
                if runs and runs[-1]["marks"]==marks:
                    runs[-1]["text"]+=value
                else:
                    runs.append(dict(text=value,marks=list(marks)))
                offset+=len(value)
        if fmt=="epub":
            emit(clone[i-1].text,[])
            for n in group:
                if n.tag==H+"a":
                    found.append(take(n,fmt,ident,i,offset,links))
                else:
                    p=ET.Element(H+"p")
                    fragment=copy.deepcopy(n)
                    fragment.tail=None
                    p.append(fragment)
                    for r in formatted.read_xhtml(p):
                        emit(r["text"],r["marks"])
                emit(n.tail,[])
        else:
            for j,ch in enumerate(group):
                link=ch.find("HyperlinkTextSource")
                if link is not None:
                    if ch.attrib or ch.text or ch.tail or (i==1 and j==0 and kind=="endnote"):
                        fail("INVALID_NOTE_HYPERLINK_RANGE")
                    found.append(take(link,fmt,ident,i,offset,links))
                else:
                    r,_=formatted.read_range(ch,marker=kind=="endnote" and i==1 and j==0)
                    if r:
                        emit(r["text"],r["marks"])
        paras.append(dict(runs=runs,style=styles[i-1]))
    return paras,found

def project(data,fmt):
    if fmt not in pub.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    parts=pub.read_members(data)
    result=dict(parts)
    links={}
    if fmt=="idml":
        design=notes.parse(parts[base.DESIGN])
        for n in list(design.findall("Hyperlink")):
            source=n.get("Source","")
            if not source.startswith(SOURCE):
                continue
            dest=n.findtext("Properties/Destination") or ""
            if source in links or not dest.startswith(bib.base.PREFIX):
                fail("INVALID_NOTE_HYPERLINK_RELATIONSHIP")
            links[source]=dest[len(bib.base.PREFIX):]
            design.remove(n)
        result[base.DESIGN]=pub.xml_bytes(design)
    calls={}
    for path,root,rows in note_roots(parts,fmt):
        for ident,kind,node in rows:
            paras,found=scan_note(node,fmt,kind,ident,links)
            for i,c in found:
                if i in calls or len(calls)>=128:
                    fail("DUPLICATE_OR_EXCESS_NOTE_CITATION")
                calls[i]=c
            if found:
                formatted.replace(node,fmt,kind,[p["runs"] for p in paras])
                para.decorate(node,fmt,kind,paras)
        result[path]=pub.xml_bytes(root)
    if links:
        fail("ORPHAN_NOTE_HYPERLINK")
    if set(calls)!=set(range(1,len(calls)+1)):
        fail("INCOMPLETE_NOTE_CITATION_ORDINALS")
    return parts,pub.office.archive(result.items()),[calls[i] for i in range(1,len(calls)+1)]

def reconstruct(model,calls):
    return validate(dict(model,profile=MODEL,noteCitations=calls))

def decode(data,fmt):
    try:
        parts,projected,calls=project(data,fmt)
        model=reconstruct(base.decode(projected,fmt),calls)
        expected=members(model,fmt)
        if set(parts)!=set(expected):
            fail("UNSUPPORTED_PACKAGE_PART")
        for path,raw in parts.items():
            if path=="mimetype":
                if raw!=expected[path]:
                    fail("INVALID_PACKAGE_TYPE")
            elif not pub.same(notes.parse(raw),notes.parse(expected[path])):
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
            order.extend(dict(scope="note",index=i) for i in groups.get(model["notes"][c["index"]-1]["id"],[]))
    return order

def compare(a,b):
    checks=base.compare(primary(a),primary(b))["checks"]
    checks.extend(dict(id=k,outcome="pass" if equal else "fail") for k,equal in (
        ("note-citations",a["noteCitations"]==b["noteCitations"]),
        ("logical-citation-reading-order",reading_order(a)==reading_order(b))))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in pub.FORMATS or tf not in pub.FORMATS or sf==tf:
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
                artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(intermediate),
                               target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
                diagnostics=["RESTRICTED_PUBLICATION_NOTE_INTERNAL_CITATIONS","SECONDARY_TARGETS_METADATA_ONLY",
                             "COMPONENT_OBSERVERS_ON_PROJECTED_PACKAGES","UNFORMATTED_CACHED_LABELS",
                             "LOGICAL_ORDER_NOT_CSL_NOTE_NUMBERING","NATIVE_APPLICATION_METADATA_RETENTION_NOT_TESTED",
                             "NATIVE_STANDARD_VALIDATION_NOT_RUN","NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"])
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
