"""Integrated JATS/HTML body, note citations, tables and figure references."""
import importlib.util
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

HERE=Path(__file__).parent
def load(name):
    spec=importlib.util.spec_from_file_location(name,HERE/(name+".py"))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

prior=load("run-exchange-integrated-web-note-citations")
grid=load("reconstruct-exchange-table-grid")
base,body,ref=prior.base,prior.body,prior.ref
XL=grid.native.XL
MODEL="urn:omi:profile:reference-integrated-web-table-figure-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-web-table-figure-roundtrip:0.1.0"
KEYS=("paragraphs","notes","bibliography","citations","callOrder","noteCitations")
ERRORS=prior.ERRORS+(grid.native.body.ReviewError,)
ID=re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}")
ASSET=re.compile(r"media/[A-Za-z0-9_-][A-Za-z0-9_.-]{0,119}\.(?:png|jpg|jpeg|webp)")
SECTIONS=("thead","tbody","tfoot")

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict(profile=prior.MODEL,**{k:m[k] for k in KEYS})

def lexical(s,limit=65536,empty=True):
    if (not isinstance(s,str) or len(s)>limit or not empty and not s or
        any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF or ord(c) in (0xFFFE,0xFFFF) for c in s)):
        fail("INVALID_VISUAL_TEXT")
    return s

def topology(table):
    rows=[]
    for i,g in enumerate(table["groups"]):
        for row in g["rows"]:
            rows.append(dict(section=g["section"],groupId=str(i),cells=row))
    try:
        return grid.jats_grid(dict(rows=rows))
    except grid.GridError as exc:
        fail(str(exc))

def validate(m):
    if not isinstance(m,dict) or set(m)!={"profile",*KEYS,"tables","figures","blockOrder"} or m["profile"]!=MODEL:
        fail("INVALID_VISUAL_DOCUMENT")
    prior.validate(primary(m))
    prior.integrated.dump(m)
    if not all(isinstance(m[k],list) for k in ("tables","figures","blockOrder")):
        fail("INVALID_VISUAL_INVENTORY")
    if len(m["tables"])+len(m["figures"])>128 or len(m["blockOrder"])>256:
        fail("RESOURCE_LIMIT")
    ids={p["id"] for p in m["paragraphs"]}|{r["id"] for r in m["bibliography"]}|{prior.identity(n) for n in m["notes"]}
    order=[p["id"] for p in m["paragraphs"]]
    cells=slots=total=0
    for table in m["tables"]:
        if not isinstance(table,dict) or set(table)!={"id","caption","groups"}:
            fail("INVALID_TABLE")
        ident=table["id"]
        if not isinstance(ident,str) or not ID.fullmatch(ident) or ident in ids:
            fail("VISUAL_IDENTITY_COLLISION")
        ids.add(ident)
        total+=len(lexical(table["caption"]))
        groups=table["groups"]
        if not isinstance(groups,list) or not 1<=len(groups)<=32:
            fail("INVALID_ROW_GROUP")
        sections=[]
        rows=0
        for g in groups:
            if (not isinstance(g,dict) or set(g)!={"section","rows"} or g["section"] not in SECTIONS or
                not isinstance(g["rows"],list) or not g["rows"]):
                fail("INVALID_ROW_GROUP")
            sections.append(g["section"])
            rows+=len(g["rows"])
            if rows>256:
                fail("RESOURCE_LIMIT")
            for row in g["rows"]:
                if not isinstance(row,list) or len(row)>256:
                    fail("INVALID_TABLE_ROW")
                for c in row:
                    if not isinstance(c,dict) or set(c)!={"text","header","rowSpan","columnSpan"} or type(c["header"]) is not bool:
                        fail("INVALID_TABLE_CELL")
                    if any(type(c[k]) is not int or not 1<=c[k]<=256 for k in ("rowSpan","columnSpan")):
                        fail("INVALID_TABLE_SPAN")
                    total+=len(lexical(c["text"]))
                    cells+=1
                    if cells>4096:
                        fail("RESOURCE_LIMIT")
        if ("tbody" not in sections or sections!=sorted(sections,key=SECTIONS.index) or
            sections.count("thead")>1 or sections.count("tfoot")>1):
            fail("INVALID_ROW_GROUP_ORDER")
        g=topology(table)
        slots+=g["rowCount"]*g["columnCount"]
        if slots>grid.MAX_REPORT_SLOTS:
            fail("RESOURCE_LIMIT")
    for fig in m["figures"]:
        if not isinstance(fig,dict) or set(fig)!={"id","caption","alt","asset"}:
            fail("INVALID_FIGURE")
        ident=fig["id"]
        if not isinstance(ident,str) or not ID.fullmatch(ident) or ident in ids:
            fail("VISUAL_IDENTITY_COLLISION")
        ids.add(ident)
        total+=len(lexical(fig["caption"]))+len(lexical(fig["alt"]))
        asset=fig["asset"]
        if not isinstance(asset,str) or not ASSET.fullmatch(asset) or ".." in asset:
            fail("UNSUPPORTED_ASSET_REFERENCE")
    if total>ref.MAX_TOTAL:
        fail("RESOURCE_LIMIT")
    expected=order+[t["id"] for t in m["tables"]]+[f["id"] for f in m["figures"]]
    o=m["blockOrder"]
    if (len(o)!=len(expected) or not all(isinstance(x,str) for x in o) or set(o)!=set(expected) or
        len(set(o))!=len(o)):
        fail("INVALID_BLOCK_INVENTORY")
    for subset in (order,[t["id"] for t in m["tables"]],[f["id"] for f in m["figures"]]):
        if [x for x in o if x in set(subset)]!=subset:
            fail("INVALID_BLOCK_ORDER")
    return m

