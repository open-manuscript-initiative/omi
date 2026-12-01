"""Scoped bibliography and note calls in JATS/HTML visual text."""
import copy
import importlib.util
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("hierarchical",Path(__file__).with_name("run-exchange-integrated-web-hierarchical-tables.py"))
hier=importlib.util.module_from_spec(spec)
spec.loader.exec_module(hier)
assets,visual,base,body,marks=hier.assets,hier.visual,hier.base,hier.body,hier.marks
prior=visual.prior
bib=prior.bib
MODEL="urn:omi:profile:reference-integrated-web-visual-reference-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-web-visual-reference-roundtrip:0.1.0"
NOTE_ID=re.compile(r"v[fe][1-9][0-9]{0,5}")
ERRORS=hier.ERRORS+(bib.body.ReviewError,)

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k not in ("visualCalls","visualNotes")},profile=hier.MODEL)

def slots(root,fmt):
    """Yield actual visual text slots in document reading order."""
    table_tag="table-wrap" if fmt=="jats" else "table"
    figure_tag="fig" if fmt=="jats" else "figure"
    def table(n,depth):
        if depth>hier.MAX_DEPTH:
            fail("TABLE_NESTING_LIMIT")
        ident=n.get("id")
        t=n.find("table") if fmt=="jats" else n
        caption=n.find("caption/p" if fmt=="jats" else "caption")
        if t is None or caption is None:
            fail("MISSING_TABLE_OR_CAPTION")
        yield (ident,"caption"),caption
        for gi,g in enumerate([g for g in t if g.tag in visual.SECTIONS],1):
            for ri,tr in enumerate(g,1):
                for ci,c in enumerate(tr,1):
                    key=(ident,"cell",gi,ri,ci)
                    if any(ch.tag in ("p",table_tag) for ch in c):
                        for bi,ch in enumerate(c,1):
                            if ch.tag=="p":
                                yield (*key,bi),ch
                            elif ch.tag==table_tag:
                                yield from table(ch,depth+1)
                            else:
                                fail("UNSUPPORTED_CELL_BLOCK")
                    else:
                        yield key,c
    main=root.find("body")
    if main is None:
        fail("MISSING_DOCUMENT_BODY")
    for n in main:
        if n.tag==table_tag:
            yield from table(n,1)
        elif n.tag==figure_tag:
            caption=n.find("caption/p" if fmt=="jats" else "figcaption")
            if caption is None:
                fail("MISSING_FIGURE_CAPTION")
            yield (n.get("id"),"caption"),caption

def note_container(root,fmt):
    node=root.find("back/fn-group" if fmt=="jats" else "body")
    if node is None:
        fail("MISSING_NOTE_CONTAINER")
    return node

def definition(n,fmt):
    attrs={"id":n["id"]}
    attrs.update({"specific-use":"omi-"+n["kind"]} if fmt=="jats" else {"role":"doc-"+n["kind"]})
    node=ET.Element("fn" if fmt=="jats" else "aside",attrs)
    for runs in n["paragraphs"]:
        node.append(marks.paragraph(runs,fmt))
    return node

def anchor(c,fmt):
    if c["kind"]=="citation":
        return prior.anchor(c,fmt)
    attrs={"ref-type":"fn","rid":c["target"]} if fmt=="jats" else {"role":"doc-noteref","href":"#"+c["target"]}
    n=ET.Element("xref" if fmt=="jats" else "a",attrs)
    n.text=c["label"]
    return n

def runs_check(runs):
    if not isinstance(runs,list):
        fail("INVALID_VISUAL_NOTE_RUNS")
    prev=None
    for r in runs:
        if not isinstance(r,dict) or set(r)!={"text","marks"}:
            fail("INVALID_VISUAL_NOTE_RUN")
        visual.lexical(r["text"],empty=False)
        try:
            marks.office.validate_marks(r["marks"])
        except marks.office.body.ReviewError as exc:
            fail(str(exc))
        if prev==r["marks"]:
            fail("NONCANONICAL_ADJACENT_RUNS")
        prev=r["marks"]
    visual.lexical(hier.text(runs))
    return len(runs)

