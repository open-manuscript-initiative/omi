"""Relocate native publication note anchors into visual paragraphs and captions."""
import copy
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("visual_citations",Path(__file__).with_name("run-exchange-integrated-publication-visual-citations.py"))
previous=importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
base,pub,notes,body,H,E=previous.base,previous.pub,previous.notes,previous.body,previous.H,previous.E
PARA,CHAR=previous.PARA,previous.CHAR
formatted,nc,bib=previous.formatted,previous.nc,previous.bib
ERRORS=previous.ERRORS
MODEL="urn:omi:profile:reference-integrated-publication-visual-note-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-publication-visual-note-roundtrip:0.1.0"
ATTRIBUTE="data-omi-visual-note"
KEY="omi.visual.note.v1"

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="visualNotes"},profile=previous.MODEL)

def validate(m):
    if not isinstance(m,dict) or m.get("profile")!=MODEL or "visualNotes" not in m:
        fail("INVALID_VISUAL_NOTE_MODEL")
    previous.validate(primary(m))
    calls=m["visualNotes"]
    if not isinstance(calls,list) or len(calls)>128:
        fail("VISUAL_NOTE_LIMIT")
    slots=dict(previous.model_slots(m))
    ids={n["id"] for n in m["notes"]}
    seen=set()
    last=None
    for v in calls:
        if not isinstance(v,dict) or set(v)!={"slot","offset","noteId"}:
            fail("INVALID_VISUAL_NOTE")
        k=previous.key(v["slot"])
        off=v["offset"]
        if k not in slots or type(off) is not int or not 0<=off<=sum(len(r["text"]) for r in slots[k]):
            fail("INVALID_VISUAL_NOTE_OFFSET")
        ident=v["noteId"]
        if not isinstance(ident,str) or ident not in ids or ident in seen:
            fail("INVALID_VISUAL_NOTE_ID")
        seen.add(ident)
        point=(k,off)
        if last is not None and point<last:
            fail("INVALID_VISUAL_NOTE_ORDER")
        last=point
    previous.figures.dump(m)
    return m

def metadata(v,ordinal,owner,index,offset):
    raw=bib.structured.dump(dict(profile=PROFILE,ordinal=ordinal,slot=v["slot"],offset=v["offset"],
                                 noteId=v["noteId"],projectionOwner=owner,projectionIndex=index,projectionOffset=offset))
    if len(raw)>bib.MAX_METADATA:
        fail("VISUAL_NOTE_METADATA_LIMIT")
    return raw

def decorate(node,fmt,raw):
    node=copy.deepcopy(node)
    node.tail=None
    if fmt=="epub":
        node.set(ATTRIBUTE,raw)
    else:
        p=ET.Element("Properties")
        ET.SubElement(ET.SubElement(p,"Label"),"KeyValuePair",{"Key":KEY,"Value":raw})
        node.insert(0,p)
    return node

def is_note(n,fmt):
    return base.classify(n,fmt)=="note"

def body_events(parts,fmt):
    paths=base.inventory(parts,fmt)[0] if fmt=="idml" else None
    records,events,order=base.scan(parts,fmt,paths)
    return paths,{r["id"]:r["text"] for r in records},events,order

def write_body(parts,fmt,paths,texts,events,changed):
    for path,root,slots in base.slots(parts,fmt,paths):
        edited=False
        for ident,p in slots:
            if ident in changed:
                base.render(p,fmt,texts[ident],events.get(ident,[]))
                edited=True
        if edited:
            parts[path]=pub.xml_bytes(root)

def move_out(parts,m,fmt):
    paths,texts,events,order=body_events(parts,fmt)
    if order!=m["callOrder"]:
        fail("BODY_NOTE_ORDER_MISMATCH")
    wanted={v["noteId"]:(i,v) for i,v in enumerate(m["visualNotes"],1)}
    moved={}
    changed=set()
    ordinal=0
    for owner in texts:
        kept=[]
        for index,(off,kind,n) in enumerate(events.get(owner,[])):
            if kind=="note":
                ident=m["notes"][ordinal]["id"]
                ordinal+=1
                if ident in wanted:
                    i,v=wanted[ident]
                    moved[ident]=decorate(n,fmt,metadata(v,i,owner,index,off))
                    changed.add(owner)
                    continue
            kept.append((off,kind,n))
        events[owner]=kept
    if ordinal!=len(m["notes"]) or set(moved)!=set(wanted):
        fail("UNRESOLVED_VISUAL_NOTE")
    write_body(parts,fmt,paths,texts,events,changed)
    return moved

