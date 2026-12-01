"""Combined DOCX/ODT reference notes and grouped bibliography, restricted scope."""
import copy
import importlib.util
import io
import json
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

HERE=Path(__file__).parent
def load(name):
    spec=importlib.util.spec_from_file_location(name,HERE/(name+".py"))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

notes=load("run-exchange-office-formatted-note-roundtrip")
bib=load("run-exchange-office-grouped-citation-roundtrip")
base,office,body,ref=bib.base,bib.office,bib.body,bib.ref
W,W14,X,T,O,M=bib.W,bib.W14,bib.X,bib.T,bib.O,bib.M
PROFILE="urn:omi:profile:reference-integrated-office-roundtrip:0.1.0"
MODEL="urn:omi:profile:reference-integrated-office-document:0.1.0"
FORMATS=bib.FORMATS
NOTE_PARTS=("word/footnotes.xml","word/endnotes.xml")
CT="[Content_Types].xml"
RELS=base.RELS
MANIFEST="META-INF/manifest.xml"
SIDES=(bib.contributors.SIDE,bib.SIDE)
ERRORS=(body.ReviewError,notes.body.ReviewError,notes.office.body.ReviewError)

def fail(code):
    raise body.ReviewError(code)

def validate(model):
    if not isinstance(model,dict) or set(model)!={"profile","paragraphs","notes","bibliography","citations","callOrder"} or model["profile"]!=MODEL:
        fail("INVALID_OFFICE_INTEGRATED_MODEL")
    nm,bm=components(model)
    try:
        notes.validate(nm)
        bib.validate(bm)
    except ERRORS as exc:
        fail(str(exc))
    except (TypeError,KeyError,AttributeError,IndexError,ValueError,RecursionError):
        fail("INVALID_OFFICE_COMPONENT_MODEL")
    order=model["callOrder"]
    if not isinstance(order,list) or len(order)!=len(model["notes"])+len(model["citations"]) or len(order)>256:
        fail("INVALID_MIXED_OCCURRENCE_INVENTORY")
    pos={r["id"]:i for i,r in enumerate(model["paragraphs"])}
    counts={"note":0,"citation":0}
    last=(-1,-1)
    for c in order:
        if not isinstance(c,dict) or set(c)!={"kind","index"} or c.get("kind") not in ("note","citation") or type(c["index"]) is not int:
            fail("INVALID_MIXED_OCCURRENCE")
        k=c["kind"]
        counts[k]+=1
        rows=model["notes" if k=="note" else "citations"]
        if counts[k]!=c["index"] or c["index"]>len(rows):
            fail("INVALID_MIXED_OCCURRENCE")
        row=rows[c["index"]-1]
        point=(pos[row["owner"]],row["offset"])
        if point<last:
            fail("INVALID_MIXED_ANCHOR_ORDER")
        last=point
    if counts!={"note":len(model["notes"]),"citation":len(model["citations"])}:
        fail("INVALID_MIXED_OCCURRENCE_INVENTORY")
    return model

def components(model):
    return (dict(paragraphs=model["paragraphs"],notes=model["notes"]),
            dict(paragraphs=model["paragraphs"],bibliography=model["bibliography"],citations=model["citations"]))

def combine(nm,bm,order):
    if nm["paragraphs"]!=bm["paragraphs"]:
        fail("COMPONENT_BODY_MISMATCH")
    return validate(dict(profile=MODEL,paragraphs=nm["paragraphs"],notes=nm["notes"],
                         bibliography=bm["bibliography"],citations=bm["citations"],callOrder=order))

def path(fmt):
    return "word/document.xml" if fmt=="docx" else "content.xml"

def paragraphs(root,fmt):
    return root.findall(W+"body/"+W+"p" if fmt=="docx" else O+"body/"+O+"text/"+T+"p")

def parse(raw):
    return office.strict_xml(raw.encode() if isinstance(raw,str) else raw)

def is_note(node,fmt):
    return (node.tag==W+"r" and len(node)==1 and node[0].tag in (W+"footnoteReference",W+"endnoteReference")) if fmt=="docx" else node.tag==T+"note"

def is_citation(node,fmt):
    return node.tag==(W+"fldSimple" if fmt=="docx" else T+"bibliography-mark")

def groups_in(root,fmt,counts):
    calls=[n for p in paragraphs(root,fmt) for n in p if is_citation(n,fmt)]
    result=[]
    cursor=0
    for size in counts:
        size=1 if fmt=="docx" else size
        result.append(calls[cursor:cursor+size])
        cursor+=size
    if cursor!=len(calls) or any(not batch for batch in result):
        fail("CITATION_GROUP_INVENTORY_MISMATCH")
    return result

