import copy
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("note_suite",ROOT/"scripts/run-exchange-note-roundtrip-suite.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class NoteRoundtripSuiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw,cls.data=m.corpus()
        cls.sources=m.fixtures()
        cls.modules=m.runners()

    def case(self,index=0):
        case=self.data["cases"][index]
        return case,self.sources[case["sourceFormat"],case["kind"]],self.data["oracles"][case["oracle"]],self.modules[m.runner_key(case)]

    def test_all_ten_native_routes(self):
        report=m.run_suite()
        self.assertEqual(report["fixtureOutcome"],"pass")
        self.assertEqual(report["outcome"],"indeterminate")
        self.assertEqual(report["coverage"],"incomplete")
        self.assertEqual(report["counts"],{"pass":10,"fail":0,"error":0})
        self.assertEqual(report["corpusDigest"],m.common.digest(self.raw))
        self.assertEqual([r["id"] for r in report["cases"]],[c["id"] for c in self.data["cases"]])
        for r in report["cases"]:
            self.assertEqual(r["oracle"],dict(source=True,target=True,returned=True))
            self.assertTrue(r["intermediateMatchesOracle"])
            self.assertEqual(set(r["artifacts"]),{"source","intermediate","target","returned"})
            self.assertEqual(r["coverage"],"incomplete")

    def test_independent_oracle_detects_shared_observer_omission(self):
        case,source,expected,runner=self.case()
        altered=copy.deepcopy(expected)
        altered["notes"][0]["paragraphs"][0]["style"]["before"]+=1
        report,_=m.run_case(case,source,altered,runner)
        self.assertEqual(report["fixtureOutcome"],"fail")
        self.assertFalse(any(report["oracle"].values()))
        self.assertFalse(report["intermediateMatchesOracle"])
        self.assertTrue(all(leg["outcome"]=="pass" for leg in report["legs"].values()))

    def test_reject_false_scope_and_missing_check(self):
        case,source,expected,runner=self.case()
        original=runner.run
        def wrong_scope(*args):
            report,files=original(*args)
            report["coverage"]="complete"
            report["outcome"]="pass"
            return report,files
        def missing(*args):
            report,files=original(*args)
            report["forward"]["checks"].pop()
            return report,files
        for fake in (wrong_scope,missing):
            with patch.object(runner,"run",side_effect=fake):
                result,_=m.run_case(case,source,expected,runner)
                self.assertEqual(result["fixtureOutcome"],"fail")

    def test_reject_unbound_intermediate_and_wrong_digest(self):
        case,source,expected,runner=self.case()
        original=runner.run
        def fake(*args):
            report,files=original(*args)
            value=json.loads(files["intermediate.json"])
            value["notes"][0]["offset"]+=1
            files["intermediate.json"]=json.dumps(value).encode()
            # Even a rewritten digest cannot make a false intermediate pass.
            report["artifacts"]["intermediate"]=m.common.digest(files["intermediate.json"])
            return report,files
        def wrong_digest(*args):
            report,files=original(*args)
            report["artifacts"]["target"]="sha256:"+"0"*64
            return report,files
        for altered in (fake,wrong_digest):
            with patch.object(runner,"run",side_effect=altered):
                result,_=m.run_case(case,source,expected,runner)
                self.assertEqual(result["fixtureOutcome"],"fail")

    def test_manifest_inventory_rejected(self):
        for mutate in (lambda d:d["cases"].pop(),
                       lambda d:d["cases"].append(d["cases"][0]),
                       lambda d:d["cases"][0].update(id="../escape"),
                       lambda d:d["cases"][0].update(oracle="publication-mixed"),
                       lambda d:d["oracles"].pop("publication-endnote")):
            data=copy.deepcopy(self.data)
            mutate(data)
            with self.assertRaises(ValueError):
                m.parse_corpus(json.dumps(data).encode())

    def test_route_error_does_not_hide_other_routes(self):
        original=m.run_case
        def isolated(case,*args):
            if case["id"]==self.data["cases"][0]["id"]:
                raise RuntimeError("private source content")
            return original(case,*args)
        with patch.object(m,"run_case",side_effect=isolated):
            report=m.run_suite()
        self.assertEqual(report["counts"],{"pass":9,"fail":0,"error":1})
        self.assertEqual(report["fixtureOutcome"],"fail")
        self.assertNotIn("private source content",json.dumps(report))
        self.assertEqual(report["cases"][0]["diagnostics"],["FIXTURE_EXECUTION_ERROR"])

    def test_cli_writes_bound_artifacts_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-note-roundtrip-suite.py"),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"suite-report.json").read_text()))
            for case in result["cases"]:
                dest=out/case["id"]
                self.assertEqual(case,json.loads((dest/"case-report.json").read_text()))
                sf,tf=case["sourceFormat"],case["targetFormat"]
                for key,name in (("source","source."+m.common.EXT[sf]),("intermediate","intermediate.json"),("target","target."+m.common.EXT[tf]),("returned","returned."+m.common.EXT[sf])):
                    self.assertEqual(case["artifacts"][key],m.common.digest((dest/name).read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)

if __name__=="__main__":
    unittest.main()
