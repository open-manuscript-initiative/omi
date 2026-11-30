import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("suite",ROOT/"scripts/run-exchange-roundtrip-suite.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class UnifiedRoundTripTest(unittest.TestCase):
    def test_six_routes_and_expected_observations(self):
        report=m.run_suite()
        self.assertEqual(report["fixtureOutcome"],"pass",report)
        self.assertEqual(report["counts"],{"pass":6,"fail":0,"error":0})
        self.assertEqual(report["outcome"],"indeterminate")
        self.assertEqual(report["coverage"],"incomplete")
        self.assertEqual(report["corpusDigest"],m.digest(m.CORPUS.read_bytes()))
        self.assertEqual([(r["sourceFormat"],r["targetFormat"]) for r in report["cases"]],list(m.ROUTES))
        for case in report["cases"]:
            self.assertTrue(all(case["oracle"].values()))
            self.assertEqual(case["outcome"],"indeterminate")
            self.assertEqual(case["coverage"],"incomplete")
            if case["sourceFormat"] in ("epub","idml"):
                self.assertEqual(case["legs"]["forward"]["outcome"],"indeterminate")
        self.assertEqual(report,m.run_suite())

    def test_oracle_mismatch_fails_even_when_runner_reports_pass(self):
        _,cases=m.corpus()
        case=json.loads(json.dumps(cases[0]))
        case["expected"][0]["text"]="wrong expected value"
        result,_=m.run_case(case,m.load("run-exchange-reference-roundtrip"))
        self.assertEqual(result["fixtureOutcome"],"fail")
        self.assertFalse(any(result["oracle"].values()))

    def test_inconsistent_runner_digest_and_scope_rejected(self):
        _,cases=m.corpus()
        runner=m.load("run-exchange-reference-roundtrip")
        original=runner.run
        def tampered(*args):
            report,files=original(*args)
            report["artifacts"]["target"]="sha256:"+"0"*64
            return report,files
        with patch.object(runner,"run",tampered):
            self.assertEqual(m.run_case(cases[0],runner)[0]["fixtureOutcome"],"fail")
        def false_complete(*args):
            report,files=original(*args)
            report["coverage"]="complete"
            return report,files
        with patch.object(runner,"run",false_complete):
            self.assertEqual(m.run_case(cases[0],runner)[0]["fixtureOutcome"],"fail")

    def test_route_error_does_not_hide_other_cases(self):
        original=m.run_case
        def one_error(case,runner):
            if case["id"]=="jats-html":
                raise ValueError("private message")
            return original(case,runner)
        with patch.object(m,"run_case",one_error):
            report=m.run_suite()
        self.assertEqual(report["fixtureOutcome"],"fail")
        self.assertEqual(report["counts"],{"pass":5,"fail":0,"error":1})
        self.assertNotIn("private message",json.dumps(report))
        self.assertEqual(report["cases"][0]["diagnostics"],["FIXTURE_EXECUTION_ERROR"])

    def test_unsafe_inventory_rejected(self):
        for entries in [[["../escape","x"]],[["a","x"],["a","y"]],[["/absolute","x"]]]:
            with self.assertRaises(ValueError):
                m.materialize({"members":entries})

    def test_cli_writes_all_artifacts_and_refuses_existing_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"run"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-roundtrip-suite.py"),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            report=json.loads(p.stdout)
            self.assertEqual(report,json.loads((out/"suite-report.json").read_text()))
            for case in report["cases"]:
                d=out/case["id"]
                self.assertEqual(json.loads((d/"case-report.json").read_text()),case)
                for k,filename in (("source","source."+m.EXT[case["sourceFormat"]]),
                                   ("target","target."+m.EXT[case["targetFormat"]]),
                                   ("returned","returned."+m.EXT[case["sourceFormat"]]),
                                   ("intermediate","intermediate.json")):
                    self.assertEqual(case["artifacts"][k],m.digest((d/filename).read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(report,json.loads((out/"suite-report.json").read_text()))

if __name__=="__main__":
    unittest.main()
