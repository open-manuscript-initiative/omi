"""Restricted native office bibliography exchange; no application field refresh."""
import importlib.util
import json
import re
import sys
import io
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("office",Path(__file__).with_name("run-exchange-office-roundtrip.py"))
office=importlib.util.module_from_spec(spec)
spec.loader.exec_module(office)
body,ref=office.body,office.ref
W,W14,X,O,T=office.W,office.W14,office.X,office.O,office.T
B="{http://schemas.openxmlformats.org/officeDocument/2006/bibliography}"
REL="{http://schemas.openxmlformats.org/package/2006/relationships}"
DS="{http://schemas.openxmlformats.org/officeDocument/2006/customXml}"
R="http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
PROFILE="urn:omi:profile:reference-office-bibliography-roundtrip:0.1.0"
FORMATS=office.FORMATS
SOURCE="customXml/item1.xml"
PROPS="customXml/itemProps1.xml"
RELS="word/_rels/document.xml.rels"
CUSTOM_RELS="customXml/_rels/item1.xml.rels"
PARTS={"docx":office.PARTS["docx"]+(RELS,SOURCE,PROPS,CUSTOM_RELS),"odt":office.PARTS["odt"]}
KINDS={"book":("Book","book"),"journal":("JournalArticle","article")}
FIELDS={"title":("Title","title"),"year":("Year","year"),"publisher":("Publisher","publisher"),
        "journal":("JournalName","journal"),"volume":("Volume","volume"),"issue":("Issue","number"),
        "pages":("Pages","pages"),"city":("City","address")}
TAG=re.compile(r"[A-Za-z][A-Za-z0-9_]{0,31}")
INSTR=re.compile(r" CITATION ([A-Za-z][A-Za-z0-9_]{0,31}) ")

def fail(code="UNSUPPORTED_OFFICE_BIBLIOGRAPHY"):
    raise body.ReviewError(code)

def xml(node):
    return ET.tostring(node,encoding="utf-8")

def value(v,limit=4096):
    if not isinstance(v,str) or not 1<=len(v)<=limit or v!=v.strip() or any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF or ord(c) in (0xFFFE,0xFFFF) for c in v):
        fail("INVALID_BIBLIOGRAPHIC_VALUE")
    return v

def validate(model):
    if not isinstance(model,dict) or set(model)!={"paragraphs","bibliography","citations"}:
        fail()
    rows=office.check_rows(model["paragraphs"])
    entries,calls=model["bibliography"],model["citations"]
    if not isinstance(entries,list) or not 1<=len(entries)<=128 or not isinstance(calls,list) or not 1<=len(calls)<=256:
        fail("RESOURCE_LIMIT")
    by_id={}
    for e in entries:
        if not isinstance(e,dict) or set(e)!={"id","type","author","fields"} or not isinstance(e["id"],str) or not TAG.fullmatch(e["id"]) or e["id"] in by_id or e["type"] not in KINDS:
            fail("INVALID_BIBLIOGRAPHY_RECORD")
        value(e["author"])
        f=e["fields"]
        if not isinstance(f,dict) or set(f)-set(FIELDS) or not {"title","year"}<=set(f):
            fail()
        if e["type"]=="book":
            if "publisher" not in f or set(f)&{"journal","issue"}:
                fail("INCOMPATIBLE_BIBLIOGRAPHIC_FIELD")
        elif "journal" not in f:
            fail("INCOMPATIBLE_BIBLIOGRAPHIC_FIELD")
        for v in f.values():
            value(v)
        if not re.fullmatch(r"[0-9]{4}",f["year"]) or f["year"]=="0000":
            fail("INVALID_BIBLIOGRAPHIC_YEAR")
        by_id[e["id"]]=e
    owners={r["id"]:(i,r["text"]) for i,r in enumerate(rows)}
    first=[]
    last=(-1,-1)
    total=sum(len(r["text"]) for r in rows)+sum(len(e["author"])+sum(map(len,e["fields"].values())) for e in entries)
    for c in calls:
        if not isinstance(c,dict) or set(c)!={"owner","offset","target","label"} or not isinstance(c["owner"],str) or not isinstance(c["target"],str):
            fail()
        if c["owner"] not in owners or c["target"] not in by_id:
            fail("UNRESOLVED_CITATION")
        i,text=owners[c["owner"]]
        if type(c["offset"]) is not int or not 0<=c["offset"]<=len(text) or (i,c["offset"])<last:
            fail("INVALID_CITATION_ORDER")
        value(c["label"],256)
        total+=len(c["label"])
        last=(i,c["offset"])
        if c["target"] not in first:
            first.append(c["target"])
    if first!=list(by_id):
        fail("BIBLIOGRAPHY_ORDER_OR_UNCITED_UNSUPPORTED")
    if total>ref.MAX_TOTAL:
        fail("RESOURCE_LIMIT")
    return model

