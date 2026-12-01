"""Formatted visual text in JATS/HTML reference bundles, preserving exact asset bytes."""
import copy
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("assets",Path(__file__).with_name("run-exchange-integrated-web-assets.py"))
assets=importlib.util.module_from_spec(spec)
spec.loader.exec_module(assets)
visual,base,body,ref=assets.visual,assets.base,assets.body,assets.ref
marks=visual.prior.notes
MODEL="urn:omi:profile:reference-integrated-web-formatted-visual-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-web-formatted-visual-roundtrip:0.1.0"
ERRORS=assets.ERRORS+(marks.body.ReviewError,marks.office.body.ReviewError)
MAX_RUNS=4096

def fail(code):
    raise body.ReviewError(code)

def primary(m):
    return dict({k:v for k,v in m.items() if k!="visualMarks"},profile=visual.MODEL)

def slots(m):
    """Stable lexical slot identities, independent of merged-cell coverage."""
    for t in m["tables"]:
        yield (t["id"],"caption"),t["caption"]
        for gi,g in enumerate(t["groups"],1):
            for ri,row in enumerate(g["rows"],1):
                for ci,c in enumerate(row,1):
                    yield (t["id"],"cell",gi,ri,ci),c["text"]
    for f in m["figures"]:
        yield (f["id"],"caption"),f["caption"]

def validate(m):
    if not isinstance(m,dict) or set(m)!={"profile",*visual.KEYS,"tables","figures","blockOrder","visualMarks"} or m["profile"]!=MODEL:
        fail("INVALID_FORMATTED_VISUAL_DOCUMENT")
    assets.dump(m)
    visual.validate(primary(m))
    rows=m["visualMarks"]
    if not isinstance(rows,list) or len(rows)>MAX_RUNS:
        fail("RESOURCE_LIMIT")
    inventory={key:(i,text) for i,(key,text) in enumerate(slots(m))}
    last=-1
    count=0
    for row in rows:
        if not isinstance(row,dict) or set(row)!={"slot","runs"} or not isinstance(row["slot"],list):
            fail("INVALID_VISUAL_MARK_SLOT")
        key=row["slot"]
        if (len(key) not in (2,5) or not isinstance(key[0],str) or
            (len(key)==2 and key[1]!="caption") or
            (len(key)==5 and (key[1]!="cell" or any(type(i) is not int or i<1 for i in key[2:])))):
            fail("INVALID_VISUAL_MARK_SLOT")
        slot=tuple(key)
        if slot not in inventory:
            fail("UNKNOWN_VISUAL_MARK_SLOT")
        index,text=inventory[slot]
        if index<=last:
            fail("INVALID_VISUAL_MARK_ORDER")
        last=index
        runs=row["runs"]
        if not isinstance(runs,list) or not runs:
            fail("INVALID_VISUAL_RUNS")
        previous=None
        marked=False
        chunks=[]
        for r in runs:
            if not isinstance(r,dict) or set(r)!={"text","marks"}:
                fail("INVALID_VISUAL_RUN")
            visual.lexical(r["text"],empty=False)
            try:
                marks.office.validate_marks(r["marks"])
            except marks.office.body.ReviewError as exc:
                fail(str(exc))
            if r["marks"]==previous:
                fail("NONCANONICAL_ADJACENT_RUNS")
            previous=r["marks"]
            marked=marked or bool(previous)
            chunks.append(r["text"])
            count+=1
            if count>MAX_RUNS:
                fail("RESOURCE_LIMIT")
        if not marked or "".join(chunks)!=text:
            fail("VISUAL_MARK_TEXT_MISMATCH")
    return m

def native_slots(root,fmt):
    main=root.find("body")
    if main is None:
        fail("MISSING_DOCUMENT_BODY")
    table_tag="table-wrap" if fmt=="jats" else "table"
    figure_tag="fig" if fmt=="jats" else "figure"
    # Match the model inventory order, not the interleaved body order.
    for n in main.findall(table_tag):
        ident=n.get("id")
        table=n.find("table") if fmt=="jats" else n
        caption=n.find("caption/p" if fmt=="jats" else "caption")
        if table is None or caption is None:
            fail("MISSING_TABLE_OR_CAPTION")
        yield (ident,"caption"),caption
        groups=[g for g in table if g.tag in visual.SECTIONS]
        for gi,g in enumerate(groups,1):
            for ri,row in enumerate(g,1):
                for ci,c in enumerate(row,1):
                    yield (ident,"cell",gi,ri,ci),c
    for n in main.findall(figure_tag):
        caption=n.find("caption/p" if fmt=="jats" else "figcaption")
        if caption is None:
            fail("MISSING_FIGURE_CAPTION")
        yield (n.get("id"),"caption"),caption

def wrapper(node):
    p=ET.Element("p")
    p.text=node.text
    p.extend(copy.deepcopy(list(node)))
    return p

