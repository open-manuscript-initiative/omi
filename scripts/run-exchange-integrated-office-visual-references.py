"""Native citations and relocated note anchors in Office visual paragraphs."""
import copy
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("hier",Path(__file__).with_name("run-exchange-integrated-office-hierarchical-tables.py"))
hier=importlib.util.module_from_spec(spec)
spec.loader.exec_module(hier)
rich,visual,base,body,ref=hier.rich,hier.visual,hier.base,hier.body,hier.ref
W,T,O,X,TB,S=hier.W,hier.T,hier.O,hier.X,hier.TB,hier.S
bib=visual.prior.bib
MODEL="urn:omi:profile:reference-integrated-office-visual-reference-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-office-visual-reference-roundtrip:0.1.0"
SIDE="omi-visual-citation-groups.xml"
NS="{urn:omi:profile:office-visual-citation-groups:0.1.0}"
ERRORS=hier.ERRORS

def fail(code):
    raise body.ReviewError(code)

def dump(m):
    return visual.prior.old.dump(m)

def note_id(n):
    return n["kind"][0]+n["id"]

def primary(m):
    p=dict({k:v for k,v in m.items() if k not in ("visualCalls","visualNotes")},profile=hier.MODEL)
    last=p["paragraphs"][-1]
    additions=[dict(n,owner=last["id"],offset=len(last["text"])) for n in m["visualNotes"]]
    p["notes"]=p["notes"]+additions
    p["callOrder"]=p["callOrder"]+[dict(kind="note",index=i) for i in range(len(m["notes"])+1,len(p["notes"])+1)]
    return p

def key(value):
    if not isinstance(value,list) or not value:
        fail("INVALID_VISUAL_SLOT")
    if len(value)==2 and value[0]=="caption" and isinstance(value[1],str):
        return tuple(value)
    if (len(value)==5 and value[0]=="cell" and isinstance(value[1],str) and
        all(type(i) is int and i>=0 for i in value[2:]) and value[4]>=1):
        return tuple(value)
    fail("INVALID_VISUAL_SLOT")

def model_slots(m):
    overrides={(r["tableId"],r["row"],r["column"]):r["blocks"] for r in m["cellBlocks"]}
    marks={(r["tableId"],r["row"],r["column"]):r["runs"] for r in m["cellMarks"]}
    captions={c["target"]:c["runs"] for c in m["captions"]}
    tables={t["id"]:t for t in m["tables"]}
    def visit(t,nested):
        for c in t["cells"]:
            k=(t["id"],c["row"],c["column"])
            blocks=c["blocks"] if nested else overrides.get(k)
            if blocks is None:
                runs=marks.get(k,[dict(text=c["text"],marks=[])] if c["text"] else [])
                yield ("cell",*k,1),runs
            else:
                for i,b in enumerate(blocks,1):
                    if b["kind"]=="paragraph":
                        yield ("cell",*k,i),b["runs"]
                    else:
                        yield from visit(b["table"],True)
    for ident in m["blockOrder"]:
        if ident in tables:
            yield from visit(tables[ident],False)
        if ident in captions:
            yield ("caption",ident),captions[ident]

