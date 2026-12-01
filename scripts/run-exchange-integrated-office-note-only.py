"""Office note-only bibliography records using an explicitly temporary validation projection."""
import copy
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("note_citations",Path(__file__).with_name("run-exchange-integrated-office-note-citations.py"))
old=importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
base,bib,body,ref=old.base,old.bib,old.body,old.ref
W,T=old.W,old.T
MODEL="urn:omi:profile:reference-integrated-office-note-only-document:0.1.0"
PROFILE="urn:omi:profile:reference-integrated-office-note-only-roundtrip:0.1.0"
LABEL="[OMI validation projection]"
ERRORS=old.ERRORS

def fail(code):
    raise body.ReviewError(code)

def first(calls):
    return list(dict.fromkeys(t for c in calls for t in c["targets"]))

def virtual_calls(rows,missing):
    last=rows[-1]
    return [dict(owner=last["id"],offset=len(last["text"]),targets=[ident],label=LABEL)
            for ident in missing]

def augment(model):
    if not isinstance(model,dict) or set(model)!={"profile","paragraphs","notes","bibliography","citations","callOrder","noteCitations"} or model["profile"]!=MODEL:
        fail("INVALID_NOTE_ONLY_MODEL")
    if not all(isinstance(model[k],list) for k in ("paragraphs","notes","bibliography","citations","callOrder","noteCitations")) or not model["paragraphs"]:
        fail("INVALID_NOTE_ONLY_MODEL")
    try:
        body_ids=first(model["citations"])
        note_ids=first(model["noteCitations"])
        inventory=list(dict.fromkeys(body_ids+note_ids))
        if not inventory or inventory!=[r["id"] for r in model["bibliography"]]:
            fail("BIBLIOGRAPHY_SCOPE_ORDER_OR_UNCITED_UNSUPPORTED")
        missing=[x for x in note_ids if x not in body_ids]
        extra=virtual_calls(model["paragraphs"],missing)
        order=model["callOrder"]+[dict(kind="citation",index=len(model["citations"])+i)
                                  for i in range(1,len(extra)+1)]
        augmented=dict(model,profile=old.MODEL,citations=model["citations"]+extra,callOrder=order)
        old.validate(augmented)
        # Original body order must be complete independently of projection.
        if len(model["callOrder"])!=len(model["notes"])+len(model["citations"]):
            fail("INVALID_MIXED_OCCURRENCE_INVENTORY")
        old.dump(model)
        return augmented,missing
    except (TypeError,KeyError,AttributeError,IndexError,ValueError,RecursionError):
        fail("INVALID_NOTE_ONLY_MODEL")

def validate(model):
    augment(model)
    return model

def groups(parts,fmt):
    if fmt=="docx":
        return []
    raw=parts[bib.SIDE]
    root=base.parse(raw)
    if not len(root):
        if not bib.base.same(root,bib.group_side([])):
            fail("INVALID_EMPTY_BODY_GROUP_CONTEXT")
        return []
    return bib.read_groups(raw)

def scan_body(parts,fmt):
    root=base.parse(parts[base.path(fmt)])
    rows,events,order=base.scan_body(root,fmt,groups(parts,fmt))
    calls=[]
    for row in rows:
        for offset,k,batch in events.get(row["id"],[]):
            if k!="citation":
                continue
            n=batch[0]
            if fmt=="docx":
                ids=bib.parse_instruction(n.get(W+"instr"))
                t=n.find(W+"r/"+W+"t")
                if t is None:
                    fail("UNSUPPORTED_CITATION_FIELD")
                label=t.text or ""
            else:
                ids=[x.get(T+"identifier") for x in batch]
                label=n.text or ""
            calls.append(dict(owner=row["id"],offset=offset,targets=ids,label=label))
    return root,rows,events,order,calls

def update_body(parts,fmt,root,rows,events,calls):
    parts[base.path(fmt)]=bib.base.xml(base.render_body(root,fmt,rows,events))
    if fmt=="odt":
        parts[bib.SIDE]=bib.base.xml(bib.group_side(calls))

def members(model,fmt):
    augmented,missing=augment(model)
    parts=old.members(augmented,fmt)
    root,rows,events,_,calls=scan_body(parts,fmt)
    if calls!=augmented["citations"]:
        fail("PROJECTION_CITATION_INVENTORY_MISMATCH")
    if missing:
        # The old encoder supplied validation-only body occurrences.
        # Remove exactly the appended occurrences; their bibliography
        # records and actual note anchors remain in the native package.
        last=events[rows[-1]["id"]]
        if len(last)<len(missing) or any(k!="citation" for _,k,_ in last[-len(missing):]):
            fail("PROJECTION_CITATION_INVENTORY_MISMATCH")
        del last[-len(missing):]
    update_body(parts,fmt,root,rows,events,model["citations"])
    return parts

def encode(model,fmt):
    if fmt not in base.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    try:
        return base.office.archive(members(model,fmt).items())
    except ERRORS as exc:
        fail(str(exc))

def note_marks(parts):
    root=base.parse(parts["content.xml"])
    result={}
    for note in root.iter(T+"note-body"):
        for n in note.iter(T+"bibliography-mark"):
            ident=n.get(T+"identifier")
            attrs=dict(n.attrib)
            if ident in result and result[ident]!=attrs:
                fail("CONFLICTING_NOTE_BIBLIOGRAPHY_RECORD")
            result[ident]=attrs
    return result

