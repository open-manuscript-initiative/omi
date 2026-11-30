"""Structured Word contributor names and context-assisted ODF round trips."""
import importlib.util
import json
import sys
import io
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("base",Path(__file__).with_name("run-exchange-office-bibliography-roundtrip.py"))
base=importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
body,office,ref=base.body,base.office,base.ref
B,T,O=base.B,base.T,base.O
M="{urn:oasis:names:tc:opendocument:xmlns:manifest:1.0}"
N="{urn:omi:profile:office-contributors:0.1.0}"
PROFILE="urn:omi:profile:reference-office-contributor-bibliography-roundtrip:0.1.0"
SIDE="omi-bibliography-contributors.xml"
ROLES={"author":"Author","editor":"Editor","translator":"Translator"}
NAME_FIELDS={"family":"Last","given":"First","middle":"Middle"}
FORMATS=base.FORMATS

def fail(code="UNSUPPORTED_OFFICE_CONTRIBUTORS"):
    raise body.ReviewError(code)

def display(names,role):
    # Deterministic literal projection, never used to infer structured names.
    return "; ".join(n["literal"] if n["kind"]=="organization" else
                     " ".join(n[k] for k in ("family","given","middle") if k in n and n[k])
                     for n in names if n["role"]==role)

def projection(model):
    return dict(paragraphs=model["paragraphs"],citations=model["citations"],bibliography=[
        dict(id=e["id"],type=e["type"],fields=e["fields"],author=display(e["contributors"],"author"))
        for e in model["bibliography"]])

def validate(model):
    if not isinstance(model,dict) or set(model)!={"paragraphs","bibliography","citations"} or not isinstance(model["bibliography"],list) or not 1<=len(model["bibliography"])<=128:
        fail()
    total=0
    for e in model["bibliography"]:
        if not isinstance(e,dict) or set(e)!={"id","type","fields","contributors"}:
            fail()
        names=e["contributors"]
        if not isinstance(names,list) or not 1<=len(names)<=32:
            fail("INVALID_CONTRIBUTOR_COUNT")
        order=[]
        for n in names:
            if not isinstance(n,dict) or n.get("role") not in ROLES:
                fail("INVALID_CONTRIBUTOR_ROLE")
            order.append(n["role"])
            if n.get("kind")=="organization" and set(n)=={"role","kind","literal"}:
                if n["role"]!="author":
                    fail("UNSUPPORTED_CORPORATE_ROLE")
                total+=len(base.value(n["literal"],255))
            elif n.get("kind")=="person" and set(n)=={"role","kind","family","given","middle"}:
                for k in NAME_FIELDS:
                    v=n[k]
                    if k=="middle" and v=="":
                        continue
                    total+=len(base.value(v,255))
            else:
                fail("INVALID_CONTRIBUTOR_NAME")
        if "author" not in order or order!=sorted(order,key=list(ROLES).index):
            fail("INVALID_CONTRIBUTOR_ORDER")
        authors=[n for n in names if n["role"]=="author"]
        if any(n["kind"]=="organization" for n in authors) and len(authors)!=1:
            fail("MIXED_CORPORATE_AUTHOR_UNSUPPORTED")
    if total>ref.MAX_TOTAL:
        fail("RESOURCE_LIMIT")
    base.validate(projection(model))
    return model

def word_names(parent,names):
    outer=ET.Element(B+"Author")
    for role,tag in ROLES.items():
        group=[n for n in names if n["role"]==role]
        if not group:
            continue
        node=ET.SubElement(outer,B+tag)
        if group[0]["kind"]=="organization":
            ET.SubElement(node,B+"Corporate").text=group[0]["literal"]
        else:
            lst=ET.SubElement(node,B+"NameList")
            for n in group:
                person=ET.SubElement(lst,B+"Person")
                for key,field in NAME_FIELDS.items():
                    ET.SubElement(person,B+field).text=n[key]
    previous=parent.find(B+"Author")
    if previous is None:
        fail()
    idx=list(parent).index(previous)
    parent.remove(previous)
    parent.insert(idx,outer)

