import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_publication_roundtrip_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("note_citations_publication",ROOT/"scripts/run-exchange-integrated-publication-note-citations.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

MODEL=copy.deepcopy(previous.MODEL)
targets=[r["id"] for r in MODEL["bibliography"]]
f,e=[n["id"] for n in MODEL["notes"][:2]]
MODEL.update(profile=m.MODEL,noteCitations=[
    dict(noteId=f,paragraph=1,offset=0,targets=targets[:2],label="[A]"),
    dict(noteId=f,paragraph=1,offset=0,targets=targets[-1:],label="[B]"),
    dict(noteId=e,paragraph=1,offset=0,targets=targets[:1],label="[C]"),
    dict(noteId=e,paragraph=2,offset=0,targets=targets[-1:],label="[D]")])

def edit_part(data,path,edit):
    parts=m.pub.read_members(data)
    root=m.notes.parse(parts[path])
    edit(root)
    parts[path]=m.pub.xml_bytes(root)
    return m.pub.office.archive(parts.items())

class PublicationNoteCitationTest(unittest.TestCase):
    def test_both_routes(self):
        for sf,tf in (("epub","idml"),("idml","epub")):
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
                dict(scope=k,index=i) for k,i in (("body",1),("note",1),("note",2),("body",2),("note",3),("note",4),("body",3))])
            self.assertEqual(report["artifacts"]["source"],m.pub.ref.digest(data))

    def test_native_links_and_projection(self):
        for fmt in m.pub.FORMATS:
            parts,projected,calls=m.project(m.encode(MODEL,fmt),fmt)
            self.assertEqual(calls,MODEL["noteCitations"])
            self.assertEqual(m.base.observe(projected,fmt),previous.MODEL)
            if fmt=="idml":
                design=m.notes.parse(parts[m.base.DESIGN])
                links=[n for n in design.findall("Hyperlink") if n.get("Source","").startswith(m.SOURCE)]
                self.assertEqual(len(links),4)
                self.assertEqual([n.findtext("Properties/Destination") for n in links],
                                 [m.bib.base.PREFIX+c["targets"][0] for c in calls])
                end=m.notes.parse(parts[m.base.END])
                self.assertTrue(any(n.tag==m.ET.ProcessingInstruction and n.text=="ACE 4" for n in end.iter()))
            else:
                root=m.notes.parse(parts[m.base.TEXT])
                links=[n for n in root.iter(m.H+"a") if m.ATTRIBUTE in n.attrib]
                self.assertEqual(len(links),4)

    def test_unicode_marks_order_and_note_only_targets(self):
        changed=copy.deepcopy(MODEL)
        changed["notes"][0]["paragraphs"][0]["runs"]=[dict(text="Á😀Z",marks=["bold"])]
        changed["noteCitations"][:2]=reversed(changed["noteCitations"][:2])
        changed["noteCitations"][0]["offset"]=2
        changed["noteCitations"][1]["offset"]=2
        changed["citations"]=[]
        changed["callOrder"]=[dict(kind="note",index=i) for i in range(1,len(changed["notes"])+1)]
        for fmt in m.pub.FORMATS:
            self.assertEqual(m.observe(m.encode(changed,fmt),fmt),changed)

    def test_invalid_owner_offsets_targets_and_order(self):
        for update in (dict(noteId="absent"),dict(paragraph=True),dict(offset=999),
                       dict(targets=["u999999"]),dict(targets=[targets[0],targets[0]]),dict(label="")):
            changed=copy.deepcopy(MODEL);changed["noteCitations"][0].update(update)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"epub")
        changed=copy.deepcopy(MODEL);changed["noteCitations"].reverse()
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"epub")

    def test_epub_metadata_binding_and_unknown_content(self):
        data=m.encode(MODEL,"epub")
        def bad_target(root):
            n=next(n for n in root.iter(m.H+"a") if m.ATTRIBUTE in n.attrib)
            n.set("href","#u999999")
        def bad_digest(root):
            n=next(n for n in root.iter(m.H+"a") if m.ATTRIBUTE in n.attrib)
            n.text="[changed]"
        for edit in (bad_target,bad_digest):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,m.base.TEXT,edit),"epub")

    def test_idml_relationship_and_extra_parts(self):
        data=m.encode(MODEL,"idml")
        def bad_link(root):
            n=next(n for n in root.findall("Hyperlink") if n.get("Source","").startswith(m.SOURCE))
            n.find("Properties/Destination").text="omi-biblio-absent"
        def missing_link(root):
            n=next(n for n in root.findall("Hyperlink") if n.get("Source","").startswith(m.SOURCE))
            root.remove(n)
        for edit in (bad_link,missing_link):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,m.base.DESIGN,edit),"idml")
        parts=m.pub.read_members(data);parts["extra.xml"]=b"<extra/>"
        with self.assertRaises(m.body.ReviewError):
            m.decode(m.pub.office.archive(parts.items()),"idml")

if __name__=="__main__":
    unittest.main()