def render_body(root,fmt,rows,events,keep=None):
    """Render explicit text chunks; labels are never included in body offsets."""
    ps=paragraphs(root,fmt)
    if len(ps)!=len(rows):
        fail("BODY_INVENTORY_MISMATCH")
    for p,row in zip(ps,rows):
        for child in list(p):
            p.remove(child)
        p.text=None
        cursor=0
        prev=None
        for offset,k,batch in events.get(row["id"],[]):
            if keep is not None and keep!=k:
                continue
            chunk=row["text"][cursor:offset]
            if fmt=="docx":
                # Note-only profile omits empty text runs. Bibliography and
                # combined profiles explicitly preserve the empty run.
                if chunk or keep!="note":
                    base.word_run(p,row["language"],chunk)
            elif prev is None:
                p.text=chunk
            else:
                prev.tail=chunk
            for original in batch:
                n=copy.deepcopy(original)
                n.tail=None
                p.append(n)
                prev=n
            cursor=offset
        chunk=row["text"][cursor:]
        if fmt=="docx":
            if chunk or keep!="note":
                base.word_run(p,row["language"],chunk)
        elif prev is None:
            p.text=chunk
        else:
            prev.tail=chunk
    return root

def scan_body(root,fmt,group_rows):
    """Read order from the original mixed native elements, not the sidecar."""
    rows,events,order=[],{},[]
    count={"note":0,"citation":0}
    for p in paragraphs(root,fmt):
        ident="p"+p.get(W14+"paraId","") if fmt=="docx" else p.get(X+"id")
        text="" if fmt=="docx" else p.text or ""
        language=None if fmt=="docx" else p.get(X+"lang")
        children=list(p)
        i=0
        while i<len(children):
            n=children[i]
            if is_note(n,fmt):
                k="note";batch=[n]
            elif is_citation(n,fmt):
                k="citation"
                if fmt=="odt":
                    if count[k]>=len(group_rows):
                        fail("CITATION_GROUP_INVENTORY_MISMATCH")
                    g=group_rows[count[k]]
                    size=len(g["targets"])
                    batch=children[i:i+size]
                    if (len(batch)!=size or any(not is_citation(x,fmt) for x in batch) or
                        (ident,len(text))!=(g["owner"],g["offset"]) or
                        [x.get(T+"identifier") for x in batch]!=g["targets"] or
                        any(x.tail for x in batch[:-1]) or any(x.text for x in batch[1:])):
                        fail("NONCONTIGUOUS_OR_MISMATCHED_CITATION_GROUP")
                else:
                    batch=[n]
            elif fmt=="docx" and n.tag==W+"r":
                t=n.find(W+"t")
                l=n.find(W+"rPr/"+W+"lang")
                if t is None or l is None or language is not None and language!=l.get(W+"val"):
                    fail("UNSUPPORTED_BODY_RUN")
                language=l.get(W+"val")
                text+=t.text or ""
                i+=1
                continue
            else:
                fail("UNSUPPORTED_MIXED_INLINE")
            count[k]+=1
            if len(order)>=256:
                fail("RESOURCE_LIMIT")
            order.append(dict(kind=k,index=count[k]))
            events.setdefault(ident,[]).append((len(text),k,batch))
            if fmt=="odt":
                text+=batch[-1].tail or ""
            i+=len(batch)
        rows.append(dict(id=ident,language=language,text=text))
    if fmt=="odt" and count["citation"]!=len(group_rows):
        fail("CITATION_GROUP_INVENTORY_MISMATCH")
    return rows,events,order

def note_ct(node):
    return node.get("PartName") in {"/"+p for p in NOTE_PARTS}

def note_rel(node):
    return node.get("Target") in ("footnotes.xml","endnotes.xml")

def members(model,fmt):
    validate(model)
    nm,bm=components(model)
    try:
        np,bp=dict(notes.members(nm,fmt)),dict(bib.members(bm,fmt))
    except ERRORS as exc:
        fail(str(exc))
    nr,br=parse(np[path(fmt)]),parse(bp[path(fmt)])
    ns=[[n] for p in paragraphs(nr,fmt) for n in p if is_note(n,fmt)]
    bs=groups_in(br,fmt,[len(c["targets"]) for c in model["citations"]])
    events={}
    for c in model["callOrder"]:
        k,i=c["kind"],c["index"]-1
        row=model["notes" if k=="note" else "citations"][i]
        events.setdefault(row["owner"],[]).append((row["offset"],k,(ns if k=="note" else bs)[i]))
    result=dict(bp)
    if fmt=="docx":
        for name in NOTE_PARTS:
            result[name]=np[name]
        for name,predicate in ((CT,note_ct),(RELS,note_rel)):
            dest=parse(bp[name])
            dest.extend(copy.deepcopy(n) for n in parse(np[name]) if predicate(n))
            result[name]=base.xml(dest)
    else:
        for i,node in enumerate(nr.findall(O+"automatic-styles")):
            br.insert(i,copy.deepcopy(node))
    result[path(fmt)]=base.xml(render_body(br,fmt,model["paragraphs"],events))
    return result

