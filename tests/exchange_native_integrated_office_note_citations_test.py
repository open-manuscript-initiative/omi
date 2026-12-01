import copy
import importlib.util
import json
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
import exchange_native_integrated_office_roundtrip_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("note_citations_office",ROOT/"scripts/run-exchange-integrated-office-note-citations.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

MODEL=copy.deepcopy(previous.MODEL)
targets=MODEL["citations"][0]["targets"]
other=MODEL["citations"][1]["targets"][0]
MODEL.update(profile=m.MODEL,noteCitations=[
    dict(noteId="f1",paragraph=1,offset=3,targets=list(targets),label="[A]"),
    dict(noteId="f1",paragraph=1,offset=3,targets=[other],label="[B]"),
    dict(noteId="f1",paragraph=2,offset=0,targets=[other],label="[C]"),
    dict(noteId="e1",paragraph=1,offset=7,targets=[other],label="[D]")])

def edit_part(data,fmt,path,edit):
    parts=m.read(data,fmt)
    root=m.base.parse(parts[path])
    edit(root)
    parts[path]=m.bib.base.xml(root)
    return m.base.office.archive(parts.items())

class OfficeNoteCitationTest(unittest.TestCase):
    def test_both_routes(self):
        for sf,tf in (("docx","odt"),("odt","docx")):
            data=m.encode(MODEL,sf)
            self.assertEqual(m.decode(data,sf),MODEL)
            self.assertEqual(m.observe(data,sf),MODEL)
            report,files=m.run(data,sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(report["noteCitationCount"],4)
            self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
            self.assertEqual(m.observe(files["target."+tf],tf),MODEL)
            self.assertEqual(m.observe(files["returned."+sf],sf),MODEL)
            self.assertEqual(report["logicalCitationOrder"],[
                dict(scope=k,index=i) for k,i in (("body",1),("note",1),("note",2),("note",3),
                                                  ("body",2),("note",4),("body",3))])
            self.assertEqual(report["artifacts"]["source"],m.ref.digest(data))

    def test_native_field_inventory_and_projection(self):
        for fmt in m.base.FORMATS:
            parts,projected,calls=m.project(m.encode(MODEL,fmt),fmt)
            self.assertEqual(m.reconstruct(m.base.decode(projected,fmt),calls),MODEL)
            self.assertEqual(m.base.observe(projected,fmt),previous.MODEL)
            if fmt=="docx":
                p=m.base.parse(parts["word/footnotes.xml"])
                fields=list(p.iter(m.W+"fldSimple"))
                self.assertEqual([m.bib.parse_instruction(n.get(m.W+"instr")) for n in fields],
                                 [c["targets"] for c in MODEL["noteCitations"][:3]])
            else:
                self.assertIn(m.SIDE,parts)
                self.assertEqual(len(m.base.parse(parts[m.SIDE])),4)
                root=m.base.parse(parts["content.xml"])
                marks=[n for note in root.iter(m.T+"note-body") for n in note.iter(m.T+"bibliography-mark")]
                self.assertEqual(len(marks),sum(len(c["targets"]) for c in MODEL["noteCitations"]))

    def test_equal_offsets_unicode_and_empty_paragraph(self):
        changed=copy.deepcopy(MODEL)
        changed["noteCitations"][:2]=reversed(changed["noteCitations"][:2])
        changed["notes"][0]["paragraphs"][0]=[dict(text="Á😀Z",marks=["bold"])]
        changed["noteCitations"][0]["offset"]=2
        changed["noteCitations"][1]["offset"]=3
        for fmt in m.base.FORMATS:
            self.assertEqual(m.observe(m.encode(changed,fmt),fmt),changed)
            self.assertEqual(m.compare(MODEL,changed)["outcome"],"fail")

    def test_invalid_model(self):
        for values in (dict(noteId="absent"),dict(paragraph=True),dict(offset=999),
                       dict(targets=["Absent"]),dict(targets=[other,other]),dict(label="")):
            changed=copy.deepcopy(MODEL);changed["noteCitations"][0].update(values)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"docx")

    def test_odt_group_adjacency_and_context(self):
        data=m.encode(MODEL,"odt")
        def bad_offset(root):
            root[0].set("offset","999")
        with self.assertRaises(m.body.ReviewError):
            m.decode(edit_part(data,"odt",m.SIDE,bad_offset),"odt")
        def interrupt(root):
            p=next(p for note in root.iter(m.T+"note-body") for p in note if p.find(m.T+"bibliography-mark") is not None)
            n=p.find(m.T+"bibliography-mark")
            n.tail="interruption"
        with self.assertRaises(m.body.ReviewError):
            m.decode(edit_part(data,"odt","content.xml",interrupt),"odt")
        parts=m.read(data,"odt");parts.pop(m.SIDE)
        with self.assertRaises(m.body.ReviewError):
            m.decode(m.base.office.archive(parts.items()),"odt")

    def test_word_unknown_field_and_package_inventory(self):
        data=m.encode(MODEL,"docx")
        def bad_field(root):
            root.find(".//"+m.W+"fldSimple").set(m.W+"instr"," INCLUDETEXT unknown ")
        with self.assertRaises(m.body.ReviewError):
            m.decode(edit_part(data,"docx","word/footnotes.xml",bad_field),"docx")
        def bad_attr(root):
            root.find(".//"+m.W+"fldSimple").set("extra","unsupported")
        with self.assertRaises(m.body.ReviewError):
            m.decode(edit_part(data,"docx","word/footnotes.xml",bad_attr),"docx")
        parts=m.read(data,"docx");parts["extra.xml"]=b"<extra/>"
        with self.assertRaises(m.body.ReviewError):
            m.decode(m.base.office.archive(parts.items()),"docx")

if __name__=="__main__":
    unittest.main()
