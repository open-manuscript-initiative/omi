import base64
import copy
import hashlib
import importlib.util
import json
import struct
import unittest
import zlib
from pathlib import Path
import exchange_native_integrated_publication_nested_tables_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_cell_figures",ROOT/"scripts/run-exchange-integrated-publication-cell-figures.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def chunk(tag,value):
    return struct.pack(">I",len(value))+tag+value+struct.pack(">I",zlib.crc32(tag+value))

RAW=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",1,1,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(b"\x00\xff\x00\x00"))+chunk(b"IEND",b"")
PATH="images/"+hashlib.sha256(RAW).hexdigest()+".png"
MODEL=copy.deepcopy(previous.MODEL)
SHARED=next(iter(MODEL["assets"]))
MODEL["assets"][PATH]=base64.b64encode(RAW).decode("ascii")
def entry(t,r,c,after,ident,path,alt="",caption=""):
    return dict(tableId=t,row=r,column=c,afterBlock=after,
                figure=dict(id=ident,asset=path,alt=alt,caption=caption))
MODEL.update(profile=m.MODEL,cellFigures=[
    entry("omi-table-A",0,0,0,"omi-figure-E",SHARED,"Fejléc","Ábra 😀"),
    entry("omi-table-A",1,0,2,"omi-figure-F",PATH,"Belső","Új kép"),
    entry("omi-table-A",1,0,2,"omi-figure-G",SHARED,"Második",""),
    entry("omi-table-A",1,0,6,"omi-figure-H",PATH),
    entry("omi-table-E",1,0,3,"omi-figure-I",PATH,"Mélyebb","Felirat")])

def edit_part(data,path,edit):
    parts=m.pub.read_members(data)
    root=m.notes.parse(parts[path])
    edit(root)
    parts[path]=m.pub.xml_bytes(root)
    return m.pub.office.archive(parts.items())

class IntegratedPublicationCellFigureTest(unittest.TestCase):
    def test_roundtrip(self):
        for sf,tf in (("epub","idml"),("idml","epub")):
            data=m.encode(MODEL,sf)
            self.assertEqual(m.decode(data,sf),MODEL)
            self.assertEqual(m.observe(data,sf),MODEL)
            report,files=m.run(data,sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(report["cellFigureCount"],5)
            self.assertEqual(len(report["assetInventory"]),2)
            self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
            self.assertEqual(m.decode(files["target."+tf],tf),MODEL)
            self.assertEqual(m.decode(files["returned."+sf],sf),MODEL)

    def test_native_shapes_order_and_projection(self):
        for fmt in m.pub.FORMATS:
            parts,projected,rows=m.project(m.encode(MODEL,fmt),fmt)
            self.assertEqual(rows,MODEL["cellFigures"])
            self.assertEqual(m.previous.observe(projected,fmt),m.primary(MODEL))
            if fmt=="epub":
                root=m.notes.parse(parts[m.base.TEXT])
                node=root.find(".//"+m.H+"table[@id='omi-table-A']")
                cell=node.find(m.H+"tbody/"+m.H+"tr/"+m.H+"td")
                self.assertEqual([x.get("id") for x in cell if x.tag==m.H+"figure"],["omi-figure-F","omi-figure-G","omi-figure-H"])
                self.assertEqual(cell[2].get("id"),"omi-figure-F")
                self.assertEqual(cell[3].get("id"),"omi-figure-G")
                self.assertEqual(cell[-1].get("id"),"omi-figure-H")
                main=root.find(m.H+"body")
                self.assertEqual(len(main.findall(m.H+"figure")),len(MODEL["figures"]))
                self.assertEqual(parts["EPUB/"+PATH],RAW)
                manifest=m.notes.parse(parts[m.figures.OPF]).find(m.pub.P+"manifest")
                self.assertEqual(len([n for n in manifest if n.get("href")==PATH]),1)
            else:
                root=m.notes.parse(parts[m.base.story_path(MODEL["records"][0]["id"])])
                cell=root.find(".//Table[@Self='omi-table-A']/Cell[@Name='0:1']")
                self.assertEqual(cell[2].find(m.CHAR+"/Rectangle").get("Self"),"omi-figure-F")
                self.assertEqual(cell[3].find(m.CHAR+"/Rectangle").get("Self"),"omi-figure-G")
                self.assertEqual(cell[-1].find(m.CHAR+"/Rectangle").get("Self"),"omi-figure-H")
                nested=root.find(".//Table[@Self='omi-table-E']/Cell[@Name='0:1']")
                rect=nested[3].find(m.CHAR+"/Rectangle")
                self.assertEqual(rect.get("Self"),"omi-figure-I")
                self.assertEqual(base64.b64decode(rect.findtext("Image/Contents")),RAW)
                self.assertEqual(rect.find("ObjectExportOption").get("CustomAltText"),"Mélyebb")

    def test_invalid_slots_and_assets(self):
        for update in (dict(tableId="missing"),dict(row=True),dict(column=1),dict(afterBlock=99)):
            changed=copy.deepcopy(MODEL)
            changed["cellFigures"][0].update(update)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"epub")
        changed=copy.deepcopy(MODEL)
        changed["cellFigures"][0]["figure"]["id"]=changed["figures"][0]["id"]
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")
        changed=copy.deepcopy(MODEL)
        changed["assets"].pop(PATH)
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")
        changed=copy.deepcopy(MODEL)
        changed["cellFigures"].reverse()
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"epub")

    def test_epub_tampering(self):
        data=m.encode(MODEL,"epub")
        def bad_src(root):
            root.find(".//"+m.H+"figure[@id='omi-figure-F']/"+m.H+"img").set("src","../bad.png")
        def bad_markup(root):
            root.find(".//"+m.H+"figure[@id='omi-figure-F']").set("style","float:right")
        for edit in (bad_src,bad_markup):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,m.base.TEXT,edit),"epub")
        parts=m.pub.read_members(data)
        parts["EPUB/"+PATH]=RAW+b"x"
        with self.assertRaises(m.body.ReviewError):
            m.decode(m.pub.office.archive(parts.items()),"epub")

    def test_idml_tampering(self):
        data=m.encode(MODEL,"idml")
        path=m.base.story_path(MODEL["records"][0]["id"])
        def external(root):
            root.find(".//Rectangle[@Self='omi-figure-F']/Image/Link").set("StoredState","Normal")
        def corrupt(root):
            root.find(".//Rectangle[@Self='omi-figure-F']/Image/Contents").text="invalid!"
        def geometry(root):
            root.find(".//Rectangle[@Self='omi-figure-F']/Image/Properties/GraphicBounds").set("Right","100")
        for edit in (external,corrupt,geometry):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,path,edit),"idml")

    def test_empty_inventory(self):
        changed=copy.deepcopy(previous.MODEL)
        changed.update(profile=m.MODEL,cellFigures=[])
        for fmt in m.pub.FORMATS:
            self.assertEqual(m.encode(changed,fmt),m.previous.encode(previous.MODEL,fmt))
            self.assertEqual(m.observe(m.encode(changed,fmt),fmt),changed)

if __name__=="__main__":
    unittest.main()
