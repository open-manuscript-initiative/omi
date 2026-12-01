import base64
import copy
import hashlib
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_publication_tables_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_figures",ROOT/"scripts/run-exchange-integrated-publication-figures.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

PNG="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jC5sAAAAASUVORK5CYII="
RAW=base64.b64decode(PNG)
DIGEST=hashlib.sha256(RAW).hexdigest()
PATH="images/"+DIGEST+".png"
MODEL=copy.deepcopy(previous.MODEL)
owners=[r["id"] for r in MODEL["records"]]
MODEL.update(profile=m.MODEL,assets={PATH:PNG},figures=[
    dict(id="omi-figure-A",after=owners[0],afterTables=0,asset=PATH,alt="Ábra 😀",caption="Első & <kép>"),
    dict(id="omi-figure-B",after=owners[0],afterTables=1,asset=PATH,alt="",caption="Második"),
    dict(id="omi-figure-C",after=owners[0],afterTables=1,asset=PATH,alt="C",caption=""),
    dict(id="omi-figure-D",after=owners[-1],afterTables=1,asset=PATH,alt="D",caption="Utolsó")])

def edit_part(data,path,edit):
    parts=m.pub.read_members(data)
    root=m.notes.parse(parts[path])
    edit(root)
    parts[path]=m.pub.xml_bytes(root)
    return m.pub.office.archive(parts.items())

class IntegratedPublicationFigureTest(unittest.TestCase):
    def test_roundtrip(self):
        for sf,tf in (("epub","idml"),("idml","epub")):
            data=m.encode(MODEL,sf)
            self.assertEqual(m.decode(data,sf),MODEL)
            self.assertEqual(m.observe(data,sf),MODEL)
            report,files=m.run(data,sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(report["figureCount"],4)
            self.assertEqual(report["assetInventory"],[dict(path=PATH,sha256=DIGEST,bytes=len(RAW))])
            self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
            self.assertEqual(m.decode(files["target."+tf],tf),MODEL)
            self.assertEqual(m.decode(files["returned."+sf],sf),MODEL)

    def test_native_shapes_order_and_projection(self):
        for fmt in m.pub.FORMATS:
            parts,projected,figures,assets=m.project(m.encode(MODEL,fmt),fmt)
            self.assertEqual(figures,MODEL["figures"])
            self.assertEqual(assets,MODEL["assets"])
            self.assertEqual(m.previous.observe(projected,fmt),previous.MODEL)
            if fmt=="epub":
                root=m.notes.parse(parts[m.base.TEXT])
                visual=[n.get("id") for n in root.find(m.H+"body") if n.tag in (m.H+"table",m.H+"figure")]
                self.assertEqual(visual,["omi-figure-A","omi-table-A","omi-figure-B","omi-figure-C","omi-table-B","omi-table-C","omi-figure-D"])
                self.assertEqual(parts["EPUB/"+PATH],RAW)
                manifest=m.notes.parse(parts[m.OPF]).find(m.pub.P+"manifest")
                self.assertEqual(len([n for n in manifest if n.get("href")==PATH]),1)
            else:
                root=m.notes.parse(parts[m.base.story_path(owners[0])])
                visual=[n.get("Self") for n in root.iter() if n.tag in ("Table","Rectangle")]
                self.assertEqual(visual,["omi-figure-A","omi-table-A","omi-figure-B","omi-figure-C","omi-table-B"])
                self.assertEqual(len(root.findall(".//Image/Contents")),3)
                for image in root.findall(".//Image"):
                    self.assertEqual(image.find("Link").get("StoredState"),"Embedded")
                    self.assertEqual(base64.b64decode(image.findtext("Contents")),RAW)
                self.assertEqual(root.find(".//ObjectExportOption").get("CustomAltText"),"Ábra 😀")

    def test_invalid_model(self):
        for update in (dict(id="bad"),dict(after="absent"),dict(afterTables=True),dict(afterTables=3),
                       dict(asset="../escape.png"),dict(alt="a\nb"),dict(caption=None)):
            changed=copy.deepcopy(MODEL)
            changed["figures"][0].update(update)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"epub")
        changed=copy.deepcopy(MODEL)
        changed["assets"][PATH]=base64.b64encode(RAW+b"x").decode()
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")

    def test_epub_manifest_and_binary_tampering(self):
        data=m.encode(MODEL,"epub")
        def bad_manifest(root):
            node=next(n for n in root.find(m.pub.P+"manifest") if n.get("href")==PATH)
            node.set("media-type","image/jpeg")
        with self.assertRaises(m.body.ReviewError):
            m.decode(edit_part(data,m.OPF,bad_manifest),"epub")
        parts=m.pub.read_members(data)
        parts["EPUB/"+PATH]=RAW+b"x"
        with self.assertRaises(m.body.ReviewError):
            m.decode(m.pub.office.archive(parts.items()),"epub")
        parts=m.pub.read_members(data)
        parts.pop("EPUB/"+PATH)
        with self.assertRaises(m.body.ReviewError):
            m.decode(m.pub.office.archive(parts.items()),"epub")

    def test_idml_external_links_and_embedded_tampering(self):
        data=m.encode(MODEL,"idml")
        path=m.base.story_path(owners[0])
        def external(root):
            root.find(".//Image/Link").set("StoredState","Normal")
        def corrupt(root):
            root.find(".//Image/Contents").text="invalid!"
        def geometry(root):
            root.find(".//Image/Properties/GraphicBounds").set("Right","100")
        for edit in (external,corrupt,geometry):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,path,edit),"idml")

    def test_empty_inventory(self):
        changed=copy.deepcopy(MODEL)
        changed.update(figures=[],assets={})
        for fmt in m.pub.FORMATS:
            self.assertEqual(m.encode(changed,fmt),m.previous.encode(previous.MODEL,fmt))
            self.assertEqual(m.observe(m.encode(changed,fmt),fmt),changed)

if __name__=="__main__":
    unittest.main()