def validate(m):
    if not isinstance(m,dict) or set(m)!={"profile",*visual.KEYS,"tables","figures","blockOrder","cellMarks","captions","cellBlocks","visualCalls","visualNotes"} or m["profile"]!=MODEL:
        fail("INVALID_OFFICE_VISUAL_REFERENCES")
    dump(m)
    if not isinstance(m["visualCalls"],list) or not isinstance(m["visualNotes"],list) or len(m["visualNotes"])>128:
        fail("INVALID_VISUAL_REFERENCE_INVENTORY")
    for n in m["visualNotes"]:
        if not isinstance(n,dict) or set(n)!={"kind","id","paragraphs"} or n["kind"] not in ("footnote","endnote") or not isinstance(n["id"],str):
            fail("INVALID_VISUAL_NOTE")
    hier.validate(primary(m))
    if len(m["callOrder"])+len(m["noteCitations"])+len(m["visualCalls"])>256:
        fail("RESOURCE_LIMIT")
    slots={k:(i,len(rich.text(runs))) for i,(k,runs) in enumerate(model_slots(m))}
    ids={r["id"] for r in m["bibliography"]}
    note_ids=[note_id(n) for n in m["visualNotes"]]
    seen=[]
    last=(-1,-1)
    count=sum(len(c["targets"]) for c in m["citations"]+m["noteCitations"])
    for c in m["visualCalls"]:
        if not isinstance(c,dict) or c.get("kind") not in ("citation","note"):
            fail("INVALID_VISUAL_CALL")
        kind=c["kind"]
        if set(c)!=({"slot","offset","kind","targets","label"} if kind=="citation" else {"slot","offset","kind","target"}):
            fail("INVALID_VISUAL_CALL")
        k=key(c["slot"])
        if k not in slots:
            fail("UNKNOWN_VISUAL_SLOT")
        i,length=slots[k]
        off=c["offset"]
        if type(off) is not int or not 0<=off<=length or (i,off)<last:
            fail("INVALID_VISUAL_OFFSET_OR_ORDER")
        last=(i,off)
        if kind=="note":
            if not isinstance(c["target"],str) or c["target"] not in note_ids or c["target"] in seen:
                fail("INVALID_VISUAL_NOTE_TARGET")
            seen.append(c["target"])
        else:
            targets=c["targets"]
            if not isinstance(targets,list) or not 1<=len(targets)<=16 or not all(isinstance(t,str) and t in ids for t in targets) or len(set(targets))!=len(targets):
                fail("INVALID_VISUAL_CITATION_TARGET")
            visual.lexical(c["label"])
            if not 1<=len(c["label"])<=256:
                fail("INVALID_VISUAL_CITATION_LABEL")
            count+=len(targets)
            if count>256:
                fail("RESOURCE_LIMIT")
    if seen!=note_ids:
        fail("VISUAL_NOTE_ORDER_OR_INVENTORY_MISMATCH")
    return m

def native_slots(root,fmt):
    table_tag=W+"tbl" if fmt=="docx" else TB+"table"
    p_tag=W+"p" if fmt=="docx" else T+"p"
    def visit(t,nested,depth):
        if depth>hier.MAX_DEPTH:
            fail("TABLE_NESTING_LIMIT")
        for r,c,_,tc in hier.anchors(t,fmt):
            content=[n for n in tc if fmt!="docx" or n.tag!=W+"tcPr"]
            mode="hierarchy" if nested or len(content)>1 else "cell"
            for i,n in enumerate(content,1):
                if n.tag==p_tag:
                    yield ("cell",t.get(X+"id"),r,c,i),n,mode
                elif n.tag==table_tag:
                    yield from visit(n,True,depth+1)
                else:
                    fail("UNSUPPORTED_CELL_BLOCK")
    for n in visual.container(root,fmt):
        if n.tag==table_tag:
            yield from visit(n,False,1)
        elif n.get(X+"id","").startswith("caption-"):
            yield ("caption",n.get(X+"id")[8:]),n,"caption"

def is_note(n,fmt):
    return base.is_note(n,fmt)

def native_note_id(n,fmt):
    if fmt=="docx":
        return ("f" if n[0].tag==W+"footnoteReference" else "e")+n[0].get(W+"id","")
    return n.get(T+"id","")

def last_body(root,fmt):
    ps=[n for n in visual.container(root,fmt) if n.tag==(W+"p" if fmt=="docx" else T+"p")
        and not n.get(X+"id","").startswith("caption-") and rich.visual_owner(n,fmt) is None]
    if not ps:
        fail("MISSING_DOCUMENT_BODY")
    return ps[-1]

def language(p,fmt):
    if fmt=="odt":
        return p.get(X+"lang")
    n=p.find(W+"r/"+W+"rPr/"+W+"lang")
    if n is None:
        fail("MISSING_BODY_LANGUAGE")
    return n.get(W+"val")

def body_note_nodes(root,fmt,wanted):
    p=last_body(root,fmt)
    notes={}
    for n in list(p):
        if not is_note(n,fmt) or native_note_id(n,fmt) not in wanted:
            continue
        ident=native_note_id(n,fmt)
        if ident in notes or n.tail:
            fail("INVALID_PROJECTED_NOTE")
        if fmt=="docx":
            i=list(p).index(n)
            if i+1>=len(p):
                fail("MISSING_PROJECTED_EMPTY_RUN")
            wrapper=ET.Element(W+"p")
            bib.base.word_run(wrapper,language(p,fmt),"")
            if not base.base.same(p[i+1],wrapper[0]):
                fail("INVALID_PROJECTED_EMPTY_RUN")
            p.remove(p[i+1])
        notes[ident]=n
        p.remove(n)
    if set(notes)!=wanted:
        fail("MISSING_PROJECTED_NOTE")
    return notes