def encode(m,fmt):
    validate(m)
    root=base.parse(visual.encode(primary(m),fmt),fmt)
    values={tuple(r["slot"]):r["runs"] for r in m["visualMarks"]}
    for key,node in native_slots(root,fmt):
        if key in values:
            p=marks.paragraph(values[key],fmt)
            node.text=p.text
            node.extend(list(p))
    return visual.serialize(root,fmt)

def project(data,fmt):
    root=base.parse(data,fmt)
    records=[]
    count=0
    for key,node in native_slots(root,fmt):
        if not len(node):
            continue
        p=wrapper(node)
        try:
            runs=marks.read_runs(p,fmt)
        except marks.body.ReviewError as exc:
            fail(str(exc))
        if not any(r["marks"] for r in runs):
            fail("UNSUPPORTED_VISUAL_MARKUP")
        count+=len(runs)
        if count>MAX_RUNS:
            fail("RESOURCE_LIMIT")
        records.append(dict(slot=list(key),runs=runs))
        node.text="".join(r["text"] for r in runs)
        for c in list(node):
            node.remove(c)
    return visual.serialize(root,fmt),records

def reconstruct(m,rows):
    return validate(dict(m,profile=MODEL,visualMarks=rows))

def decode(data,fmt):
    try:
        projected,rows=project(data,fmt)
        m=reconstruct(visual.decode(projected,fmt),rows)
        if not base.web.same(base.parse(data,fmt),base.parse(encode(m,fmt),fmt)):
            fail("UNSUPPORTED_FORMATTED_VISUAL_STRUCTURE")
        return m
    except ERRORS as exc:
        fail(str(exc))

def independent_marks(data,fmt):
    if fmt!="jats":
        fail("UNSUPPORTED_INDEPENDENT_OBSERVER_FORMAT")
    # Independent lexical ancestry traversal from the original native
    # elements (not the strict decoder or its flattened projection).
    root=base.parse(data,fmt)
    rows=[]
    for key,node in native_slots(root,fmt):
        runs=marks.jats_runs(wrapper(node))
        if any(r["marks"] for r in runs):
            rows.append(dict(slot=list(key),runs=runs))
    return rows

def observe(data,fmt):
    m=decode(data,fmt)
    try:
        projected,rows=project(data,fmt)
        observed=reconstruct(visual.observe(projected,fmt),rows)
        if fmt=="jats":
            if independent_marks(data,fmt)!=rows:
                fail("VISUAL_MARK_OBSERVATION_MISMATCH")
            # The existing original-document observer must agree with the
            # plain projection on lexical content, spans and associations.
            a=visual.grid.native.observe(data,fmt)
            b=visual.grid.native.observe(projected,fmt)
            if any(a[k]!=b[k] for k in ("tables","media","captions")):
                fail("VISUAL_LEXICAL_OBSERVATION_MISMATCH")
    except ERRORS as exc:
        fail(str(exc))
    if m!=observed:
        fail("FORMATTED_VISUAL_OBSERVATION_MISMATCH")
    return observed

def compare(a,b):
    checks=visual.compare(primary(a),primary(b))["checks"]
    checks.append(dict(id="visual-direct-marks",outcome="pass" if a["visualMarks"]==b["visualMarks"] else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

class Codec:
    validate=staticmethod(validate)
    encode=staticmethod(encode)
    decode=staticmethod(decode)
    observe=staticmethod(observe)
    compare=staticmethod(compare)

def pack(document,fmt,payloads):
    return assets.pack(document,fmt,payloads,codec=Codec)

def unpack(raw,fmt):
    return assets.unpack(raw,fmt,codec=Codec)

def run(source,sf,tf):
    try:
        report,files=assets.run(source,sf,tf,codec=Codec)
    except ERRORS as exc:
        fail(str(exc))
    report["profile"]=PROFILE
    report["diagnostics"].remove("PLAIN_CELL_AND_CAPTION_TEXT_ONLY")
    report["diagnostics"].extend(["RESTRICTED_DIRECT_VISUAL_MARKS","HTML_MARK_SCAN_NOT_INDEPENDENT",
                                  "NO_NESTED_TABLES_OR_CELL_PARAGRAPHS","NO_CSS_STYLE_CASCADE_VALIDATION"])
    return report,files

def main():
    if len(sys.argv)!=5:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        _,sf,tf,src,dest=sys.argv
        with Path(src).open("rb") as f:
            raw=f.read(assets.MAX_BUNDLE_BYTES+1)
        report,files=run(raw,sf,tf)
        out=Path(dest)
        out.mkdir()
        for name,value in files.items():
            with (out/name).open("xb") as f:
                f.write(value)
        with (out/"report.json").open("xb") as f:
            f.write(assets.dump(report))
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
