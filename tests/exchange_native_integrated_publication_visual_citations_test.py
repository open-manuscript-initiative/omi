import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_publication_cell_figures_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_visual_citations",ROOT/"scripts/run-exchange-integrated-publication-visual-citations.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

MODEL=copy.deepcopy(previous.MODEL)
targets=[r["id"] for r in MODEL["bibliography"]]
def call(slot,offset,label,ids=None):
    return dict(slot=slot,offset=offset,targets=ids or targets[:2],label=label)
MODEL.update(profile=m.MODEL,visualCitations=[
    call(["caption","omi-figure-A"],0,"[1]"),
    call(["caption","omi-figure-E"],5,"[2]",targets[-1:]),
    call(["cell","omi-table-A",0,0,0],2,"[3]"),
    call(["cell","omi-table-A",0,0,0],2,"[4]",targets[-1:]),
    call(["cell","omi-table-A",1,0,1],0,"[5]"),
    call(["cell","omi-table-E",1,0,2],1,"[6]")])

def edit_part(data,path,edit):
    parts=m.pub.read_members(data)
    root=m.notes.parse(parts[path])
    edit(root)
    parts[path]=m.pub.xml_bytes(root)
    return m.pub.office.archive(parts.items())

class IntegratedPublicationVisualCitationTest(unittest.TestCase):
    def test_roundtrip(self):
        for sf,tf in (("epub","idml"),("idml","epub")):
            data=m.encode(MODEL,sf)
            self.assertEqual(m.decode(data,sf),MODEL)
            self.assertEqual(m.observe(data,sf),MODEL)
            report,files=m.run(data,sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(report["visualCitationCount"],6)
            self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
            self.assertEqual(m.decode(files["target."+tf],tf),MODEL)
            self.assertEqual(m.decode(files["returned."+sf],sf),MODEL)

    def test_native_slots_and_projection(self):
        for fmt in m.pub.FORMATS:
            parts,projected,rows=m.project(m.encode(MODEL,fmt),fmt)
            self.assertEqual(rows,MODEL["visualCitations"])
            self.assertEqual(m.previous.observe(projected,fmt),m.primary(MODEL))
            slots={k:p for _,_,rows in m.native_slots(parts,fmt) for k,p in rows}
            p=slots["cell","omi-table-A",0,0,0]
            self.assertEqual(len([n for n in p.iter() if m.is_call(n,fmt)]),2)
            cap=slots["caption","omi-figure-E"]
            self.assertEqual(len([n for n in cap.iter() if m.is_call(n,fmt)]),1)
            if fmt=="idml":
                design=m.notes.parse(parts[m.base.DESIGN])
                links=[n for n in design.findall("Hyperlink") if n.get("Source","").startswith(m.SOURCE)]
                self.assertEqual(len(links),6)
                self.assertEqual([n.findtext("Properties/Destination") for n in links],
                                 [m.bib.base.PREFIX+c["targets"][0] for c in MODEL["visualCitations"]])

    def test_invalid_model(self):
        for update in (dict(slot=["caption","missing"]),dict(offset=True),dict(offset=999),
                       dict(targets=["u999999"]),dict(targets=[targets[0],targets[0]]),dict(label="")):
            changed=copy.deepcopy(MODEL)
            changed["visualCitations"][0].update(update)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"epub")
        changed=copy.deepcopy(MODEL)
        changed["visualCitations"].reverse()
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")

    def test_epub_binding(self):
        data=m.encode(MODEL,"epub")
        def bad_target(root):
            n=next(n for n in root.iter(m.H+"a") if m.ATTRIBUTE in n.attrib)
            n.set("href","#u999999")
        def bad_label(root):
            n=next(n for n in root.iter(m.H+"a") if m.ATTRIBUTE in n.attrib)
            n.text="[changed]"
        for edit in (bad_target,bad_label):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,m.base.TEXT,edit),"epub")

    def test_idml_binding(self):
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

    def test_empty_inventory(self):
        changed=copy.deepcopy(previous.MODEL)
        changed.update(profile=m.MODEL,visualCitations=[])
        for fmt in m.pub.FORMATS:
            self.assertEqual(m.encode(changed,fmt),m.previous.encode(previous.MODEL,fmt))
            self.assertEqual(m.observe(m.encode(changed,fmt),fmt),changed)

if __name__=="__main__":
    unittest.main()