def parse_word_names(node):
    outer=node.find(B+"Author")
    if outer is None:
        fail()
    names=[]
    for group in outer:
        role=next((k for k,v in ROLES.items() if group.tag==B+v),None)
        if role is None or len(group)!=1:
            fail()
        child=group[0]
        if child.tag==B+"Corporate":
            names.append(dict(role=role,kind="organization",literal=child.text or ""))
        elif child.tag==B+"NameList":
            for person in child:
                if person.tag!=B+"Person" or [n.tag for n in person]!=[B+f for f in NAME_FIELDS.values()]:
                    fail()
                names.append(dict(role=role,kind="person",**{k:person.findtext(B+f) or "" for k,f in NAME_FIELDS.items()}))
        else:
            fail()
    return names

def sidecar(entries):
    root=ET.Element(N+"contributors",{"profile":PROFILE})
    for e in entries:
        row=ET.SubElement(root,N+"record",{"id":e["id"]})
        for n in e["contributors"]:
            node=ET.SubElement(row,N+n["kind"],{"role":n["role"]})
            for k in ("literal",) if n["kind"]=="organization" else NAME_FIELDS:
                ET.SubElement(node,N+k).text=n[k]
    return root

def read_side(root):
    if root.tag!=N+"contributors" or root.get("profile")!=PROFILE:
        fail("INVALID_CONTRIBUTOR_CONTEXT")
    result={}
    for row in root:
        ident=row.get("id")
        if row.tag!=N+"record" or not ident or ident in result:
            fail("INVALID_CONTRIBUTOR_CONTEXT")
        names=[]
        for n in row:
            kind=next((k for k in ("person","organization") if n.tag==N+k),None)
            if kind is None:
                fail("INVALID_CONTRIBUTOR_CONTEXT")
            keys=("literal",) if kind=="organization" else NAME_FIELDS
            if [x.tag for x in n]!=[N+k for k in keys]:
                fail("INVALID_CONTRIBUTOR_CONTEXT")
            names.append(dict(kind=kind,role=n.get("role"),**{k:n.findtext(N+k) or "" for k in keys}))
        result[ident]=names
    return result

def members(model,fmt):
    validate(model)
    result=dict(base.members(projection(model),fmt))
    entries=model["bibliography"]
    if fmt=="docx":
        root=ET.fromstring(result[base.SOURCE])
        for node,e in zip(root,entries):
            word_names(node,e["contributors"])
        result[base.SOURCE]=base.xml(root)
    elif fmt=="odt":
        root=ET.fromstring(result["content.xml"])
        lookup={e["id"]:e for e in entries}
        for n in root.iter(T+"bibliography-mark"):
            editor=display(lookup[n.get(T+"identifier")]["contributors"],"editor")
            if editor:
                n.set(T+"editor",editor)
        result["content.xml"]=base.xml(root)
        manifest=ET.fromstring(result["META-INF/manifest.xml"])
        ET.SubElement(manifest,M+"file-entry",{M+"full-path":SIDE,M+"media-type":"text/xml"})
        result["META-INF/manifest.xml"]=base.xml(manifest)
        result[SIDE]=base.xml(sidecar(entries))
    else:
        fail("UNSUPPORTED_ROUTE")
    return list(result.items())

def encode(model,fmt):
    return office.archive(members(model,fmt))

def read(data,fmt):
    if fmt=="docx":
        return base.read(data,fmt)
    if fmt!="odt":
        fail("UNSUPPORTED_ROUTE")
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    required=base.PARTS["odt"]+(SIDE,)
    parts=body.package(data,required)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if set(z.namelist())!=set(required):
            fail("UNSUPPORTED_PACKAGE_PART")
        i=z.infolist()[0]
        if i.filename!="mimetype" or i.compress_type!=zipfile.ZIP_STORED or i.extra:
            fail("UNSUPPORTED_ODT_MIMETYPE_ENTRY")
    return parts

