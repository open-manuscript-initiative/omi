import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_office_figure_geometry_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("floating",ROOT/"scripts/run-exchange-integrated-office-floating-figures.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

PAYLOADS=previous.PAYLOADS

def model(all_notes=False):
    x=previous.model(all_notes)
    x["figureGeometry"]=x["figureGeometry"][2:]
    x.update(profile=m.MODEL,floatingFigures=[
        dict(figureId="fig1",xUm=12000,yUm=25000,rotation=180,wrap="both",distanceUm=2000),
        dict(figureId="fig2",xUm=40000,yUm=15000,rotation=0,wrap="top-bottom",distanceUm=1000)])
    return x

class FloatingTest(unittest.TestCase):
    def test_both_routes(self):
        for all_notes in (False,True):
            x=model(all_notes)
            for sf,tf in (("docx","odt"),("odt","docx")):
                with self.subTest(sf=sf,all_notes=all_notes):
                    source=m.encode(x,sf,PAYLOADS)
                    self.assertEqual(m.decode(source,sf),(x,PAYLOADS))
                    self.assertEqual(m.observe(source,sf),(x,PAYLOADS))
                    report,files=m.run(source,sf,tf)
                    self.assertEqual(report["fixtureOutcome"],"pass")
                    self.assertEqual(report["coverage"],"incomplete")
                    self.assertEqual(report["floatingCount"],2)
                    self.assertEqual(json.loads(files["intermediate.json"])["document"],x)
                    self.assertEqual(m.observe(files["target."+tf],tf),(x,PAYLOADS))
                    self.assertEqual(m.observe(files["returned."+sf],sf),(x,PAYLOADS))

    def test_native_declarations_and_projection(self):
        x=model()
        for fmt in m.base.FORMATS:
            parts,projected,rows=m.project(m.encode(x,fmt,PAYLOADS),fmt)
            self.assertEqual(rows,x["floatingFigures"])
            self.assertEqual(m.geo.observe(projected,fmt),(m.primary(x),PAYLOADS))
            root=m.base.parse(parts[m.base.path(fmt)])
            if fmt=="docx":
                anchors=list(root.iter(m.WP+"anchor"))
                self.assertEqual(len(anchors),2)
                self.assertEqual(anchors[0].findtext(m.WP+"positionH/"+m.WP+"posOffset"),"432000")
                self.assertEqual(anchors[0].find(m.WP+"wrapSquare").get("wrapText"),"bothSides")
                self.assertEqual(m.transform(anchors[0]).get("rot"),"10800000")
                self.assertIsNotNone(anchors[1].find(m.WP+"wrapTopAndBottom"))
            else:
                frames=[n for n in root.iter(m.D+"frame") if n.get(m.T+"anchor-type")=="paragraph"]
                self.assertEqual(len(frames),2)
                self.assertEqual(frames[0].get(m.D+"transform"),"matrix(-1 0 0 -1 0 0) translate(37.400mm 37.700mm)")
                self.assertEqual(frames[1].get(m.SVG+"x"),"40.000mm")

    def test_wrap_variations_and_zero_position(self):
        for wrap in m.WRAPS:
            x=model()
            x["floatingFigures"][0].update(wrap=wrap,xUm=0,yUm=0,rotation=0,distanceUm=0)
            for fmt in m.base.FORMATS:
                self.assertEqual(m.observe(m.encode(x,fmt,PAYLOADS),fmt),(x,PAYLOADS))

    def test_invalid_identity_position_and_rotation(self):
        for edit in (lambda r:r.update(figureId="fig3"),
                     lambda r:r.update(figureId="missing"),
                     lambda r:r.update(rotation=90),
                     lambda r:r.update(rotation=True),
                     lambda r:r.update(xUm=-1),
                     lambda r:r.update(distanceUm=1000001),
                     lambda r:r.update(wrap="tight")):
            x=model();edit(x["floatingFigures"][0])
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"docx",PAYLOADS)
        x=model()
        x["figureGeometry"]=previous.model()["figureGeometry"]
        with self.assertRaises(m.body.ReviewError):
            m.encode(x,"odt",PAYLOADS)

    def test_native_tampering(self):
        for fmt in m.base.FORMATS:
            source=m.encode(model(),fmt,PAYLOADS)
            parts=m.visual.read_parts(source,fmt)
            root=m.base.parse(parts[m.base.path(fmt)])
            if fmt=="docx":
                anchor=next(root.iter(m.WP+"anchor"))
                anchor.find(m.WP+"positionH").set("relativeFrom","column")
            else:
                frame=next(n for n in root.iter(m.D+"frame") if n.get(m.T+"anchor-type")=="paragraph")
                frame.set(m.D+"transform","rotate(17)")
            parts[m.base.path(fmt)]=m.base.base.xml(root)
            with self.assertRaises(m.body.ReviewError):
                m.decode(m.base.office.archive(parts.items()),fmt)

    def test_previous_profile_and_changed_position(self):
        x=model()
        y=copy.deepcopy(x);y["floatingFigures"][0]["xUm"]+=1
        self.assertEqual(m.compare((x,PAYLOADS),(y,PAYLOADS))["outcome"],"fail")
        for fmt in m.base.FORMATS:
            with self.assertRaises(m.geo.body.ReviewError):
                m.geo.decode(m.encode(x,fmt,PAYLOADS),fmt)
            y=copy.deepcopy(previous.model())
            y.update(profile=m.MODEL,floatingFigures=[])
            self.assertEqual(m.observe(m.encode(y,fmt,PAYLOADS),fmt),(y,PAYLOADS))

if __name__=="__main__":
    unittest.main()
