"""Restricted combined EPUB/IDML note and grouped bibliography exchange."""
import copy
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

HERE=Path(__file__).parent
def load(name):
    spec=importlib.util.spec_from_file_location(name,HERE/(name+".py"))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

notes=load("run-exchange-publication-mixed-note-roundtrip")
bib=load("run-exchange-publication-grouped-citation-roundtrip")
pub,body,H,E,I=notes.pub,notes.body,notes.H,notes.E,notes.I
PROFILE="urn:omi:profile:reference-integrated-publication-roundtrip:0.1.0"
MODEL="urn:omi:profile:reference-integrated-publication-document:0.1.0"
DESIGN="designmap.xml"
SPREAD="Spreads/Spread_fixture.xml"
TEXT="EPUB/text.xhtml"
END=notes.end.END_PATH
END_ID=notes.end.END_STORY
ERRORS=(body.ReviewError,bib.body.ReviewError,pub.body.ReviewError)

def fail(code):
    raise body.ReviewError(code)

def components(model):
    return (dict(records=model["records"],notes=model["notes"]),
            dict(records=model["records"],bibliography=model["bibliography"],citations=model["citations"]))

def validate(model):
    if not isinstance(model,dict) or set(model)!={"profile","records","notes","bibliography","citations","callOrder"} or model["profile"]!=MODEL:
        fail("INVALID_INTEGRATED_PUBLICATION_MODEL")
    nm,bm=components(model)
    try:
        notes.validate(nm)
        bib.validate(bm)
    except ERRORS as exc:
        fail(str(exc))
    except (TypeError,KeyError,AttributeError,IndexError,ValueError,RecursionError):
        fail("INVALID_COMPONENT_MODEL")
    ids=[r["id"] for r in model["records"]+model["bibliography"]+model["notes"]]
    if len(set(ids))!=len(ids) or END_ID in ids:
        fail("INTEGRATED_IDENTITY_COLLISION")
    order=model["callOrder"]
    if not isinstance(order,list) or len(order)!=len(model["notes"])+len(model["citations"]) or len(order)>256:
        fail("INVALID_MIXED_OCCURRENCE_INVENTORY")
    positions={r["id"]:i for i,r in enumerate(model["records"])}
    counts={"note":0,"citation":0}
    last=(-1,-1)
    for c in order:
        if not isinstance(c,dict) or set(c)!={"kind","index"} or c["kind"] not in ("note","citation") or type(c["index"]) is not int:
            fail("INVALID_MIXED_OCCURRENCE")
        k=c["kind"]
        counts[k]+=1
        rows=model["notes" if k=="note" else "citations"]
        if counts[k]!=c["index"] or c["index"]>len(rows):
            fail("INVALID_MIXED_OCCURRENCE")
        row=rows[c["index"]-1]
        point=(positions[row["owner"]],row["offset"])
        if point<last:
            fail("INVALID_MIXED_ANCHOR_ORDER")
        last=point
    if counts!={"note":len(model["notes"]),"citation":len(model["citations"])}:
        fail("INVALID_MIXED_OCCURRENCE_INVENTORY")
    return model

def story_path(ident):
    return bib.base.story_path(ident)

def classify(n,fmt):
    if fmt=="epub" and n.tag==H+"a":
        return {"noteref":"note","biblioref":"citation"}.get(n.get(E+"type"))
    if fmt=="idml":
        if n.tag in ("Footnote","Endnote"):
            return "note"
        if n.tag=="HyperlinkTextSource":
            return "citation"
    return None

def slots(parts,fmt,paths=None):
    if fmt=="epub":
        root=notes.parse(parts[TEXT])
        return [(TEXT,root,[(p.get("id"),p) for p in root.findall(H+"body/"+H+"p")])]
    result=[]
    for path in paths:
        root=notes.parse(parts[path])
        story=root.find("Story")
        ch=bib.base.range_node(root)
        result.append((path,root,[(story.get("Self"),ch)]))
    return result

def render(slot,fmt,text,events,keep=None):
    for n in list(slot):
        slot.remove(n)
    slot.text=None
    cursor=0
    prev=None
    for offset,k,node in events:
        if keep is not None and keep!=k:
            continue
        chunk=text[cursor:offset]
        if fmt=="idml":
            if chunk:
                ET.SubElement(slot,"Content").text=chunk
        elif prev is None:
            slot.text=chunk
        else:
            prev.tail=chunk
        prev=copy.deepcopy(node)
        prev.tail=None
        slot.append(prev)
        cursor=offset
    chunk=text[cursor:]
    if fmt=="idml":
        if chunk:
            ET.SubElement(slot,"Content").text=chunk
    elif prev is None:
        slot.text=chunk
    else:
        prev.tail=chunk