def table_node(t,fmt):
    table=ET.Element("table")
    if fmt=="jats":
        node=ET.Element("table-wrap",{"id":t["id"]})
        ET.SubElement(ET.SubElement(node,"caption"),"p").text=t["caption"]
        node.append(table)
    else:
        node=table
        table.set("id",t["id"])
        ET.SubElement(table,"caption").text=t["caption"]
    for g in t["groups"]:
        group=ET.SubElement(table,g["section"])
        for row in g["rows"]:
            tr=ET.SubElement(group,"tr")
            for c in row:
                attrs={}
                for k,attr in (("rowSpan","rowspan"),("columnSpan","colspan")):
                    if c[k]!=1:
                        attrs[attr]=str(c[k])
                ET.SubElement(tr,"th" if c["header"] else "td",attrs).text=c["text"]
    return node

def figure_node(f,fmt):
    if fmt=="jats":
        n=ET.Element("fig",{"id":f["id"]})
        ET.SubElement(ET.SubElement(n,"caption"),"p").text=f["caption"]
        ET.SubElement(n,"alt-text").text=f["alt"]
        ET.SubElement(n,"graphic",{XL+"href":f["asset"]})
    else:
        n=ET.Element("figure",{"id":f["id"]})
        ET.SubElement(n,"img",{"src":f["asset"],"alt":f["alt"]})
        ET.SubElement(n,"figcaption").text=f["caption"]
    return n

def serialize(root,fmt):
    raw=base.serialize(root,fmt)
    # Only the XML-compatible HTML void img element is self-closed;
    # all other empty elements retain explicit end tags.
    return raw.replace(b"></img>",b" />") if fmt=="html" else raw

def encode(m,fmt):
    validate(m)
    root=base.parse(prior.encode(primary(m),fmt),fmt)
    main=root.find("body")
    blocks={p.get("id"):p for p in main.findall("p")}
    for p in blocks.values():
        main.remove(p)
    blocks.update((t["id"],table_node(t,fmt)) for t in m["tables"])
    blocks.update((f["id"],figure_node(f,fmt)) for f in m["figures"])
    for i,ident in enumerate(m["blockOrder"]):
        main.insert(i,blocks[ident])
    return serialize(root,fmt)

def leaf(n):
    if n is None or len(n):
        fail("UNSUPPORTED_VISUAL_CONTENT")
    return n.text or ""

def span(c,key):
    s=c.get(key,"1")
    if not re.fullmatch(r"[1-9][0-9]{0,2}",s) or int(s)>256:
        fail("INVALID_TABLE_SPAN")
    return int(s)

def read_table(n,fmt):
    table=n.find("table") if fmt=="jats" else n
    if table is None:
        fail("MISSING_TABLE")
    t=dict(id=n.get("id"),caption=leaf(n.find("caption/p" if fmt=="jats" else "caption")),groups=[])
    for group in table:
        if fmt=="html" and group.tag=="caption":
            continue
        if group.tag not in SECTIONS:
            fail("UNSUPPORTED_ROW_GROUP")
        rows=[]
        for tr in group:
            if tr.tag!="tr":
                fail("UNSUPPORTED_TABLE_ROW")
            row=[]
            for c in tr:
                if c.tag not in ("td","th"):
                    fail("UNSUPPORTED_TABLE_CELL")
                row.append(dict(text=leaf(c),header=c.tag=="th",rowSpan=span(c,"rowspan"),columnSpan=span(c,"colspan")))
            rows.append(row)
        t["groups"].append(dict(section=group.tag,rows=rows))
    if not base.web.same(n,table_node(t,fmt)):
        fail("UNSUPPORTED_TABLE_STRUCTURE")
    return t

