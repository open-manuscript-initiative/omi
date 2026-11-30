import copy
import importlib.util
import json
import unittest
from pathlib import Path
from exchange_native_body_test import archive
import exchange_native_office_contributor_bibliography_roundtrip_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("office_groups",ROOT/"scripts/run-exchange-office-grouped-citation-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

WORD=previous.previous.WORD.replace(" CITATION R2 "," CITATION R2 \\m R1 ",1).replace(">[2]<",">[2,1]<",1)
MARK1='<text:bibliography-mark '+previous.previous.A1+'>[1]</text:bibliography-mark>'
ODF=previous.ODF.replace(">[2]</text:bibliography-mark>",">[2,1]</text:bibliography-mark>",1).replace(MARK1,MARK1.replace(">[1]<","><")+MARK1,1)
GROUPS='<g:groups xmlns:g="urn:omi:profile:office-citation-groups:0.1.0" profile="urn:omi:profile:reference-office-grouped-citation-roundtrip:0.1.0"><g:group ordinal="1" owner="p12345612" offset="2"><g:target id="R2"/><g:target id="R1"/></g:group><g:group ordinal="2" owner="p12345612" offset="2"><g:target id="R1"/></g:group><g:group ordinal="3" owner="p12345613" offset="0"><g:target id="R2"/></g:group></g:groups>'
MANIFEST=previous.MANIFEST.replace('</manifest:manifest>','<manifest:file-entry manifest:full-path="omi-bibliography-citation-groups.xml" manifest:media-type="text/xml"/></manifest:manifest>')
def docx(word=WORD):
    return previous.previous.docx(word=word,source=previous.SOURCE)
def odt(content=ODF,groups=GROUPS,manifest=MANIFEST):
    return archive([("mimetype",m.body.ODT_TYPE),("content.xml",content),("META-INF/manifest.xml",manifest),
                    (m.contributors.SIDE,previous.SIDE),(m.SIDE,groups)])
EXPECTED=copy.deepcopy(previous.EXPECTED)
EXPECTED["citations"]=[
    dict(owner="p12345612",offset=2,targets=["R2","R1"],label="[2,1]"),
    dict(owner="p12345612",offset=2,targets=["R1"],label="[1]"),
    dict(owner="p12345613",offset=0,targets=["R2"],label="(2025)")]

class OfficeGroupedCitationTest(unittest.TestCase):
    def test_independent_native_routes(self):
        for sf,tf,data in (("docx","odt",docx()),("odt","docx",odt())):
            with self.subTest(sf=sf):
                report,files=m.run(data,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["citationCount"],3)
                self.assertEqual(report["targetCount"],4)
                self.assertEqual(json.loads(files["intermediate.json"]),EXPECTED)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(len(report[key]["checks"]),16)
                    self.assertEqual(report[key]["outcome"],"pass")
                for raw,fmt in ((data,sf),(files["target."+tf],tf),(files["returned."+sf],sf)):
                    self.assertEqual(m.observe(raw,fmt),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.ref.digest(data),intermediate=m.ref.digest(files["intermediate.json"]),target=m.ref.digest(files["target."+tf]),returned=m.ref.digest(files["returned."+sf])))

    def test_group_boundary_and_repeated_occurrences(self):
        model=copy.deepcopy(EXPECTED)
        model["citations"]=[
            dict(owner="p12345612",offset=2,targets=["R2"],label="[2,1]"),
            dict(owner="p12345612",offset=2,targets=["R1"],label=m.SECONDARY),
            *model["citations"][1:]]
        self.assertEqual(m.expanded(model),m.expanded(EXPECTED))
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(m.encode(model,"odt"),"odt"))["checks"]}
        self.assertEqual(checks["citation-target-order"],"pass")
        self.assertEqual(checks["citation-group-boundaries"],"fail")
        self.assertEqual(checks["citation-group-target-order"],"fail")

    def test_multiple_targets_in_order(self):
        model=copy.deepcopy(EXPECTED)
        model["bibliography"].reverse()
        model["citations"][0]["targets"].reverse()
        model["citations"][0]["label"]="[1,2]"
        report,files=m.run(m.encode(model,"docx"),"docx","odt")
        self.assertEqual(report["fixtureOutcome"],"pass")
        self.assertEqual(m.observe(files["target.odt"],"odt"),model)

    def test_invalid_word_switches_and_targets(self):
        for value in (" CITATION R2 \\m R2 "," CITATION R2 \\m Missing "," CITATION R2 \\p 7 "," CITATION R2  \\m R1 "," CITATION R2 \\m "):
            with self.subTest(value=value),self.assertRaises(m.body.ReviewError):
                m.run(docx(WORD.replace(" CITATION R2 \\m R1 ",value)),"docx","odt")

    def test_context_mismatch_or_missing(self):
        for data in (
            previous.odt(ODF),
            odt(manifest=previous.MANIFEST),
            odt(groups=GROUPS.replace('offset="2"','offset="3"',1)),
            odt(groups=GROUPS.replace('<g:target id="R1"/>','<g:target id="R2"/>',1)),
            odt(groups=GROUPS.replace('ordinal="2"','ordinal="4"')),
            odt(content=ODF.replace("></text:bibliography-mark>",">unexpected</text:bibliography-mark>",1)),
            odt(content=ODF.replace(MARK1.replace(">[1]<","><"),"",1)),
        ):
            with self.assertRaises(m.body.ReviewError):
                m.run(data,"odt","docx")

    def test_resource_limits_and_legacy_profile(self):
        for ids in ([],["R2"]*17,["R2","R2"],["R2","Missing"],[True]):
            model=copy.deepcopy(EXPECTED);model["citations"][0]["targets"]=ids
            with self.assertRaises(m.body.ReviewError):
                m.encode(model,"docx")
        model=copy.deepcopy(EXPECTED)
        model["citations"]=[model["citations"][0]]*129
        with self.assertRaises(m.body.ReviewError):
            m.encode(model,"odt")
        with self.assertRaises(m.body.ReviewError):
            m.contributors.run(docx(),"docx","odt")
        single=m.decode(previous.previous.docx(source=previous.SOURCE),"docx")
        self.assertTrue(all(len(c["targets"])==1 for c in single["citations"]))

if __name__=="__main__":
    unittest.main()