def slot_key(k):
    if (not isinstance(k,list) or len(k) not in (2,5,6) or not isinstance(k[0],str) or
        (len(k)==2 and k[1]!="caption") or
        (len(k)>2 and (k[1]!="cell" or any(type(i) is not int or i<1 for i in k[2:])))):
        fail("INVALID_VISUAL_CALL_SLOT")
    return tuple(k)

def validate(m):
    if not isinstance(m,dict) or set(m)!={"profile",*visual.KEYS,"tables","figures","blockOrder","visualMarks","cellBlocks","visualCalls","visualNotes"} or m["profile"]!=MODEL:
        fail("INVALID_VISUAL_REFERENCE_DOCUMENT")
    assets.dump(m)
    base_model=primary(m)
    hier.validate(base_model)
    if not isinstance(m["visualCalls"],list) or not isinstance(m["visualNotes"],list):
        fail("INVALID_VISUAL_REFERENCE_INVENTORY")
    calls=m["visualCalls"]
    definitions=m["visualNotes"]
    if len(calls)+len(m["callOrder"])+len(m["noteCitations"])>256 or len(definitions)>128:
        fail("RESOURCE_LIMIT")
    root=base.parse(hier.encode(base_model,"jats"),"jats")
    inventory={key:(i,len("".join(n.itertext()))) for i,(key,n) in enumerate(slots(root,"jats"))}
    native_ids={n.get("id") for n in root.iter() if n.get("id")}
    targets={r["id"] for r in m["bibliography"]}
    note_ids=[]
    count=total=0
    for n in definitions:
        if (not isinstance(n,dict) or set(n)!={"id","kind","paragraphs"} or
            not isinstance(n["id"],str) or not NOTE_ID.fullmatch(n["id"]) or
            n["kind"] not in ("footnote","endnote") or n["id"][1]!=n["kind"][0] or n["id"] in native_ids):
            fail("INVALID_VISUAL_NOTE_IDENTITY")
        native_ids.add(n["id"])
        note_ids.append(n["id"])
        if not isinstance(n["paragraphs"],list) or not 1<=len(n["paragraphs"])<=64:
            fail("INVALID_VISUAL_NOTE_PARAGRAPHS")
        for runs in n["paragraphs"]:
            count+=runs_check(runs)
            total+=len(hier.text(runs))
            if count>4096 or total>visual.ref.MAX_TOTAL:
                fail("RESOURCE_LIMIT")
    seen=[]
    last=(-1,-1)
    target_count=sum(len(c["targets"]) for c in m["citations"]+m["noteCitations"])
    for c in calls:
        if not isinstance(c,dict) or c.get("kind") not in ("citation","note"):
            fail("INVALID_VISUAL_CALL")
        kind=c["kind"]
        if set(c)!={"slot","offset","kind","label","targets" if kind=="citation" else "target"}:
            fail("INVALID_VISUAL_CALL")
        key=slot_key(c["slot"])
        if key not in inventory:
            fail("UNKNOWN_VISUAL_CALL_SLOT")
        i,length=inventory[key]
        offset=c["offset"]
        if type(offset) is not int or not 0<=offset<=length or (i,offset)<last:
            fail("INVALID_VISUAL_CALL_ORDER_OR_OFFSET")
        last=(i,offset)
        visual.lexical(c["label"],256,empty=False)
        if kind=="citation":
            ids=c["targets"]
            if (not isinstance(ids,list) or not 1<=len(ids)<=16 or
                not all(isinstance(t,str) and t in targets for t in ids) or len(set(ids))!=len(ids)):
                fail("INVALID_VISUAL_CITATION_TARGET")
            target_count+=len(ids)
        else:
            if not isinstance(c["target"],str) or c["target"] not in note_ids or c["target"] in seen:
                fail("UNRESOLVED_OR_REPEATED_VISUAL_NOTE")
            seen.append(c["target"])
        if target_count>256:
            fail("RESOURCE_LIMIT")
    if seen!=note_ids:
        fail("VISUAL_NOTE_INVENTORY_OR_ORDER_MISMATCH")
    return m

def emit_calls(node,runs,calls,fmt):
    bounds=[]
    end=0
    for r in runs:
        bounds.append((end,end+len(r["text"]),r))
        end+=len(r["text"])
    node.text=None
    for ch in list(node):
        node.remove(ch)
    def segment(start,stop):
        for a,b,r in bounds:
            lo,hi=max(a,start),min(b,stop)
            if lo<hi:
                prior.emit(node,r["text"][lo-a:hi-a],r["marks"],fmt)
    cursor=0
    for c in calls:
        segment(cursor,c["offset"])
        node.append(anchor(c,fmt))
        cursor=c["offset"]
    segment(cursor,end)

