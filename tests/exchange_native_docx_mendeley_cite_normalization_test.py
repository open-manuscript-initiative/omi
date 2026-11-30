import base64
import copy
import importlib.util
import json
import unittest
from pathlib import Path
from xml.sax.saxutils import quoteattr
import exchange_native_docx_citation_manager_normalization_test as previous
from exchange_native_body_test import docx

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("mendeley_cite",ROOT/"scripts/run-exchange-docx-mendeley-cite-normalization.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

PAYLOAD=copy.deepcopy(previous.Z)
PAYLOAD["citationID"]="MENDELEY_CITATION_12345678"
PAYLOAD["isEdited"]=False
PAYLOAD["manualOverride"]={"isManuallyOverridden":False,"citeprocText":"[1,2]","manualOverrideText":""}
for item in PAYLOAD["citationItems"]:
    item.update(isTemporary=False,**{"suppress-author":False,"author-only":False,"composite":False})
PAYLOAD["citationItems"][0]["suffix"]=""
def tag(payload=PAYLOAD):
    return "MENDELEY_CITATION_v3_"+base64.b64encode(json.dumps(payload,ensure_ascii=False).encode()).decode()
def sdt(value,content):
    return "<w:sdt><w:sdtPr><w:tag w:val="+quoteattr(value)+"/></w:sdtPr><w:sdtContent>"+content+"</w:sdtContent></w:sdt>"
def fixture(payload=PAYLOAD,extra=(),value=None):
    p=previous.previous
    return docx(body=p.para(p.run("Á😀")+sdt(tag(payload) if value is None else value,p.run("[1")+p.run(",2]"))+p.run(" forrás.")),extra=extra)
def web(values):
    rows=[dict(citationTag=t) for t in values]
    return '<we:webextension xmlns:we="'+m.WE[1:-1]+'"><we:properties><we:property name="MENDELEY_CITATIONS" value='+quoteattr(json.dumps(rows))+'/></we:properties></we:webextension>'

class ModernMendeleyCiteTest(unittest.TestCase):
    def test_native_inline_to_bridge_with_inactive_flags(self):
        raw=fixture(extra=((m.EXT,web([tag()])),))
        report,files=m.run(raw,"hu")
        self.assertTrue(report["bridgeReady"],report["blockers"])
        model=json.loads(files["model.json"])
        self.assertEqual(model["paragraphs"],[dict(id="p1",language="hu",text="Á😀 forrás.")])
        self.assertEqual(model["citations"],[dict(owner="p1",offset=2,targets=["r1","r2"],label="[1,2]")])
        observed=json.loads(files["inventory.json"])
        self.assertEqual(observed["citations"][0]["payload"],PAYLOAD)
        self.assertEqual(observed["webextensionInventory"],[dict(citationTag=tag())])
        bridge={k:files[k] for k in m.normalization.bridge.NAMES}
        self.assertEqual(m.normalization.bridge.reconstruct(bridge),model)
        self.assertEqual(m.normalization.verifier.citation_options(files["citation-options.json"],bridge)[0],
                         [{"locator":"42r","label":"folio","prefix":"Vö. "},{"suffix":", ên"}])
        self.assertEqual(report["artifacts"],{k:m.inventory.digest(v) for k,v in files.items()})

    def test_manual_override_active_flags_and_full_dates_block(self):
        for kind in ("override","edited","author","date"):
            payload=copy.deepcopy(PAYLOAD)
            if kind=="override":
                payload["manualOverride"]["isManuallyOverridden"]=True
            elif kind=="edited":
                payload["isEdited"]=True
            elif kind=="author":
                payload["citationItems"][0]["suppress-author"]=True
            else:
                payload["citationItems"][0]["itemData"]["issued"]={"date-parts":[[2025,2,1]]}
            report,files=m.run(fixture(payload),"hu")
            self.assertFalse(report["bridgeReady"])
            self.assertEqual(set(files),{"inventory.json"})
            self.assertEqual(json.loads(files["inventory.json"])["citations"][0]["payload"],payload)

    def test_invalid_base64_json_and_duplicate_tags(self):
        for value in (m.PREFIX+"?",m.PREFIX+"e30===",m.PREFIX+base64.b64encode(b'{"citationItems":[{"id":1,"id":2}]}').decode(),
                      m.PREFIX+base64.b64encode(b'{"citationItems":[]}').decode()):
            with self.assertRaises(m.body.ReviewError):
                m.scan(fixture(value=value))
        p=previous.previous
        with self.assertRaises(m.body.ReviewError):
            m.scan(docx(body=p.para(sdt(tag(),p.run("[1,2]"))+sdt(tag(),p.run("[1,2]")))))

    def test_webextension_corroboration_and_unpadded_tag(self):
        report,files=m.run(fixture(value=tag().rstrip("="),extra=((m.EXT,web([tag()])),)),"hu")
        self.assertTrue(report["bridgeReady"],report["blockers"])
        different=copy.deepcopy(PAYLOAD);different["citationID"]="other"
        report,files=m.run(fixture(extra=((m.EXT,web([tag(different)])),)),"hu")
        self.assertFalse(report["bridgeReady"])
        self.assertIn("MENDELEY_WEBEXTENSION_TAG_MISMATCH",[b["code"] for b in report["blockers"]])
        self.assertEqual(set(files),{"inventory.json"})

    def test_block_control_bibliography_and_unknown_version(self):
        p=previous.previous
        body=p.para(p.run("Body")+sdt(tag(),p.run("[1,2]")))
        bibliography=sdt("MENDELEY_BIBLIOGRAPHY",p.para(p.run("Reference")))
        report,files=m.run(docx(body=body+bibliography),"hu")
        self.assertFalse(report["bridgeReady"])
        self.assertEqual(json.loads(files["inventory.json"])["bibliographies"][0]["cachedText"],"Reference")
        report,files=m.run(docx(body=sdt(tag(),p.para(p.run("[1,2]")))),"hu")
        self.assertFalse(report["bridgeReady"])
        self.assertEqual(json.loads(files["inventory.json"])["citations"][0]["fieldKind"],"block-content-control-v3")
        report,_=m.run(fixture(value="MENDELEY_CITATION_v4_test"),"hu")
        self.assertIn("UNSUPPORTED_MENDELEY_CITATION_VERSION",[b["code"] for b in report["blockers"]])

    def test_conflicting_records_and_separate_source_identity(self):
        p=previous.previous
        second=copy.deepcopy(PAYLOAD);second["citationID"]="second";second["citationItems"][0]["itemData"]["title"]="Changed"
        raw=docx(body=p.para(p.run("x")+sdt(tag(),p.run("[1,2]"))+sdt(tag(second),p.run("[1,2]"))))
        report,files=m.run(raw,"hu")
        self.assertFalse(report["bridgeReady"])
        self.assertIn("CONFLICTING_EMBEDDED_ITEM_DATA",[b["code"] for b in report["blockers"]])
        self.assertEqual(len(json.loads(files["inventory.json"])["citations"]),2)

if __name__=="__main__":
    unittest.main()
