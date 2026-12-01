import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_web_hierarchical_tables_test as previous
from exchange_native_integrated_web_assets_test import ASSETS

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("visual_references",ROOT/"scripts/run-exchange-integrated-web-visual-references.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

MODEL=copy.deepcopy(previous.MODEL)
MODEL.update(profile=m.MODEL,visualCalls=[
    dict(slot=["table1","caption"],offset=3,kind="citation",targets=["r2","r1"],label="[A]"),
    dict(slot=["table1","cell",2,1,2,2],offset=0,kind="note",target="vf1",label="1"),
    dict(slot=["nested1","cell",1,1,1,1],offset=1,kind="citation",targets=["r3"],label="[B]"),
    dict(slot=["figure1","caption"],offset=3,kind="note",target="ve1",label="2")],
    visualNotes=[
        dict(id="vf1",kind="footnote",paragraphs=[[dict(text="Cell note",marks=["italic"])],[]]),
        dict(id="ve1",kind="endnote",paragraphs=[[dict(text="Caption note",marks=["bold"])]])])

JATS=previous.JATS.replace(b"<bold>Adatok</bold>",b'<bold>Ada</bold><xref ref-type="bibr" rid="r2 r1">[A]</xref><bold>tok</bold>').replace(
    b'<p><italic>B</italic></p><p></p>',b'<p><italic>B</italic></p><p><xref ref-type="fn" rid="vf1">1</xref></p>').replace(
    b"<p><bold>X</bold></p>",b'<p><bold>X</bold><xref ref-type="bibr" rid="r3">[B]</xref></p>').replace(
    "<italic>Kép</italic>".encode(),'<italic>Kép</italic><xref ref-type="fn" rid="ve1">2</xref>'.encode()).replace(
    b"</fn-group>",b'<fn id="vf1" specific-use="omi-footnote"><p><italic>Cell note</italic></p><p></p></fn><fn id="ve1" specific-use="omi-endnote"><p><bold>Caption note</bold></p></fn></fn-group>')
HTML=previous.HTML.replace(b"<b>Adatok</b>",b'<b>Ada</b><a role="doc-biblioref" href="#r2" data-omi-citation-targets="r2 r1">[A]</a><b>tok</b>').replace(
    b'<p><i>B</i></p><p></p>',b'<p><i>B</i></p><p><a role="doc-noteref" href="#vf1">1</a></p>').replace(
    b"<p><b>X</b></p>",b'<p><b>X</b><a role="doc-biblioref" href="#r3">[B]</a></p>').replace(
    "<i>Kép</i>".encode(),'<i>Kép</i><a role="doc-noteref" href="#ve1">2</a>'.encode()).replace(
    b"<section",b'<aside id="vf1" role="doc-footnote"><p><i>Cell note</i></p><p></p></aside><aside id="ve1" role="doc-endnote"><p><b>Caption note</b></p></aside><section',1)

class VisualReferenceTest(unittest.TestCase):
    def test_native_both_routes(self):
        for doc,sf,tf in ((JATS,"jats","html"),(HTML,"html","jats")):
            with self.subTest(sf=sf):
                self.assertEqual(m.decode(doc,sf),MODEL)
                self.assertEqual(m.observe(doc,sf),MODEL)
                report,files=m.run(m.pack(doc,sf,ASSETS),sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(len(report["forward"]["checks"]),19)
                self.assertEqual(json.loads(files["intermediate.json"])["document"],MODEL)
                for data,fmt in ((files["target.zip"],tf),(files["returned.zip"],sf)):
                    actual,model,payloads,_=m.unpack(data,fmt)
                    self.assertEqual(model,MODEL)
                    self.assertEqual(m.observe(actual,fmt),MODEL)
                    self.assertEqual(payloads,ASSETS)

    def test_projection_and_logical_order(self):
        for doc,fmt in ((JATS,"jats"),(HTML,"html")):
            projected,calls,defs=m.project(doc,fmt)
            self.assertEqual(calls,MODEL["visualCalls"])
            self.assertEqual(defs,MODEL["visualNotes"])
            self.assertEqual(m.hier.observe(projected,fmt),previous.MODEL)
        order=m.reading_order(MODEL)
        self.assertEqual([x["index"] for x in order if x["scope"]=="visual"],[1,2,3,4])
        first=next(i for i,x in enumerate(order) if x["scope"]=="visual")
        self.assertTrue(all(x["scope"]=="visual" for x in order[first:first+4]))

    def test_same_offset_unicode_and_inline_cell(self):
        x=copy.deepcopy(MODEL)
        x["visualCalls"].insert(1,dict(slot=["table1","caption"],offset=3,kind="citation",targets=["r1"],label="[C]"))
        x["visualCalls"].insert(2,dict(slot=["table1","cell",1,1,1],offset=1,kind="citation",targets=["r2"],label="[D]"))
        x["tables"][0]["groups"][0]["rows"][0][0]["text"]="É😀v"
        x["visualMarks"][1]["runs"][0]["text"]="É😀v"
        for fmt in m.base.FORMATS:
            self.assertEqual(m.observe(m.encode(x,fmt),fmt),x)

    def test_invalid_scope_offset_target_and_order(self):
        for edit in (lambda x:x["visualCalls"][0].update(offset=True),
                     lambda x:x["visualCalls"][0].update(offset=999),
                     lambda x:x["visualCalls"][0].update(targets=["missing"]),
                     lambda x:x["visualCalls"][0].update(targets=["r1","r1"]),
                     lambda x:x["visualCalls"][1].update(slot=["table1","cell",2,1,2,3]),
                     lambda x:x["visualCalls"].reverse()):
            x=copy.deepcopy(MODEL);edit(x)
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"jats")

    def test_invalid_notes_and_orphans(self):
        for edit in (lambda x:x["visualNotes"].pop(),
                     lambda x:x["visualNotes"][0].update(kind="endnote"),
                     lambda x:x["visualCalls"][3].update(target="vf1"),
                     lambda x:x["visualNotes"][0].update(id="f1"),
                     lambda x:x["visualNotes"][0]["paragraphs"][0][0].update(marks=["superscript","subscript"]),
                     lambda x:x["visualNotes"].reverse()):
            x=copy.deepcopy(MODEL);edit(x)
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"html")

    def test_unsupported_native_structure(self):
        for doc,fmt in ((JATS.replace(b'rid="vf1"',b'rid="f1"'),"jats"),
                        (HTML.replace(b'href="#ve1"',b'href="ve1"'),"html"),
                        (JATS.replace(b'<xref ref-type="bibr" rid="r3">[B]</xref>',b'<xref ref-type="bibr" rid="r3"><bold>[B]</bold></xref>'),"jats"),
                        (HTML.replace(b'<aside id="vf1"',b'<aside class="unexpected" id="vf1"'),"html")):
            with self.subTest(fmt=fmt),self.assertRaises(m.body.ReviewError):
                m.decode(doc,fmt)
        with self.assertRaises(m.hier.body.ReviewError):
            m.hier.decode(JATS,"jats")

if __name__=="__main__":
    unittest.main()
