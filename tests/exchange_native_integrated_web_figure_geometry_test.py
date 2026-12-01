import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_web_cell_figures_test as previous
from exchange_native_integrated_web_assets_test import PNG,raw_entries

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("geometry",ROOT/"scripts/run-exchange-integrated-web-figure-geometry.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def geometry(ident,fit="contain"):
    return dict(figureId=ident,pixelWidth=1,pixelHeight=1,frameWidthUm=25400,frameHeightUm=12700,
                cropPpm=dict(x=0,y=0,width=1000000,height=1000000),fit=fit,alignment="center",declaredPpi=dict(x=300,y=300))

MODEL=copy.deepcopy(previous.MODEL)
MODEL.update(profile=m.MODEL,figureGeometry=[geometry("figure1"),geometry("cellFigure1","cover"),geometry("cellFigure2","stretch")])

def native_fixture(fmt):
    # Insert independently authored geometry attributes into existing
    # native fixtures without invoking the new geometry encoder.
    root=m.base.parse(previous.JATS if fmt=="jats" else previous.HTML,fmt)
    ids={g["figureId"]:g for g in MODEL["figureGeometry"]}
    for n in root.iter("fig" if fmt=="jats" else "figure"):
        image=n.find("graphic" if fmt=="jats" else "img")
        image.set(m.ATTR[fmt],json.dumps(ids[n.get("id")],sort_keys=True,ensure_ascii=True,separators=(",",":")))
    return m.visual.serialize(root,fmt)

class GeometryTest(unittest.TestCase):
    def test_native_both_routes(self):
        for sf,tf in (("jats","html"),("html","jats")):
            with self.subTest(sf=sf):
                doc=native_fixture(sf)
                self.assertEqual(m.decode(doc,sf),MODEL)
                self.assertEqual(m.observe(doc,sf),MODEL)
                report,files=m.run(m.pack(doc,sf,previous.PAYLOADS),sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["geometryCount"],3)
                self.assertEqual(len(report["forward"]["checks"]),23)
                self.assertEqual(json.loads(files["intermediate.json"])["document"],MODEL)
                for data,fmt in ((files["target.zip"],tf),(files["returned.zip"],sf)):
                    actual,model,payloads,_=m.unpack(data,fmt)
                    self.assertEqual(model,MODEL)
                    self.assertEqual(m.observe(actual,fmt),MODEL)
                    self.assertEqual(payloads,previous.PAYLOADS)

    def test_exact_theoretical_ppi(self):
        vals=[m.effective(g) for g in MODEL["figureGeometry"]]
        self.assertEqual([(v["x"],v["y"]) for v in vals],[
            (dict(numerator=2,denominator=1),dict(numerator=2,denominator=1)),
            (dict(numerator=1,denominator=1),dict(numerator=1,denominator=1)),
            (dict(numerator=1,denominator=1),dict(numerator=2,denominator=1))])
        g=geometry("figure1","stretch")
        g["cropPpm"]["width"]=500000
        self.assertEqual(m.effective(g)["x"],dict(numerator=1,denominator=2))

    def test_header_dimensions_and_bad_headers(self):
        self.assertEqual(m.raster_dimensions("media/a.png",PNG),(1,1))
        jpeg=b"\xff\xd8\xff\xc0\x00\x0b\x08\x00\x02\x00\x03\x01\x01\x11\x00"
        self.assertEqual(m.raster_dimensions("media/a.jpg",jpeg),(3,2))
        chunk=b"\x2f"+(2|(1<<14)).to_bytes(4,"little")
        webp=b"RIFF"+(18).to_bytes(4,"little")+b"WEBPVP8L"+(5).to_bytes(4,"little")+chunk+b"\x00"
        self.assertEqual(m.raster_dimensions("media/a.webp",webp),(3,2))
        for path,raw in (("media/a.png",PNG[:29]),("media/a.png",PNG[:29]+b"\0"*4),
                         ("media/a.jpg",jpeg[:-1]),("media/a.webp",webp[:-1])):
            with self.assertRaises(m.assets.body.ReviewError):
                m.raster_dimensions(path,raw)

    def test_declared_geometry_validation(self):
        for edit in (lambda g:g.update(figureId="missing"),lambda g:g.update(pixelWidth=True),
                     lambda g:g.update(frameWidthUm=0),lambda g:g["cropPpm"].update(x=1),
                     lambda g:g.update(fit="unknown"),lambda g:g.update(declaredPpi={"x":0,"y":300})):
            x=copy.deepcopy(MODEL);edit(x["figureGeometry"][0])
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"html")
        x=copy.deepcopy(MODEL);x["figureGeometry"].reverse()
        with self.assertRaises(m.body.ReviewError):
            m.encode(x,"jats")

    def test_asset_dimension_mismatch_and_old_profile(self):
        x=copy.deepcopy(MODEL);x["figureGeometry"][0]["pixelWidth"]=2
        with self.assertRaises(m.body.ReviewError):
            m.pack(m.encode(x,"html"),"html",previous.PAYLOADS)
        source=m.pack(native_fixture("jats"),"jats",previous.PAYLOADS)
        entries=raw_entries(source)
        entries["media/inside.png"]+=b"x"
        with self.assertRaises(m.body.ReviewError):
            m.unpack(m.assets.archive(entries),"jats")
        old=m.figures.pack(previous.JATS,"jats",previous.PAYLOADS)
        self.assertEqual(m.figures.unpack(old,"jats")[1],previous.MODEL)
        with self.assertRaises(m.figures.body.ReviewError):
            m.figures.decode(native_fixture("jats"),"jats")

    def test_projection_and_geometry_only_change(self):
        for fmt in ("jats","html"):
            projected,rows=m.project(native_fixture(fmt),fmt)
            self.assertEqual(m.figures.observe(projected,fmt),previous.MODEL)
            self.assertEqual(rows,MODEL["figureGeometry"])
        x=copy.deepcopy(MODEL);x["figureGeometry"][1]["alignment"]="right"
        self.assertEqual(m.primary(x),previous.MODEL)
        self.assertEqual(m.compare(x,MODEL)["outcome"],"fail")
        self.assertEqual(m.observe(m.encode(x,"html"),"html"),x)

if __name__=="__main__":
    unittest.main()
