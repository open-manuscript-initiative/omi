import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_web_contributor_bibliography_roundtrip_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("grouped",ROOT/"scripts/run-exchange-web-grouped-citation-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Independently authored native group representations; the oracle is explicit.
JATS=previous.JATS.replace(b'<xref ref-type="bibr" rid="r2">[2]</xref><xref ref-type="bibr" rid="r1">[1]</xref>',
                           b'<xref ref-type="bibr" rid="r2 r1 r3">[2,1,3]</xref><xref ref-type="bibr" rid="r1 r2">[1,2]</xref>')
HTML=previous.HTML.replace(b'<a role="doc-biblioref" href="#r2">[2]</a><a role="doc-biblioref" href="#r1">[1]</a>',
                           b'<a role="doc-biblioref" href="#r2" data-omi-citation-targets="r2 r1 r3">[2,1,3]</a><a role="doc-biblioref" href="#r1" data-omi-citation-targets="r1 r2">[1,2]</a>')
EXPECTED=dict(paragraphs=previous.EXPECTED["paragraphs"],bibliography=previous.EXPECTED["bibliography"],citations=[
    dict(owner="p1",offset=2,targets=["r2","r1","r3"],label="[2,1,3]"),
    dict(owner="p1",offset=2,targets=["r1","r2"],label="[1,2]"),
    dict(owner="p1",offset=9,targets=["r2"],label="(2020)"),
    dict(owner="p2",offset=0,targets=["r1"],label="[1]")])

class GroupedCitationTest(unittest.TestCase):
    def test_independent_native_routes(self):
        for sf,tf,source in (("jats","html",JATS),("html","jats",HTML)):
            with self.subTest(sf=sf):
                report,files=m.run(source,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["citationCount"],4)
                self.assertEqual(report["targetCount"],7)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["outcome"],"pass")
                    self.assertEqual(len(report[key]["checks"]),14)
                target,returned=files["target."+m.EXT[tf]],files["returned."+m.EXT[sf]]
                for data,fmt in ((source,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(data,fmt),EXPECTED)
                self.assertEqual(json.loads(files["intermediate.json"]),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.ref.digest(source),intermediate=m.ref.digest(files["intermediate.json"]),target=m.ref.digest(target),returned=m.ref.digest(returned)))
                self.assertIn("HTML_SECONDARY_TARGETS_METADATA_ONLY",report["diagnostics"])

    def test_secondary_target_order_and_boundary(self):
        changed=HTML.replace(b'r2 r1 r3',b'r2 r3 r1')
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(changed,"html"))["checks"]}
        self.assertEqual(checks["citation-target-order"],"pass")
        self.assertEqual(checks["citation-labels"],"pass")
        self.assertEqual(checks["citation-group-target-order"],"fail")
        self.assertEqual(checks["citation-group-boundaries"],"fail")
        changed=JATS.replace(b'r2 r1 r3',b'r2 r1').replace(b'r1 r2">[1,2]',b'r1 r2 r3">[1,2]')
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(changed,"jats"))["checks"]}
        self.assertEqual(checks["citation-group-boundaries"],"fail")

    def test_same_offset_and_repeat_preserved(self):
        a,b=EXPECTED["citations"][:2]
        self.assertEqual(a["offset"],b["offset"])
        self.assertIn("r2",a["targets"])
        self.assertIn("r2",b["targets"])
        model=copy.deepcopy(EXPECTED)
        model["citations"][:2]=[b,a]
        report,files=m.run(m.encode(model,"jats"),"jats","html")
        self.assertEqual(report["fixtureOutcome"],"pass")
        self.assertEqual(m.observe(files["target.html"],"html"),model)
        self.assertEqual(m.compare(EXPECTED,model)["outcome"],"fail")

    def test_reject_ambiguous_or_unresolved_groups(self):
        for value in (b"r2 r2",b"r2 missing",b"r2  r1",b" r2",b"r2 "):
            with self.subTest(value=value),self.assertRaises(m.body.ReviewError):
                m.run(JATS.replace(b"r2 r1 r3",value),"jats","html")
        for value in (b"r1 r2",b"r2",b"r2 missing",b"r2 r2"):
            with self.subTest(value=value),self.assertRaises(m.body.ReviewError):
                m.run(HTML.replace(b"r2 r1 r3",value),"html","jats")

    def test_limits_and_single_target_compatibility(self):
        for ids in ([],["r1"]*17,["r1","r1"],["missing"],[True]):
            model=copy.deepcopy(EXPECTED)
            model["citations"][0]["targets"]=ids
            with self.assertRaises(m.body.ReviewError):
                m.encode(model,"html")
        model=copy.deepcopy(EXPECTED)
        model["citations"]=[model["citations"][0]]*86
        with self.assertRaises(m.body.ReviewError):
            m.encode(model,"jats")
        single=m.decode(previous.JATS,"jats")
        self.assertTrue(all(len(c["targets"])==1 for c in single["citations"]))
        self.assertTrue(m.web.same(m.web.parse(m.encode(single,"jats"),"jats"),m.web.parse(previous.JATS,"jats")))

    def test_label_change_and_legacy_profile(self):
        changed=HTML.replace(b"[2,1,3]",b"[3,1,2]")
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(changed,"html"))["checks"]}
        self.assertEqual(checks["citation-group-target-order"],"pass")
        self.assertEqual(checks["citation-labels"],"fail")
        with self.assertRaises(m.base.body.ReviewError):
            m.base.run(JATS,"jats","html")

if __name__=="__main__":
    unittest.main()