def read_figure(n,fmt):
    if fmt=="jats":
        image=n.find("graphic")
        f=dict(id=n.get("id"),caption=leaf(n.find("caption/p")),alt=leaf(n.find("alt-text")),
               asset=image.get(XL+"href") if image is not None else None)
    else:
        image=n.find("img")
        f=dict(id=n.get("id"),caption=leaf(n.find("figcaption")),alt=image.get("alt") if image is not None else None,
               asset=image.get("src") if image is not None else None)
    if any(not isinstance(v,str) for v in f.values()) or not base.web.same(n,figure_node(f,fmt)):
        fail("UNSUPPORTED_FIGURE_STRUCTURE")
    return f

def project(data,fmt):
    root=base.parse(data,fmt)
    main=root.find("body")
    if main is None:
        fail("MISSING_DOCUMENT_BODY")
    order,tables,figures=[],[],[]
    definitions=False
    for n in list(main):
        if n.tag in ("p","table-wrap" if fmt=="jats" else "table","fig" if fmt=="jats" else "figure"):
            if definitions or len(order)>=256:
                fail("INVALID_BLOCK_ORDER")
            order.append(n.get("id"))
            if n.tag=="p":
                continue
            if n.tag in ("table","table-wrap"):
                tables.append(read_table(n,fmt))
            else:
                figures.append(read_figure(n,fmt))
            if n.tail:
                fail("UNSUPPORTED_BLOCK_TAIL")
            main.remove(n)
        else:
            definitions=True
    return base.serialize(root,fmt),dict(tables=tables,figures=figures,blockOrder=order)

def reconstruct(m,visual):
    return validate(dict(m,profile=MODEL,**visual))

def decode(data,fmt):
    try:
        projected,visual=project(data,fmt)
        m=reconstruct(prior.decode(projected,fmt),visual)
        if not base.web.same(base.parse(data,fmt),base.parse(encode(m,fmt),fmt)):
            fail("UNSUPPORTED_VISUAL_DOCUMENT_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))

def observe(data,fmt):
    m=decode(data,fmt)
    try:
        projected,visual=project(data,fmt)
        result=reconstruct(prior.observe(projected,fmt),visual)
        if fmt=="jats" and (m["tables"] or m["figures"]):
            observed=grid.native.observe(data,fmt)
            tables=observed["tables"]
            if len(tables)!=len(m["tables"]):
                fail("TABLE_OBSERVATION_MISMATCH")
            for a,b in zip(tables,m["tables"]):
                if (a["nativeId"],a["caption"])!=(b["id"],b["caption"]) or grid.jats_grid(a)!=topology(b):
                    fail("TABLE_OBSERVATION_MISMATCH")
            expected=[dict(nativeId=f["id"],target=f["asset"],digest=None,alternativeText=f["alt"]) for f in m["figures"]]
            captions=[dict(nativeId=f["id"],text=f["caption"],association="figure") for f in m["figures"]]
            if observed["media"]!=expected or observed["captions"]!=captions:
                fail("FIGURE_OBSERVATION_MISMATCH")
    except ERRORS as exc:
        fail(str(exc))
    except grid.GridError as exc:
        fail(str(exc))
    if result!=m:
        fail("VISUAL_OBSERVATION_MISMATCH")
    return result

def compare(a,b):
    checks=prior.compare(primary(a),primary(b))["checks"]
    for key in ("tables","figures","blockOrder"):
        checks.append(dict(id=key,outcome="pass" if a[key]==b[key] else "fail"))
    checks.append(dict(id="table-grid",outcome="pass" if
        [topology(t) for t in a["tables"]]==[topology(t) for t in b["tables"]] else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf):
    if sf not in base.FORMATS or tf not in base.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    m=decode(source,sf)
    intermediate=prior.integrated.dump(m)
    target=encode(prior.integrated.read(intermediate),tf)
    returned=encode(decode(target,tf),sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":intermediate,"target."+base.EXT[tf]:target,"returned."+base.EXT[sf]:returned}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,forward=forward,backward=backward,roundTrip=roundtrip,
                tableCount=len(m["tables"]),figureCount=len(m["figures"]),
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),
                               target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_VISUAL_BLOCKS","PLAIN_CELL_AND_CAPTION_TEXT_ONLY",
                             "ASSET_REFERENCE_ONLY_NO_FETCH_OR_IMAGE_BYTES","HTML_XML_COMPATIBLE_FIXTURE_ONLY",
                             "BASE_OBSERVERS_ON_PROJECTED_DOCUMENT","HTML_VISUAL_SCAN_NOT_INDEPENDENT",
                             "NO_RENDERED_LAYOUT_OR_NATIVE_STANDARD_VALIDATION","NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"])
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
            f.write(prior.integrated.dump(report))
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
