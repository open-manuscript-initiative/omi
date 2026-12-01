import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"scripts/run-exchange-integrated-document.py"
spec=importlib.util.spec_from_file_location("integrated",SCRIPT)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

P1="p10000001"
P2="p10000002"
MODEL=dict(profile=m.PROFILE,paragraphs=[
    dict(id=P1,language="hu",text="Á😀 forrás"),
    dict(id=P2,language="de",text="Weitere Quellen")],
    notes=[
        dict(kind="footnote",id="1",owner=P1,offset=2,paragraphs=[
            [dict(text="Forrás",marks=["bold","italic"]),dict(text=" & adat",marks=[])],
            [],[dict(text="2",marks=["superscript"])]]),
        dict(kind="endnote",id="1",owner=P2,offset=0,paragraphs=[[dict(text="Endnote",marks=[]) ]])],
    bibliography=[
        dict(id="r1",language="hu",type="book",contributors=[dict(role="author",kind="person",family="Nagy",given="Éva")],
             fields=dict(title="Forrás",publisher="Példa",year="2025")),
        dict(id="r2",language="de",type="collection",contributors=[dict(role="editor",kind="organization",literal="Archiv")],
             fields=dict(title="Quellen",publisher="Beispiel",year="2024")),
        dict(id="r3",language="en",type="book",contributors=[dict(role="author",kind="person",family="Smith",given="John")],
             fields=dict(title="Uncited",publisher="Example",year="2023"))],
    citations=[
        dict(owner=P1,offset=2,targets=["r2","r1"],label="[2,1]"),
        dict(owner=P1,offset=2,targets=["r1"],label="[1]"),
        dict(owner=P2,offset=0,targets=["r2"],label="[2]")],
    callOrder=[dict(kind="citation",index=1),dict(kind="note",index=1),
               dict(kind="citation",index=2),dict(kind="note",index=2),dict(kind="citation",index=3)])

class IntegratedDocumentTest(unittest.TestCase):
    def test_exact_components_and_native_probes(self):
        raw=m.dump(MODEL)
        report,files=m.run(raw)
        self.assertEqual(report["fixtureOutcome"],"pass")
        self.assertEqual(report["outcome"],"indeterminate")
        self.assertEqual(report["coverage"],"incomplete")
        self.assertTrue(report["exactContextAssistedReconstruction"])
        self.assertEqual(report["counts"],dict(paragraphs=2,notes=2,bibliography=3,citations=3,orderedCalls=5))
        self.assertEqual(m.reconstruct({k:files[k] for k in m.NAMES}),MODEL)
        self.assertEqual(json.loads(files["model.json"]),MODEL)
        self.assertEqual(len(report["componentProbes"]),4)
        self.assertTrue(all(p["decodedEqual"] and p["observedEqual"] for p in report["componentProbes"]))
        self.assertEqual(report["artifacts"],{k:m.ref.digest(v) for k,v in files.items()})

    def test_equal_offset_cross_kind_order_is_not_inferred(self):
        alternative=copy.deepcopy(MODEL)
        alternative["callOrder"][0:2]=reversed(alternative["callOrder"][0:2])
        first=m.prepare(MODEL)
        second=m.prepare(alternative)
        self.assertEqual(first["notes.json"],second["notes.json"])
        self.assertEqual(first["bibliography.json"],second["bibliography.json"])
        self.assertNotEqual(first["component-context.json"],second["component-context.json"])
        self.assertEqual(m.reconstruct(second),alternative)

    def test_occurrence_inventory_and_anchor_order(self):
        for mutation in (
            lambda x:x["callOrder"].pop(),
            lambda x:x["callOrder"][0].update(index=True),
            lambda x:x["callOrder"][0].update(index=2),
            lambda x:x["callOrder"][0].update(kind="unknown"),
            lambda x:x["callOrder"].insert(0,x["callOrder"].pop(3)),
            lambda x:x["callOrder"][1].update(kind="citation",index=2)):
            model=copy.deepcopy(MODEL);mutation(model)
            with self.assertRaises(m.body.ReviewError):
                m.prepare(model)

    def test_global_identity_and_component_validation(self):
        for mutation in (
            lambda x:x["bibliography"][2].update(id="f1"),
            lambda x:x["notes"][0].update(owner="missing"),
            lambda x:x["notes"][0].update(offset=999),
            lambda x:x["citations"][0].update(targets=["missing"]),
            lambda x:x["notes"][0]["paragraphs"][0][0].update(marks=["superscript","subscript"]),
            lambda x:x["citations"][0].update(targets=["r1","r1"])):
            model=copy.deepcopy(MODEL);mutation(model)
            with self.assertRaises(m.body.ReviewError):
                m.prepare(model)

    def test_digest_body_and_context_mutation(self):
        files=m.prepare(MODEL)
        changed=dict(files)
        nm=json.loads(changed["notes.json"])
        nm["paragraphs"][0]["text"]="Different"
        changed["notes.json"]=m.dump(nm)
        with self.assertRaisesRegex(m.body.ReviewError,"COMPONENT_DIGEST_MISMATCH"):
            m.reconstruct(changed)
        ctx=json.loads(changed["component-context.json"])
        ctx["notesDigest"]=m.ref.digest(changed["notes.json"])
        changed["component-context.json"]=m.dump(ctx)
        with self.assertRaisesRegex(m.body.ReviewError,"COMPONENT_BODY_MISMATCH"):
            m.reconstruct(changed)
        changed=dict(files);ctx=json.loads(changed["component-context.json"])
        ctx["callOrder"][0:2]=reversed(ctx["callOrder"][0:2])
        changed["component-context.json"]=m.dump(ctx)
        with self.assertRaisesRegex(m.body.ReviewError,"INTEGRATED_MODEL_DIGEST_MISMATCH"):
            m.reconstruct(changed)
        changed=dict(files);changed["extra.json"]=b"{}"
        with self.assertRaisesRegex(m.body.ReviewError,"INVALID_COMPONENT_INVENTORY"):
            m.reconstruct(changed)

    def test_cli_and_duplicate_json(self):
        with self.assertRaises(m.body.ReviewError):
            m.run(b'{"profile":1,"profile":2}')
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"source.json";out=Path(tmp)/"out"
            raw=m.dump(MODEL);src.write_bytes(raw)
            args=[sys.executable,str(SCRIPT),str(src),str(out)]
            p=subprocess.run(args,capture_output=True,check=False)
            self.assertEqual(p.returncode,0,p.stdout+p.stderr)
            self.assertEqual(src.read_bytes(),raw)
            self.assertEqual(json.loads((out/"model.json").read_bytes()),MODEL)
            self.assertNotEqual(subprocess.run(args,capture_output=True,check=False).returncode,0)

if __name__=="__main__":
    unittest.main()
