"""Integrated reference model; separate native component probes, not a document converter."""
import importlib.util
import json
import sys
from pathlib import Path

HERE=Path(__file__).parent
def load(name):
    spec=importlib.util.spec_from_file_location(name,HERE/(name+".py"))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

notes=load("run-exchange-web-formatted-note-roundtrip")
biblio=load("run-exchange-web-grouped-citation-roundtrip")
bridge=load("run-exchange-csl-bibliography-bridge")
body,ref=notes.body,notes.ref
PROFILE="urn:omi:profile:reference-integrated-document:0.1.0"
CONTEXT="urn:omi:profile:reference-integrated-document-component-context:0.1.0"
NAMES=("notes.json","bibliography.json","component-context.json")
MAX_BYTES=body.MAX_BYTES

def fail(code):
    raise body.ReviewError(code)

def dump(value):
    try:
        return bridge.dump(value)
    except bridge.body.ReviewError as exc:
        fail(str(exc))

def read(raw):
    try:
        return bridge.load(raw)
    except bridge.body.ReviewError as exc:
        fail(str(exc))

def component_models(model):
    return (dict(paragraphs=model["paragraphs"],notes=model["notes"]),
            dict(paragraphs=model["paragraphs"],bibliography=model["bibliography"],
                 citations=model["citations"]))

def validate(model):
    if not isinstance(model,dict) or set(model)!={"profile","paragraphs","notes","bibliography","citations","callOrder"} or model["profile"]!=PROFILE:
        fail("INVALID_INTEGRATED_MODEL")
    # Cap serialized input before traversing shared component structures.
    dump(model)
    if not all(isinstance(model[k],list) for k in ("paragraphs","notes","bibliography","citations","callOrder")):
        fail("INVALID_INTEGRATED_MODEL")
    note_model,bib_model=component_models(model)
    try:
        notes.validate(note_model)
        biblio.validate(bib_model)
    except (notes.body.ReviewError,biblio.body.ReviewError,notes.office.body.ReviewError) as exc:
        fail(str(exc))
    except (TypeError,KeyError,AttributeError,IndexError,ValueError,RecursionError):
        fail("INVALID_COMPONENT_MODEL")
    # The native web profiles prefix note IDs with f/e. Prevent a
    # future composition from making an ambiguous document-local target.
    native_ids=[p["id"] for p in model["paragraphs"]]+[b["id"] for b in model["bibliography"]]
    native_ids += [n["kind"][0]+n["id"] for n in model["notes"]]
    if len(set(native_ids))!=len(native_ids):
        fail("INTEGRATED_IDENTITY_COLLISION")
    calls=model["callOrder"]
    expected={"note":len(model["notes"]),"citation":len(model["citations"])}
    if len(calls)!=sum(expected.values()) or len(calls)>256:
        fail("INCOMPLETE_INTEGRATED_CALL_ORDER")
    indices={"note":0,"citation":0}
    order={p["id"]:i for i,p in enumerate(model["paragraphs"])}
    last=(-1,-1)
    for c in calls:
        if not isinstance(c,dict) or set(c)!={"kind","index"} or not isinstance(c["kind"],str) or c["kind"] not in indices or type(c["index"]) is not int:
            fail("INVALID_INTEGRATED_CALL")
        kind=c["kind"]
        indices[kind]+=1
        if c["index"]!=indices[kind] or c["index"]>expected[kind]:
            fail("INVALID_COMPONENT_OCCURRENCE_ORDER")
        row=model["notes" if kind=="note" else "citations"][c["index"]-1]
        pos=(order[row["owner"]],row["offset"])
        if pos<last:
            fail("INVALID_INTEGRATED_ANCHOR_ORDER")
        last=pos
    if indices!=expected:
        fail("INCOMPLETE_INTEGRATED_CALL_ORDER")
    return model

def prepare(model):
    validate(model)
    nm,bm=component_models(model)
    n,b=dump(nm),dump(bm)
    ctx=dict(profile=CONTEXT,notesDigest=ref.digest(n),bibliographyDigest=ref.digest(b),
             modelDigest=ref.digest(dump(model)),callOrder=model["callOrder"])
    return dict(zip(NAMES,(n,b,dump(ctx))))

