import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_publication_visual_notes_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_formatted_captions",ROOT/"scripts/run-exchange-integrated-publication-formatted-captions.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

MODEL=copy.deepcopy(previous.MODEL)
captions={f["id"]:f["caption"] for f in MODEL["figures"]+[v["figure"] for v in MODEL["cellFigures"]]}
def run(text,*marks):
    return dict(text=text,marks=list(marks))

MODEL.update(profile=m.MODEL,captionParagraphs=[
    dict(figureId="omi-figure-A",paragraphs=[[],[run(captions["omi-figure-A"][:4],"bold","italic")],[run(captions["omi-figure-A"][4:],"underline")]]),
    dict(figureId="omi-figure-B",paragraphs=[[run(captions["omi-figure-B"],"superscript")]]),
    dict(figureId="omi-figure-E",paragraphs=[[run(captions["omi-figure-E"][:5],"italic")],[],[run(captions["omi-figure-E"][5:],"subscript")]]),
    dict(figureId="omi-figure-G",paragraphs=[[],[]])])

def edit_part(data,path,edit):
    parts=m.pub.read_members(data)
    root=m.notes.parse(parts[path])
    edit(root)
    parts[path]=m.pub.xml_bytes(root)
    return m.pub.office.archive(parts.items())

class IntegratedPublicationFormattedCaptionTest(unittest.TestCase):
    def test_roundtrip(self):
        for sf,tf in (("epub","idml"),("idml","epub")):
            data=m.encode(MODEL,sf)
            self.assertEqual(m.decode(data,sf),MODEL)
            self.assertEqual(m.observe(data,sf),MODEL)
            report,files=m.run(data,sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(report["formattedCaptionCount"],4)
            self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
            self.assertEqual(m.decode(files["target."+tf],tf),MODEL)
            self.assertEqual(m.decode(files["returned."+sf],sf),MODEL)

    def test_native_shapes_and_projection(self):
        for fmt in m.pub.FORMATS:
            parts,projected,rows=m.project(m.encode(MODEL,fmt),fmt)
            self.assertEqual(rows,MODEL["captionParagraphs"])
            self.assertEqual(m.previous.observe(projected,fmt),m.primary(MODEL))
            native={ident:n for _,_,rows in m.locations(parts,fmt) for ident,n in rows}
            a,e,g=(native["omi-figure-"+s] for s in ("A","E","G"))
            if fmt=="epub":
                self.assertEqual([ch.tag for ch in a],[m.H+"p"]*3)
                self.assertEqual(len([ch for ch in a[0] if m.is_call(ch,fmt)]),2)
                self.assertEqual(a[1].find(m.H+"b/"+m.H+"i").text,captions["omi-figure-A"][:4])
                self.assertEqual(len([ch for ch in e[0] if m.is_call(ch,fmt)]),2)
                self.assertEqual(len(g),2)
            else:
                self.assertIsNotNone(a[0].find("Rectangle"))
                self.assertEqual(len(a.findall(m.CHAR+"/Br")),2)
                self.assertEqual(len(e.findall(m.CHAR+"/Br")),2)
                self.assertTrue(any(ch.get("FontStyle")=="Bold Italic" for ch in a))
                self.assertTrue(any(ch.get("Position")=="Subscript" for ch in e))
                self.assertEqual(len(g.findall(m.CHAR+"/Br")),1)
            self.assertEqual(m.read(a,fmt)[0],MODEL["captionParagraphs"][0]["paragraphs"])
            self.assertEqual(m.read(e,fmt)[0],MODEL["captionParagraphs"][2]["paragraphs"])

    def test_invalid_model(self):
        for update in (dict(figureId="missing"),dict(paragraphs=[]),
                       dict(paragraphs=[[run("wrong")]]),
                       dict(paragraphs=[[run(captions["omi-figure-A"],"superscript","subscript")]]),
                       dict(paragraphs=[[run(captions["omi-figure-A"][:4],"bold"),run(captions["omi-figure-A"][4:],"bold")]])):
            changed=copy.deepcopy(MODEL)
            changed["captionParagraphs"][0].update(update)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"epub")
        changed=copy.deepcopy(MODEL)
        changed["captionParagraphs"].reverse()
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")

    def test_epub_tampering(self):
        data=m.encode(MODEL,"epub")
        def bad_style(root):
            root.find(".//"+m.H+"figure[@id='omi-figure-A']/"+m.H+"figcaption/"+m.H+"p").set("style","color:red")
        def bad_boundary(root):
            cap=root.find(".//"+m.H+"figure[@id='omi-figure-A']/"+m.H+"figcaption")
            for child in list(cap[0]):
                cap[0].remove(child)
                cap[1].insert(0,child)
        for edit in (bad_style,bad_boundary):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,m.base.TEXT,edit),"epub")

    def test_idml_tampering(self):
        data=m.encode(MODEL,"idml")
        path=m.base.story_path(MODEL["records"][0]["id"])
        def wrapper(root):
            return next(p for p in root.iter(m.PARA) if p.find(m.CHAR+"/Rectangle[@Self='omi-figure-A']") is not None)
        def bad_style(root):
            ch=next(ch for ch in wrapper(root) if ch.get("FontStyle")=="Bold Italic")
            ch.set("FontStyle","Light")
        def bad_break(root):
            p=wrapper(root)
            m.ET.SubElement(p[-1],"Br")
        def extra_geometry(root):
            wrapper(root)[0].find("Rectangle/Image/Properties/GraphicBounds").set("Right","100")
        for edit in (bad_style,bad_break,extra_geometry):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,path,edit),"idml")

    def test_empty_inventory(self):
        changed=copy.deepcopy(previous.MODEL)
        changed.update(profile=m.MODEL,captionParagraphs=[])
        for fmt in m.pub.FORMATS:
            self.assertEqual(m.encode(changed,fmt),m.previous.encode(previous.MODEL,fmt))
            self.assertEqual(m.observe(m.encode(changed,fmt),fmt),changed)

if __name__=="__main__":
    unittest.main()
