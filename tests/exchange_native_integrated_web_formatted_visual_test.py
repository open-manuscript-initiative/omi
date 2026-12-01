import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_web_visual_blocks_test as previous
from exchange_native_integrated_web_assets_test import ASSETS

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("formatted_visual",ROOT/"scripts/run-exchange-integrated-web-formatted-visual.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def run(text,*marks):
    return dict(text=text,marks=list(marks))

MODEL=copy.deepcopy(previous.MODEL)
MODEL.update(profile=m.MODEL,visualMarks=[
    dict(slot=["table1","caption"],runs=[run("Adatok","bold")]),
    dict(slot=["table1","cell",1,1,1],runs=[run("Év","bold","italic")]),
    dict(slot=["table1","cell",2,1,1],runs=[run("A","superscript")]),
    dict(slot=["table1","cell",2,2,1],runs=[run("C","subscript")]),
    dict(slot=["figure1","caption"],runs=[run("Kép","italic"),run(" & "),run("forrás","underline")])])

JATS=previous.JATS.replace(b"<caption><p>Adatok</p>",b"<caption><p><bold>Adatok</bold></p>").replace(
    '<th colspan="2">Év</th>'.encode(),'<th colspan="2"><bold><italic>Év</italic></bold></th>'.encode()).replace(
    b'<td rowspan="2">A</td>',b'<td rowspan="2"><sup>A</sup></td>').replace(
    b"<td>C</td>",b"<td><sub>C</sub></td>").replace(
    "Kép &amp; forrás".encode(),"<italic>Kép</italic> &amp; <underline>forrás</underline>".encode())
HTML=previous.HTML.replace(b"<caption>Adatok</caption>",b"<caption><b>Adatok</b></caption>").replace(
    '<th colspan="2">Év</th>'.encode(),'<th colspan="2"><b><i>Év</i></b></th>'.encode()).replace(
    b'<td rowspan="2">A</td>',b'<td rowspan="2"><sup>A</sup></td>').replace(
    b"<td>C</td>",b"<td><sub>C</sub></td>").replace(
    "Kép &amp; forrás".encode(),"<i>Kép</i> &amp; <u>forrás</u>".encode())

class FormattedVisualTest(unittest.TestCase):
    def test_independent_native_routes_and_exact_assets(self):
        for doc,sf,tf in ((JATS,"jats","html"),(HTML,"html","jats")):
            with self.subTest(sf=sf):
                self.assertEqual(m.decode(doc,sf),MODEL)
                self.assertEqual(m.observe(doc,sf),MODEL)
                bundle=m.pack(doc,sf,ASSETS)
                report,files=m.run(bundle,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(len(report["forward"]["checks"]),14)
                self.assertEqual(json.loads(files["intermediate.json"])["document"],MODEL)
                for data,fmt in ((files["target.zip"],tf),(files["returned.zip"],sf)):
                    actual,model,payloads,_=m.unpack(data,fmt)
                    self.assertEqual(model,MODEL)
                    self.assertEqual(m.observe(actual,fmt),MODEL)
                    self.assertEqual(payloads,ASSETS)

    def test_plain_projection_and_independent_mark_evidence(self):
        for data,fmt in ((JATS,"jats"),(HTML,"html")):
            projected,rows=m.project(data,fmt)
            self.assertEqual(rows,MODEL["visualMarks"])
            self.assertEqual(m.visual.observe(projected,fmt),previous.MODEL)
        self.assertEqual(m.independent_marks(JATS,"jats"),MODEL["visualMarks"])

    def test_mark_only_change_and_unicode(self):
        changed=copy.deepcopy(MODEL)
        changed["visualMarks"][0]["runs"][0]["marks"]=["underline"]
        self.assertEqual(m.primary(changed),previous.MODEL)
        self.assertEqual(m.compare(MODEL,changed)["checks"][-1]["outcome"],"fail")
        changed["tables"][0]["caption"]="Á😀Z"
        changed["visualMarks"][0]["runs"]=[run("Á😀","bold"),run("Z")]
        for fmt in m.base.FORMATS:
            self.assertEqual(m.observe(m.encode(changed,fmt),fmt),changed)

    def test_bad_slot_and_run_inventory(self):
        for edit in (lambda x:x["visualMarks"][1].update(slot=["table1","cell",True,1,1]),
                     lambda x:x["visualMarks"][1].update(slot=["table1","cell",9,1,1]),
                     lambda x:x["visualMarks"].reverse(),
                     lambda x:x["visualMarks"].append(copy.deepcopy(x["visualMarks"][0])),
                     lambda x:x["visualMarks"][0]["runs"][0].update(text="wrong"),
                     lambda x:x["visualMarks"][0]["runs"][0].update(marks=[]),
                     lambda x:x["visualMarks"][0]["runs"][0].update(marks=["superscript","subscript"]),
                     lambda x:x["visualMarks"][0].update(runs=[run("Ada","bold"),run("tok","bold")])):
            changed=copy.deepcopy(MODEL);edit(changed)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"jats")

    def test_unsupported_markup_and_attributes(self):
        for doc,fmt in ((JATS.replace(b"<bold>Adatok",b'<bold style="unknown">Adatok'),"jats"),
                        (JATS.replace(b"<sup>A</sup>",b"<p>A</p>"),"jats"),
                        (HTML.replace(b"<sub>C</sub>",b'<span class="unknown">C</span>'),"html"),
                        (HTML.replace(b"<i>K",b"<a>K").replace(b"</i> &amp;",b"</a> &amp;"),"html"),
                        (HTML.replace(b"<b>Adatok</b>",b"<b>A</b><b>datok</b>"),"html")):
            with self.subTest(fmt=fmt),self.assertRaises(m.body.ReviewError):
                m.decode(doc,fmt)

    def test_old_profile_unchanged_and_tampered_asset(self):
        # The default codec still rejects rich markup; no silent relaxation.
        with self.assertRaises(m.assets.body.ReviewError):
            m.assets.pack(JATS,"jats",ASSETS)
        old=m.assets.pack(previous.JATS,"jats",ASSETS)
        self.assertEqual(m.assets.unpack(old,"jats")[1],previous.MODEL)
        new=m.pack(JATS,"jats",ASSETS)
        _,files=m.run(new,"jats","html")
        with self.assertRaises(m.body.ReviewError):
            m.assets.restore(files["intermediate.json"],
                {"media/photo.png":ASSETS["media/photo.png"]+b"x"},codec=m.Codec)

if __name__=="__main__":
    unittest.main()
