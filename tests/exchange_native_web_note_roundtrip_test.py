import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from exchange_native_office_note_roundtrip_test import EXPECTED

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("web_notes",ROOT/"scripts/run-exchange-web-note-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

JATS=('<article xml:lang="en" dtd-version="1.4"><front><article-meta><title-group><article-title>OMI exchange fixture</article-title></title-group></article-meta></front>'
      '<body><p id="p12345612" xml:lang="hu">Árvíz<xref ref-type="fn" rid="f1">1</xref> &amp; 😀<xref ref-type="fn" rid="e1">1</xref> próba</p>'
      '<p id="p12345613" xml:lang="hu">Második</p></body><back><fn-group>'
      '<fn id="f1" specific-use="omi-footnote"><p>Lábjegyzet &amp; forrás</p></fn>'
      '<fn id="e1" specific-use="omi-endnote"><p>Végjegyzet – példa</p></fn></fn-group></back></article>').encode()
HTML=('<!doctype html><html lang="en"><head><title>OMI exchange fixture</title></head>'
      '<body><p id="p12345612" lang="hu">Árvíz<a role="doc-noteref" href="#f1">1</a> &amp; 😀<a role="doc-noteref" href="#e1">1</a> próba</p>'
      '<p id="p12345613" lang="hu">Második</p>'
      '<aside id="f1" role="doc-footnote"><p>Lábjegyzet &amp; forrás</p></aside>'
      '<aside id="e1" role="doc-endnote"><p>Végjegyzet – példa</p></aside></body></html>').encode()

class WebNoteRoundTripTest(unittest.TestCase):
    def test_both_real_routes_with_expected_observations(self):
        for sf,tf,source in (("jats","html",JATS),("html","jats",HTML)):
            with self.subTest(route=(sf,tf)):
                report,files=m.run(source,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["noteCount"],2)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["outcome"],"pass")
                    self.assertEqual(len(report[key]["checks"]),6)
                target,returned=files["target."+m.EXT[tf]],files["returned."+m.EXT[sf]]
                for data,fmt in ((source,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(data,fmt),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.ref.digest(source),intermediate=m.ref.digest(files["intermediate.json"]),target=m.ref.digest(target),returned=m.ref.digest(returned)))
                self.assertEqual((report,files),m.run(source,sf,tf))

    def test_note_anchor_shift_detected(self):
        anchor=b'<a role="doc-noteref" href="#f1">1</a>'
        modified=HTML.replace("Árvíz".encode()+anchor,"Árví".encode()+anchor+b"z")
        report=m.office_notes.compare(EXPECTED,m.observe(modified,"html"))
        checks={c["id"]:c["outcome"] for c in report["checks"]}
        self.assertEqual(checks["paragraph-text"],"pass")
        self.assertEqual(checks["note-anchor-order"],"fail")

    def test_note_text_mutation_detected(self):
        modified=JATS.replace("Lábjegyzet".encode(),b"Changed")
        report=m.office_notes.compare(EXPECTED,m.observe(modified,"jats"))
        self.assertEqual(next(c for c in report["checks"] if c["id"]=="note-text")["outcome"],"fail")

    def test_class_requires_explicit_profile_marker(self):
        for source,sf,tf,old,new in (
            (JATS,"jats","html",b' specific-use="omi-footnote"',b''),
            (JATS,"jats","html",b'omi-footnote',b'omi-endnote'),
            (HTML,"html","jats",b'doc-footnote',b'doc-endnote')):
            with self.subTest(sf=sf,new=new),self.assertRaisesRegex(m.body.ReviewError,"NOTE_CLASS_UNAVAILABLE"):
                m.run(source.replace(old,new),sf,tf)

    def test_unresolved_duplicate_or_orphan_notes(self):
        call=b'<xref ref-type="fn" rid="f1">1</xref>'
        for data,code in (
            (JATS.replace(b'rid="f1"',b'rid="f2"'),"UNRESOLVED_NOTE"),
            (JATS.replace(call,call*2),"DUPLICATE_NOTE_REFERENCE"),
            (JATS.replace(call,b""),"UNSUPPORTED_NOTE_FIXTURE"),
            (JATS.replace(b'</fn-group>',b'<fn id="f1" specific-use="omi-footnote"><p>Duplicate</p></fn></fn-group>'),"DUPLICATE_NOTE_ID")):
            with self.subTest(code=code),self.assertRaisesRegex(m.body.ReviewError,code):
                m.run(data,"jats","html")

    def test_unsupported_markup_and_labels_not_flattened(self):
        for data,sf,tf in (
            (HTML.replace(b'role="doc-noteref" href="#f1">1',b'role="doc-noteref" href="#f1">*'),"html","jats"),
            (JATS.replace(b'<p>L',b'<p><bold>L').replace(b'forr\xc3\xa1s</p>',b'forr\xc3\xa1s</bold></p>'),"jats","html"),
            (HTML.replace(b'<aside id="f1"',b'<aside class="extra" id="f1"'),"html","jats"),
            (JATS.replace(b'<fn-group>',b'<fn-group><!-- ignored -->'),"jats","html")):
            with self.subTest(sf=sf),self.assertRaises(m.body.ReviewError):
                m.run(data,sf,tf)

    def test_same_position_and_boundary_anchors(self):
        model=m.decode(JATS,"jats")
        for note in model["notes"]:
            note["offset"]=len(model["paragraphs"][0]["text"])
        for sf,tf in (("jats","html"),("html","jats")):
            report,files=m.run(m.encode(model,sf),sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual([n["offset"] for n in m.observe(files["target."+m.EXT[tf]],tf)["notes"]],[len(model["paragraphs"][0]["text"])]*2)

    def test_cli_writes_bound_files_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.xml";source.write_bytes(JATS)
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-web-note-roundtrip.py"),"jats","html",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.ref.digest((out/"target.html").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),JATS)

if __name__=="__main__":
    unittest.main()
