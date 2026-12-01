import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_web_roundtrip_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("note_citations",ROOT/"scripts/run-exchange-integrated-web-note-citations.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

MODEL=copy.deepcopy(previous.MODEL)
MODEL.update(profile=m.MODEL,noteCitations=[
    dict(noteId="f1",paragraph=1,offset=3,targets=["r2","r1"],label="[A]"),
    dict(noteId="f1",paragraph=1,offset=3,targets=["r3"],label="[B]"),
    dict(noteId="f1",paragraph=2,offset=0,targets=["r1"],label="[C]"),
    dict(noteId="e1",paragraph=1,offset=7,targets=["r2"],label="[D]")])

# Native examples authored independently on the earlier fixture envelopes.
JATS=previous.JATS.replace(
    '<bold><italic>Forrás</italic></bold> &amp; adat'.encode(),
    '<bold><italic>For</italic></bold><xref ref-type="bibr" rid="r2 r1">[A]</xref><xref ref-type="bibr" rid="r3">[B]</xref><bold><italic>rás</italic></bold> &amp; adat'.encode()).replace(
    b'<p></p><p><sup>2',b'<p><xref ref-type="bibr" rid="r1">[C]</xref></p><p><sup>2').replace(
    b'<p>Endnote</p>',b'<p>Endnote<xref ref-type="bibr" rid="r2">[D]</xref></p>')
HTML=previous.HTML.replace(
    '<b><i>Forrás</i></b> &amp; adat'.encode(),
    '<b><i>For</i></b><a role="doc-biblioref" href="#r2" data-omi-citation-targets="r2 r1">[A]</a><a role="doc-biblioref" href="#r3">[B]</a><b><i>rás</i></b> &amp; adat'.encode()).replace(
    b'<p></p><p><sup>2',b'<p><a role="doc-biblioref" href="#r1">[C]</a></p><p><sup>2').replace(
    b'<p>Endnote</p>',b'<p>Endnote<a role="doc-biblioref" href="#r2">[D]</a></p>')

class NoteCitationTest(unittest.TestCase):
    def test_independent_both_native_routes(self):
        for source,sf,tf in ((JATS,"jats","html"),(HTML,"html","jats")):
            with self.subTest(sf=sf):
                self.assertEqual(m.decode(source,sf),MODEL)
                self.assertEqual(m.observe(source,sf),MODEL)
                report,files=m.run(source,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["noteCitationCount"],4)
                self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
                self.assertEqual(m.observe(files["target."+m.base.EXT[tf]],tf),MODEL)
                self.assertEqual(m.observe(files["returned."+m.base.EXT[sf]],sf),MODEL)
                self.assertEqual(report["artifacts"]["source"],m.ref.digest(source))
                self.assertEqual(report["logicalCitationOrder"],[
                    dict(scope=k,index=i) for k,i in (("body",1),("note",1),("note",2),("note",3),
                                                     ("body",2),("note",4),("body",3))])
                self.assertTrue(all(len(report[k]["checks"])==7 for k in ("forward","backward","roundTrip")))

    def test_projection_preserves_original_marks_and_empty_paragraph(self):
        for data,fmt,expected in ((JATS,"jats",previous.JATS),(HTML,"html",previous.HTML)):
            projected,calls=m.project(data,fmt)
            self.assertEqual(calls,MODEL["noteCitations"])
            self.assertTrue(m.base.web.same(m.base.parse(projected,fmt),m.base.parse(expected,fmt)))
            self.assertEqual(m.base.observe(projected,fmt),previous.MODEL)

    def test_equal_offset_group_order_and_note_only_targets(self):
        changed=copy.deepcopy(MODEL)
        changed["noteCitations"][:2]=reversed(changed["noteCitations"][:2])
        for fmt in m.base.FORMATS:
            a=m.observe(m.encode(changed,fmt),fmt)
            self.assertEqual(a,changed)
            self.assertEqual(m.primary(a),previous.MODEL)
            self.assertEqual(m.compare(MODEL,a)["outcome"],"fail")
        # A reference may be used only in a note; body citations are optional.
        changed=copy.deepcopy(MODEL)
        changed["citations"]=[]
        changed["callOrder"]=[dict(kind="note",index=1),dict(kind="note",index=2)]
        self.assertEqual(m.decode(m.encode(changed,"jats"),"jats"),changed)

    def test_unicode_codepoint_and_end_boundary(self):
        changed=copy.deepcopy(MODEL)
        changed["notes"][0]["paragraphs"][0]=[dict(text="Á😀Z",marks=["bold"])]
        changed["noteCitations"][0]["offset"]=2
        changed["noteCitations"][1]["offset"]=3
        for fmt in m.base.FORMATS:
            self.assertEqual(m.observe(m.encode(changed,fmt),fmt),changed)

    def test_invalid_owner_offsets_targets_and_order(self):
        for update in (dict(noteId="missing"),dict(paragraph=True),dict(paragraph=99),
                       dict(offset=True),dict(offset=99),dict(targets=["missing"]),
                       dict(targets=["r1","r1"]),dict(label="")):
            changed=copy.deepcopy(MODEL)
            changed["noteCitations"][0].update(update)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"jats")
        changed=copy.deepcopy(MODEL)
        changed["noteCitations"].reverse()
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"jats")

    def test_unsupported_native_markup_and_group_primary(self):
        for source,fmt in (
            (JATS.replace(b'rid="r2 r1">[A]',b'rid="unknown">[A]'),"jats"),
            (JATS.replace(b'>[A]</xref>',b'><bold>[A]</bold></xref>'),"jats"),
            (JATS.replace(b'<xref ref-type="bibr" rid="r3">[B]</xref>',b'<xref ref-type="fn" rid="f1">[B]</xref>'),"jats"),
            (HTML.replace(b'data-omi-citation-targets="r2 r1">[A]',b'data-omi-citation-targets="r1 r2">[A]'),"html"),
            (HTML.replace(b'>[B]</a>',b'>[B]</a><span>unsupported</span>'),"html")):
            with self.subTest(fmt=fmt),self.assertRaises(m.body.ReviewError):
                m.decode(source,fmt)

if __name__=="__main__":
    unittest.main()
