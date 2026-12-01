"""Native rich caption paragraphs over the integrated EPUB/IDML visual model."""
import copy
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("visual_notes",Path(__file__).with_name("run-exchange-integrated-publication-visual-notes.py"))
previous=importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
visual=previous.previous
base,pub,notes,body,H=previous.base,previous.pub,previous.notes,previous.body,previous.H
PARA,CHAR=previous.PARA,previous.CHAR
formatted,nc=previous.formatted,previous.nc
figures=visual.figures
ERRORS=previous.ERRORS
MODEL="urn:omi:profile:reference-integrated-publication-formatted-caption-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-publication-formatted-caption-roundtrip:0.1.0"

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="captionParagraphs"},profile=previous.MODEL)

def lexical(ps):
    return "".join(r["text"] for p in ps for r in p)

def validate(m):
    if not isinstance(m,dict) or m.get("profile")!=MODEL or "captionParagraphs" not in m:
        fail("INVALID_RICH_CAPTION_MODEL")
    previous.validate(primary(m))
    rows=m["captionParagraphs"]
    if not isinstance(rows,list) or len(rows)>32:
        fail("RICH_CAPTION_LIMIT")
    captions={f["id"]:f["caption"] for f in list(m["figures"])+[v["figure"] for v in m["cellFigures"]]}
    last=""
    paras=count=0
    for v in rows:
        if not isinstance(v,dict) or set(v)!={"figureId","paragraphs"}:
            fail("INVALID_RICH_CAPTION")
        ident,ps=v["figureId"],v["paragraphs"]
        if not isinstance(ident,str) or ident not in captions or ident<=last:
            fail("INVALID_RICH_CAPTION_ID_OR_ORDER")
        last=ident
        if not isinstance(ps,list) or not 1<=len(ps)<=16:
            fail("CAPTION_PARAGRAPH_LIMIT")
        paras+=len(ps)
        for p in ps:
            if not isinstance(p,list):
                fail("INVALID_CAPTION_PARAGRAPH")
            prior=None
            for r in p:
                if not isinstance(r,dict) or set(r)!={"text","marks"} or not isinstance(r["text"],str) or not r["text"] or not figures.lexical(r["text"]):
                    fail("INVALID_CAPTION_RUN")
                formatted.validate_marks(r["marks"])
                if r["marks"]==prior:
                    fail("NONCANONICAL_CAPTION_RUNS")
                prior=r["marks"]
                count+=1
                if count>1024:
                    fail("CAPTION_RUN_LIMIT")
        if paras>128 or lexical(ps)!=captions[ident]:
            fail("CAPTION_TEXT_OR_PARAGRAPH_LIMIT")
    figures.dump(m)
    return m

def locations(parts,fmt):
    for path,root,rows in visual.native_slots(parts,fmt):
        parents={child:parent for parent in root.iter() for child in parent} if fmt=="idml" else {}
        yield path,root,[(k[1],p if fmt=="epub" else parents[p]) for k,p in rows if k[0]=="caption"]

def is_call(n,fmt):
    return previous.is_note(n,fmt) or visual.is_call(n,fmt)

def capture_flat(n,fmt):
    p=n if fmt=="epub" else n.find(CHAR)
    text=p.text or "" if fmt=="epub" else ""
    events=[]
    for ch in p:
        if fmt=="idml" and ch.tag=="Rectangle":
            continue
        if is_call(ch,fmt):
            events.append((len(text),previous.copy_without_tail(ch)))
        elif fmt=="idml" and ch.tag=="Content" and not len(ch):
            text+=ch.text or ""
        else:
            fail("UNSUPPORTED_FLAT_CAPTION")
        if fmt=="epub":
            text+=ch.tail or ""
    return text,events

def clear(n,fmt):
    n.text=None
    for child in list(n):
        if fmt=="idml" and child is n.find(CHAR):
            previous.previous.clear(child,fmt,("caption",))
        else:
            n.remove(child)

def emit_run(parent,fmt,r):
    if fmt=="epub":
        nc.emit_xhtml(parent,r)
    else:
        formatted.ranges(parent,[r])

