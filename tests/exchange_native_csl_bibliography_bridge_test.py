import copy
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import exchange_native_web_grouped_citation_roundtrip_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("csl_bridge",ROOT/"scripts/run-exchange-csl-bibliography-bridge.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Independent CSL data expectations, not derived from the bridge.
ITEMS=[
    {"id":"r1","type":"chapter","language":"de","title":"Fejezet","container-title":"Tanulmányok",
     "issued":{"date-parts":[[2025]]},"publisher":"Példa","publisher-place":"Budapest","page-first":"007","page":"007-019",
     "ISBN":"978-1-4028-9462-6","author":[{"family":"Nagy","given":"Éva"},{"literal":"Levéltár"}],
     "editor":[{"family":"Kiss","given":"Anna"}],"translator":[{"family":"Müller","given":"Max"}]},
    {"id":"r2","type":"book","language":"hu","title":"Gyűjtemény","issued":{"date-parts":[[2024]]},"publisher":"Példa",
     "editor":[{"literal":"Kutatócsoport"},{"family":"Kovács","given":"Ádám"}]},
    {"id":"r3","type":"article-journal","language":"ar","title":"Article 😀","container-title":"Historica",
     "issued":{"date-parts":[[2023]]},"author":[{"literal":"Archive"}]}
]
TARGETS=[["r2","r1","r3"],["r1","r2"],["r2"],["r1"]]
CLUSTERS=[{"schema":"https://resource.citationstyles.org/schema/latest/input/json/csl-citation.json",
           "citationID":"citation-"+str(i),"citationItems":[{"id":x} for x in targets],"properties":{"noteIndex":0}}
          for i,targets in enumerate(TARGETS,1)]

class CSLBridgeTest(unittest.TestCase):
    def test_independent_native_inputs_and_csl_expectations(self):
        for fmt,source in (("jats",previous.JATS),("html",previous.HTML)):
            with self.subTest(fmt=fmt):
                report,files=m.run(source,fmt)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertTrue(report["exactContextAssistedReconstruction"])
                self.assertEqual(len(report["checks"]),14)
                self.assertEqual(json.loads(files["items.json"]),ITEMS)
                self.assertEqual(json.loads(files["citations.json"]),CLUSTERS)
                self.assertEqual(m.reconstruct(files),previous.EXPECTED)
                self.assertEqual(report["artifacts"],{"source":m.ref.digest(source),**{k:m.ref.digest(v) for k,v in files.items()}})
                self.assertIn("CSL_STYLE_PROCESSOR_NOT_RUN",report["diagnostics"])
                self.assertEqual((report,files),m.run(source,fmt))
        self.assertEqual(m.run(previous.JATS,"jats")[1],m.run(previous.HTML,"html")[1])

    def test_no_inferred_locators_or_label_replacement(self):
        files=m.prepare(previous.EXPECTED)
        context=json.loads(files["context.json"])
        self.assertEqual(context["anchors"],[
            {"citationID":"citation-1","owner":"p1","offset":2,"originalLabel":"[2,1,3]"},
            {"citationID":"citation-2","owner":"p1","offset":2,"originalLabel":"[1,2]"},
            {"citationID":"citation-3","owner":"p1","offset":9,"originalLabel":"(2020)"},
            {"citationID":"citation-4","owner":"p2","offset":0,"originalLabel":"[1]"}])
        self.assertTrue(all(set(c)=={"id"} for cl in CLUSTERS for c in cl["citationItems"]))
        self.assertEqual(context["records"][1]["originalType"],"collection")

    def test_exact_page_fields_and_year(self):
        model=copy.deepcopy(previous.EXPECTED)
        f=model["bibliography"][0]["fields"]
        f.update(year="0007",firstPage="A-01",lastPage="A-09",doi="10.0000/EXAMPLE")
        files=m.prepare(model)
        item=json.loads(files["items.json"])[0]
        self.assertEqual(item["issued"],{"date-parts":[[7]]})
        self.assertEqual(item["page"],"A-01-A-09")
        self.assertEqual(item["DOI"],"10.0000/EXAMPLE")
        self.assertEqual(m.reconstruct(files),model)
        del f["lastPage"]
        self.assertEqual(m.reconstruct(m.prepare(model)),model)

    def test_reject_unsupported_or_inconsistent_artifacts(self):
        for name,change in (
            ("items.json",lambda a:a[0].update(page="7-19")),
            ("items.json",lambda a:a[0].update(URL="https://example.org")),
            ("items.json",lambda a:a[0]["author"][0].update(suffix="Jr.")),
            ("items.json",lambda a:a[0].update(issued={"date-parts":[[2025,2]]})),
            ("items.json",lambda a:a[0].update(type="book")),
            ("citations.json",lambda a:a[0]["citationItems"][0].update(locator="7")),
            ("citations.json",lambda a:a[0]["citationItems"][0].update(id="missing")),
            ("citations.json",lambda a:a[0]["properties"].update(noteIndex=True)),
            ("citations.json",lambda a:a.reverse()),
            ("context.json",lambda a:a["anchors"][0].update(offset=True)),
            ("context.json",lambda a:a["records"][0]["pageParts"].update(firstPage="7")),
        ):
            files=m.prepare(previous.EXPECTED)
            value=json.loads(files[name]);change(value);files[name]=m.dump(value)
            with self.subTest(name=name),self.assertRaises(m.body.ReviewError):
                m.reconstruct(files)
        files=m.prepare(previous.EXPECTED);del files["context.json"]
        with self.assertRaises(m.body.ReviewError):
            m.reconstruct(files)

    def test_malformed_duplicate_and_bounded_json(self):
        for raw in (b'{',b'{"a":1,"a":2}',b'NaN',b'['*2000,b'x'*(m.body.MAX_BYTES+1)):
            files=m.prepare(previous.EXPECTED);files["context.json"]=raw
            with self.assertRaises(m.body.ReviewError):
                m.reconstruct(files)
        files=m.prepare(previous.EXPECTED);files["items.json"]=b'[null,null,null]'
        with self.assertRaises(m.body.ReviewError):
            m.reconstruct(files)

    def test_semantic_edit_is_not_original_proof(self):
        # A supported changed title is reconstructed as changed content;
        # artifact digests bind the original export, not arbitrary future edits.
        files=m.prepare(previous.EXPECTED)
        original=m.ref.digest(files["items.json"])
        value=json.loads(files["items.json"]);value[0]["title"]="Másik fejezet"
        files["items.json"]=m.dump(value)
        self.assertNotEqual(m.ref.digest(files["items.json"]),original)
        result=m.reconstruct(files)
        self.assertEqual(result["bibliography"][0]["fields"]["title"],"Másik fejezet")
        self.assertEqual(m.grouped.compare(previous.EXPECTED,result)["outcome"],"fail")

    def test_cli_writes_bound_files_exclusively(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.xml";source.write_bytes(previous.JATS)
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-csl-bibliography-bridge.py"),"jats",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            files={k:(out/k).read_bytes() for k in m.NAMES}
            self.assertEqual(m.reconstruct(files),previous.EXPECTED)
            self.assertEqual(result["artifacts"]["items.json"],m.ref.digest(files["items.json"]))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),previous.JATS)

if __name__=="__main__":
    unittest.main()
