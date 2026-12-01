import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_publication_visual_citations_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_visual_notes",ROOT/"scripts/run-exchange-integrated-publication-visual-notes.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

MODEL=copy.deepcopy(previous.MODEL)
notes=[n["id"] for n in MODEL["notes"]]
def call(slot,offset,noteId):
    return dict(slot=slot,offset=offset,noteId=noteId)
MODEL.update(profile=m.MODEL,visualNotes=[
    call(["caption","omi-figure-A"],0,notes[1]),
    call(["caption","omi-figure-E"],5,notes[3]),
    call(["cell","omi-table-A",0,0,0],2,notes[0]),
    call(["cell","omi-table-E",1,0,2],1,notes[2])])

def edit_part(data,path,edit):
    parts=m.pub.read_members(data)
    root=m.notes.parse(parts[path])
    edit(root)
    parts[path]=m.pub.xml_bytes(root)
    return m.pub.office.archive(parts.items())

class IntegratedPublicationVisualNoteTest(unittest.TestCase):
    def test_roundtrip(self):
        for sf,tf in (("epub","idml"),("idml","epub")):
            data=m.encode(MODEL,sf)
            self.assertEqual(m.decode(data,sf),MODEL)
            self.assertEqual(m.observe(data,sf),MODEL)
            report,files=m.run(data,sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(report["visualNoteCount"],4)
            self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
            self.assertEqual(m.decode(files["target."+tf],tf),MODEL)
            self.assertEqual(m.decode(files["returned."+sf],sf),MODEL)

    def test_native_slots_and_projection(self):
        for fmt in m.pub.FORMATS:
            parts,projected,rows=m.project(m.encode(MODEL,fmt),fmt)
            self.assertEqual(rows,MODEL["visualNotes"])
            self.assertEqual(m.previous.observe(projected,fmt),m.primary(MODEL))
            slots={k:p for _,_,rows in m.previous.native_slots(parts,fmt) for k,p in rows}
            p=slots["cell","omi-table-A",0,0,0]
            direct=[m.source(n,fmt,("cell",)) for n in p]
            kinds=[m.base.classify(n,fmt) for n in direct if n is not None]
            self.assertEqual([k for k in kinds if k],["citation","citation","note"])
            cap=slots["caption","omi-figure-A"]
            native=[n for n in cap if m.is_note(n,fmt)]
            self.assertEqual(len(native),1)
            if fmt=="epub":
                self.assertEqual(native[0].get("href"),"#"+notes[1])
                self.assertIn(m.ATTRIBUTE,native[0].attrib)
            else:
                self.assertEqual(native[0].tag,"Endnote")
                self.assertEqual(native[0].get("EndnoteTextRange"),"r-"+notes[1])
                self.assertEqual(native[0].find("Properties/Label/KeyValuePair").get("Key"),m.KEY)
                foot=next(n for n in direct if n is not None and n.tag=="Footnote")
                self.assertTrue(len(foot.findall(m.PARA)))
            _,_,events,order=m.body_events(parts,fmt)
            self.assertFalse(any(kind=="note" for values in events.values() for _,kind,_ in values))

    def test_invalid_model(self):
        for update in (dict(slot=["caption","missing"]),dict(offset=True),dict(offset=999),
                       dict(noteId="missing"),dict(slot=["cell","omi-table-A",0,1,0])):
            changed=copy.deepcopy(MODEL)
            changed["visualNotes"][0].update(update)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"epub")
        changed=copy.deepcopy(MODEL)
        changed["visualNotes"][1]["noteId"]=changed["visualNotes"][0]["noteId"]
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")
        changed=copy.deepcopy(MODEL)
        changed["visualNotes"].reverse()
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")

    def test_epub_binding(self):
        data=m.encode(MODEL,"epub")
        def bad_target(root):
            n=next(n for n in root.iter(m.H+"a") if m.ATTRIBUTE in n.attrib)
            n.set("href","#absent")
        def bad_position(root):
            n=next(n for n in root.iter(m.H+"a") if m.ATTRIBUTE in n.attrib)
            g=json.loads(n.get(m.ATTRIBUTE))
            g["offset"]+=1
            n.set(m.ATTRIBUTE,m.bib.structured.dump(g))
        def missing(root):
            n=next(n for n in root.iter(m.H+"a") if m.ATTRIBUTE in n.attrib)
            n.attrib.pop(m.ATTRIBUTE)
        for edit in (bad_target,bad_position,missing):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,m.base.TEXT,edit),"epub")

    def test_idml_binding(self):
        data=m.encode(MODEL,"idml")
        paths=m.base.inventory(m.pub.read_members(data),"idml")[0]
        path=next(p for p in paths if any(n.tag=="Footnote" and n.find("Properties/Label/KeyValuePair") is not None
                     for n in m.notes.parse(m.pub.read_members(data)[p]).iter()))
        def bad_metadata(root):
            n=next(n for n in root.iter("Footnote") if n.find("Properties/Label/KeyValuePair") is not None)
            pair=n.find("Properties/Label/KeyValuePair")
            g=json.loads(pair.get("Value"))
            g["projectionIndex"]=255
            pair.set("Value",m.bib.structured.dump(g))
        def missing_metadata(root):
            n=next(n for n in root.iter("Footnote") if n.find("Properties/Label/KeyValuePair") is not None)
            n.remove(n.find("Properties"))
        for edit in (bad_metadata,missing_metadata):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,path,edit),"idml")
        def broken_endnote(root):
            n=root.find(".//EndnoteRange")
            n.set("Self","r-missing")
        with self.assertRaises(m.body.ReviewError):
            m.decode(edit_part(data,m.base.END,broken_endnote),"idml")

    def test_empty_and_partial_inventory(self):
        changed=copy.deepcopy(previous.MODEL)
        changed.update(profile=m.MODEL,visualNotes=[])
        for fmt in m.pub.FORMATS:
            self.assertEqual(m.encode(changed,fmt),m.previous.encode(previous.MODEL,fmt))
            self.assertEqual(m.observe(m.encode(changed,fmt),fmt),changed)
        partial=copy.deepcopy(MODEL)
        partial["visualNotes"]=partial["visualNotes"][2:]
        for fmt in m.pub.FORMATS:
            self.assertEqual(m.observe(m.encode(partial,fmt),fmt),partial)

if __name__=="__main__":
    unittest.main()