def emit_call(parent,fmt,node):
    node=previous.copy_without_tail(node)
    if fmt=="epub":
        parent.append(node)
    else:
        ET.SubElement(parent,CHAR).append(node)

def render(n,fmt,paragraphs,events):
    clear(n,fmt)
    start=0
    j=0
    for i,runs in enumerate(paragraphs):
        p=ET.SubElement(n,H+"p") if fmt=="epub" else n
        first=len(p)
        length=sum(len(r["text"]) for r in runs)
        end=start+length
        cursor=start
        def segment(a,b):
            pos=start
            for r in runs:
                stop=pos+len(r["text"])
                lo,hi=max(a,pos),min(b,stop)
                if lo<hi:
                    emit_run(p,fmt,dict(text=r["text"][lo-pos:hi-pos],marks=r["marks"]))
                pos=stop
        # A boundary offset belongs to the earliest paragraph ending there.
        while j<len(events) and events[j][0]<=end:
            off,node=events[j]
            if off<cursor:
                fail("INVALID_CAPTION_CALL_ORDER")
            segment(cursor,off)
            emit_call(p,fmt,node)
            cursor=off
            j+=1
        segment(cursor,end)
        if fmt=="idml":
            if len(p)==first:
                formatted.ranges(p,[])
            if i<len(paragraphs)-1:
                ET.SubElement(p[-1],"Br")
        start=end
    if j!=len(events):
        fail("UNRESOLVED_CAPTION_CALL")

def members(m,fmt):
    validate(m)
    parts=previous.members(primary(m),fmt)
    selected={v["figureId"]:v["paragraphs"] for v in m["captionParagraphs"]}
    consumed=set()
    for path,root,rows in locations(parts,fmt):
        changed=False
        for ident,n in rows:
            if ident in selected:
                if ident in consumed:
                    fail("DUPLICATE_CAPTION_ID")
                text,events=capture_flat(n,fmt)
                if text!=lexical(selected[ident]):
                    fail("CAPTION_TEXT_MISMATCH")
                render(n,fmt,selected[ident],events)
                consumed.add(ident)
                changed=True
        if changed:
            parts[path]=pub.xml_bytes(root)
    if consumed!=set(selected):
        fail("MISSING_CAPTION")
    return parts

def encode(m,fmt):
    return pub.office.archive(members(m,fmt).items())

def read(n,fmt):
    if fmt=="epub":
        if not any(ch.tag==H+"p" for ch in n):
            return None
        if n.text or not 1<=len(n)<=16:
            fail("INVALID_RICH_CAPTION_PARAGRAPHS")
        groups=list(n)
    else:
        if len(n)<=1:
            return None
        groups=[]
        current=[]
        for ch in list(n)[1:]:
            current.append(ch)
            if ch.find("Br") is not None:
                groups.append(current)
                current=[]
        if not current:
            fail("MISSING_FINAL_CAPTION_PARAGRAPH")
        groups.append(current)
        if len(groups)>16:
            fail("CAPTION_PARAGRAPH_LIMIT")
    ps=[]
    events=[]
    off=0
    for group in groups:
        runs=[]
        def add(text,marks):
            nonlocal off
            if text:
                if runs and runs[-1]["marks"]==marks:
                    runs[-1]["text"]+=text
                else:
                    runs.append(dict(text=text,marks=list(marks)))
                off+=len(text)
        if fmt=="epub":
            if group.tag!=H+"p" or group.attrib or group.tail:
                fail("INVALID_CAPTION_PARAGRAPH")
            add(group.text,[])
            for ch in group:
                if is_call(ch,fmt):
                    events.append((off,previous.copy_without_tail(ch)))
                else:
                    p=ET.Element(H+"p")
                    p.append(previous.copy_without_tail(ch))
                    for r in formatted.read_xhtml(p):
                        add(r["text"],r["marks"])
                add(ch.tail,[])
        else:
            for ch in group:
                if ch.tag!=CHAR:
                    fail("INVALID_CAPTION_RANGE")
                calls=[x for x in ch if is_call(x,fmt)]
                if calls:
                    if len(calls)!=1 or ch.attrib or ch.text or ch.tail:
                        fail("INVALID_CAPTION_CALL_RANGE")
                    events.append((off,previous.copy_without_tail(calls[0])))
                else:
                    r,_=formatted.read_range(ch)
                    if r:
                        add(r["text"],r["marks"])
        ps.append(runs)
        if len(events)>256 or sum(len(p) for p in ps)>1024:
            fail("CAPTION_SCAN_LIMIT")
    return ps,events