def members(model,fmt):
    validate(model)
    if fmt not in pub.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    nm,bm=components(model)
    try:
        np,bp=dict(notes.members(nm,fmt)),dict(bib.members(bm,fmt))
    except ERRORS as exc:
        fail(str(exc))
    paths=[story_path(r["id"]) for r in model["records"]]
    calls={"note":[],"citation":[]}
    for parts,k in ((np,"note"),(bp,"citation")):
        for _,_,rows in slots(parts,fmt,paths):
            calls[k].extend(n for _,p in rows for n in p if classify(n,fmt)==k)
    events={}
    for c in model["callOrder"]:
        k,i=c["kind"],c["index"]-1
        row=model["notes" if k=="note" else "citations"][i]
        events.setdefault(row["owner"],[]).append((row["offset"],k,calls[k][i]))
    result=dict(bp)
    if fmt=="epub":
        root=notes.parse(np[TEXT])
        main=root.find(H+"body")
        main.append(copy.deepcopy(notes.parse(bp[TEXT]).find(H+"body/"+H+"section")))
        result[TEXT]=pub.xml_bytes(root)
    else:
        result[END]=np[END]
        design=notes.parse(bp[DESIGN])
        design.set("StoryList",design.get("StoryList")+" "+END_ID)
        # Keep all story declarations before hyperlink declarations.
        declaration=next(n for n in notes.parse(np[DESIGN]).findall(I+"Story") if n.get("src")==END)
        design.insert(1+len(model["records"])+len(model["bibliography"]),copy.deepcopy(declaration))
        result[DESIGN]=pub.xml_bytes(design)
        spread=notes.parse(bp[SPREAD])
        frame=notes.parse(np[SPREAD]).find("Spread/EndnoteTextFrame")
        spread.find("Spread").append(copy.deepcopy(frame))
        result[SPREAD]=pub.xml_bytes(spread)
    lookup={r["id"]:r["text"] for r in model["records"]}
    for path,root,rows in slots(result,fmt,paths):
        for ident,slot in rows:
            render(slot,fmt,lookup[ident],events.get(ident,[]))
        result[path]=pub.xml_bytes(root)
    return result

def encode(model,fmt):
    return pub.office.archive(members(model,fmt).items())

def inventory(parts,fmt):
    if fmt=="epub":
        if set(parts)!=set(pub.EPUB_PARTS):
            fail("UNSUPPORTED_PACKAGE_PART")
        return [],[]
    if fmt!="idml" or END not in parts or DESIGN not in parts or SPREAD not in parts:
        fail("MISSING_PACKAGE_PART")
    paths=[]
    entries=[]
    seen=set()
    found_bibliography=False
    for d in notes.parse(parts[DESIGN]).findall(I+"Story"):
        path=d.get("src")
        if path in seen or path not in parts:
            fail("INVALID_STORY_INVENTORY")
        seen.add(path)
        if path==END:
            continue
        root=notes.parse(parts[path])
        ch=bib.base.range_node(root)
        if len(ch) and ch[0].tag=="HyperlinkTextDestination":
            found_bibliography=True
            entries.append(path)
        else:
            if found_bibliography:
                fail("INVALID_STORY_ORDER")
            paths.append(path)
    if END not in seen or set(parts)!={"mimetype",DESIGN,SPREAD,END,*paths,*entries}:
        fail("UNSUPPORTED_PACKAGE_PART")
    return paths,entries

def scan(parts,fmt,paths):
    records=[]
    events={}
    order=[]
    count={"note":0,"citation":0}
    for _,_,rows in slots(parts,fmt,paths):
        for ident,slot in rows:
            text="" if fmt=="idml" else slot.text or ""
            for n in slot:
                if fmt=="idml" and n.tag=="Content":
                    if len(n):
                        fail("UNSUPPORTED_BODY_CONTENT")
                    text+=n.text or ""
                    continue
                k=classify(n,fmt)
                if k is None:
                    fail("UNSUPPORTED_MIXED_INLINE")
                count[k]+=1
                if len(order)>=256:
                    fail("RESOURCE_LIMIT")
                order.append(dict(kind=k,index=count[k]))
                events.setdefault(ident,[]).append((len(text),k,n))
                if fmt=="epub":
                    text+=n.tail or ""
            records.append(dict(id=ident,text=text))
    return records,events,order

