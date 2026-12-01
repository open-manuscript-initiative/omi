import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_web_visual_references_test as previous
from exchange_native_integrated_web_assets_test import ASSETS,PNG,raw_entries

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("cell_figures",ROOT/"scripts/run-exchange-integrated-web-cell-figures.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def figure(ident,slot,after,path,caption):
    return dict(slot=slot,after=after,figure=dict(id=ident,caption=caption,alt="Alt",asset=path),
                captionRuns=[dict(text=caption,marks=["italic"])])

MODEL=copy.deepcopy(previous.MODEL)
MODEL.update(profile=m.MODEL,cellFigures=[
    figure("cellFigure1",["table1","cell",2,1,2],2,"media/photo.png","Outer"),
    figure("cellFigure2",["nested1","cell",1,1,1],1,"media/inside.png","Inner")])
PAYLOADS=dict(ASSETS,**{"media/inside.png":PNG})
JATS=previous.JATS.replace(b'<table-wrap id="nested1">',b'<fig id="cellFigure1"><caption><p><italic>Outer</italic></p></caption><alt-text>Alt</alt-text><graphic xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="media/photo.png"/></fig><table-wrap id="nested1">').replace(
    b"<p>Y</p>",b'<fig id="cellFigure2"><caption><p><italic>Inner</italic></p></caption><alt-text>Alt</alt-text><graphic xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="media/inside.png"/></fig><p>Y</p>')
HTML=previous.HTML.replace(b'<table id="nested1">',b'<figure id="cellFigure1"><img src="media/photo.png" alt="Alt"/><figcaption><i>Outer</i></figcaption></figure><table id="nested1">').replace(
    b"<p>Y</p>",b'<figure id="cellFigure2"><img src="media/inside.png" alt="Alt"/><figcaption><i>Inner</i></figcaption></figure><p>Y</p>')

class CellFiguresTest(unittest.TestCase):
    def test_native_both_routes(self):
        for doc,sf,tf in ((JATS,"jats","html"),(HTML,"html","jats")):
            with self.subTest(sf=sf):
                self.assertEqual(m.decode(doc,sf),MODEL)
                self.assertEqual(m.observe(doc,sf),MODEL)
                report,files=m.run(m.pack(doc,sf,PAYLOADS),sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["assetCount"],2)
                self.assertEqual(len(report["forward"]["checks"]),21)
                self.assertEqual(json.loads(files["intermediate.json"])["document"],MODEL)
                for data,fmt in ((files["target.zip"],tf),(files["returned.zip"],sf)):
                    actual,model,payloads,manifest=m.unpack(data,fmt)
                    self.assertEqual(model,MODEL)
                    self.assertEqual(m.observe(actual,fmt),MODEL)
                    self.assertEqual(payloads,PAYLOADS)
                    self.assertEqual(manifest["assets"][1]["figureIds"],["figure1","cellFigure1"])

    def test_independent_media_caption_includes_cached_call_labels(self):
        x=copy.deepcopy(MODEL)
        x["visualCalls"].append(dict(slot=["figure1","caption"],offset=3,
                                     kind="citation",targets=["r1"],label="[extra]"))
        doc=m.encode(x,"jats")
        report=m.visual.grid.native.observe(doc,"jats")
        caption=next(c["text"] for c in report["captions"] if c["nativeId"]=="figure1")
        self.assertEqual(caption,"Kép2[extra] & forrás")
        self.assertEqual(m.observe(doc,"jats"),x)
        self.assertEqual(m.observe(m.encode(x,"html"),"html"),x)

    def test_projection_preserves_prior_calls(self):
        for doc,fmt in ((JATS,"jats"),(HTML,"html")):
            projected,rows=m.project(doc,fmt)
            self.assertEqual(rows,MODEL["cellFigures"])
            self.assertEqual(m.references.observe(projected,fmt),previous.MODEL)
            self.assertEqual(m.primary(MODEL)["visualCalls"],previous.MODEL["visualCalls"])

    def test_same_boundary_and_nested_order(self):
        x=copy.deepcopy(MODEL)
        x["cellFigures"].insert(1,figure("cellFigure3",["table1","cell",2,1,2],2,"media/photo.png","Again"))
        x["cellFigures"].append(figure("cellFigure4",["table1","cell",2,1,2],4,"media/photo.png","Last"))
        for fmt in m.base.FORMATS:
            self.assertEqual(m.observe(m.encode(x,fmt),fmt),x)
        y=copy.deepcopy(x)
        y["cellFigures"][0],y["cellFigures"][1]=y["cellFigures"][1],y["cellFigures"][0]
        self.assertEqual(m.compare(x,y)["outcome"],"fail")
        x["cellFigures"].reverse()
        with self.assertRaises(m.body.ReviewError):
            m.encode(x,"jats")

    def test_invalid_identity_boundary_and_caption(self):
        for edit in (lambda r:r.update(after=True),
                     lambda r:r.update(after=99),
                     lambda r:r.update(slot=["table1","cell",1,1,1]),
                     lambda r:r["figure"].update(id="vf1"),
                     lambda r:r["figure"].update(id="nested1"),
                     lambda r:r["figure"].update(asset="media/../bad.png"),
                     lambda r:r["captionRuns"][0].update(text="Wrong")):
            x=copy.deepcopy(MODEL);edit(x["cellFigures"][0])
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"html")

    def test_asset_binding_and_prior_codec(self):
        with self.assertRaises(m.body.ReviewError):
            m.pack(JATS,"jats",ASSETS)
        raw=m.pack(JATS,"jats",PAYLOADS)
        entries=raw_entries(raw)
        entries["media/inside.png"]+=b"x"
        with self.assertRaises(m.body.ReviewError):
            m.unpack(m.assets.archive(entries),"jats")
        old=m.references.pack(previous.JATS,"jats",ASSETS)
        self.assertEqual(m.references.unpack(old,"jats")[1],previous.MODEL)
        with self.assertRaises(m.references.body.ReviewError):
            m.references.decode(JATS,"jats")

    def test_unsupported_native_structure(self):
        for doc,fmt in ((JATS.replace(b'<fig id="cellFigure1">',b'<fig id="cellFigure1" extra="bad">'),"jats"),
                        (HTML.replace(b'<i>Outer</i>',b'<i>Outer</i><a href="#r1">x</a>'),"html"),
                        (JATS.replace(b'</fig><table-wrap id="nested1">',b'</fig>unexpected<table-wrap id="nested1">'),"jats"),
                        (HTML.replace(b' src="media/inside.png"',b' src="https://example.invalid/x.png"'),"html")):
            with self.subTest(fmt=fmt),self.assertRaises(m.body.ReviewError):
                m.decode(doc,fmt)

if __name__=="__main__":
    unittest.main()