def word_run(p,language,text):
    r=ET.SubElement(p,W+"r")
    ET.SubElement(ET.SubElement(r,W+"rPr"),W+"lang",{W+"val":language})
    ET.SubElement(r,W+"t",{X+"space":"preserve"}).text=text

def word_source(root,e):
    n=ET.SubElement(root,B+"Source")
    ET.SubElement(n,B+"Tag").text=e["id"]
    ET.SubElement(n,B+"SourceType").text=KINDS[e["type"]][0]
    ET.SubElement(ET.SubElement(ET.SubElement(n,B+"Author"),B+"Author"),B+"Corporate").text=e["author"]
    for k,(word,_) in FIELDS.items():
        if k in e["fields"]:
            ET.SubElement(n,B+word).text=e["fields"][k]

def odt_attrs(e):
    return {T+"identifier":e["id"],T+"bibliography-type":KINDS[e["type"]][1],T+"author":e["author"],
            **{T+odt:e["fields"][k] for k,(_,odt) in FIELDS.items() if k in e["fields"]}}

def relationship(kind,target):
    root=ET.Element(REL+"Relationships")
    ET.SubElement(root,REL+"Relationship",{"Id":"rId1","Type":R+kind,"Target":target})
    return xml(root)

def members(model,fmt):
    validate(model)
    by_id={e["id"]:e for e in model["bibliography"]}
    if fmt=="docx":
        root=ET.Element(W+"document")
        main=ET.SubElement(root,W+"body")
        for row in model["paragraphs"]:
            p=ET.SubElement(main,W+"p",{W14+"paraId":row["id"][1:]})
            cursor=0
            # Empty initial run preserves declared language even for a leading field.
            for c in (c for c in model["citations"] if c["owner"]==row["id"]):
                word_run(p,row["language"],row["text"][cursor:c["offset"]])
                field=ET.SubElement(p,W+"fldSimple",{W+"instr":" CITATION "+c["target"]+" "})
                word_run(field,row["language"],c["label"])
                cursor=c["offset"]
            word_run(p,row["language"],row["text"][cursor:])
        sources=ET.Element(B+"Sources")
        for e in model["bibliography"]:
            word_source(sources,e)
        props=ET.Element(DS+"datastoreItem",{DS+"itemID":"{11111111-1111-4111-8111-111111111111}"})
        ET.SubElement(ET.SubElement(props,DS+"schemaRefs"),DS+"schemaRef",{DS+"uri":B[1:-1]})
        ct=ET.fromstring(office.CT)
        ET.SubElement(ct,body.CT+"Default",{"Extension":"xml","ContentType":"application/xml"})
        ET.SubElement(ct,body.CT+"Override",{"PartName":"/"+PROPS,"ContentType":"application/vnd.openxmlformats-officedocument.customXmlProperties+xml"})
        return [("[Content_Types].xml",xml(ct)),("_rels/.rels",office.RELS),("word/document.xml",xml(root)),
                (RELS,relationship("customXml","../"+SOURCE)),(SOURCE,xml(sources)),(PROPS,xml(props)),
                (CUSTOM_RELS,relationship("customXmlProps","itemProps1.xml"))]
    if fmt=="odt":
        root=ET.Element(O+"document-content",{O+"version":"1.3"})
        main=ET.SubElement(ET.SubElement(root,O+"body"),O+"text")
        for row in model["paragraphs"]:
            p=ET.SubElement(main,T+"p",{X+"id":row["id"],X+"lang":row["language"]})
            cursor=0
            previous=None
            for c in (c for c in model["citations"] if c["owner"]==row["id"]):
                chunk=row["text"][cursor:c["offset"]]
                if previous is None:
                    p.text=chunk
                else:
                    previous.tail=chunk
                previous=ET.SubElement(p,T+"bibliography-mark",odt_attrs(by_id[c["target"]]))
                previous.text=c["label"]
                cursor=c["offset"]
            if previous is None:
                p.text=row["text"]
            else:
                previous.tail=row["text"][cursor:]
        return [("mimetype",body.ODT_TYPE),("content.xml",xml(root)),("META-INF/manifest.xml",office.MANIFEST)]
    fail("UNSUPPORTED_ROUTE")