def trim_idml(parts,keep,paths,entries):
    design=notes.parse(parts[DESIGN])
    spread=notes.parse(parts[SPREAD])
    removed=set(entries if keep=="note" else [END])
    for n in list(design):
        if n.tag==I+"Story" and n.get("src") in removed or keep=="note" and n.tag=="Hyperlink":
            design.remove(n)
    # Retain exact original frame attributes and survivor order; only
    # remove frames belonging to the other component.
    removed_ids={notes.parse(parts[p]).find("Story").get("Self") for p in removed}
    for n in list(spread.find("Spread")):
        if n.get("ParentStory") in removed_ids:
            spread.find("Spread").remove(n)
    design.set("StoryList"," ".join(s for s in design.get("StoryList","").split() if s not in removed_ids))
    for p in removed:
        parts.pop(p)
    parts[DESIGN]=pub.xml_bytes(design)
    parts[SPREAD]=pub.xml_bytes(spread)

def split(data,fmt):
    if fmt not in pub.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    parts=pub.read_members(data)
    paths,entries=inventory(parts,fmt)
    records,events,order=scan(parts,fmt,paths)
    lookup={r["id"]:r["text"] for r in records}
    projected=[]
    for keep in ("note","citation"):
        dest=dict(parts)
        if fmt=="epub":
            root=notes.parse(dest[TEXT])
            main=root.find(H+"body")
            for n in list(main):
                if (keep=="note" and n.tag==H+"section" and n.get(E+"type")=="bibliography" or
                    keep=="citation" and (n.tag==H+"aside" or n.tag==H+"section" and n.get(E+"type")=="endnotes")):
                    main.remove(n)
            dest[TEXT]=pub.xml_bytes(root)
        else:
            trim_idml(dest,keep,paths,entries)
        for path,root,rows in slots(dest,fmt,paths):
            for ident,slot in rows:
                render(slot,fmt,lookup[ident],events.get(ident,[]),keep)
            dest[path]=pub.xml_bytes(root)
        projected.append(pub.office.archive(dest.items()))
    return parts,order,projected

def combine(nm,bm,order):
    if nm["records"]!=bm["records"]:
        fail("COMPONENT_BODY_MISMATCH")
    return validate(dict(profile=MODEL,records=nm["records"],notes=nm["notes"],
                         bibliography=bm["bibliography"],citations=bm["citations"],callOrder=order))

def decode(data,fmt):
    parts,order,(n,b)=split(data,fmt)
    try:
        model=combine(notes.decode(n,fmt),bib.decode(b,fmt),order)
    except ERRORS as exc:
        fail(str(exc))
    expected=members(model,fmt)
    if set(expected)!=set(parts):
        fail("UNSUPPORTED_PACKAGE_PART")
    for path,raw in parts.items():
        if path=="mimetype":
            if raw!=expected[path]:
                fail("INVALID_PACKAGE_TYPE")
        elif not pub.same(notes.parse(raw),notes.parse(expected[path])):
            fail("UNSUPPORTED_COMBINED_NATIVE_STRUCTURE")
    return model

def observe(data,fmt):
    decoded=decode(data,fmt)
    _,order,(n,b)=split(data,fmt)
    try:
        observed=combine(notes.observe(n,fmt),bib.observe(b,fmt),order)
    except ERRORS as exc:
        fail(str(exc))
    if observed!=decoded:
        fail("COMPONENT_OBSERVATION_MISMATCH")
    return observed

def compare(a,b):
    checks=[dict(id=k,outcome="pass" if a[k]==b[k] else "fail") for k in
            ("records","notes","bibliography","citations","callOrder")]
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in pub.FORMATS or tf not in pub.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    model=decode(source,sf)
    intermediate=json.dumps(model,sort_keys=True,ensure_ascii=True,separators=(",",":")).encode()
    if len(intermediate)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    target=encode(json.loads(intermediate),tf)
    returned=encode(decode(target,tf),sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":intermediate,"target."+tf:target,"returned."+sf:returned}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=pub.ref.digest(source),intermediate=pub.ref.digest(intermediate),
                               target=pub.ref.digest(target),returned=pub.ref.digest(returned)),
                diagnostics=["RESTRICTED_COMBINED_PUBLICATION_FIXTURE_ONLY","SECONDARY_TARGETS_METADATA_ONLY",
                             "COMPONENT_OBSERVERS_RUN_ON_PROJECTED_PACKAGES","MIXED_ORDER_READ_FROM_NATIVE_BODY",
                             "NO_CITATIONS_INSIDE_NOTES","NO_LAYOUT_OR_NATIVE_APPLICATION_VALIDATION",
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
        for name,data in files.items():
            with (out/name).open("xb") as f:
                f.write(data)
        with (out/"report.json").open("x",encoding="utf-8") as f:
            json.dump(report,f,ensure_ascii=True)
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