def record_ids(parts,fmt):
    if fmt=="docx":
        root=base.parse(parts[bib.base.SOURCE])
        ids=[n.findtext(bib.base.B+"Tag") for n in root]
    else:
        ids=list(bib.contributors.read_side(base.parse(parts[bib.contributors.SIDE])))
    if not ids or len(ids)>128 or not all(isinstance(x,str) and bib.base.TAG.fullmatch(x) for x in ids) or len(set(ids))!=len(ids):
        fail("INVALID_BIBLIOGRAPHY_INVENTORY")
    return ids

def project(data,fmt):
    # The existing note scanner reads original note anchors, then removes
    # them from a working copy. It does not interpret bibliography records.
    original,projected,note_calls=old.project(data,fmt)
    parts=base.read(projected,fmt)
    root,rows,events,order,calls=scan_body(parts,fmt)
    if not rows:
        fail("MISSING_DOCUMENT_BODY")
    ids=record_ids(original,fmt)
    body_ids=first(calls)
    missing=[ident for ident in ids if ident not in body_ids]
    note_ids=set(first(note_calls))
    if not set(missing)<=note_ids or not set(body_ids)<=set(ids) or not note_ids<=set(ids):
        fail("UNRESOLVED_OR_UNCITED_RECORD")
    extra=virtual_calls(rows,missing)
    marks=note_marks(original) if fmt=="odt" else {}
    for c in extra:
        ident=c["targets"][0]
        if fmt=="docx":
            n=ET.Element(W+"fldSimple",{W+"instr":bib.instruction([ident])})
            bib.base.word_run(n,rows[-1]["language"],LABEL)
        else:
            if ident not in marks:
                fail("MISSING_NOTE_BIBLIOGRAPHY_RECORD")
            n=ET.Element(T+"bibliography-mark",marks[ident])
            n.text=LABEL
        events.setdefault(c["owner"],[]).append((c["offset"],"citation",[n]))
    update_body(parts,fmt,root,rows,events,calls+extra)
    return original,base.office.archive(parts.items()),note_calls,calls,order

def restore(augmented,note_calls,calls,order):
    model=old.reconstruct(augmented,note_calls)
    result=dict(model,profile=MODEL,citations=calls,callOrder=order)
    expected,_=augment(result)
    if expected!=model:
        fail("VALIDATION_PROJECTION_MISMATCH")
    return result

def decode(data,fmt):
    try:
        parts,projected,note_calls,calls,order=project(data,fmt)
        model=restore(base.decode(projected,fmt),note_calls,calls,order)
        expected=members(model,fmt)
        if set(expected)!=set(parts):
            fail("UNSUPPORTED_PACKAGE_PART")
        for path,raw in parts.items():
            value=expected[path]
            if isinstance(value,str):
                value=value.encode()
            if path=="mimetype":
                if value!=raw:
                    fail("INVALID_PACKAGE_TYPE")
            elif not bib.base.same(base.parse(raw),base.parse(value)):
                fail("UNSUPPORTED_NOTE_ONLY_STRUCTURE")
        return model
    except ERRORS as exc:
        fail(str(exc))

def observe(data,fmt):
    decoded=decode(data,fmt)
    try:
        _,projected,note_calls,calls,order=project(data,fmt)
        model=restore(base.observe(projected,fmt),note_calls,calls,order)
    except ERRORS as exc:
        fail(str(exc))
    if model!=decoded:
        fail("NOTE_ONLY_OBSERVATION_MISMATCH")
    return model

def compare(a,b):
    return old.compare(a,b)

def run(source,sf,tf):
    if sf not in base.FORMATS or tf not in base.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    model=decode(source,sf)
    intermediate=old.dump(model)
    target=encode(json.loads(intermediate),tf)
    returned=encode(decode(target,tf),sf)
    a,b,c=observe(source,sf),observe(target,tf),observe(returned,sf)
    forward,backward,roundtrip=compare(a,b),compare(b,c),compare(a,c)
    files={"intermediate.json":intermediate,"target."+tf:target,"returned."+sf:returned}
    missing=[r["id"] for r in model["bibliography"] if r["id"] not in first(model["citations"])]
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,forward=forward,backward=backward,roundTrip=roundtrip,
                bodyCitationCount=len(model["citations"]),noteCitationCount=len(model["noteCitations"]),
                noteOnlyRecordIds=missing,logicalCitationOrder=old.reading_order(model),
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(intermediate),
                               target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_OFFICE_NOTE_ONLY_RECORDS","BODY_FIRST_THEN_NOTE_FIRST_RECORD_ORDER",
                             "UNCITED_RECORDS_UNSUPPORTED","VALIDATION_ONLY_SYNTHETIC_BODY_OCCURRENCES",
                             "SYNTHETIC_OCCURRENCES_ABSENT_FROM_OUTPUT","COMPONENT_OBSERVERS_ON_PROJECTED_PACKAGES",
                             "ODT_NOTE_GROUP_AND_CONTRIBUTOR_CONTEXT_REQUIRED","NATIVE_FIELD_REFRESH_NOT_TESTED",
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
        for name,value in files.items():
            with (out/name).open("xb") as f:
                f.write(value)
        with (out/"report.json").open("xb") as f:
            f.write(old.dump(report))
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