def render(p,fmt,k,runs,citations,visual,moved):
    previous.clear(p,fmt,k)
    events=[(c["offset"],0,i,c) for i,c in citations]+[(v["offset"],1,i,v) for i,v in visual]
    events.sort(key=lambda row:row[:3])
    cursor=0
    def segment(start,stop):
        end=0
        for r in runs:
            a,b=end,end+len(r["text"])
            end=b
            lo,hi=max(a,start),min(b,stop)
            if lo>=hi:
                continue
            v=dict(text=r["text"][lo-a:hi-a],marks=r["marks"])
            if fmt=="epub":
                nc.emit_xhtml(p,v)
            elif k[0]=="cell":
                formatted.ranges(p,[v])
            else:
                ET.SubElement(p,"Content").text=v["text"]
    for off,kind,i,v in events:
        segment(cursor,off)
        n=previous.anchor(v,i,fmt) if kind==0 else moved[v["noteId"]]
        if fmt=="idml" and k[0]=="cell":
            ET.SubElement(p,CHAR).append(n)
        else:
            p.append(n)
        cursor=off
    segment(cursor,sum(len(r["text"]) for r in runs))

def members(m,fmt):
    validate(m)
    parts=previous.members(primary(m),fmt)
    if not m["visualNotes"]:
        return parts
    moved=move_out(parts,m,fmt)
    slots=dict(previous.model_slots(m))
    cites={}
    calls={}
    for i,c in enumerate(m["visualCitations"],1):
        cites.setdefault(previous.key(c["slot"]),[]).append((i,c))
    for i,v in enumerate(m["visualNotes"],1):
        calls.setdefault(previous.key(v["slot"]),[]).append((i,v))
    consumed=set()
    for path,root,rows in previous.native_slots(parts,fmt):
        changed=False
        for k,p in rows:
            if k in calls:
                if k in consumed:
                    fail("DUPLICATE_VISUAL_SLOT")
                render(p,fmt,k,slots[k],cites.get(k,[]),calls[k],moved)
                consumed.add(k)
                changed=True
        if changed:
            parts[path]=pub.xml_bytes(root)
    if consumed!=set(calls):
        fail("MISSING_VISUAL_NOTE_SLOT")
    return parts

def encode(m,fmt):
    return pub.office.archive(members(m,fmt).items())

def extract(n,fmt,k,off):
    clone=copy.deepcopy(n)
    clone.tail=None
    if fmt=="epub":
        raw=clone.attrib.pop(ATTRIBUTE,None)
    else:
        p=clone.find("Properties")
        pair=p.find("Label/KeyValuePair") if p is not None else None
        if pair is None or pair.get("Key")!=KEY:
            fail("MISSING_VISUAL_NOTE_METADATA")
        raw=pair.get("Value")
        clone.remove(p)
    if not isinstance(raw,str) or not raw or len(raw)>bib.MAX_METADATA:
        fail("INVALID_VISUAL_NOTE_METADATA")
    try:
        g=json.loads(raw,object_pairs_hook=bib.structured.unique,parse_constant=lambda _:fail("INVALID_VISUAL_NOTE_METADATA"))
    except (ValueError,RecursionError):
        fail("INVALID_VISUAL_NOTE_METADATA")
    if not isinstance(g,dict) or set(g)!={"profile","ordinal","slot","offset","noteId","projectionOwner","projectionIndex","projectionOffset"}:
        fail("INVALID_VISUAL_NOTE_METADATA")
    i,owner,index,offset,ident=(g[x] for x in ("ordinal","projectionOwner","projectionIndex","projectionOffset","noteId"))
    if type(i) is not int or not 1<=i<=128 or not isinstance(owner,str) or not pub.ID.fullmatch(owner) or type(index) is not int or not 0<=index<256 or type(offset) is not int or offset<0 or not isinstance(ident,str):
        fail("INVALID_VISUAL_NOTE_PROJECTION")
    v=dict(slot=list(k),offset=off,noteId=ident)
    if raw!=metadata(v,i,owner,index,offset) or not pub.same(decorate(clone,fmt,raw),copy_without_tail(n)):
        fail("VISUAL_NOTE_BINDING_MISMATCH")
    if fmt=="epub" and clone.get("href")!="#"+ident or fmt=="idml" and clone.tag=="Endnote" and clone.get("Self")!=ident:
        fail("VISUAL_NOTE_ID_MISMATCH")
    return i,v,owner,index,offset,clone

def copy_without_tail(n):
    c=copy.deepcopy(n)
    c.tail=None
    return c

def source(n,fmt,k):
    if fmt=="epub" or k[0]=="caption":
        return n
    for tag in ("Footnote","Endnote","HyperlinkTextSource"):
        found=n.find(tag)
        if found is not None:
            return found
    return None

