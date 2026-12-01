"""Grouped native bibliography calls in hierarchical publication cells and captions."""
import copy
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("cell_figures",Path(__file__).with_name("run-exchange-integrated-publication-cell-figures.py"))
previous=importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
nested,rich,spans,figures=previous.previous,previous.rich,previous.spans,previous.figures
nc=figures.previous.previous
base,pub,notes,body,H=previous.base,previous.pub,previous.notes,previous.body,previous.H
E=base.E
PARA,CHAR=previous.PARA,previous.CHAR
formatted=rich.formatted
bib=nc.bib
ERRORS=previous.ERRORS
MODEL="urn:omi:profile:reference-integrated-publication-visual-citation-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-publication-visual-citation-roundtrip:0.1.0"
ATTRIBUTE="data-omi-visual-citation-group"
KEY="omi.visual.citation.group.v1"
SOURCE="omi-visual-cite-source-"
LINK="omi-visual-cite-link-"

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="visualCitations"},profile=previous.MODEL)

def key(slot):
    if not isinstance(slot,list):
        fail("INVALID_VISUAL_SLOT")
    if len(slot)==2 and slot[0]=="caption" and isinstance(slot[1],str):
        return tuple(slot)
    if len(slot)==5 and slot[0]=="cell" and isinstance(slot[1],str) and all(type(v) is int and v>=0 for v in slot[2:]):
        return tuple(slot)
    fail("INVALID_VISUAL_SLOT")

def model_slots(m):
    for p in list(m["cellParagraphs"])+[p for t in m["nestedTables"] for p in t["cellParagraphs"]]:
        for i,runs in enumerate(p["paragraphs"]):
            yield ("cell",p["tableId"],p["row"],p["column"],i),runs
    for f in list(m["figures"])+[v["figure"] for v in m["cellFigures"]]:
        yield ("caption",f["id"]),[dict(text=f["caption"],marks=[])] if f["caption"] else []

def validate(m):
    if not isinstance(m,dict) or m.get("profile")!=MODEL or "visualCitations" not in m:
        fail("INVALID_VISUAL_CITATION_MODEL")
    previous.validate(primary(m))
    calls=m["visualCitations"]
    if not isinstance(calls,list) or len(calls)+len(m["citations"])+len(m["noteCitations"])>128 or len(calls)+len(m["noteCitations"])+len(m["callOrder"])>256:
        fail("VISUAL_CITATION_LIMIT")
    slots=dict(model_slots(m))
    ids={b["id"] for b in m["bibliography"]}
    total=sum(len(c["targets"]) for c in m["citations"]+m["noteCitations"])
    last=None
    for c in calls:
        if not isinstance(c,dict) or set(c)!={"slot","offset","targets","label"}:
            fail("INVALID_VISUAL_CITATION")
        k=key(c["slot"])
        off=c["offset"]
        if k not in slots or type(off) is not int or not 0<=off<=sum(len(r["text"]) for r in slots[k]):
            fail("INVALID_VISUAL_OFFSET")
        point=(k,off)
        if last is not None and point<last:
            fail("INVALID_VISUAL_CITATION_ORDER")
        last=point
        targets=c["targets"]
        if not isinstance(targets,list) or not 1<=len(targets)<=16 or not all(isinstance(t,str) and t in ids for t in targets) or len(set(targets))!=len(targets):
            fail("INVALID_VISUAL_CITATION_TARGETS")
        if not figures.lexical(c["label"]) or not 1<=len(c["label"])<=256:
            fail("INVALID_VISUAL_CITATION_LABEL")
        total+=len(targets)
        if total>256:
            fail("VISUAL_CITATION_LIMIT")
    figures.dump(m)
    return m

def metadata(c,i):
    raw=bib.structured.dump(dict(profile=PROFILE,ordinal=i,slot=c["slot"],offset=c["offset"],
                                 targets=c["targets"],labelDigest=pub.ref.digest(c["label"].encode("utf-8"))))
    if len(raw)>bib.MAX_METADATA:
        fail("VISUAL_METADATA_LIMIT")
    return raw

def anchor(c,i,fmt):
    raw=metadata(c,i)
    if fmt=="epub":
        n=ET.Element(H+"a",{E+"type":"biblioref","role":"doc-biblioref","href":"#"+c["targets"][0],ATTRIBUTE:raw})
        n.text=c["label"]
    else:
        n=ET.Element("HyperlinkTextSource",{"Self":SOURCE+str(i)})
        p=ET.SubElement(n,"Properties")
        ET.SubElement(ET.SubElement(p,"Label"),"KeyValuePair",{"Key":KEY,"Value":raw})
        ET.SubElement(n,"Content").text=c["label"]
    return n

def link(c,i):
    n=ET.Element("Hyperlink",{"Self":LINK+str(i),"Source":SOURCE+str(i)})
    ET.SubElement(ET.SubElement(n,"Properties"),"Destination",{"type":"object"}).text=bib.base.PREFIX+c["targets"][0]
    return n

