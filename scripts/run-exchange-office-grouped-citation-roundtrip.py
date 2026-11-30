"""Grouped Word CITATION fields and ODF context-assisted bibliography marks."""
import importlib.util
import io
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("contributors",Path(__file__).with_name("run-exchange-office-contributor-bibliography-roundtrip.py"))
contributors=importlib.util.module_from_spec(spec)
spec.loader.exec_module(contributors)
base,body,office,ref=contributors.base,contributors.body,contributors.office,contributors.ref
W,W14,X,T,O,M=base.W,base.W14,base.X,base.T,base.O,contributors.M
FORMATS=base.FORMATS
PROFILE="urn:omi:profile:reference-office-grouped-citation-roundtrip:0.1.0"
NS="{urn:omi:profile:office-citation-groups:0.1.0}"
SIDE="omi-bibliography-citation-groups.xml"
# Synthetic nonempty label ONLY in the internal single-target projection.
SECONDARY="[OMI secondary]"
TAG=r"[A-Za-z][A-Za-z0-9_]{0,31}"
INSTR=re.compile(r" CITATION "+TAG+r"(?: \\m "+TAG+r"){0,15} ")

def fail(code="UNSUPPORTED_OFFICE_CITATION_GROUP"):
    raise body.ReviewError(code)

def instruction(ids):
    return " CITATION "+ids[0]+"".join(" \\m "+x for x in ids[1:])+" "

def parse_instruction(value):
    if not isinstance(value,str) or not INSTR.fullmatch(value):
        fail("UNSUPPORTED_CITATION_FIELD")
    ids=value[len(" CITATION "):-1].split(" \\m ")
    if len(set(ids))!=len(ids):
        fail("DUPLICATE_GROUP_TARGET")
    return ids

def expanded(model):
    return dict(paragraphs=model["paragraphs"],bibliography=model["bibliography"],citations=[
        dict(owner=c["owner"],offset=c["offset"],target=target,label=c["label"] if i==0 else SECONDARY)
        for c in model["citations"] for i,target in enumerate(c["targets"])])

def validate(model):
    if not isinstance(model,dict) or set(model)!={"paragraphs","bibliography","citations"} or not isinstance(model["citations"],list) or not 1<=len(model["citations"])<=256:
        fail()
    total=0
    for c in model["citations"]:
        if not isinstance(c,dict) or set(c)!={"owner","offset","targets","label"}:
            fail()
        ids=c["targets"]
        if not isinstance(ids,list) or not 1<=len(ids)<=16 or not all(isinstance(x,str) and base.TAG.fullmatch(x) for x in ids):
            fail("INVALID_CITATION_GROUP")
        if len(set(ids))!=len(ids):
            fail("DUPLICATE_GROUP_TARGET")
        total+=len(ids)
        if total>256:
            fail("RESOURCE_LIMIT")
    contributors.validate(expanded(model))
    return model

def group_side(calls):
    root=ET.Element(NS+"groups",{"profile":PROFILE})
    for i,c in enumerate(calls,1):
        node=ET.SubElement(root,NS+"group",{"ordinal":str(i),"owner":c["owner"],"offset":str(c["offset"])})
        for target in c["targets"]:
            ET.SubElement(node,NS+"target",{"id":target})
    return root

def read_groups(raw):
    root=office.strict_xml(raw)
    if root.tag!=NS+"groups" or root.get("profile")!=PROFILE or not 1<=len(root)<=256:
        fail("INVALID_GROUP_CONTEXT")
    groups=[]
    total=0
    for i,node in enumerate(root,1):
        offset=node.get("offset","")
        if node.tag!=NS+"group" or node.get("ordinal")!=str(i) or not re.fullmatch(r"0|[1-9][0-9]{0,6}",offset):
            fail("INVALID_GROUP_CONTEXT")
        targets=[n.get("id") for n in node]
        if not 1<=len(targets)<=16 or any(n.tag!=NS+"target" for n in node) or not all(isinstance(x,str) and base.TAG.fullmatch(x) for x in targets):
            fail("INVALID_GROUP_CONTEXT")
        if len(set(targets))!=len(targets):
            fail("DUPLICATE_GROUP_TARGET")
        total+=len(targets)
        if total>256:
            fail("RESOURCE_LIMIT")
        groups.append(dict(owner=node.get("owner"),offset=int(offset),targets=targets))
    return groups

def field_nodes(root):
    return [n for p in root.findall(W+"body/"+W+"p") for n in p if n.tag==W+"fldSimple"]

