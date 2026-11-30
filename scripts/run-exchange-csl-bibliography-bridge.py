"""Bounded CSL-JSON preparation and exact context-assisted reconstruction.

No style execution, locale lookup, citation-label parsing or network access.
"""
import importlib.util
import json
import sys
from pathlib import Path

spec=importlib.util.spec_from_file_location("grouped",Path(__file__).with_name("run-exchange-web-grouped-citation-roundtrip.py"))
grouped=importlib.util.module_from_spec(spec)
spec.loader.exec_module(grouped)
body,ref=grouped.body,grouped.ref
PROFILE="urn:omi:profile:reference-csl-bibliography-bridge:0.1.0"
CITATION_SCHEMA="https://resource.citationstyles.org/schema/latest/input/json/csl-citation.json"
TYPES={"journal":"article-journal","book":"book","chapter":"chapter","collection":"book"}
ROLES=("author","editor","translator")
FIELDS={"title":"title","publisher":"publisher","publisherPlace":"publisher-place","volume":"volume",
        "issue":"issue","doi":"DOI","isbn":"ISBN","issn":"ISSN"}
NAMES=("items.json","citations.json","context.json")

def fail(code="UNSUPPORTED_CSL_BRIDGE"):
    raise body.ReviewError(code)

def dump(value):
    try:
        raw=json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    except (TypeError,ValueError,RecursionError):
        fail("INVALID_JSON")
    if len(raw)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    return raw

def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result:
            fail("DUPLICATE_JSON_MEMBER")
        result[k]=v
    return result

def load(raw):
    if not isinstance(raw,bytes) or len(raw)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    try:
        return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda _:fail("INVALID_JSON"))
    except (UnicodeError,ValueError,RecursionError):
        fail("INVALID_JSON")

def item(entry):
    f=entry["fields"]
    result=dict(id=entry["id"],type=TYPES[entry["type"]],language=entry["language"],
                issued={"date-parts":[[int(f["year"])]]})
    result.update({target:f[key] for key,target in FIELDS.items() if key in f})
    if entry["type"] in ("journal","chapter"):
        result["container-title"]=f["journal" if entry["type"]=="journal" else "containerTitle"]
    if "firstPage" in f:
        result["page-first"]=f["firstPage"]
        result["page"]=f["firstPage"]+("-"+f["lastPage"] if "lastPage" in f else "")
    for role in ROLES:
        names=[{k:a[k] for k in ("family","given") if k in a} if a["kind"]=="person"
               else {"literal":a["literal"]} for a in entry["contributors"] if a["role"]==role]
        if names:
            result[role]=names
    return result

def prepare(model):
    grouped.validate(model)
    items=[item(r) for r in model["bibliography"]]
    clusters=[]
    anchors=[]
    for i,c in enumerate(model["citations"],1):
        ident="citation-"+str(i)
        clusters.append(dict(schema=CITATION_SCHEMA,citationID=ident,
                             citationItems=[dict(id=x) for x in c["targets"]],properties=dict(noteIndex=0)))
        anchors.append(dict(citationID=ident,owner=c["owner"],offset=c["offset"],originalLabel=c["label"]))
    context=dict(profile=PROFILE,paragraphs=model["paragraphs"],anchors=anchors,
                 records=[dict(id=r["id"],originalType=r["type"],pageParts={
                     k:r["fields"][k] for k in ("firstPage","lastPage") if k in r["fields"]})
                          for r in model["bibliography"]])
    files=dict(zip(NAMES,map(dump,(items,clusters,context))))
    return files