def native_slots(parts,fmt):
    def caption(n):
        rect=previous.figure_node(n,fmt)
        if rect is None:
            fail("MISSING_FIGURE")
        p=n.find(H+"figcaption") if fmt=="epub" else n.find(CHAR)
        if p is None:
            fail("MISSING_CAPTION")
        return ("caption",previous.identity(rect,fmt)),p
    def visit(t,depth):
        if depth>nested.MAX_DEPTH:
            fail("TABLE_NESTING_LIMIT")
        ident=previous.identity(t,fmt)
        for r,c,cell in rich.cells(t,fmt):
            i=0
            for n in cell:
                child=nested.nested_child(n,fmt)
                if child is not None:
                    yield from visit(child,depth+1)
                elif previous.figure_node(n,fmt) is not None:
                    yield caption(n)
                elif n.tag==(H+"p" if fmt=="epub" else PARA):
                    yield ("cell",ident,r,c,i),n
                    i+=1
    if fmt=="epub":
        path=base.TEXT
        root=notes.parse(parts[path])
        main=root.find(H+"body")
        rows=[]
        for n in main:
            if n.tag==H+"table":
                rows.extend(visit(n,1))
            elif n.tag==H+"figure":
                rows.append(caption(n))
        yield path,root,rows
    elif fmt=="idml":
        paths,_=base.inventory(parts,fmt)
        for path in paths:
            root=notes.parse(parts[path])
            story=root.find("Story")
            rows=[]
            for n in story:
                t=nested.nested_child(n,fmt)
                if t is not None:
                    rows.extend(visit(t,1))
                elif previous.figure_node(n,fmt) is not None:
                    rows.append(caption(n))
            yield path,root,rows
    else:
        fail("UNSUPPORTED_ROUTE")

def clear(p,fmt,k):
    p.text=None
    for n in list(p):
        if not (fmt=="idml" and k[0]=="caption" and n.tag=="Rectangle"):
            p.remove(n)

def emit(p,fmt,k,runs,calls):
    clear(p,fmt,k)
    for typ,v in nc.fragments(runs,calls):
        if typ=="text":
            if fmt=="epub":
                nc.emit_xhtml(p,v)
            elif k[0]=="cell":
                formatted.ranges(p,[v])
            else:
                ET.SubElement(p,"Content").text=v["text"]
        else:
            i,c=v
            n=anchor(c,i,fmt)
            if fmt=="idml" and k[0]=="cell":
                ET.SubElement(p,CHAR).append(n)
            else:
                p.append(n)

def members(m,fmt):
    validate(m)
    parts=previous.members(primary(m),fmt)
    values=dict(model_slots(m))
    calls={}
    for i,c in enumerate(m["visualCitations"],1):
        calls.setdefault(key(c["slot"]),[]).append((i,c))
    consumed=set()
    for path,root,rows in native_slots(parts,fmt):
        changed=False
        for k,p in rows:
            if k in calls:
                if k in consumed:
                    fail("DUPLICATE_VISUAL_SLOT")
                emit(p,fmt,k,values[k],calls[k])
                consumed.add(k)
                changed=True
        if changed:
            parts[path]=pub.xml_bytes(root)
    if consumed!=set(calls):
        fail("MISSING_VISUAL_SLOT")
    if fmt=="idml" and calls:
        root=notes.parse(parts[base.DESIGN])
        root.extend(link(c,i) for i,c in enumerate(m["visualCitations"],1))
        parts[base.DESIGN]=pub.xml_bytes(root)
    return parts

def encode(m,fmt):
    return pub.office.archive(members(m,fmt).items())

def take(n,fmt,k,off):
    if fmt=="epub":
        raw=n.get(ATTRIBUTE)
        label=n.text or ""
    else:
        pair=n.find("Properties/Label/KeyValuePair")
        if pair is None or pair.get("Key")!=KEY:
            fail("INVALID_VISUAL_LINK")
        raw=pair.get("Value")
        label=n.findtext("Content") or ""
    if not isinstance(raw,str) or not raw or len(raw)>bib.MAX_METADATA:
        fail("INVALID_VISUAL_METADATA")
    try:
        g=json.loads(raw,object_pairs_hook=bib.structured.unique,parse_constant=lambda _:fail("INVALID_VISUAL_METADATA"))
    except (ValueError,RecursionError):
        fail("INVALID_VISUAL_METADATA")
    if not isinstance(g,dict) or set(g)!={"profile","ordinal","slot","offset","targets","labelDigest"}:
        fail("INVALID_VISUAL_METADATA")
    i=g["ordinal"]
    targets=g["targets"]
    if type(i) is not int or not 1<=i<=128 or not isinstance(targets,list) or not 1<=len(targets)<=16 or not all(isinstance(t,str) and pub.ID.fullmatch(t) for t in targets) or len(set(targets))!=len(targets):
        fail("INVALID_VISUAL_METADATA")
    c=dict(slot=list(k),offset=off,targets=targets,label=label)
    clone=copy.deepcopy(n)
    clone.tail=None
    if raw!=metadata(c,i) or not pub.same(clone,anchor(c,i,fmt)):
        fail("VISUAL_CITATION_BINDING_MISMATCH")
    return i,c

