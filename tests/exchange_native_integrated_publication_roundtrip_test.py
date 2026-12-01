import copy
import importlib.util
import json
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
import exchange_native_publication_mixed_note_roundtrip_test as previous
import exchange_native_publication_grouped_citation_roundtrip_test as group

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("integrated_pub",ROOT/"scripts/run-exchange-integrated-publication-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

MODEL=copy.deepcopy(group.EXPECTED)
MODEL.update(profile=m.MODEL,notes=copy.deepcopy(previous.expected()["notes"]))
# Use the bibliography fixture's two body records; position both note
# classes at the existing equal-offset citation calls.
for i,n in enumerate(MODEL["notes"]):
    n["offset"]=2 if i<2 else 0
MODEL["callOrder"]=[dict(kind=k,index=i) for k,i in (
    ("citation",1),("note",1),("citation",2),("note",2),("note",3),("citation",3),("note",4))]

def mutate(data,path,edit):
    parts=m.pub.read_members(data)
    root=m.notes.parse(parts[path])
    edit(root)
    parts[path]=m.pub.xml_bytes(root)
    return m.pub.office.archive(parts.items())

class IntegratedPublicationTest(unittest.TestCase):
    def test_both_routes(self):
        for sf,tf in (("epub","idml"),("idml","epub")):
            source=m.encode(MODEL,sf)
            self.assertEqual(m.decode(source,sf),MODEL)
            self.assertEqual(m.observe(source,sf),MODEL)
            report,files=m.run(source,sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
            self.assertEqual(m.observe(files["target."+tf],tf),MODEL)
            self.assertEqual(m.observe(files["returned."+sf],sf),MODEL)
            self.assertEqual(report["artifacts"]["source"],m.pub.ref.digest(source))

    def test_independent_bibliography_projection(self):
        for fmt,entries in (("epub",group.EPUB),("idml",group.IDML)):
            _,_,(_,b)=m.split(m.encode(MODEL,fmt),fmt)
            native=group.archive(entries)
            self.assertEqual(m.bib.decode(b,fmt),m.bib.decode(native,fmt))
            a=m.pub.read_members(native)
            observed=m.pub.read_members(b)
            self.assertEqual(set(a),set(observed))
            for path in a:
                if path=="mimetype":
                    self.assertEqual(a[path],observed[path])
                else:
                    self.assertTrue(m.pub.same(m.notes.parse(a[path]),m.notes.parse(observed[path])),path)

    def test_native_mixed_order(self):
        other=copy.deepcopy(MODEL)
        other["callOrder"][:2]=reversed(other["callOrder"][:2])
        for fmt in m.pub.FORMATS:
            a=m.observe(m.encode(MODEL,fmt),fmt)
            b=m.observe(m.encode(other,fmt),fmt)
            self.assertEqual(m.components(a),m.components(b))
            self.assertNotEqual(a["callOrder"],b["callOrder"])
            self.assertEqual(m.compare(a,b)["outcome"],"fail")

    def test_extra_content_and_package_parts(self):
        for fmt in m.pub.FORMATS:
            source=m.encode(MODEL,fmt)
            path=m.TEXT if fmt=="epub" else m.story_path(MODEL["records"][0]["id"])
            def edit(root):
                slot=root.find(m.H+"body/"+m.H+"p") if fmt=="epub" else m.bib.base.range_node(root)
                ET.SubElement(slot,"unexpected")
            with self.assertRaises(m.body.ReviewError):
                m.decode(mutate(source,path,edit),fmt)
            parts=m.pub.read_members(source)
            parts["extra.xml"]=b"<extra/>"
            with self.assertRaises(m.body.ReviewError):
                m.decode(m.pub.office.archive(parts.items()),fmt)

    def test_broken_note_and_citation_links(self):
        source=m.encode(MODEL,"epub")
        def edit(root):
            a=next(a for a in root.findall(m.H+"body/"+m.H+"p/"+m.H+"a") if a.get(m.E+"type")=="noteref")
            a.set("href","#absent")
        with self.assertRaises(m.body.ReviewError):
            m.decode(mutate(source,m.TEXT,edit),"epub")
        source=m.encode(MODEL,"idml")
        def edit(root):
            root.find("Hyperlink/Properties/Destination").text="omi-biblio-absent"
        with self.assertRaises(m.body.ReviewError):
            m.decode(mutate(source,m.DESIGN,edit),"idml")

    def test_invalid_model_order_and_group(self):
        for edit in (lambda x:x["callOrder"].pop(),
                     lambda x:x["callOrder"][0].update(index=True),
                     lambda x:x["citations"][0].update(targets=["u000099"]),
                     lambda x:x["bibliography"][0].update(id=x["records"][0]["id"])):
            changed=copy.deepcopy(MODEL);edit(changed)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"epub")

if __name__=="__main__":
    unittest.main()