def encode(model,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    return office.archive(members(model,fmt).items())

def read(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    required=base.PARTS[fmt]+(NOTE_PARTS if fmt=="docx" else SIDES)
    parts=body.package(data,required)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if set(z.namelist())!=set(required):
            fail("UNSUPPORTED_PACKAGE_PART")
        if fmt=="odt":
            i=z.infolist()[0]
            if i.filename!="mimetype" or i.compress_type!=zipfile.ZIP_STORED or i.extra:
                fail("UNSUPPORTED_ODT_MIMETYPE_ENTRY")
    return {k:parts[k] for k in required}

def split(parts,fmt):
    root=parse(parts[path(fmt)])
    groups=bib.read_groups(parts[bib.SIDE]) if fmt=="odt" else []
    rows,events,order=scan_body(root,fmt,groups)
    np=dict(parts)
    bp=dict(parts)
    if fmt=="docx":
        for name in NOTE_PARTS:
            bp.pop(name)
        for name in (base.SOURCE,base.PROPS,base.CUSTOM_RELS):
            np.pop(name)
        for name,predicate in ((CT,note_ct),(RELS,note_rel)):
            bn=parse(parts[name])
            nn=parse(parts[name])
            for n in list(bn):
                if predicate(n):
                    bn.remove(n)
            for n in list(nn):
                if name==RELS and not predicate(n) or name==CT and (
                    n.get("Extension")=="xml" or n.get("PartName")=="/"+base.PROPS):
                    nn.remove(n)
            bp[name]=base.xml(bn)
            np[name]=base.xml(nn)
    else:
        for name in SIDES:
            np.pop(name)
        manifest=parse(np[MANIFEST])
        for node in list(manifest):
            if node.get(M+"full-path") in SIDES:
                manifest.remove(node)
        np[MANIFEST]=base.xml(manifest)
    for dest,keep in ((np,"note"),(bp,"citation")):
        tree=copy.deepcopy(root)
        if fmt=="odt" and keep=="citation":
            for node in tree.findall(O+"automatic-styles"):
                tree.remove(node)
        dest[path(fmt)]=base.xml(render_body(tree,fmt,rows,events,keep))
    return order,office.archive(np.items()),office.archive(bp.items())

def decode(data,fmt):
    parts=read(data,fmt)
    order,n,b=split(parts,fmt)
    try:
        model=combine(notes.decode(n,fmt),bib.decode(b,fmt),order)
    except ERRORS as exc:
        fail(str(exc))
    # No unknown metadata, text run attributes, orphan parts or alternate
    # structures may disappear during projection and canonical rebuilding.
    expected=members(model,fmt)
    if set(expected)!=set(parts):
        fail("UNSUPPORTED_PACKAGE_PART")
    for name,raw in parts.items():
        value=expected[name]
        if name=="mimetype":
            if raw!=(value.encode() if isinstance(value,str) else value):
                fail("INVALID_PACKAGE_TYPE")
        elif not base.same(parse(raw),parse(value)):
            fail("UNSUPPORTED_COMBINED_NATIVE_STRUCTURE")
    return model

def observe(data,fmt):
    decoded=decode(data,fmt)
    order,n,b=split(read(data,fmt),fmt)
    try:
        nm=notes.observe(n,fmt)
        for p in nm["paragraphs"]:
            if p.get("kind")!="paragraph":
                fail("UNEXPECTED_BLOCK_KIND")
        nm["paragraphs"]=[{k:p[k] for k in ("id","language","text")} for p in nm["paragraphs"]]
        model=combine(nm,bib.observe(b,fmt),order)
    except ERRORS as exc:
        fail(str(exc))
    if decoded!=model:
        fail("COMPONENT_OBSERVATION_MISMATCH")
    return model

def compare(a,b):
    checks=[dict(id=k,outcome="pass" if a[k]==b[k] else "fail") for k in
            ("paragraphs","notes","bibliography","citations","callOrder")]
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in FORMATS or tf not in FORMATS or sf==tf:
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
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),
                               target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_COMBINED_OFFICE_FIXTURE_ONLY","ODT_CONTRIBUTORS_AND_GROUP_CONTEXT_REQUIRED",
                             "COMPONENT_OBSERVERS_RUN_ON_PROJECTED_PACKAGES","MIXED_ORDER_READ_FROM_NATIVE_BODY",
                             "NO_UNCITED_RECORDS_OR_NOTE_INTERNAL_CITATIONS","NATIVE_APPLICATION_REFRESH_NOT_RUN",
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