def flatten(n,fmt,ps,events):
    clear(n,fmt)
    p=n if fmt=="epub" else n.find(CHAR)
    text=lexical(ps)
    cursor=0
    prior=None
    def segment(value):
        if fmt=="epub":
            if prior is None:
                p.text=value
            else:
                prior.tail=value
        elif value:
            ET.SubElement(p,"Content").text=value
    for off,node in events:
        segment(text[cursor:off])
        prior=node
        p.append(node)
        cursor=off
    segment(text[cursor:])
    if fmt=="idml" and not events and not text:
        ET.SubElement(p,"Content").text=""

def project(data,fmt):
    parts=pub.read_members(data)
    result=dict(parts)
    found=[]
    paras=runs=0
    for path,root,rows in locations(parts,fmt):
        changed=False
        for ident,n in rows:
            value=read(n,fmt)
            if value is not None:
                ps,events=value
                paras+=len(ps)
                runs+=sum(len(p) for p in ps)
                if len(found)>=32 or paras>128 or runs>1024:
                    fail("CAPTION_SCAN_LIMIT")
                found.append(dict(figureId=ident,paragraphs=ps))
                flatten(n,fmt,ps,events)
                changed=True
        if changed:
            result[path]=pub.xml_bytes(root)
    found.sort(key=lambda v:v["figureId"])
    return parts,pub.office.archive(result.items()),found

def reconstruct(m,rows):
    return validate(dict(m,profile=MODEL,captionParagraphs=rows))

def decode(data,fmt):
    try:
        parts,projected,rows=project(data,fmt)
        m=reconstruct(previous.decode(projected,fmt),rows)
        expected=members(m,fmt)
        if set(parts)!=set(expected):
            fail("UNSUPPORTED_PACKAGE_PART")
        for path,raw in parts.items():
            if path=="mimetype" or path.startswith("EPUB/images/"):
                if raw!=expected[path]:
                    fail("ASSET_OR_PACKAGE_MISMATCH")
            elif not pub.same(notes.parse(raw),notes.parse(expected[path])):
                fail("UNSUPPORTED_RICH_CAPTION_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))
    except (KeyError,TypeError,AttributeError,IndexError,ValueError,RecursionError):
        fail("INVALID_RICH_CAPTION_STRUCTURE")

def observe(data,fmt):
    m=decode(data,fmt)
    _,projected,rows=project(data,fmt)
    if reconstruct(previous.observe(projected,fmt),rows)!=m:
        fail("RICH_CAPTION_OBSERVATION_MISMATCH")
    return m

def compare(a,b):
    checks=previous.compare(primary(a),primary(b))["checks"]
    checks.append(dict(id="caption-paragraphs-and-marks",outcome="pass" if a["captionParagraphs"]==b["captionParagraphs"] else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in pub.FORMATS or tf not in pub.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    m=decode(source,sf)
    raw=figures.dump(m)
    target=encode(json.loads(raw),tf)
    returned=encode(decode(target,tf),sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    f,r,rt=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":raw,"target."+tf:target,"returned."+sf:returned}
    return dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
        fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (f,r,rt)) else "fail",
        sourceFormat=sf,targetFormat=tf,forward=f,backward=r,roundTrip=rt,formattedCaptionCount=len(m["captionParagraphs"]),
        artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(raw),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
        diagnostics=["RESTRICTED_NATIVE_CAPTION_PARAGRAPHS_AND_DIRECT_MARKS","CAPTION_SCAN_SHARED_WITH_DECODER",
            "EARLIEST_PARAGRAPH_AT_SHARED_LEXICAL_BOUNDARY","NO_LAYOUT_OR_NATIVE_APPLICATION_VALIDATION",
            "NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"]),files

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
            f.write(figures.dump(report))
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