def reconstruct(files):
    if not isinstance(files,dict) or set(files)!=set(NAMES):
        fail("INVALID_COMPONENT_INVENTORY")
    n,b,c=(files[k] for k in NAMES)
    nm,bm,ctx=map(read,(n,b,c))
    if not isinstance(ctx,dict) or set(ctx)!={"profile","notesDigest","bibliographyDigest","modelDigest","callOrder"} or ctx["profile"]!=CONTEXT:
        fail("INVALID_COMPONENT_CONTEXT")
    if ctx["notesDigest"]!=ref.digest(n) or ctx["bibliographyDigest"]!=ref.digest(b):
        fail("COMPONENT_DIGEST_MISMATCH")
    if not isinstance(nm,dict) or set(nm)!={"paragraphs","notes"} or not isinstance(bm,dict) or set(bm)!={"paragraphs","bibliography","citations"}:
        fail("INVALID_COMPONENT_MODEL")
    if dump(nm["paragraphs"])!=dump(bm["paragraphs"]):
        fail("COMPONENT_BODY_MISMATCH")
    model=dict(profile=PROFILE,paragraphs=nm["paragraphs"],notes=nm["notes"],
               bibliography=bm["bibliography"],citations=bm["citations"],callOrder=ctx["callOrder"])
    validate(model)
    if ctx["modelDigest"]!=ref.digest(dump(model)):
        fail("INTEGRATED_MODEL_DIGEST_MISMATCH")
    if prepare(model)!=files:
        fail("NONCANONICAL_COMPONENT_ARTIFACT")
    return model

def observe_notes(data,fmt):
    """Check the observed block kind before projecting to shared rows."""
    observed=notes.observe(data,fmt)
    paragraphs=[]
    for row in observed["paragraphs"]:
        if set(row)!={"id","kind","language","text"} or row["kind"]!="paragraph":
            fail("UNEXPECTED_NOTE_COMPONENT_BLOCK_KIND")
        paragraphs.append({k:row[k] for k in ("id","language","text")})
    return dict(paragraphs=paragraphs,notes=observed["notes"])

def run(raw):
    model=validate(read(raw))
    components=prepare(model)
    restored=reconstruct(components)
    nm,bm=component_models(model)
    artifacts=dict(components)
    probes=[]
    for fmt in ("jats","html"):
        for name,adapter,value in (("notes",notes,nm),("bibliography",biblio,bm)):
            try:
                native=adapter.encode(value,fmt)
                decoded=adapter.decode(native,fmt)
                observed=observe_notes(native,fmt) if name=="notes" else adapter.observe(native,fmt)
            except (adapter.body.ReviewError,ValueError,TypeError,KeyError,IndexError,AttributeError):
                fail("COMPONENT_NATIVE_PROBE_FAILED")
            # These native documents are deliberately separate. Their
            # observers cannot establish a combined document's ordering.
            path=name+"-component."+adapter.EXT[fmt]
            artifacts[path]=native
            probes.append(dict(component=name,format=fmt,artifact=path,
                               decodedEqual=dump(decoded)==dump(value),
                               observedEqual=dump(observed)==dump(value),
                               digest=ref.digest(native)))
    exact=dump(restored)==dump(model)
    artifacts["model.json"]=dump(restored)
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if exact and all(p["decodedEqual"] and p["observedEqual"] for p in probes) else "fail",
                sourceDigest=ref.digest(raw),exactContextAssistedReconstruction=exact,
                counts=dict(paragraphs=len(model["paragraphs"]),notes=len(model["notes"]),
                            bibliography=len(model["bibliography"]),citations=len(model["citations"]),
                            orderedCalls=len(model["callOrder"])),
                componentProbes=probes,artifacts={k:ref.digest(v) for k,v in artifacts.items()},
                diagnostics=["RESTRICTED_INTEGRATED_REFERENCE_MODEL_ONLY","COMPONENT_NATIVE_FILES_NOT_COMBINED_DOCUMENTS",
                             "CROSS_COMPONENT_CALL_ORDER_CONTEXT_ONLY","NO_NATIVE_DOCUMENT_CONVERSION",
                             "TABLES_MEDIA_STYLES_REVISIONS_NOT_MODELED","NO_CANONICAL_OMI_OR_STUDIO_CONFORMANCE",
                             "NATIVE_STANDARD_VALIDATION_NOT_RUN"])
    return report,artifacts

def main():
    if len(sys.argv)!=3:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        with Path(sys.argv[1]).open("rb") as f:
            raw=f.read(MAX_BYTES+1)
        report,files=run(raw)
        out=Path(sys.argv[2])
        out.mkdir()
        for name,value in files.items():
            with (out/name).open("xb") as f:
                f.write(value)
        with (out/"report.json").open("xb") as f:
            f.write(dump(report))
        print(json.dumps({"profile":PROFILE,"fixtureOutcome":report["fixtureOutcome"],"counts":report["counts"]}))
        return 0 if report["fixtureOutcome"]=="pass" else 1
    except body.ReviewError as exc:
        print(json.dumps({"code":str(exc)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
