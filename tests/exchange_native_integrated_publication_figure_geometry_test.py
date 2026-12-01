import copy
import hashlib
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_publication_formatted_captions_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_geometry",ROOT/"scripts/run-exchange-integrated-publication-figure-geometry.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def geom(ident,w,h,crop,alignment,rotation):
    return dict(figureId=ident,frameWidthUm=w,frameHeightUm=h,cropPpm=dict(zip(m.EDGES,crop)),
                alignment=alignment,rotation=rotation)

MODEL=copy.deepcopy(previous.MODEL)
MODEL.update(profile=m.MODEL,figureGeometry=[
    geom("omi-figure-A",20320,10160,(100000,0,100000,200000),"center",180),
    geom("omi-figure-B",12700,25400,(0,0,0,0),"left",0),
    geom("omi-figure-E",10160,20320,(0,100000,200000,100000),"right",0),
])

def edit_part(data,path,edit):
    parts=m.pub.read_members(data)
    root=m.notes.parse(parts[path])
    edit(root)
    parts[path]=m.pub.xml_bytes(root)
    return m.pub.office.archive(parts.items())

class IntegratedPublicationGeometryTest(unittest.TestCase):
    def test_roundtrip(self):
        for sf,tf in (("epub","idml"),("idml","epub")):
            data=m.encode(MODEL,sf)
            self.assertEqual(m.decode(data,sf),MODEL)
            self.assertEqual(m.observe(data,sf),MODEL)
            report,files=m.run(data,sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(report["geometryCount"],3)
            self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
            self.assertEqual(m.decode(files["target."+tf],tf),MODEL)
            self.assertEqual(m.decode(files["returned."+sf],sf),MODEL)
            self.assertEqual(report["effectivePpi"][0],dict(figureId="omi-figure-A",
                pixelWidth=1,pixelHeight=1,effectivePpi=dict(x=dict(numerator=1,denominator=1),
                                                           y=dict(numerator=2,denominator=1))))

    def test_native_shapes_projection_and_assets(self):
        for fmt in m.pub.FORMATS:
            parts,projected,rows=m.project(m.encode(MODEL,fmt),fmt)
            self.assertEqual(rows,MODEL["figureGeometry"])
            self.assertEqual(m.previous.observe(projected,fmt),m.primary(MODEL))
            native={ident:(n,p) for _,_,rows in m.locations(parts,fmt) for ident,n,p in rows}
            a,p=native["omi-figure-A"]
            e,q=native["omi-figure-E"]
            if fmt=="epub":
                self.assertEqual(a.get("style"),"text-align:center")
                view=a.find(m.H+"span")
                self.assertIn("width:20.32mm;height:10.16mm",view.get("style"))
                self.assertIn("rotate(180deg)",view.get("style"))
                self.assertIn("left:-2.54mm;top:0mm",view[0].get("style"))
                self.assertEqual(e.get("style"),"text-align:right")
                self.assertEqual(a.find(m.H+"figcaption")[0].tag,m.H+"p")
            else:
                self.assertEqual(p.get("Justification"),"CenterAlign")
                self.assertEqual(q.get("Justification"),"RightAlign")
                self.assertEqual(a.get("ItemTransform"),"-1 0 0 -1 57.6 28.8")
                self.assertEqual(a.find("Image").get("ItemTransform"),"1 0 0 1 -7.2 0")
                self.assertEqual(a.find("Image/Properties/GraphicBounds").get("Right"),"72")
                self.assertEqual(a.find("Image/Properties/GraphicBounds").get("Bottom"),"36")
            for path,value in MODEL["assets"].items():
                self.assertEqual(hashlib.sha256(m.figures.binary(value)).hexdigest(),path.split("/")[-1].split(".")[0])

    def test_invalid_model(self):
        for update in (dict(figureId="missing"),dict(frameWidthUm=0),dict(frameWidthUm=1),
                       dict(frameHeightUm=True),dict(rotation=90),dict(alignment="justify"),
                       dict(cropPpm=dict(left=1000000,top=0,right=0,bottom=0)),
                       dict(cropPpm=dict(left=100000,top=0,right=900000,bottom=0)),
                       dict(cropPpm=dict(left=123456,top=0,right=0,bottom=0))):
            changed=copy.deepcopy(MODEL)
            changed["figureGeometry"][0].update(update)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"epub")
        changed=copy.deepcopy(MODEL)
        changed["figureGeometry"].reverse()
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")

    def test_header_checks(self):
        path=MODEL["figures"][0]["asset"]
        raw=m.figures.binary(MODEL["assets"][path])
        self.assertEqual(m.raster_dimensions(path,raw),(1,1))
        corrupt=raw[:29]+bytes([raw[29]^1])+raw[30:]
        badpath="images/"+hashlib.sha256(corrupt).hexdigest()+".png"
        with self.assertRaises(m.body.ReviewError):
            m.raster_dimensions(badpath,corrupt)

    def test_epub_tampering(self):
        data=m.encode(MODEL,"epub")
        def bad_style(root):
            a=root.find(".//"+m.H+"figure[@id='omi-figure-A']/"+m.H+"span")
            a.set("style",a.get("style").replace("overflow:hidden","overflow:visible"))
        def bad_crop(root):
            a=root.find(".//"+m.H+"figure[@id='omi-figure-A']/"+m.H+"span/"+m.H+"img")
            a.set("style",a.get("style").replace("left:-2.54mm","left:5mm"))
        for edit in (bad_style,bad_crop):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,m.base.TEXT,edit),"epub")

    def test_idml_tampering(self):
        data=m.encode(MODEL,"idml")
        path=m.base.story_path(MODEL["records"][0]["id"])
        def bad_transform(root):
            root.find(".//Rectangle[@Self='omi-figure-A']").set("ItemTransform","0 1 -1 0 0 0")
        def bad_bounds(root):
            root.find(".//Rectangle[@Self='omi-figure-A']/Image/Properties/GraphicBounds").set("Left","1")
        def bad_path(root):
            n=root.find(".//Rectangle[@Self='omi-figure-A']/Properties/PathGeometry/GeometryPathType/PathPointArray")
            n[1].set("RightDirection","17 0")
        for edit in (bad_transform,bad_bounds,bad_path):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,path,edit),"idml")

    def test_empty_inventory(self):
        changed=copy.deepcopy(previous.MODEL)
        changed.update(profile=m.MODEL,figureGeometry=[])
        for fmt in m.pub.FORMATS:
            self.assertEqual(m.encode(changed,fmt),m.previous.encode(previous.MODEL,fmt))
            self.assertEqual(m.observe(m.encode(changed,fmt),fmt),changed)

if __name__=="__main__":
    unittest.main()