def is_call(n,fmt):
    return n.tag==H+"a" and ATTRIBUTE in n.attrib if fmt=="epub" else n.tag=="HyperlinkTextSource" and n.get("Self","").startswith(SOURCE)

def scan(p,fmt,k):
    # Nonvisual links or nested unsupported markup survive projection and are
    # rejected by the earlier decoder or by complete native reconstruction.
    if not any(is_call(n,fmt) for n in p.iter()):
        return None
    runs=[]
    found=[]
    offset=0
    def add(text,marks):
        nonlocal offset
        if text:
            if runs and runs[-1]["marks"]==marks:
                runs[-1]["text"]+=text
            else:
                runs.append(dict(text=text,marks=list(marks)))
            offset+=len(text)
    if fmt=="epub":
        add(p.text,[])
        for n in p:
            if is_call(n,fmt):
                found.append(take(n,fmt,k,offset))
            elif k[0]=="cell":
                q=ET.Element(H+"p")
                fragment=copy.deepcopy(n)
                fragment.tail=None
                q.append(fragment)
                for r in formatted.read_xhtml(q):
                    add(r["text"],r["marks"])
            else:
                fail("UNSUPPORTED_CAPTION_MARKUP")
            add(n.tail,[])
    else:
        for n in p:
            if k[0]=="caption":
                if n.tag=="Rectangle":
                    continue
                if is_call(n,fmt):
                    found.append(take(n,fmt,k,offset))
                elif n.tag=="Content" and not len(n):
                    add(n.text,[])
                else:
                    fail("UNSUPPORTED_CAPTION_MARKUP")
            else:
                a=n.find("HyperlinkTextSource")
                if a is not None and is_call(a,fmt):
                    found.append(take(a,fmt,k,offset))
                else:
                    r,br=formatted.read_range(n)
                    if br:
                        fail("UNSUPPORTED_CELL_BREAK")
                    if r:
                        add(r["text"],r["marks"])
    if not found:
        fail("INVALID_VISUAL_CITATION_PLACEMENT")
    clear(p,fmt,k)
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
    for path,root,rows in native_slots(parts,fmt):
        changed=False
        for k,p in rows:
            values=scan(p,fmt,k)
            if values is not None:
                found.extend(values)
                if len(found)>128:
                    fail("VISUAL_CITATION_LIMIT")
                changed=True
        if changed:
            result[path]=pub.xml_bytes(root)
    found.sort(key=lambda v:v[0])
    if [i for i,_ in found]!=list(range(1,len(found)+1)):
        fail("INVALID_VISUAL_CITATION_ORDINAL")
    if fmt=="idml":
        root=notes.parse(parts[base.DESIGN])
        links=[n for n in root.findall("Hyperlink") if n.get("Source","").startswith(SOURCE)]
        if len(links)!=len(found) or any(not pub.same(n,link(c,i)) for n,(i,c) in zip(links,found)):
            fail("VISUAL_CITATION_LINK_MISMATCH")
        if links:
            for n in links:
                root.remove(n)
            result[base.DESIGN]=pub.xml_bytes(root)
    return parts,pub.office.archive(result.items()),[c for _,c in found]

def reconstruct(m,calls):
    return validate(dict(m,profile=MODEL,visualCitations=calls))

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
                fail("UNSUPPORTED_VISUAL_CITATION_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))
    except (KeyError,TypeError,AttributeError,IndexError,ValueError,RecursionError):
        fail("INVALID_VISUAL_CITATION_STRUCTURE")

def observe(data,fmt):
    m=decode(data,fmt)
    _,projected,calls=project(data,fmt)
    if reconstruct(previous.observe(projected,fmt),calls)!=m:
        fail("VISUAL_CITATION_OBSERVATION_MISMATCH")
    return m

def compare(a,b):
    checks=previous.compare(primary(a),primary(b))["checks"]
    checks.append(dict(id="visual-citation-slots-and-targets",outcome="pass" if a["visualCitations"]==b["visualCitations"] else "fail"))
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
        sourceFormat=sf,targetFormat=tf,forward=f,backward=r,roundTrip=rt,visualCitationCount=len(m["visualCitations"]),
        artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(raw),target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
        diagnostics=["RESTRICTED_NATIVE_VISUAL_BIBLIOGRAPHY_CALLS","SECONDARY_TARGETS_METADATA_ONLY","VISUAL_SCAN_SHARED_WITH_DECODER",
            "NO_VISUAL_FOOTNOTE_OR_ENDNOTE_RELOCATION","NO_NATIVE_APPLICATION_OR_STANDARD_VALIDATION","NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"]),files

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
