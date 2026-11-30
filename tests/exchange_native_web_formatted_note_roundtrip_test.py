import importlib.util
import itertools
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from exchange_native_web_note_roundtrip_test import JATS,HTML
from exchange_native_office_formatted_note_roundtrip_test import EXPECTED

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("formatted_web",ROOT/"scripts/run-exchange-web-formatted-note-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Independently authored native examples, not converter-generated fixtures.
JATS_MULTI=JATS.replace(
    "<p>Lábjegyzet &amp; forrás</p>".encode(),
    "<p><bold><italic>Lábjegyzet</italic></bold> &amp; <underline>forrás</underline></p><p></p><p><bold><sup>2😀</sup></bold>x<sub>3</sub></p>".encode()
).replace("<p>Végjegyzet – példa</p>".encode(),"<p><bold><italic>Végjegyzet – példa</italic></bold></p>".encode())
HTML_MULTI=HTML.replace(
    "<p>Lábjegyzet &amp; forrás</p>".encode(),
    "<p><b><i>Lábjegyzet</i></b> &amp; <u>forrás</u></p><p></p><p><b><sup>2😀</sup></b>x<sub>3</sub></p>".encode()
).replace("<p>Végjegyzet – példa</p>".encode(),"<p><b><i>Végjegyzet – példa</i></b></p>".encode())

class WebFormattedNoteTest(unittest.TestCase):
    def test_both_real_routes(self):
        for sf,tf,source in (("jats","html",JATS_MULTI),("html","jats",HTML_MULTI)):
            with self.subTest(route=(sf,tf)):
                report,files=m.run(source,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["outcome"],"indeterminate")
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["outcome"],"pass")
                    self.assertEqual(len(report[key]["checks"]),8)
                target,returned=files["target."+m.EXT[tf]],files["returned."+m.EXT[sf]]
                for data,fmt in ((source,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(data,fmt),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.ref.digest(source),intermediate=m.ref.digest(files["intermediate.json"]),target=m.ref.digest(target),returned=m.ref.digest(returned)))
                self.assertEqual((report,files),m.run(source,sf,tf))

    def test_all_supported_combinations_in_both_directions(self):
        for combination in itertools.product((False,True),repeat=3):
            for vertical in (None,"superscript","subscript"):
                marks=[k for k,on in zip(m.office.MARKS[:3],combination) if on]+([vertical] if vertical else [])
                for sf,tf in (("jats","html"),("html","jats")):
                    with self.subTest(marks=marks,route=(sf,tf)):
                        model=m.decode(JATS_MULTI,"jats")
                        model["notes"][0]["paragraphs"]=[[dict(text="Á😀",marks=marks)]]
                        report,files=m.run(m.encode(model,sf),sf,tf)
                        self.assertEqual(report["fixtureOutcome"],"pass")
                        self.assertEqual(m.observe(files["target."+m.EXT[tf]],tf)["notes"][0]["paragraphs"],model["notes"][0]["paragraphs"])

    def test_shifted_mark_range_with_unchanged_text(self):
        changed=HTML_MULTI.replace("<b><i>Lábjegyzet</i></b>".encode(),"<b><i>Lábjegyze</i></b>t".encode())
        self.assertEqual(m.web.observe(HTML_MULTI,"html"),m.web.observe(changed,"html"))
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(changed,"html"))["checks"]}
        self.assertEqual(checks["note-text"],"pass")
        self.assertEqual(checks["note-paragraph-boundaries"],"pass")
        self.assertEqual(checks["note-inline-mark-ranges"],"fail")

    def test_empty_paragraph_loss(self):
        changed=JATS_MULTI.replace(b"<p></p>",b"")
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(changed,"jats"))["checks"]}
        self.assertEqual(checks["note-paragraph-boundaries"],"fail")

    def test_unsupported_markup_and_noncanonical_structure(self):
        for old,new in ((b"<b><i>",b'<b class="x"><i>'),
                        (b"<b><i>",b"<i><b>"),
                        (b"</i></b>",b"</b></i>"),
                        (b"<sub>3</sub>",b"<sub><sup>3</sup></sub>"),
                        (b"<u>for",b"<span>for")):
            with self.subTest(new=new),self.assertRaises(m.body.ReviewError):
                m.run(HTML_MULTI.replace(old,new),"html","jats")
        with self.assertRaises(m.body.ReviewError):
            m.run(JATS_MULTI.replace(b"<underline>",b'<underline specific-use="x">'),"jats","html")

    def test_conflicting_marks_and_legacy_profile(self):
        model=m.decode(JATS_MULTI,"jats")
        model["notes"][0]["paragraphs"][0][0]["marks"]=["superscript","subscript"]
        with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_NOTE_MARKS"):
            m.encode(model,"html")
        with self.assertRaises(m.multi.body.ReviewError):
            m.multi.run(JATS_MULTI,"jats","html")

    def test_cli_writes_bound_files_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.xml";source.write_bytes(JATS_MULTI)
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-web-formatted-note-roundtrip.py"),"jats","html",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.ref.digest((out/"target.html").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),JATS_MULTI)

if __name__=="__main__":
    unittest.main()