def read(data,fmt):
    if fmt not in FORMATS:
        fail("UNSUPPORTED_ROUTE")
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    parts=body.package(data,PARTS[fmt])
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if set(z.namelist())!=set(PARTS[fmt]):
            fail("UNSUPPORTED_PACKAGE_PART")
        if fmt=="odt":
            i=z.infolist()[0]
            if i.filename!="mimetype" or i.compress_type!=zipfile.ZIP_STORED or i.extra:
                fail("UNSUPPORTED_ODT_MIMETYPE_ENTRY")
    return parts

def same(a,b):
    return (a.tag==b.tag and a.attrib==b.attrib and (a.text or "")==(b.text or "") and
            len(a)==len(b) and all((x.tail or "")==(y.tail or "") and same(x,y) for x,y in zip(a,b)))

def word_record(n):
    k=next((k for k,v in KINDS.items() if v[0]==n.findtext(B+"SourceType")),None)
    return dict(id=n.findtext(B+"Tag"),type=k,author=n.findtext(B+"Author/"+B+"Author/"+B+"Corporate"),
                fields={key:n.findtext(B+word) for key,(word,_) in FIELDS.items() if n.find(B+word) is not None})

def odt_record(n):
    k=next((k for k,v in KINDS.items() if v[1]==n.get(T+"bibliography-type")),None)
    return dict(id=n.get(T+"identifier"),type=k,author=n.get(T+"author"),
                fields={key:n.get(T+odt) for key,(_,odt) in FIELDS.items() if T+odt in n.attrib})

def scan(parts,fmt):
    rows,calls=[],[]
    entries={}
    if fmt=="docx":
        for n in office.strict_xml(parts[SOURCE]):
            e=word_record(n)
            if e["id"] in entries:
                fail("DUPLICATE_BIBLIOGRAPHY_ID")
            entries[e["id"]]=e
        root=office.strict_xml(parts["word/document.xml"])
        main=root.find(W+"body")
        if main is None:
            fail()
        for p in main:
            owner="p"+p.get(W14+"paraId","")
            chunks=[]
            language=None
            for n in p:
                if n.tag==W+"r":
                    lang=n.find(W+"rPr/"+W+"lang")
                    t=n.find(W+"t")
                    if lang is None or t is None or language is not None and language!=lang.get(W+"val"):
                        fail("UNSUPPORTED_CITATION_LANGUAGE")
                    language=lang.get(W+"val")
                    chunks.append(t.text or "")
                elif n.tag==W+"fldSimple":
                    instr=INSTR.fullmatch(n.get(W+"instr",""))
                    t=n.find(W+"r/"+W+"t")
                    if instr is None or t is None:
                        fail("UNSUPPORTED_CITATION_FIELD")
                    calls.append(dict(owner=owner,offset=sum(map(len,chunks)),target=instr[1],label=t.text or ""))
                else:
                    fail()
            rows.append(dict(id=owner,language=language,text="".join(chunks)))
    else:
        root=office.strict_xml(parts["content.xml"])
        main=root.find(O+"body/"+O+"text")
        if main is None:
            fail()
        for p in main:
            owner=p.get(X+"id")
            chunks=[p.text or ""]
            for n in p:
                if n.tag!=T+"bibliography-mark":
                    fail()
                e=odt_record(n)
                ident=e["id"]
                if ident in entries and entries[ident]!=e:
                    fail("CONFLICTING_BIBLIOGRAPHY_RECORD")
                entries[ident]=e
                calls.append(dict(owner=owner,offset=sum(map(len,chunks)),target=ident,label=n.text or ""))
                chunks.append(n.tail or "")
            rows.append(dict(id=owner,language=p.get(X+"lang"),text="".join(chunks)))
    return validate(dict(paragraphs=rows,bibliography=list(entries.values()),citations=calls))

