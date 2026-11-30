"""Run the pinned synthetic corpus across the six restricted reference routes."""
import hashlib
import importlib.util
import io
import json
import sys
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CORPUS=ROOT/"static/examples/omi-exchange/0.1.0/reference-roundtrip-corpus.json"
PROFILE="urn:omi:profile:reference-roundtrip-suite:0.1.0"
ROUTES=(("jats","html"),("html","jats"),("docx","odt"),("odt","docx"),("epub","idml"),("idml","epub"))
MAX_BYTES=4*1024*1024
EXT={"jats":"xml","html":"html","docx":"docx","odt":"odt","epub":"epub","idml":"idml"}
LEGS=("forward","backward","roundTrip")

def load(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/"scripts"/(name+".py"))
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def digest(data):
    return "sha256:"+hashlib.sha256(data).hexdigest()

def materialize(source):
    if set(source)=={"text"}:
        data=source["text"].encode()
    elif set(source)=={"members"}:
        entries=source["members"]
        if not 1<=len(entries)<=128 or len({p for p,v in entries})!=len(entries):
            raise ValueError("invalid fixture inventory")
        stream=io.BytesIO()
        with zipfile.ZipFile(stream,"w",compression=zipfile.ZIP_STORED) as archive:
            for path,text in entries:
                if not path or "\\" in path or ":" in path or any(p in ("",".","..") for p in path.split("/")):
                    raise ValueError("unsafe fixture member")
                archive.writestr(zipfile.ZipInfo(path,(2020,1,1,0,0,0)),text.encode())
        data=stream.getvalue()
    else:
        raise ValueError("invalid fixture source")
    if len(data)>MAX_BYTES:
        raise ValueError("fixture too large")
    return data

def corpus():
    with CORPUS.open("rb") as stream:
        raw=stream.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:
        raise ValueError("corpus too large")
    data=json.loads(raw)
    if data["profile"]!="urn:omi:profile:reference-roundtrip-corpus:0.1.0":
        raise ValueError("invalid corpus profile")
    cases=data["cases"]
    if [(c["sourceFormat"],c["targetFormat"]) for c in cases]!=list(ROUTES):
        raise ValueError("invalid route inventory")
    for case in cases:
        if case["id"]!=case["sourceFormat"]+"-"+case["targetFormat"]:
            raise ValueError("invalid case identity")
    return raw,cases

def run_case(case,runner):
    sf,tf=case["sourceFormat"],case["targetFormat"]
    source=materialize(case["source"])
    report,files=runner.run(source,sf,tf)
    target=files["target."+EXT[tf]]
    returned=files["returned."+EXT[sf]]
    expected=case["expected"]
    # Independent expected observations are in the corpus, not derived from
    # converter output. Verify the source too, so shared observer omissions
    # do not silently count as a successful fixture.
    oracle={key:runner.observe(data,fmt)==expected for key,data,fmt in
            (("source",source,sf),("target",target,tf),("returned",returned,sf))}
    artifacts={key:digest(data) for key,data in
               (("source",source),("intermediate",files["intermediate.json"]),("target",target),("returned",returned))}
    scope_ok=(report["sourceFormat"]==sf and report["targetFormat"]==tf
              and report["coverage"]=="incomplete" and report["outcome"]=="indeterminate")
    pub=sf in ("epub","idml")
    expected_checks={"identity-order":"pass","text":"pass","language":"indeterminate" if pub else "pass",
                     "layout" if pub else "kind":"indeterminate" if pub else "pass"}
    leg_ok=all(len(report[k]["checks"])==len(expected_checks)
               and {c["id"]:c["outcome"] for c in report[k]["checks"]}==expected_checks
               and report[k]["outcome"]==("indeterminate" if pub else "pass")
               and (not pub or report[k]["fixtureOutcome"]=="pass") for k in LEGS)
    passed=scope_ok and leg_ok and all(oracle.values()) and report["artifacts"]==artifacts and report["fixtureOutcome"]=="pass"
    result=dict(id=case["id"],sourceFormat=sf,targetFormat=tf,
                fixtureOutcome="pass" if passed else "fail",coverage="incomplete",
                outcome="indeterminate",oracle=oracle,artifacts=artifacts,
                legs={k:report[k] for k in LEGS},
                diagnostics=[] if passed else ["FIXTURE_EXPECTATION_MISMATCH"])
    return result,{"source."+EXT[sf]:source,**files,
                   "runner-report.json":json.dumps(report,ensure_ascii=True,indent=2).encode()}

def run_suite(output=None):
    raw,cases=corpus()
    modules=[load("run-exchange-reference-roundtrip"),load("run-exchange-office-roundtrip"),
             load("run-exchange-publication-roundtrip")]
    results=[]
    for i,case in enumerate(cases):
        runner=modules[i//2]
        try:
            result,files=run_case(case,runner)
        except Exception:
            # One failed route must not hide the rest. Do not echo arbitrary
            # exception strings or manuscript content into the report.
            result=dict(id=case["id"],sourceFormat=case["sourceFormat"],targetFormat=case["targetFormat"],
                        fixtureOutcome="error",coverage="incomplete",outcome="indeterminate",
                        diagnostics=["FIXTURE_EXECUTION_ERROR"])
            files={}
        results.append(result)
        if output is not None:
            dest=output/case["id"]
            dest.mkdir()
            for name,data in files.items():
                with (dest/name).open("xb") as stream:
                    stream.write(data)
            with (dest/"case-report.json").open("x",encoding="utf-8") as stream:
                json.dump(result,stream,ensure_ascii=True,indent=2)
    counts={k:sum(r["fixtureOutcome"]==k for r in results) for k in ("pass","fail","error")}
    return dict(profile=PROFILE,corpusDigest=digest(raw),outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if counts["pass"]==len(ROUTES) else "fail",counts=counts,
                cases=results,diagnostics=["SYNTHETIC_REFERENCE_FIXTURES_ONLY","NATIVE_STANDARD_VALIDATION_NOT_RUN",
                                           "STUDIO_ADAPTER_NOT_TESTED","NO_CONVERTER_CONFORMANCE_CLAIM"])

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
