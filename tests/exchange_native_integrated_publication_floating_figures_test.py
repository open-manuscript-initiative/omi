import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_publication_figure_geometry_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_floating",ROOT/"scripts/run-exchange-integrated-publication-floating-figures.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

MODEL=copy.deepcopy(previous.MODEL)
MODEL["figureGeometry"][0].update(frameHeightUm=20320,alignment="left",rotation=0)
MODEL["figureGeometry"][1].update(alignment="right",rotation=0)
MODEL["figureGeometry"].insert(2,previous.geom("omi-figure-C",25400,25400,(0,0,0,0),"left",0))
def floating(ident,placement,x,y,distance,rot):
    return dict(figureId=ident,placement=placement,xUm=x,yUm=y,distanceUm=distance,rotation=rot)
MODEL.update(profile=m.MODEL,floatingFigures=[
    floating("omi-figure-A","left",2540,-1270,2540,90),
    floating("omi-figure-B","right",-2540,1270,1270,180),
    floating("omi-figure-C","block",0,0,1270,270)])

def edit_part(data,path,edit):
    parts=m.pub.read_members(data)
    root=m.notes.parse(parts[path])
    edit(root)
    parts[path]=m.pub.xml_bytes(root)
    return m.pub.office.archive(parts.items())

class IntegratedPublicationFloatingFigureTest(unittest.TestCase):
    def test_roundtrip(self):
        for sf,tf in (("epub","idml"),("idml","epub")):
            data=m.encode(MODEL,sf)
            self.assertEqual(m.decode(data,sf),MODEL)
            self.assertEqual(m.observe(data,sf),MODEL)
            report,files=m.run(data,sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(report["floatingFigureCount"],3)
            self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
            self.assertEqual(m.decode(files["target."+tf],tf),MODEL)
            self.assertEqual(m.decode(files["returned."+sf],sf),MODEL)

    def test_native_declarations_and_projection(self):
        for fmt in m.pub.FORMATS:
            parts,projected,rows=m.project(m.encode(MODEL,fmt),fmt)
            self.assertEqual(rows,MODEL["floatingFigures"])
            self.assertEqual(m.geo.observe(projected,fmt),m.primary(MODEL))
            native={ident:(n,p) for _,_,rows in m.geo.locations(parts,fmt) for ident,n,p in rows}
            a,b,c=(native["omi-figure-"+s][0] for s in ("A","B","C"))
            if fmt=="epub":
                self.assertIn("float:left;clear:none",a.get("style"))
                self.assertIn("left:2.54mm;top:-1.27mm;margin:2.54mm",a.get("style"))
                self.assertIn("rotate(90deg)",a.find(m.H+"span").get("style"))
                self.assertIn("float:right",b.get("style"))
                self.assertIn("float:none;clear:both",c.get("style"))
                self.assertIn("rotate(270deg)",c.find(m.H+"span").get("style"))
            else:
                self.assertEqual(a.get("ItemTransform"),"0 1 -1 0 57.6 0")
                self.assertEqual(b.get("ItemTransform"),"-1 0 0 -1 36 72")
                self.assertEqual(c.get("ItemTransform"),"0 -1 1 0 0 72")
                self.assertEqual(a.find("AnchoredObjectSetting").get("AnchorYoffset"),"-3.6")
                self.assertEqual(b.find("AnchoredObjectSetting").get("AnchorPoint"),"TopRightAnchor")
                self.assertEqual(a.find("TextWrapPreference").get("TextWrapSide"),"RightSide")
                self.assertEqual(b.find("TextWrapPreference").get("TextWrapSide"),"LeftSide")
                self.assertEqual(c.find("TextWrapPreference").get("TextWrapMode"),"JumpObjectTextWrap")
                self.assertEqual(a.find("TextWrapPreference/Properties/TextWrapOffset").get("Top"),"7.2")

    def test_invalid_model(self):
        for update in (dict(figureId="missing"),dict(figureId="omi-figure-E"),
                       dict(placement="both"),dict(placement="right"),dict(rotation=45),
                       dict(distanceUm=-1),dict(xUm=True),dict(yUm=1000001),dict(xUm=1)):
            changed=copy.deepcopy(MODEL)
            changed["floatingFigures"][0].update(update)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"epub")
        changed=copy.deepcopy(MODEL)
        changed["floatingFigures"][1]["rotation"]=90
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")
        changed=copy.deepcopy(MODEL)
        changed["floatingFigures"].reverse()
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")

    def test_epub_tampering(self):
        data=m.encode(MODEL,"epub")
        def bad_clear(root):
            a=root.find(".//"+m.H+"figure[@id='omi-figure-A']")
            a.set("style",a.get("style").replace("clear:none","clear:both"))
        def bad_rotation(root):
            n=root.find(".//"+m.H+"figure[@id='omi-figure-C']/"+m.H+"span")
            n.set("style",n.get("style").replace("rotate(270deg)","rotate(45deg)"))
        for edit in (bad_clear,bad_rotation):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,m.base.TEXT,edit),"epub")

    def test_idml_tampering(self):
        data=m.encode(MODEL,"idml")
        path=m.base.story_path(MODEL["records"][0]["id"])
        def bad_reference(root):
            root.find(".//Rectangle[@Self='omi-figure-A']/AnchoredObjectSetting").set("HorizontalReferencePoint","PageEdge")
        def bad_distance(root):
            root.find(".//Rectangle[@Self='omi-figure-A']/TextWrapPreference/Properties/TextWrapOffset").set("Left","3.6")
        def bad_matrix(root):
            root.find(".//Rectangle[@Self='omi-figure-A']").set("ItemTransform","0 1 -1 0 0 0")
        for edit in (bad_reference,bad_distance,bad_matrix):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,path,edit),"idml")

    def test_empty_inventory(self):
        changed=copy.deepcopy(previous.MODEL)
        changed.update(profile=m.MODEL,floatingFigures=[])
        for fmt in m.pub.FORMATS:
            self.assertEqual(m.encode(changed,fmt),m.geo.encode(previous.MODEL,fmt))
            self.assertEqual(m.observe(m.encode(changed,fmt),fmt),changed)

if __name__=="__main__":
    unittest.main()