def group_context(calls):
    rows=[{k:c[k] for k in ("slot","offset","targets")} for c in calls if c["kind"]=="citation"]
    n=ET.Element(NS+"groups")
    n.text=dump(rows).decode("ascii")
    return n

def read_groups(raw):
    n=base.parse(raw)
    try:
        rows=json.loads(n.text or "")
    except (ValueError,RecursionError):
        fail("INVALID_VISUAL_GROUP_CONTEXT")
    if n.tag!=NS+"groups" or n.attrib or len(n) or not isinstance(rows,list) or len(rows)>256 or dump(rows).decode("ascii")!=n.text:
        fail("INVALID_VISUAL_GROUP_CONTEXT")
    result={}
    for r in rows:
        if not isinstance(r,dict) or set(r)!={"slot","offset","targets"} or type(r["offset"]) is not int or not 0<=r["offset"]<=65536:
            fail("INVALID_VISUAL_GROUP")
        k=key(r["slot"])
        targets=r["targets"]
        if not isinstance(targets,list) or not 1<=len(targets)<=16 or not all(isinstance(t,str) and bib.base.TAG.fullmatch(t) for t in targets) or len(set(targets))!=len(targets):
            fail("INVALID_VISUAL_GROUP")
        result.setdefault(k,[]).append(r)
    return result

def paragraph(runs,fmt,mode):
    if mode=="hierarchy":
        return hier.paragraph(runs,fmt)
    if mode=="cell" and not runs:
        return ET.Element(W+"p" if fmt=="docx" else T+"p")
    return rich.rich_paragraph(runs,fmt)

def clear(p,fmt):
    p.text=None
    for n in list(p):
        if fmt!="docx" or n.tag!=W+"pPr":
            p.remove(n)

def append(p,runs,fmt,mode):
    chunk=paragraph(runs,fmt,mode)
    if fmt=="odt" and chunk.text:
        if len(p):
            p[-1].tail=(p[-1].tail or "")+chunk.text
        else:
            p.text=(p.text or "")+chunk.text
    p.extend(list(chunk))

def emit(p,runs,calls,fmt,mode,lang,attrs,notes):
    clear(p,fmt)
    bounds=[]
    end=0
    for r in runs:
        bounds.append((end,end+len(r["text"]),r))
        end+=len(r["text"])
    def segment(start,stop):
        for a,b,r in bounds:
            lo,hi=max(a,start),min(b,stop)
            if lo<hi:
                append(p,[dict(text=r["text"][lo-a:hi-a],marks=r["marks"])],fmt,mode)
    cursor=0
    for c in calls:
        segment(cursor,c["offset"])
        if c["kind"]=="note":
            p.append(notes[c["target"]])
        elif fmt=="docx":
            n=ET.SubElement(p,W+"fldSimple",{W+"instr":bib.instruction(c["targets"])})
            bib.base.word_run(n,lang,c["label"])
        else:
            for i,t in enumerate(c["targets"]):
                if t not in attrs:
                    fail("MISSING_BIBLIOGRAPHY_MARK")
                n=ET.SubElement(p,T+"bibliography-mark",attrs[t])
                n.text=c["label"] if i==0 else None
        cursor=c["offset"]
    segment(cursor,end)

def members(m,fmt,payloads):
    validate(m)
    parts=hier.members(primary(m),fmt,payloads)
    root=base.parse(parts[base.path(fmt)])
    lang=language(last_body(root,fmt),fmt)
    attrs={}
    if fmt=="odt":
        for n in root.iter(T+"bibliography-mark"):
            ident=n.get(T+"identifier")
            if ident in attrs and attrs[ident]!=n.attrib:
                fail("CONFLICTING_BIBLIOGRAPHY_MARK")
            attrs[ident]=dict(n.attrib)
    notes=body_note_nodes(root,fmt,{note_id(n) for n in m["visualNotes"]})
    values=dict(model_slots(m))
    calls={}
    for c in m["visualCalls"]:
        calls.setdefault(tuple(c["slot"]),[]).append(c)
    for k,p,mode in native_slots(root,fmt):
        if k in calls:
            emit(p,values[k],calls.pop(k),fmt,mode,lang,attrs,notes)
    if calls:
        fail("UNRESOLVED_VISUAL_SLOT")
    if fmt=="odt":
        parts[SIDE]=base.base.xml(group_context(m["visualCalls"]))
        manifest=base.parse(parts[base.MANIFEST])
        ET.SubElement(manifest,visual.M+"file-entry",{visual.M+"full-path":SIDE,visual.M+"media-type":"text/xml"})
        parts[base.MANIFEST]=base.base.xml(manifest)
    parts[base.path(fmt)]=base.base.xml(root)
    return parts