def members(model,fmt):
    validate(model)
    result=dict(contributors.members(expanded(model),fmt))
    calls=model["citations"]
    if fmt=="docx":
        path="word/document.xml"
        root=ET.fromstring(result[path])
        nodes=field_nodes(root)
        parent={n:p for p in root.findall(W+"body/"+W+"p") for n in p}
        cursor=0
        for c in calls:
            size=len(c["targets"])
            first=nodes[cursor]
            p=parent[first]
            first.set(W+"instr",instruction(c["targets"]))
            for n in nodes[cursor+1:cursor+size]:
                if parent[n] is not p:
                    fail("GROUP_PROJECTION_MISMATCH")
                idx=list(p).index(n)
                # The single-target writer inserts an empty body run before
                # every secondary field at this same position.
                p.remove(p[idx-1])
                p.remove(n)
            cursor+=size
        result[path]=base.xml(root)
    elif fmt=="odt":
        path="content.xml"
        root=ET.fromstring(result[path])
        nodes=list(root.iter(T+"bibliography-mark"))
        cursor=0
        for c in calls:
            size=len(c["targets"])
            for n in nodes[cursor+1:cursor+size]:
                n.text=None
            cursor+=size
        result[path]=base.xml(root)
        manifest=ET.fromstring(result["META-INF/manifest.xml"])
        ET.SubElement(manifest,M+"file-entry",{M+"full-path":SIDE,M+"media-type":"text/xml"})
        result["META-INF/manifest.xml"]=base.xml(manifest)
        result[SIDE]=base.xml(group_side(calls))
    else:
        fail("UNSUPPORTED_ROUTE")
    return list(result.items())

def read(data,fmt):
    if fmt=="docx":
        return contributors.read(data,fmt)
    if fmt!="odt":
        fail("UNSUPPORTED_ROUTE")
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    required=base.PARTS["odt"]+(contributors.SIDE,SIDE)
    parts=body.package(data,required)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if set(z.namelist())!=set(required):
            fail("UNSUPPORTED_PACKAGE_PART")
        i=z.infolist()[0]
        if i.filename!="mimetype" or i.compress_type!=zipfile.ZIP_STORED or i.extra:
            fail("UNSUPPORTED_ODT_MIMETYPE_ENTRY")
    return parts

def project(parts,fmt):
    projected=dict(parts)
    groups=[]
    total=0
    if fmt=="docx":
        path="word/document.xml"
        root=office.strict_xml(parts[path])
        for p in root.findall(W+"body/"+W+"p"):
            owner="p"+p.get(W14+"paraId","")
            offset=0
            language=None
            for n in list(p):
                if n.tag==W+"r":
                    t=n.find(W+"t")
                    l=n.find(W+"rPr/"+W+"lang")
                    if t is None or l is None:
                        fail()
                    offset+=len(t.text or "")
                    language=l.get(W+"val")
                elif n.tag==W+"fldSimple":
                    ids=parse_instruction(n.get(W+"instr"))
                    total+=len(ids)
                    if total>256 or language is None:
                        fail("INVALID_CITATION_GROUP")
                    groups.append(dict(owner=owner,offset=offset,targets=ids))
                    n.set(W+"instr",instruction(ids[:1]))
                    at=list(p).index(n)+1
                    for target in ids[1:]:
                        blank=ET.Element("temporary")
                        base.word_run(blank,language,"")
                        p.insert(at,blank[0])
                        at+=1
                        field=ET.Element(W+"fldSimple",{W+"instr":instruction([target])})
                        base.word_run(field,language,SECONDARY)
                        p.insert(at,field)
                        at+=1
                else:
                    fail()
        projected[path]=base.xml(root)
    else:
        groups=read_groups(parts[SIDE])
        projected.pop(SIDE)
        path="content.xml"
        root=office.strict_xml(parts[path])
        marks=[]
        for p in root.findall(O+"body/"+O+"text/"+T+"p"):
            offset=len(p.text or "")
            for n in p:
                if n.tag!=T+"bibliography-mark":
                    fail()
                marks.append((p.get(X+"id"),offset,n))
                offset+=len(n.tail or "")
        cursor=0
        for g in groups:
            for i,target in enumerate(g["targets"]):
                if cursor>=len(marks):
                    fail("GROUP_PROJECTION_MISMATCH")
                owner,offset,n=marks[cursor]
                if (owner,offset,n.get(T+"identifier"))!=(g["owner"],g["offset"],target):
                    fail("GROUP_PROJECTION_MISMATCH")
                if i:
                    if n.text:
                        fail("SECONDARY_LABEL_MUST_BE_EMPTY")
                    n.text=SECONDARY
                cursor+=1
        if cursor!=len(marks):
            fail("GROUP_PROJECTION_MISMATCH")
        projected[path]=base.xml(root)
        manifest=office.strict_xml(parts["META-INF/manifest.xml"])
        nodes=[n for n in manifest if n.get(M+"full-path")==SIDE]
        if len(nodes)!=1 or nodes[0].get(M+"media-type")!="text/xml":
            fail("INVALID_GROUP_MANIFEST")
        manifest.remove(nodes[0])
        projected["META-INF/manifest.xml"]=base.xml(manifest)
    return groups,office.archive(projected.items())