def scan(p,fmt,k):
    if not any((a:=source(n,fmt,k)) is not None and is_note(a,fmt) for n in p):
        return None
    runs=[]
    found=[]
    cites=[]
    off=0
    def add(text,marks):
        nonlocal off
        if text:
            if runs and runs[-1]["marks"]==marks:
                runs[-1]["text"]+=text
            else:
                runs.append(dict(text=text,marks=list(marks)))
            off+=len(text)
    if fmt=="epub":
        add(p.text,[])
    for n in p:
        a=source(n,fmt,k)
        if a is not None and is_note(a,fmt):
            found.append(extract(a,fmt,k,off))
        elif a is not None and previous.is_call(a,fmt):
            cites.append(previous.take(a,fmt,k,off))
        elif fmt=="epub" and k[0]=="cell":
            q=ET.Element(H+"p")
            q.append(copy_without_tail(n))
            for r in formatted.read_xhtml(q):
                add(r["text"],r["marks"])
        elif fmt=="idml" and k[0]=="cell":
            r,br=formatted.read_range(n)
            if br:
                fail("UNSUPPORTED_CELL_BREAK")
            if r:
                add(r["text"],r["marks"])
        elif fmt=="idml" and k[0]=="caption" and n.tag=="Rectangle":
            pass
        elif fmt=="idml" and k[0]=="caption" and n.tag=="Content" and not len(n):
            add(n.text,[])
        else:
            fail("UNSUPPORTED_VISUAL_NOTE_CONTENT")
        if fmt=="epub":
            add(n.tail,[])
    if cites:
        previous.emit(p,fmt,k,runs,cites)
    else:
        previous.clear(p,fmt,k)
        if fmt=="epub":
            q=formatted.xhtml_p(runs)
            p.text=q.text
            p.extend(list(q))
        elif k[0]=="cell":
            formatted.ranges(p,runs)
        else:
            ET.SubElement(p,"Content").text="".join(r["text"] for r in runs)
    return found

def project(data,fmt):
    parts=pub.read_members(data)
    result=dict(parts)
    found=[]
    for path,root,rows in previous.native_slots(parts,fmt):
        changed=False
        for k,p in rows:
            values=scan(p,fmt,k)
            if values is not None:
                found.extend(values)
                if len(found)>128:
                    fail("VISUAL_NOTE_LIMIT")
                changed=True
        if changed:
            result[path]=pub.xml_bytes(root)
    found.sort(key=lambda row:row[0])
    if [r[0] for r in found]!=list(range(1,len(found)+1)):
        fail("INVALID_VISUAL_NOTE_ORDINAL")
    if found:
        paths,texts,events,_=body_events(result,fmt)
        occupied=set()
        changed=set()
        for _,v,owner,index,offset,n in sorted(found,key=lambda r:(r[2],r[3])):
            if owner not in texts or not 0<=offset<=len(texts[owner]) or (owner,index) in occupied:
                fail("INVALID_VISUAL_NOTE_PROJECTION")
            occupied.add((owner,index))
            rows=events.setdefault(owner,[])
            if index>len(rows):
                fail("INVALID_VISUAL_NOTE_PROJECTION")
            rows.insert(index,(offset,"note",n))
            changed.add(owner)
        for owner in changed:
            offsets=[r[0] for r in events[owner]]
            if offsets!=sorted(offsets):
                fail("INVALID_VISUAL_NOTE_PROJECTION_ORDER")
        write_body(result,fmt,paths,texts,events,changed)
    return parts,pub.office.archive(result.items()),[r[1] for r in found]

def reconstruct(m,calls):
    return validate(dict(m,profile=MODEL,visualNotes=calls))

def decode(data,fmt):
    try:
        parts,projected,calls=project(data,fmt)
        m=reconstruct(previous.decode(projected,fmt),calls)
        expected=members(m,fmt)
        if set(parts)!=set(expected):
            fail("UNSUPPORTED_PACKAGE_PART")
        for path,raw in parts.items():
            if path=="mimetype" or path.startswith("EPUB/images/"):
                if raw!=expected[path]:
                    fail("ASSET_OR_PACKAGE_MISMATCH")
            elif not pub.same(notes.parse(raw),notes.parse(expected[path])):
                fail("UNSUPPORTED_VISUAL_NOTE_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))
    except (KeyError,TypeError,AttributeError,IndexError,ValueError,RecursionError):
        fail("INVALID_VISUAL_NOTE_STRUCTURE")

def observe(data,fmt):
    m=decode(data,fmt)
    _,projected,calls=project(data,fmt)
    if reconstruct(previous.observe(projected,fmt),calls)!=m:
        fail("VISUAL_NOTE_OBSERVATION_MISMATCH")
    return m

def compare(a,b):
    checks=previous.compare(primary(a),primary(b))["checks"]
    checks.append(dict(id="visual-note-slots-and-identity",outcome="pass" if a["visualNotes"]==b["visualNotes"] else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in pub.FORMATS or tf not in pub.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    m=decode(source,sf)
    raw=previous.figures.dump(m)
    target=encode(json.loads(raw),tf)
    returned=encode(decode(target,tf),sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    f,r,rt=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":raw,"target."+tf:target,"returned."+sf:returned}
    return dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
        fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (f,r,rt)) else "fail",
        sourceFormat=sf,targetFormat=tf,forward=f,backward=r,roundTrip=rt,visualNoteCount=len(m["visualNotes"]),
        artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(raw),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
        diagnostics=["RESTRICTED_NATIVE_VISUAL_NOTE_RELOCATION","PROJECTION_IDENTITY_METADATA_REQUIRED","VISUAL_SCAN_SHARED_WITH_DECODER",
            "CITATION_BEFORE_NOTE_AT_EQUAL_OFFSET","NO_NATIVE_APPLICATION_OR_STANDARD_VALIDATION","NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"]),files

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
            f.write(previous.figures.dump(report))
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