def encode(m,fmt,payloads):
    if fmt not in base.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    try:
        return base.office.archive(members(m,fmt,payloads).items())
    except ERRORS as exc:
        fail(str(exc))

def scan(p,fmt,k,mode,styles,groups):
    runs,calls,notes=[],[],[]
    offset=0
    def add(s,marks):
        nonlocal offset
        if s:
            if runs and runs[-1]["marks"]==marks:
                runs[-1]["text"]+=s
            else:
                runs.append(dict(text=s,marks=list(marks)))
            offset+=len(s)
    if fmt=="odt":
        add(p.text,[])
    children=list(p)
    i=0
    count=0
    while i<len(children):
        n=children[i]
        if fmt=="docx" and n.tag==W+"pPr":
            i+=1
            continue
        c=dict(slot=list(k),offset=offset)
        if is_note(n,fmt):
            ident=native_note_id(n,fmt)
            clone=copy.deepcopy(n)
            clone.tail=None
            notes.append(clone)
            calls.append(dict(c,kind="note",target=ident))
            batch=[n]
        elif fmt=="docx" and n.tag==W+"fldSimple":
            t=n.find(W+"r/"+W+"t")
            if t is None:
                fail("INVALID_VISUAL_CITATION")
            calls.append(dict(c,kind="citation",targets=bib.parse_instruction(n.get(W+"instr")),label=t.text or ""))
            batch=[n]
        elif fmt=="odt" and n.tag==T+"bibliography-mark":
            if count>=len(groups):
                fail("MISSING_VISUAL_GROUP")
            g=groups[count]
            count+=1
            targets=g["targets"]
            batch=children[i:i+len(targets)]
            if (g["offset"]!=offset or len(batch)!=len(targets) or
                any(x.tag!=T+"bibliography-mark" or len(x) for x in batch) or
                [x.get(T+"identifier") for x in batch]!=targets or
                any(x.tail for x in batch[:-1]) or any(x.text for x in batch[1:])):
                fail("INVALID_NATIVE_VISUAL_GROUP")
            calls.append(dict(c,kind="citation",targets=targets,label=n.text or ""))
        else:
            clone=copy.deepcopy(n)
            clone.tail=None
            wrapper=ET.Element(W+"p" if fmt=="docx" else T+"p")
            wrapper.append(clone)
            for r in rich.read_rich(wrapper,fmt,styles):
                add(r["text"],r["marks"])
            batch=[n]
        if fmt=="odt":
            add(batch[-1].tail,[])
        i+=len(batch)
        if len(calls)>256:
            fail("RESOURCE_LIMIT")
    if fmt=="odt" and count!=len(groups):
        fail("ORPHAN_VISUAL_GROUP")
    return runs,calls,notes

def project(data,fmt):
    parts=visual.read_parts(data,fmt)
    projected=dict(parts)
    if base.path(fmt) not in parts:
        fail("MISSING_DOCUMENT_BODY")
    root=base.parse(parts[base.path(fmt)])
    styles={}
    groups={}
    if fmt=="odt":
        if SIDE not in parts:
            fail("MISSING_VISUAL_GROUP_CONTEXT")
        groups=read_groups(parts[SIDE])
        projected.pop(SIDE)
        manifest=base.parse(parts[base.MANIFEST])
        found=[n for n in manifest if n.get(visual.M+"full-path")==SIDE]
        if len(found)!=1 or found[0].get(visual.M+"media-type")!="text/xml":
            fail("INVALID_VISUAL_GROUP_MANIFEST")
        manifest.remove(found[0])
        projected[base.MANIFEST]=base.base.xml(manifest)
        auto=root.find(O+"automatic-styles")
        for n in auto if auto is not None else []:
            name=n.get(S+"name","")
            for prefix in (rich.STYLE_PREFIX,hier.PREFIX):
                if name.startswith(prefix):
                    styles[name]=name[len(prefix):].split("_")
    calls,notes=[],[]
    for k,p,mode in native_slots(root,fmt):
        if not any(is_note(n,fmt) or n.tag==(W+"fldSimple" if fmt=="docx" else T+"bibliography-mark") for n in p):
            continue
        runs,found,relocated=scan(p,fmt,k,mode,styles,groups.pop(k,[]))
        calls.extend(found)
        notes.extend(relocated)
        if len(calls)>256:
            fail("RESOURCE_LIMIT")
        clear(p,fmt)
        append(p,runs,fmt,mode)
    if groups:
        fail("ORPHAN_VISUAL_GROUP")
    last=last_body(root,fmt)
    lang=language(last,fmt)
    for n in notes:
        last.append(n)
        if fmt=="docx":
            bib.base.word_run(last,lang,"")
    projected[base.path(fmt)]=base.base.xml(root)
    return parts,base.office.archive(projected.items()),calls