def encode(m,fmt):
    validate(m)
    root=base.parse(hier.encode(primary(m),fmt),fmt)
    lookup={}
    for c in m["visualCalls"]:
        lookup.setdefault(tuple(c["slot"]),[]).append(c)
    for key,n in slots(root,fmt):
        if key in lookup:
            emit_calls(n,hier.read_runs(n,fmt),lookup[key],fmt)
    container=note_container(root,fmt)
    if fmt=="html":
        # Place new note definitions after existing notes, before bibliography.
        index=next((i for i,n in enumerate(container) if n.tag=="section"),len(container))
    else:
        index=len(container)
    for i,n in enumerate(m["visualNotes"]):
        container.insert(index+i,definition(n,fmt))
    return visual.serialize(root,fmt)

def scan_slot(node,fmt,key):
    runs,calls=[],[]
    offset=0
    def emit(s,styles):
        nonlocal offset
        if s:
            if runs and runs[-1]["marks"]==styles:
                runs[-1]["text"]+=s
            else:
                runs.append(dict(text=s,marks=list(styles)))
            offset+=len(s)
    emit(node.text,[])
    for n in node:
        if n.tag==("xref" if fmt=="jats" else "a"):
            if len(n):
                fail("UNSUPPORTED_VISUAL_CALL_CONTENT")
            kind=n.get("ref-type" if fmt=="jats" else "role")
            c=dict(slot=list(key),offset=offset,label=n.text or "")
            if kind==("bibr" if fmt=="jats" else "doc-biblioref"):
                try:
                    c.update(kind="citation",targets=bib.ids_from(n.tag,n.attrib,fmt))
                except bib.body.ReviewError as exc:
                    fail(str(exc))
            elif kind==("fn" if fmt=="jats" else "doc-noteref"):
                target=n.get("rid") if fmt=="jats" else n.get("href","").removeprefix("#")
                if not isinstance(target,str) or not NOTE_ID.fullmatch(target):
                    fail("UNSUPPORTED_VISUAL_NOTE_TARGET")
                c.update(kind="note",target=target)
            else:
                fail("UNSUPPORTED_VISUAL_CALL")
            # Verify attributes and label, excluding the following text.
            clone=copy.deepcopy(n)
            clone.tail=None
            if not base.web.same(clone,anchor(c,fmt)):
                fail("UNSUPPORTED_VISUAL_CALL_ATTRIBUTES")
            calls.append(c)
            if len(calls)>256:
                fail("RESOURCE_LIMIT")
        else:
            p=ET.Element("p")
            clone=copy.deepcopy(n)
            clone.tail=None
            p.append(clone)
            for r in marks.read_runs(p,fmt):
                emit(r["text"],r["marks"])
        emit(n.tail,[])
    return runs,calls

def project(data,fmt):
    root=base.parse(data,fmt)
    calls=[]
    for key,n in slots(root,fmt):
        if not any(ch.tag==("xref" if fmt=="jats" else "a") for ch in n):
            continue
        runs,found=scan_slot(n,fmt,key)
        calls.extend(found)
        if len(calls)>256:
            fail("RESOURCE_LIMIT")
        n.text=None
        for ch in list(n):
            n.remove(ch)
        hier.fill(n,runs,fmt)
    defs=[]
    container=note_container(root,fmt)
    for n in list(container):
        ident=n.get("id","")
        if n.tag!=("fn" if fmt=="jats" else "aside") or not NOTE_ID.fullmatch(ident):
            continue
        kind="footnote" if ident[1]=="f" else "endnote"
        if n.text or n.tail or not 1<=len(n)<=64 or any(p.tag!="p" or p.attrib or p.tail for p in n):
            fail("UNSUPPORTED_VISUAL_NOTE_DEFINITION")
        d=dict(id=ident,kind=kind,paragraphs=[hier.read_runs(p,fmt) for p in n])
        if not base.web.same(n,definition(d,fmt)):
            fail("UNSUPPORTED_VISUAL_NOTE_DEFINITION")
        defs.append(d)
        if len(defs)>128:
            fail("RESOURCE_LIMIT")
        container.remove(n)
    return visual.serialize(root,fmt),calls,defs

