import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_odt_zotero_normalization_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("mendeley_odt",ROOT/"scripts/run-exchange-odt-mendeley-normalization.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

PAYLOAD=copy.deepcopy(previous.Z)
PAYLOAD["citationID"]="legacy-1"
PAYLOAD["mendeley"]={k:"[1,2]" for k in ("formattedCitation","plainTextFormattedCitation","previouslyFormattedCitation")}
BOOK="Mendeley_Bookmark_Abcdef1234"
def code(payload=PAYLOAD,prefix="ADDIN CSL_CITATION "):
    return prefix+json.dumps(payload,ensure_ascii=True,separators=(",",":"))
def ref(payload=PAYLOAD,rnd="aBcDe12345",prefix="ADDIN CSL_CITATION "):
    return previous.marks("reference-mark",code(payload,prefix)+" RND"+rnd,"[1,2]")
def properties(raw=None):
    raw=code() if raw is None else raw
    return [(BOOK+"_"+str(i//255+1),raw[i:i+255]) for i in range(0,len(raw),255)]
def bookmark():
    return previous.marks("bookmark",BOOK,"[1,2]")

class LegacyMendeleyODTTest(unittest.TestCase):
    def test_native_reference_and_bookmark_storage(self):
        for content,props in ((ref(),None),(bookmark(),properties()),
                              (ref(prefix="Mendeley Citation{123} CSL_CITATION "),None),
                              (previous.marks("reference-mark",code(prefix="CSL_CITATION "),"[1,2]"),None)):
            source=previous.odt(previous.p("Á😀"+content+" forrás."),props)
            report,files=m.run(source,"hu")
            self.assertTrue(report["bridgeReady"],report["blockers"])
            model=json.loads(files["model.json"])
            self.assertEqual(model["paragraphs"],[dict(id="p1",language="hu",text="Á😀 forrás.")])
            self.assertEqual(model["citations"],[dict(owner="p1",offset=2,targets=["r1","r2"],label="[1,2]")])
            obs=json.loads(files["inventory.json"])
            self.assertEqual(obs["citations"][0]["payload"],PAYLOAD)
            self.assertEqual(obs["citations"][0]["manager"],m.MANAGER)
            self.assertEqual(obs["itemCandidates"][0]["manager"],m.MANAGER)
            bridge={k:files[k] for k in m.normalization.bridge.NAMES}
            self.assertEqual(m.normalization.bridge.reconstruct(bridge),model)
            self.assertEqual(m.normalization.verifier.citation_options(files["citation-options.json"],bridge)[0],
                             [{"locator":"42r","label":"folio","prefix":"Vö. "},{"suffix":", ên"}])
            self.assertEqual(report["artifacts"],{k:m.inventory.digest(v) for k,v in files.items()})

    def test_repeated_group_and_original_occurrence_order(self):
        source=previous.odt(previous.p("Á<text:s text:c='2'/>"+ref()+bookmark()+"😀"),properties())
        report,files=m.run(source,"hu")
        self.assertTrue(report["bridgeReady"],report["blockers"])
        model=json.loads(files["model.json"])
        self.assertEqual(model["paragraphs"][0]["text"],"Á  😀")
        self.assertEqual([c["offset"] for c in model["citations"]],[3,3])
        self.assertEqual([c["targets"] for c in model["citations"]],[["r1","r2"],["r1","r2"]])
        self.assertEqual(len(model["bibliography"]),2)

    def test_opaque_or_edited_extension_blocks(self):
        for ext in ({"opaque":"retained"},{"formattedCitation":"[1,2]"},
                    {**PAYLOAD["mendeley"],"previouslyFormattedCitation":"manual"},
                    {**PAYLOAD["mendeley"],"manualOverride":True}):
            payload=copy.deepcopy(PAYLOAD);payload["mendeley"]=ext
            report,files=m.run(previous.odt(previous.p(ref(payload))),"hu")
            self.assertFalse(report["bridgeReady"])
            self.assertIn("OPAQUE_MANAGER_CITATION_EXTENSION",[b["code"] for b in report["blockers"]])
            self.assertEqual(json.loads(files["inventory.json"])["citations"][0]["payload"],payload)
            self.assertEqual(set(files),{"inventory.json"})

        report,files=m.run(previous.odt(previous.p(ref(prefix="Mendeley Edited Citation{123} CSL_CITATION "))),"hu")
        self.assertFalse(report["bridgeReady"])
        self.assertIn("MENDELEY_EDITED_CITATION_UNMAPPED",[b["code"] for b in report["blockers"]])
        self.assertEqual(json.loads(files["inventory.json"])["citations"][0]["payload"],PAYLOAD)

    def test_bad_ranges_chunks_and_json(self):
        broken=previous.marks("reference-mark","ADDIN CSL_CITATION {"+'\"citationItems\":[]}'+" RNDaBcDe12345","[1]")
        duplicate=previous.marks("reference-mark",'ADDIN CSL_CITATION {"citationItems":[{"id":1,"id":2}]} RNDaBcDe12345',"[1]")
        for source in (previous.odt(previous.p(ref(rnd="wrong"))),
                       previous.odt(previous.p(ref().replace("reference-mark-end","bookmark-end"))),
                       previous.odt(previous.p(bookmark())),
                       previous.odt(previous.p(bookmark()),properties()[1:]),
                       previous.odt(previous.p(bookmark()),properties()+properties()[:1]),
                       previous.odt(previous.p(broken)),previous.odt(previous.p(duplicate))):
            with self.assertRaises(m.body.ReviewError):
                m.scan(source)

    def test_zotero_not_misclassified_and_bibliography_unmapped(self):
        source=previous.odt(previous.p(ref()+previous.ref()))
        report,files=m.run(source,"hu")
        self.assertFalse(report["bridgeReady"])
        self.assertEqual(len(json.loads(files["inventory.json"])["citations"]),1)
        zotero=previous.m.run(previous.odt(previous.p("Body "+previous.ref())),"hu")[0]
        self.assertTrue(zotero["bridgeReady"],zotero["blockers"])
        empty,files=previous.m.run(previous.odt(previous.p(previous.ref())),"hu")
        self.assertFalse(empty["bridgeReady"])
        self.assertEqual(set(files),{"inventory.json"})
        self.assertIn("BRIDGE_PROFILE_VALIDATION_FAILED",[b["code"] for b in empty["blockers"]])
        source=previous.odt(previous.p(ref())+'<text:section text:name="Mendeley Bibliography CSL_BIBLIOGRAPHY"><text:p>Reference</text:p></text:section>')
        report,files=m.run(source,"hu")
        self.assertFalse(report["bridgeReady"])
        self.assertIn("UNSUPPORTED_BLOCK_NOT_SCANNED",[b["code"] for b in report["blockers"]])

    def test_note_and_orphan_inventory(self):
        note='<text:note text:id="n1" text:note-class="footnote"><text:note-citation>1</text:note-citation><text:note-body><text:p>'+ref()+'</text:p></text:note-body></text:note>'
        report,files=m.run(previous.odt(previous.p("Body"+note)),"hu")
        self.assertFalse(report["bridgeReady"])
        self.assertEqual(json.loads(files["inventory.json"])["citations"][0]["noteId"],"n1")
        report,files=m.run(previous.odt(previous.p(ref()),properties()),"hu")
        self.assertFalse(report["bridgeReady"])
        self.assertIn("ORPHAN_MENDELEY_BOOKMARK_PROPERTY",[b["code"] for b in report["blockers"]])

if __name__=="__main__":
    unittest.main()
