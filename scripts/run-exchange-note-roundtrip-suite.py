"""Offline suite of ten pinned note-reference routes and independent oracles.

The native input fixtures are the hand-authored examples already checked in
under tests/. The manifest pins the case inventory and expected observations,
not a converter-generated source or an observation computed at runtime.
"""
import importlib.util
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CORPUS=ROOT/"static/examples/omi-exchange/0.1.0/reference-note-roundtrip-corpus.json"
PROFILE="urn:omi:profile:reference-note-roundtrip-suite:0.1.0"
CORPUS_PROFILE="urn:omi:profile:reference-note-roundtrip-corpus:0.1.0"
spec=importlib.util.spec_from_file_location("plain_suite",ROOT/"scripts/run-exchange-roundtrip-suite.py")
common=importlib.util.module_from_spec(spec)
spec.loader.exec_module(common)
ROUTES=(
    ("docx","odt","mixed"),("odt","docx","mixed"),
    ("jats","html","mixed"),("html","jats","mixed"),
    ("epub","idml","footnote"),("epub","idml","endnote"),("epub","idml","mixed"),
    ("idml","epub","footnote"),("idml","epub","endnote"),("idml","epub","mixed"),
)
OFFICE_CHECKS=("paragraph-identity-order","paragraph-text","declared-language","note-identity-type",
               "note-text","note-anchor-order","note-paragraph-boundaries","note-inline-mark-ranges","note-paragraph-declarations")
PUB_CHECKS=("record-order","text","note-text","note-anchor-order","note-paragraph-boundaries",
            "note-inline-mark-ranges","note-paragraph-declarations")
PUB_UNKNOWN=("language","layout","native-note-numbering","complete-note-semantics")

def manifest_case(route):
    sf,tf,kind=route
    return dict(id="-".join(route),sourceFormat=sf,targetFormat=tf,kind=kind,
                oracle="publication-"+kind if sf in ("epub","idml") else "office-web")

def parse_corpus(raw):
    if not isinstance(raw,bytes) or len(raw)>common.MAX_BYTES:
        raise ValueError("invalid corpus size")
    data=json.loads(raw)
    if not isinstance(data,dict) or set(data)!={"profile","cases","oracles"} or data["profile"]!=CORPUS_PROFILE:
        raise ValueError("invalid corpus profile")
    if data["cases"]!=[manifest_case(r) for r in ROUTES]:
        raise ValueError("invalid case inventory")
    oracles=data["oracles"]
    if not isinstance(oracles,dict) or set(oracles)!={"office-web","publication-footnote","publication-endnote","publication-mixed"}:
        raise ValueError("invalid oracle inventory")
    for key,oracle in oracles.items():
        group="paragraphs" if key=="office-web" else "records"
        if not isinstance(oracle,dict) or set(oracle)!={group,"notes"} or not isinstance(oracle[group],list) or not isinstance(oracle["notes"],list):
            raise ValueError("invalid oracle")
        expected_kinds={"footnote","endnote"} if key in ("office-web","publication-mixed") else {key.split("-")[1]}
        if {n["kind"] for n in oracle["notes"]}!=expected_kinds:
            raise ValueError("invalid note classes")
    return data

def corpus():
    with CORPUS.open("rb") as stream:
        raw=stream.read(common.MAX_BYTES+1)
    return raw,parse_corpus(raw)

def fixtures():
    # Fixed local fixture providers; never import a module named by input JSON.
    # Their native XML is hand-authored, not produced by the adapter.
    sys.path.insert(0,str(ROOT/"tests"))
    try:
        import exchange_native_office_paragraph_note_roundtrip_test as office
        import exchange_native_web_paragraph_note_roundtrip_test as web
        import exchange_native_publication_paragraph_note_roundtrip_test as publication
        import exchange_native_publication_mixed_note_roundtrip_test as mixed
    finally:
        sys.path.pop(0)
    return {
        ("docx","mixed"):office.archive(office.WORD_STYLED),
        ("odt","mixed"):office.archive(office.ODT_STYLED),
        ("jats","mixed"):web.JATS,("html","mixed"):web.HTML,
        **{(fmt,kind):publication.f.archive(publication.FIXTURES[kind,fmt])
           for fmt in ("epub","idml") for kind in ("footnote","endnote")},
        **{(fmt,"mixed"):mixed.f.archive(mixed.FIXTURES[fmt]) for fmt in ("epub","idml")},
    }

def runners():
    return dict(office=common.load("run-exchange-office-paragraph-note-roundtrip"),
                web=common.load("run-exchange-web-paragraph-note-roundtrip"),
                publication=common.load("run-exchange-publication-paragraph-note-roundtrip"),
                mixed=common.load("run-exchange-publication-mixed-note-roundtrip"))

def runner_key(case):
    sf,kind=case["sourceFormat"],case["kind"]
    if sf in ("docx","odt"):
        return "office"
    if sf in ("jats","html"):
        return "web"
    return "mixed" if kind=="mixed" else "publication"

def expected_checks(case):
    key=runner_key(case)
    if key in ("office","web"):
        return {k:"pass" for k in OFFICE_CHECKS}
    checks={k:"pass" for k in PUB_CHECKS}
    if key=="mixed":
        checks["mixed-note-call-order"]="pass"
    checks.update({k:"indeterminate" for k in PUB_UNKNOWN})
    return checks