def reconstruct(m,calls,defs):
    return validate(dict(m,profile=MODEL,visualCalls=calls,visualNotes=defs))

def decode(data,fmt):
    try:
        projected,calls,defs=project(data,fmt)
        m=reconstruct(hier.decode(projected,fmt),calls,defs)
        if not base.web.same(base.parse(data,fmt),base.parse(encode(m,fmt),fmt)):
            fail("UNSUPPORTED_VISUAL_REFERENCE_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))

def observe(data,fmt):
    m=decode(data,fmt)
    try:
        projected,calls,defs=project(data,fmt)
        result=reconstruct(hier.observe(projected,fmt),calls,defs)
    except ERRORS as exc:
        fail(str(exc))
    if m!=result:
        fail("VISUAL_REFERENCE_OBSERVATION_MISMATCH")
    return result

def reading_order(m):
    body_calls={}
    for c in m["callOrder"]:
        k,i=c["kind"],c["index"]-1
        owner=m["notes" if k=="note" else "citations"][i]["owner"]
        body_calls.setdefault(owner,[]).append(dict(scope="body",kind=k,index=i+1))
    # Nested tables belong to their top-level ancestor.
    records=hier.hierarchy_model(m)
    owners={}
    for i,r in enumerate(records):
        parent=r["parentTableIndex"]
        owners[r["id"]]=r["id"] if parent is None else owners[records[parent]["id"]]
    visual_calls={}
    for i,c in enumerate(m["visualCalls"],1):
        owner=owners.get(c["slot"][0],c["slot"][0])
        visual_calls.setdefault(owner,[]).append(dict(scope="visual",kind=c["kind"],index=i))
    order=[]
    for ident in m["blockOrder"]:
        order.extend(body_calls.get(ident,[]))
        order.extend(visual_calls.get(ident,[]))
    return order

def compare(a,b):
    checks=hier.compare(primary(a),primary(b))["checks"]
    for k,equal in (("visual-reference-calls",a["visualCalls"]==b["visualCalls"]),
                    ("visual-note-definitions",a["visualNotes"]==b["visualNotes"]),
                    ("visual-body-logical-call-order",reading_order(a)==reading_order(b))):
        checks.append(dict(id=k,outcome="pass" if equal else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

class Codec:
    validate=staticmethod(validate)
    encode=staticmethod(encode)
    decode=staticmethod(decode)
    observe=staticmethod(observe)
    compare=staticmethod(compare)

def pack(document,fmt,payloads):
    return assets.pack(document,fmt,payloads,codec=Codec)

def unpack(raw,fmt):
    return assets.unpack(raw,fmt,codec=Codec)

def run(source,sf,tf):
    try:
        report,files=assets.run(source,sf,tf,codec=Codec)
    except ERRORS as exc:
        fail(str(exc))
    report["profile"]=PROFILE
    report["diagnostics"].remove("PLAIN_CELL_AND_CAPTION_TEXT_ONLY")
    report["diagnostics"].extend(["RESTRICTED_VISUAL_REFERENCE_CALLS","VISUAL_NOTE_NAMESPACE_PROFILE_SPECIFIC",
                                  "VISUAL_NOTE_INTERNAL_CITATIONS_UNSUPPORTED","UNFORMATTED_CACHED_LABELS",
                                  "HTML_SECONDARY_TARGETS_METADATA_ONLY","LOGICAL_ORDER_NOT_CSL_NUMBERING",
                                  "VISUAL_REFERENCE_SCAN_SHARED_WITH_DECODER","BASE_OBSERVERS_ON_PROJECTED_DOCUMENT"])
    return report,files

def main():
    if len(sys.argv)!=5:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        _,sf,tf,src,dest=sys.argv
        with Path(src).open("rb") as f:
            raw=f.read(assets.MAX_BUNDLE_BYTES+1)
        report,files=run(raw,sf,tf)
        out=Path(dest)
        out.mkdir()
        for name,value in files.items():
            with (out/name).open("xb") as f:
                f.write(value)
        with (out/"report.json").open("xb") as f:
            f.write(assets.dump(report))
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
