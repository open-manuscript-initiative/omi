import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from exchange_native_web_note_roundtrip_test import JATS,HTML
from exchange_native_office_multiparagraph_note_roundtrip_test import EXPECTED,FOOT,END

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("multi_web",ROOT/"scripts/run-exchange-web-multiparagraph-note-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Independently authored additional native paragraphs.
def p(text):
    return ("<p>"+text+"</p>").encode()
def fixture(data):
    return data.replace(p("Lábjegyzet &amp; forrás"),p("Lábjegyzet &amp; forrás")+p("")+p(FOOT[2])).replace(p(END[0]),p(END[0])+p(END[1]))
JATS_MULTI=fixture(JATS)
HTML_MULTI=fixture(HTML)

class WebMultiparagraphNoteTest(unittest.TestCase):
    def test_both_real_routes(self):
        for sf,tf,source in (("jats","html",JATS_MULTI),("html","jats",HTML_MULTI)):
            with self.subTest(route=(sf,tf)):
                report,files=m.run(source,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["noteCount"],2)
                self.assertEqual(report["noteParagraphCount"],5)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["outcome"],"pass")
                    self.assertEqual(len(report[key]["checks"]),7)
                target,returned=files["target."+m.EXT[tf]],files["returned."+m.EXT[sf]]
                for data,fmt in ((source,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(data,fmt),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.ref.digest(source),intermediate=m.ref.digest(files["intermediate.json"]),target=m.ref.digest(target),returned=m.ref.digest(returned)))
                self.assertEqual((report,files),m.run(source,sf,tf))

    def test_html_empty_paragraph_loss_with_unchanged_lexical_projection(self):
        changed=HTML_MULTI.replace(p(""),b"")
        self.assertEqual(m.web.observe(HTML_MULTI,"html"),m.web.observe(changed,"html"))
        result=m.compare(EXPECTED,m.observe(changed,"html"))
        checks={c["id"]:c["outcome"] for c in result["checks"]}
        self.assertEqual(checks["note-paragraph-boundaries"],"fail")
        self.assertEqual(checks["note-anchor-order"],"pass")

    def test_reordered_and_joined_paragraphs(self):
        changed=JATS_MULTI.replace(p("")+p(FOOT[2]),p(FOOT[2])+p(""))
        self.assertEqual(m.compare(EXPECTED,m.observe(changed,"jats"))["outcome"],"fail")
        changed=HTML_MULTI.replace(p(END[0])+p(END[1]),p(END[0]+END[1]))
        self.assertEqual(m.web.observe(HTML_MULTI,"html"),m.web.observe(changed,"html"))
        self.assertEqual(m.compare(EXPECTED,m.observe(changed,"html"))["outcome"],"fail")

    def test_reject_unsupported_markup_and_class(self):
        for data,sf,tf in (
            (JATS_MULTI.replace(p(FOOT[2]),p("<bold>"+FOOT[2]+"</bold>")),"jats","html"),
            (HTML_MULTI.replace(p(FOOT[2]),p("<em>"+FOOT[2]+"</em>")),"html","jats"),
            (HTML_MULTI.replace(p(""),b"<p class=\"x\"></p>"),"html","jats"),
            (JATS_MULTI.replace(p(""),b"<list/>"),"jats","html"),
            (JATS_MULTI.replace(b'specific-use="omi-footnote"',b'specific-use="unknown"'),"jats","html")):
            with self.subTest(sf=sf),self.assertRaises(m.body.ReviewError):
                m.run(data,sf,tf)

    def test_limits_and_old_profile(self):
        model=m.decode(JATS_MULTI,"jats")
        model["notes"][0]["paragraphs"]=["x"]*17
        with self.assertRaisesRegex(m.body.ReviewError,"NOTE_PARAGRAPH_LIMIT"):
            m.encode(model,"html")
        model=m.decode(JATS_MULTI,"jats")
        model["notes"][0]["paragraphs"]=["a\nb"]
        with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_NOTE_PARAGRAPH_TEXT"):
            m.encode(model,"html")
        with self.assertRaises(m.web.body.ReviewError):
            m.web.run(JATS_MULTI,"jats","html")

    def test_orphan_and_duplicate_note_rejected(self):
        anchor=b'<a role="doc-noteref" href="#f1">1</a>'
        for data in (HTML_MULTI.replace(anchor,b""),HTML_MULTI.replace(anchor,anchor*2)):
            with self.assertRaises(m.body.ReviewError):
                m.run(data,"html","jats")

    def test_cli_writes_bound_files_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.xml";source.write_bytes(JATS_MULTI)
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-web-multiparagraph-note-roundtrip.py"),"jats","html",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.ref.digest((out/"target.html").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),JATS_MULTI)

if __name__=="__main__":
    unittest.main()