def encode(model,fmt):
    return office.archive(members(model,fmt))

def decode(data,fmt):
    parts=read(data,fmt)
    model=scan(parts,fmt)
    expected=dict(members(model,fmt))
    for k,raw in parts.items():
        v=expected[k]
        if isinstance(v,str):
            v=v.encode()
        if k=="mimetype":
            if raw!=v:
                fail("INVALID_PACKAGE_TYPE")
        elif not same(office.strict_xml(raw),office.strict_xml(v)):
            fail()
    return model

def observe(data,fmt):
    # Walk original native elements; reconcile body text with the existing
    # lexical extractor after removing only the observed citation fields.
    parts=read(data,fmt)
    model=scan(parts,fmt)
    path="word/document.xml" if fmt=="docx" else "content.xml"
    root=office.strict_xml(parts[path])
    for p in root.findall(W+"body/"+W+"p" if fmt=="docx" else O+"body/"+O+"text/"+T+"p"):
        for n in list(p):
            if fmt=="docx" and n.tag==W+"fldSimple":
                p.remove(n)
            elif fmt=="odt" and n.tag==T+"bibliography-mark":
                i=list(p).index(n)
                if i:
                    p[i-1].tail=(p[i-1].tail or "")+(n.tail or "")
                else:
                    p.text=(p.text or "")+(n.tail or "")
                p.remove(n)
    projected=office.archive([(k,xml(root) if k==path else v) for k,v in parts.items()])
    observed=office.observe(projected,fmt)
    if [{k:r[k] for k in ("id","language","text")} for r in observed]!=model["paragraphs"]:
        fail("OFFICE_BODY_EVIDENCE_MISMATCH")
    return model

def compare(a,b):
    checks=[]
    for name,group,keys in (
        ("paragraph-order","paragraphs",("id",)),("paragraph-text","paragraphs",("id","text")),
        ("paragraph-language","paragraphs",("id","language")),("bibliography-order","bibliography",("id",)),
        ("bibliography-type","bibliography",("id","type")),("bibliography-author-literal","bibliography",("id","author")),
        ("bibliography-fields","bibliography",("id","fields")),("citation-target-order","citations",("owner","target")),
        ("citation-anchor-order","citations",("owner","offset","target")),("citation-labels","citations",("owner","target","label"))):
        checks.append(dict(id=name,outcome="pass" if [tuple(r[k] for k in keys) for r in a[group]]==[tuple(r[k] for k in keys) for r in b[group]] else "fail"))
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
    decode(returned,sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,bibliographyCount=len(model["bibliography"]),citationCount=len(model["citations"]),
                forward=forward,backward=backward,roundTrip=roundtrip,
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_OFFICE_BIBLIOGRAPHY_FIXTURE_ONLY","AUTHOR_LITERAL_ONLY",
                             "GROUPED_CITATIONS_AND_UNCITED_RECORDS_UNSUPPORTED","NATIVE_FIELD_REFRESH_NOT_TESTED",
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