def restore(plain,groups):
    calls=[]
    cursor=0
    for g in groups:
        size=len(g["targets"])
        batch=plain["citations"][cursor:cursor+size]
        if len(batch)!=size or [c["target"] for c in batch]!=g["targets"] or any(
                (c["owner"],c["offset"])!=(g["owner"],g["offset"]) for c in batch) or any(
                c["label"]!=SECONDARY for c in batch[1:]):
            fail("GROUP_PROJECTION_MISMATCH")
        calls.append(dict(**g,label=batch[0]["label"]))
        cursor+=size
    if cursor!=len(plain["citations"]):
        fail("GROUP_PROJECTION_MISMATCH")
    return validate(dict(paragraphs=plain["paragraphs"],bibliography=plain["bibliography"],citations=calls))

def encode(model,fmt):
    return office.archive(members(model,fmt))

def decode(data,fmt):
    parts=read(data,fmt)
    groups,package=project(parts,fmt)
    model=restore(contributors.decode(package,fmt),groups)
    expected=dict(members(model,fmt))
    if set(expected)!=set(parts):
        fail("UNSUPPORTED_PACKAGE_PART")
    for k,raw in parts.items():
        value=expected[k]
        if isinstance(value,str):
            value=value.encode()
        if k=="mimetype":
            if raw!=value:
                fail("INVALID_PACKAGE_TYPE")
        elif not base.same(office.strict_xml(raw),office.strict_xml(value)):
            fail()
    return model

def observe(data,fmt):
    model=decode(data,fmt)
    groups,package=project(read(data,fmt),fmt)
    observed=restore(contributors.observe(package,fmt),groups)
    if observed!=model:
        fail("GROUP_OBSERVATION_MISMATCH")
    return observed

def compare(a,b):
    report=contributors.compare(expanded(a),expanded(b))
    for ident,keys in (("citation-group-target-order",("owner","targets")),
                       ("citation-group-boundaries",("owner","offset","targets")),
                       ("citation-group-labels",("owner","offset","label"))):
        report["checks"].append(dict(id=ident,outcome="pass" if
            [tuple(c[k] for k in keys) for c in a["citations"]]==[tuple(c[k] for k in keys) for c in b["citations"]] else "fail"))
    report["outcome"]="pass" if all(c["outcome"]=="pass" for c in report["checks"]) else "fail"
    return report

def run(source,sf,tf):
    if sf not in FORMATS or tf not in FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    model=decode(source,sf)
    intermediate=json.dumps(model,sort_keys=True,ensure_ascii=True,separators=(",",":")).encode()
    if len(intermediate)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    target=encode(json.loads(intermediate),tf)
    returned=encode(decode(target,tf),sf)
    decode(returned,sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,bibliographyCount=len(model["bibliography"]),citationCount=len(model["citations"]),
                targetCount=sum(len(c["targets"]) for c in model["citations"]),
                forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_OFFICE_GROUPED_CITATION_FIXTURE_ONLY","ODT_GROUP_CONTEXT_REQUIRED",
                             "ODT_SECONDARY_MARK_CACHED_LABELS_EMPTY","NATIVE_FIELD_REFRESH_NOT_TESTED",
                             "LOCATORS_AFFIXES_AND_UNCITED_RECORDS_UNSUPPORTED","APPLICATION_CONTEXT_RETENTION_NOT_TESTED",
                             "NATIVE_STANDARD_VALIDATION_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED","NOT_CANONICAL_OMI"])
    return report,{"intermediate.json":intermediate,"target."+tf:target,"returned."+sf:returned}

def main():
    if len(sys.argv)!=5:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        _,sf,tf,src,dest=sys.argv
        with Path(src).open("rb") as stream:
            source=stream.read(body.MAX_BYTES+1)
        report,files=run(source,sf,tf)
        out=Path(dest)
        out.mkdir()
        for name,data in files.items():
            with (out/name).open("xb") as stream:
                stream.write(data)
        with (out/"report.json").open("x",encoding="utf-8") as stream:
            json.dump(report,stream,ensure_ascii=True,indent=2)
        print(json.dumps(report,ensure_ascii=True))
        return 0 if report["fixtureOutcome"]=="pass" else 1
    except body.ReviewError as exc:
        print(json.dumps({"code":str(exc)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