def reconstruct(files):
    """Only this exact bounded projection is accepted; not generic CSL import."""
    if not isinstance(files,dict) or set(files)!=set(NAMES):
        fail("INVALID_CSL_ARTIFACT_INVENTORY")
    items,clusters,context=(load(files[k]) for k in NAMES)
    try:
        if not isinstance(context,dict) or set(context)!={"profile","paragraphs","anchors","records"} or context["profile"]!=PROFILE:
            fail("INVALID_CSL_CONTEXT")
        if not all(isinstance(x,list) for x in (items,clusters,context["anchors"],context["records"])):
            fail("INVALID_CSL_CONTEXT")
        if not 1<=len(items)<=128 or len(items)!=len(context["records"]) or len(clusters)>256 or len(clusters)!=len(context["anchors"]):
            fail("INVALID_CSL_CONTEXT")
        entries=[]
        calls=[]
        for row,original in zip(items,context["records"]):
            kind=original["originalType"]
            if row["id"]!=original["id"] or row["type"]!=TYPES[kind]:
                fail("CSL_RECORD_CONTEXT_MISMATCH")
            date=row["issued"]["date-parts"]
            if not isinstance(date,list) or len(date)!=1 or not isinstance(date[0],list) or len(date[0])!=1 or type(date[0][0]) is not int or not 1<=date[0][0]<=9999:
                fail("UNSUPPORTED_CSL_DATE")
            fields={key:row[target] for key,target in FIELDS.items() if target in row}
            fields["year"]=str(date[0][0]).zfill(4)
            if kind in ("journal","chapter"):
                fields["journal" if kind=="journal" else "containerTitle"]=row["container-title"]
            pages=original["pageParts"]
            if not isinstance(pages,dict) or set(pages)-{"firstPage","lastPage"}:
                fail("INVALID_CSL_CONTEXT")
            fields.update(pages)
            contributors=[]
            for role in ROLES:
                names=row.get(role,[])
                if not isinstance(names,list) or len(names)>32:
                    fail("UNSUPPORTED_CSL_NAME")
                for name in names:
                    if not isinstance(name,dict):
                        fail("UNSUPPORTED_CSL_NAME")
                    if set(name)=={"family","given"}:
                        contributors.append(dict(role=role,kind="person",**name))
                    elif set(name)=={"literal"}:
                        contributors.append(dict(role=role,kind="organization",**name))
                    else:
                        fail("UNSUPPORTED_CSL_NAME")
            entries.append(dict(id=row["id"],type=kind,language=row["language"],fields=fields,contributors=contributors))
        for i,(cluster,anchor) in enumerate(zip(clusters,context["anchors"]),1):
            ident="citation-"+str(i)
            if cluster["citationID"]!=ident or anchor["citationID"]!=ident:
                fail("CSL_CITATION_CONTEXT_MISMATCH")
            cites=cluster["citationItems"]
            if not isinstance(cites,list) or not 1<=len(cites)<=16:
                fail("INVALID_CSL_GROUP")
            calls.append(dict(owner=anchor["owner"],offset=anchor["offset"],label=anchor["originalLabel"],
                              targets=[c["id"] for c in cites]))
        model=dict(paragraphs=context["paragraphs"],bibliography=entries,citations=calls)
        grouped.validate(model)
        # Reject any unknown fields, dropped values, altered page composition,
        # inconsistent context or unsupported citation options. Canonical JSON
        # comparison distinguishes booleans from integers.
        expected=prepare(model)
        if any(expected[k]!=dump(load(files[k])) for k in NAMES):
            fail("CSL_PROJECTION_MISMATCH")
        return model
    except (KeyError,TypeError,IndexError,AttributeError,RecursionError,ValueError):
        fail("INVALID_CSL_CONTEXT")

def run(source,fmt):
    if fmt not in grouped.FORMATS:
        fail("UNSUPPORTED_ROUTE")
    model=grouped.decode(source,fmt)
    observed=grouped.observe(source,fmt)
    files=prepare(model)
    reconstructed=reconstruct(files)
    comparison=grouped.compare(observed,reconstructed)
    exact=dump(observed)==dump(reconstructed)==dump(model)
    report=dict(profile=PROFILE,sourceFormat=fmt,coverage="incomplete",outcome="indeterminate",
                fixtureOutcome="pass" if exact and comparison["outcome"]=="pass" else "fail",
                checks=comparison["checks"],exactContextAssistedReconstruction=exact,
                bibliographyCount=len(model["bibliography"]),citationCount=len(model["citations"]),
                artifacts={"source":ref.digest(source),**{k:ref.digest(v) for k,v in files.items()}},
                diagnostics=["CSL_JSON_SUBSET_ONLY","CONTEXT_REQUIRED_FOR_EXACT_RECONSTRUCTION",
                             "GENERATED_OCCURRENCE_IDS_NOT_PERSISTENT","ORIGINAL_LABEL_NOT_CSL_OUTPUT",
                             "CITATION_LOCATORS_AND_AFFIXES_NOT_INFERRED","CSL_SCHEMA_VALIDATION_NOT_RUN",
                             "CSL_STYLE_PROCESSOR_NOT_RUN","NATIVE_STANDARD_VALIDATION_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED"])
    return report,files

def main():
    if len(sys.argv)!=4:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        _,fmt,src,dest=sys.argv
        with Path(src).open("rb") as stream:
            source=stream.read(body.MAX_BYTES+1)
        report,files=run(source,fmt)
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