def run_case(case,source,expected,runner):
    sf,tf=case["sourceFormat"],case["targetFormat"]
    key=runner_key(case)
    args=(case["kind"],) if key=="publication" else ()
    if not isinstance(source,bytes) or len(source)>common.MAX_BYTES:
        raise ValueError("invalid fixture bytes")
    report,files=runner.run(source,sf,tf,*args)
    expected_names={"intermediate.json","target."+common.EXT[tf],"returned."+common.EXT[sf]}
    if set(files)!=expected_names or any(not isinstance(v,bytes) or len(v)>common.MAX_BYTES for v in files.values()):
        raise ValueError("invalid artifact inventory")
    target=files["target."+common.EXT[tf]]
    returned=files["returned."+common.EXT[sf]]
    oracle={label:runner.observe(data,fmt,*args)==expected for label,data,fmt in
            (("source",source,sf),("target",target,tf),("returned",returned,sf))}
    artifacts={label:common.digest(data) for label,data in
               (("source",source),("intermediate",files["intermediate.json"]),("target",target),("returned",returned))}
    scope_ok=(report["profile"]==runner.PROFILE and report["sourceFormat"]==sf and report["targetFormat"]==tf
              and report["coverage"]=="incomplete" and report["outcome"]=="indeterminate"
              and report["noteCount"]==len(expected["notes"]))
    if key=="publication":
        scope_ok=scope_ok and report.get("noteKind")==case["kind"]
    if key=="mixed":
        scope_ok=scope_ok and report.get("noteCounts")=={k:sum(n["kind"]==k for n in expected["notes"]) for k in ("footnote","endnote")}
    checks=expected_checks(case)
    pub=key in ("publication","mixed")
    legs_ok=all(len(report[k]["checks"])==len(checks)
                and {c["id"]:c["outcome"] for c in report[k]["checks"]}==checks
                and report[k]["outcome"]==("indeterminate" if pub else "pass")
                and (not pub or report[k]["fixtureOutcome"]=="pass") for k in common.LEGS)
    # Bind the actual intermediate to the declared note inventory as well.
    intermediate=json.loads(files["intermediate.json"])
    group="records" if pub else "paragraphs"
    expected_body=expected[group] if pub else [{k:v for k,v in row.items() if k!="kind"} for row in expected[group]]
    intermediate_ok=(intermediate=={group:expected_body,"notes":expected["notes"]})
    passed=(scope_ok and legs_ok and intermediate_ok and all(oracle.values())
            and report["artifacts"]==artifacts and report["fixtureOutcome"]=="pass")
    result=dict(id=case["id"],sourceFormat=sf,targetFormat=tf,kind=case["kind"],runnerProfile=runner.PROFILE,
                fixtureOutcome="pass" if passed else "fail",coverage="incomplete",outcome="indeterminate",
                oracle=oracle,intermediateMatchesOracle=intermediate_ok,artifacts=artifacts,
                legs={k:report[k] for k in common.LEGS},diagnostics=[] if passed else ["FIXTURE_EXPECTATION_MISMATCH"])
    return result,{"source."+common.EXT[sf]:source,**files,
                   "runner-report.json":json.dumps(report,ensure_ascii=True,indent=2).encode()}

def run_suite(output=None):
    raw,data=corpus()
    sources=fixtures()
    modules=runners()
    results=[]
    for case in data["cases"]:
        try:
            result,files=run_case(case,sources[case["sourceFormat"],case["kind"]],data["oracles"][case["oracle"]],modules[runner_key(case)])
        except Exception:
            # One failed route must not hide the rest; omit arbitrary exception
            # messages, paths and source text from the aggregate report.
            result=dict(id=case["id"],sourceFormat=case["sourceFormat"],targetFormat=case["targetFormat"],kind=case["kind"],
                        fixtureOutcome="error",coverage="incomplete",outcome="indeterminate",diagnostics=["FIXTURE_EXECUTION_ERROR"])
            files={}
        results.append(result)
        if output is not None:
            dest=output/case["id"]
            dest.mkdir()
            for name,value in files.items():
                with (dest/name).open("xb") as stream:
                    stream.write(value)
            with (dest/"case-report.json").open("x",encoding="utf-8") as stream:
                json.dump(result,stream,ensure_ascii=True,indent=2)
    counts={k:sum(r["fixtureOutcome"]==k for r in results) for k in ("pass","fail","error")}
    return dict(profile=PROFILE,corpusDigest=common.digest(raw),outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if counts["pass"]==len(ROUTES) else "fail",counts=counts,cases=results,
                diagnostics=["SYNTHETIC_REFERENCE_FIXTURES_ONLY","PAIRWISE_ROUTES_NOT_ALL_FORMAT_PAIRS",
                             "NATIVE_STANDARD_VALIDATION_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED","NO_CONVERTER_CONFORMANCE_CLAIM"])

def main():
    if len(sys.argv)>2:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        output=Path(sys.argv[1]) if len(sys.argv)==2 else None
        if output is not None:
            output.mkdir()
        report=run_suite(output)
        if output is not None:
            with (output/"suite-report.json").open("x",encoding="utf-8") as stream:
                json.dump(report,stream,ensure_ascii=True,indent=2)
        print(json.dumps(report,ensure_ascii=True))
        return 0 if report["fixtureOutcome"]=="pass" else 1
    except (OSError,ValueError,TypeError,KeyError):
        print(json.dumps({"code":"SUITE_INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
