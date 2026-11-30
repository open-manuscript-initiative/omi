import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import exchange_native_docx_citation_managers_test as previous

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"scripts/run-exchange-docx-citation-manager-normalization.py"
spec=importlib.util.spec_from_file_location("normalization",SCRIPT)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

Z=copy.deepcopy(previous.ZOTERO)
Z["citationItems"][0]["itemData"].update(language="hu",publisher="Példa",issued={"date-parts":[[2025]]},page="007-019")
Z["citationItems"][1]["itemData"].update(language="de",author=[{"literal":"Archive"}],
    issued={"date-parts":[[2024]]},**{"container-title":"Historica"})
M=copy.deepcopy(previous.MENDELEY)
M.pop("mendeley")
M["citationItems"][0]["itemData"].update(language="en",author=[{"family":"Smith","given":"Anna"}],publisher="Example",issued={"date-parts":[[2023]]})
def fixture(z=Z,legacy=M,repeat=False):
    p=previous
    content=p.run("Á😀")+p.complex_field(p.code(z),"[1,2]")
    if legacy is not None:
        content+=p.simple_field(p.code(legacy,"mendeley"),"[3]")
    if repeat:
        content+=p.complex_field(p.code(z),"[1,2]")
    return p.docx(body=p.para(content+p.run(" forrás.")))