def restore(m,calls):
    targets=[c["target"] for c in calls if c["kind"]=="note"]
    count=len(targets)
    notes=m["notes"][-count:] if count else []
    if [note_id(n) for n in notes]!=targets:
        fail("VISUAL_NOTE_PROJECTION_MISMATCH")
    if count and m["callOrder"][-count:]!=[dict(kind="note",index=i) for i in range(len(m["notes"])-count+1,len(m["notes"])+1)]:
        fail("VISUAL_NOTE_ORDER_PROJECTION_MISMATCH")
    result=dict(m,profile=MODEL,notes=m["notes"][:-count] if count else m["notes"],
                callOrder=m["callOrder"][:-count] if count else m["callOrder"],
                visualCalls=calls,visualNotes=[{k:n[k] for k in ("kind","id","paragraphs")} for n in notes])
    validate(result)
    if primary(result)!=m:
        fail("VISUAL_NOTE_PROJECTION_MISMATCH")
    return result

def decode(data,fmt):
    try:
        parts,projected,calls=project(data,fmt)
        old,payloads=hier.decode(projected,fmt)
        m=restore(old,calls)
        expected=members(m,fmt,payloads)
        if set(expected)!=set(parts):
            fail("UNSUPPORTED_PACKAGE_PART")
        binaries={visual.part_path(p,fmt) for p in payloads}
        for name,raw in parts.items():
            value=expected[name]
            if isinstance(value,str):
                value=value.encode()
            if name=="mimetype" or name in binaries:
                if raw!=value:
                    fail("PACKAGE_BYTE_MISMATCH")
            elif not base.base.same(base.parse(raw),base.parse(value)):
                fail("UNSUPPORTED_VISUAL_REFERENCE_STRUCTURE")
        return m,payloads
    except ERRORS as exc:
        fail(str(exc))

def observe(data,fmt):
    m,payloads=decode(data,fmt)
    try:
        _,projected,calls=project(data,fmt)
        old,actual=hier.observe(projected,fmt)
        result=restore(old,calls)
    except ERRORS as exc:
        fail(str(exc))
    if result!=m or actual!=payloads:
        fail("VISUAL_REFERENCE_OBSERVATION_MISMATCH")
    return m,payloads

def compare(a,b):
    am,ap=a
    bm,bp=b
    checks=hier.compare((primary(am),ap),(primary(bm),bp))["checks"]
    for k in ("visualCalls","visualNotes"):
        checks.append(dict(id=k,outcome="pass" if am[k]==bm[k] else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in base.FORMATS or tf not in base.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    m,payloads=decode(source,sf)
    intermediate=dump(dict(document=m,assets=visual.inventory(m,payloads)))
    target=encode(json.loads(intermediate)["document"],tf,payloads)
    tm,tp=decode(target,tf)
    returned=encode(tm,sf,tp)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":intermediate,"target."+tf:target,"returned."+sf:returned}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,forward=forward,backward=backward,roundTrip=roundtrip,
                assetInventory=visual.inventory(m,payloads),
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_VISUAL_REFERENCE_CALLS","NATIVE_NOTE_ANCHORS_RELOCATED_FROM_VALIDATION_PROJECTION",
                             "NO_SYNTHETIC_BODY_NOTE_CALLS_IN_OUTPUT","EXISTING_BIBLIOGRAPHY_RECORDS_ONLY",
                             "ODT_VISUAL_GROUP_CONTEXT_REQUIRED","NO_VISUAL_NOTE_INTERNAL_CITATIONS",
                             "CACHED_CITATION_LABELS_UNFORMATTED","WORD_LABEL_LANGUAGE_FROM_LAST_BODY_PARAGRAPH",
                             "COMPONENT_OBSERVERS_ON_PROJECTED_PACKAGES","VISUAL_CALL_SCANNER_SHARED_WITH_DECODER",
                             "NO_NATIVE_FIELD_REFRESH_OR_RENDERED_NOTE_NUMBERING","NATIVE_STANDARD_VALIDATION_NOT_RUN",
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