def scan(parts,fmt):
    projected=dict(parts)
    if fmt=="docx":
        root=office.strict_xml(parts[base.SOURCE])
        names={}
        for node in root:
            ident=node.findtext(B+"Tag")
            if not ident or ident in names:
                fail("DUPLICATE_BIBLIOGRAPHY_ID")
            group=parse_word_names(node)
            names[ident]=group
            outer=node.find(B+"Author")
            idx=list(node).index(outer)
            node.remove(outer)
            outer=ET.Element(B+"Author")
            ET.SubElement(ET.SubElement(outer,B+"Author"),B+"Corporate").text=display(group,"author")
            node.insert(idx,outer)
        projected[base.SOURCE]=base.xml(root)
    else:
        names=read_side(office.strict_xml(parts[SIDE]))
        projected.pop(SIDE)
        root=office.strict_xml(parts["content.xml"])
        for n in root.iter(T+"bibliography-mark"):
            ident=n.get(T+"identifier")
            if ident not in names:
                fail("UNRESOLVED_CONTRIBUTOR_CONTEXT")
            if n.get(T+"author")!=display(names[ident],"author") or n.get(T+"editor")!= (display(names[ident],"editor") or None):
                fail("CONTRIBUTOR_PROJECTION_MISMATCH")
            n.attrib.pop(T+"editor",None)
        projected["content.xml"]=base.xml(root)
        manifest=office.strict_xml(parts["META-INF/manifest.xml"])
        nodes=[n for n in manifest if n.get(M+"full-path")==SIDE]
        if len(nodes)!=1 or nodes[0].get(M+"media-type")!="text/xml":
            fail("INVALID_CONTRIBUTOR_MANIFEST")
        manifest.remove(nodes[0])
        projected["META-INF/manifest.xml"]=base.xml(manifest)
    package=office.archive(projected.items())
    plain=base.decode(package,fmt)
    if list(names)!=[e["id"] for e in plain["bibliography"]]:
        fail("CONTRIBUTOR_INVENTORY_MISMATCH")
    entries=[]
    for e in plain["bibliography"]:
        group=names[e["id"]]
        if e["author"]!=display(group,"author"):
            fail("CONTRIBUTOR_PROJECTION_MISMATCH")
        entries.append(dict(id=e["id"],type=e["type"],fields=e["fields"],contributors=group))
    model=validate(dict(paragraphs=plain["paragraphs"],citations=plain["citations"],bibliography=entries))
    return model,package

def decode(data,fmt):
    parts=read(data,fmt)
    model,_=scan(parts,fmt)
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
    model,package=scan(read(data,fmt),fmt)
    if base.observe(package,fmt)!=projection(model):
        fail("CONTRIBUTOR_OBSERVATION_MISMATCH")
    return model

def compare(a,b):
    report=base.compare(projection(a),projection(b))
    for ident,key in (("contributor-role-order","role"),("contributor-kind-order","kind")):
        def select(m):
            return [(e["id"],[n[key] for n in e["contributors"]]) for e in m["bibliography"]]
        report["checks"].append(dict(id=ident,outcome="pass" if select(a)==select(b) else "fail"))
    report["checks"].append(dict(id="contributor-name-components",outcome="pass" if
        [(e["id"],e["contributors"]) for e in a["bibliography"]]==[(e["id"],e["contributors"]) for e in b["bibliography"]] else "fail"))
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
                forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_OFFICE_CONTRIBUTOR_FIXTURE_ONLY","ODT_CONTEXT_REQUIRED_FOR_STRUCTURED_NAMES",
                             "ODT_TRANSLATOR_ROLE_CONTEXT_ONLY","APPLICATION_CONTEXT_RETENTION_NOT_TESTED",
                             "GROUPED_CITATIONS_AND_UNCITED_RECORDS_UNSUPPORTED","NATIVE_STANDARD_VALIDATION_NOT_RUN",
                             "STUDIO_ADAPTER_NOT_TESTED","NOT_CANONICAL_OMI"])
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