class CitationManagerNormalizationTest(unittest.TestCase):
    def test_native_source_to_verified_bridge(self):
        raw=fixture(repeat=True)
        report,files=m.run(raw,"hu")
        self.assertTrue(report["bridgeReady"],report["blockers"])
        model=json.loads(files["model.json"])
        self.assertEqual(model["paragraphs"],[dict(id="p1",language="hu",text="Á😀 forrás.")])
        self.assertEqual([c["targets"] for c in model["citations"]],[["r1","r2"],["r3"],["r1","r2"]])
        self.assertEqual([c["offset"] for c in model["citations"]],[2,2,2])
        self.assertEqual(model["bibliography"][0]["fields"]["firstPage"],"007")
        self.assertEqual(model["bibliography"][0]["fields"]["lastPage"],"019")
        self.assertEqual(model["bibliography"][1]["contributors"],[dict(role="author",kind="organization",literal="Archive")])
        self.assertEqual(model["bibliography"][2]["fields"]["title"],"Other manager")
        self.assertEqual([c["recordId"] for c in report["itemCandidates"]],["r1","r2","r3","r1","r2"])
        bridge={k:files[k] for k in m.bridge.NAMES}
        self.assertEqual(m.bridge.reconstruct(bridge),model)
        options=m.verifier.citation_options(files["citation-options.json"],bridge)
        self.assertEqual(options[0],[{"locator":"42r","label":"folio","prefix":"Vö. "},{"suffix":", ên"}])
        self.assertEqual(json.loads(files["inventory.json"]),m.inventory.scan(raw))
        self.assertEqual(report["artifacts"],{k:m.inventory.digest(v) for k,v in files.items()})

    def test_explicit_language_fallback_only(self):
        z=copy.deepcopy(Z)
        z["citationItems"][0]["itemData"].pop("language")
        report,files=m.run(fixture(z,legacy=None),"hu")
        self.assertFalse(report["bridgeReady"])
        self.assertEqual(set(files),{"inventory.json"})
        self.assertIn("EXPLICIT_LANGUAGE_REQUIRED",[b["code"] for b in report["blockers"]])
        report,files=m.run(fixture(z,legacy=None),"hu","en")
        self.assertTrue(report["bridgeReady"],report["blockers"])
        self.assertEqual(json.loads(files["model.json"])["bibliography"][0]["language"],"en")
        self.assertEqual(json.loads(files["model.json"])["bibliography"][1]["language"],"de")

    def test_missing_conflicting_and_unsupported_fields_block_export(self):
        p=previous
        other=copy.deepcopy(Z)
        other["citationItems"][0]["itemData"]["title"]="Changed"
        other["citationItems"][1].pop("itemData")
        raw=p.docx(body=p.para(p.complex_field(p.code(Z),"[1]")+p.complex_field(p.code(other),"[2]")))
        report,files=m.run(raw,"hu")
        self.assertFalse(report["bridgeReady"])
        self.assertEqual(set(files),{"inventory.json"})
        self.assertEqual(len(report["normalizedRecords"]),3)
        codes={b["code"] for b in report["blockers"]}
        self.assertTrue({"MISSING_EMBEDDED_ITEM_DATA","CONFLICTING_EMBEDDED_ITEM_DATA"}<=codes)
        for key,value in (("URL","https://example.org"),("issued",{"date-parts":[[2025,2]]}),
                          ("page","1–9"),("author",[{"family":"Nagy","given":"Éva","suffix":"Jr."}])):
            z=copy.deepcopy(Z);z["citationItems"][0]["itemData"][key]=value
            r,f=m.run(fixture(z,legacy=None),"hu")
            self.assertFalse(r["bridgeReady"])
            self.assertEqual(set(f),{"inventory.json"})
            self.assertEqual(json.loads(f["inventory.json"])["citations"][0]["payload"],z)

    def test_options_and_unsupported_word_locations(self):
        for key,value in (("suppress-author",True),("label","unknown"),("prefix","<b>bad</b>")):
            z=copy.deepcopy(Z);z["citationItems"][0][key]=value
            report,files=m.run(fixture(z,legacy=None),"hu")
            self.assertFalse(report["bridgeReady"])
            self.assertEqual(set(files),{"inventory.json"})
        z=copy.deepcopy(Z);z["properties"]["noteIndex"]=2
        report,_=m.run(fixture(z,legacy=None),"hu")
        self.assertIn("NOTE_INDEX_NOT_BODY_ZERO",[b["code"] for b in report["blockers"]])
        raw=previous.docx(body=previous.para(previous.simple_field(" PAGE ","7")+previous.complex_field(previous.code(Z),"[1]")))
        report,_=m.run(raw,"hu")
        self.assertIn("OTHER_WORD_FIELDS_NOT_INTERPRETED",[b["code"] for b in report["blockers"]])

    def test_typed_ids_uri_scope_and_duplicate_group(self):
        z=copy.deepcopy(Z)
        same=copy.deepcopy(z["citationItems"][0]);same["id"]="7"
        z["citationItems"].append(same)
        r,f=m.run(fixture(z,legacy=None),"hu")
        self.assertTrue(r["bridgeReady"],r["blockers"])
        self.assertEqual(json.loads(f["model.json"])["citations"][0]["targets"],["r1","r2","r3"])
        same["id"]=7
        same["uris"]=["https://example.org/other-library"]
        r,f=m.run(fixture(z,legacy=None),"hu")
        self.assertTrue(r["bridgeReady"],r["blockers"])
        self.assertEqual(len(r["normalizedRecords"]),3)
        same["uris"]=z["citationItems"][0]["uris"]
        r,f=m.run(fixture(z,legacy=None),"hu")
        self.assertFalse(r["bridgeReady"])
        self.assertIn("DUPLICATE_GROUP_TARGET",[b["code"] for b in r["blockers"]])

    def test_cli_writes_evidence_without_overwriting(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"source.docx";out=Path(tmp)/"out"
            raw=fixture();src.write_bytes(raw)
            args=[sys.executable,str(SCRIPT),str(src),str(out),"hu"]
            p=subprocess.run(args,capture_output=True,check=False)
            self.assertEqual(p.returncode,0,p.stdout)
            self.assertTrue(json.loads((out/"report.json").read_bytes())["bridgeReady"])
            self.assertEqual(src.read_bytes(),raw)
            self.assertNotEqual(subprocess.run(args,capture_output=True,check=False).returncode,0)
            src.write_bytes(previous.sample());blocked=Path(tmp)/"blocked"
            p=subprocess.run([sys.executable,str(SCRIPT),str(src),str(blocked),"hu"],capture_output=True,check=False)
            self.assertEqual(p.returncode,1)
            self.assertEqual({p.name for p in blocked.iterdir()},{"report.json","inventory.json"})

if __name__=="__main__":
    unittest.main()
