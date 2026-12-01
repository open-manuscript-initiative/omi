import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_publication_note_citations_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_tables",ROOT/"scripts/run-exchange-integrated-publication-tables.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

MODEL=copy.deepcopy(previous.MODEL)
owners=[r["id"] for r in MODEL["records"]]
MODEL.update(profile=m.MODEL,tables=[
    dict(id="omi-table-A",after=owners[0],headerRows=1,rows=[["Cím","Év"],["Á😀","2026"],["","&<>"]]),
    dict(id="omi-table-B",after=owners[0],headerRows=0,rows=[["második"]]),
    dict(id="omi-table-C",after=owners[-1],headerRows=0,rows=[["utolsó"]])])

def edit_part(data,path,edit):
    parts=m.pub.read_members(data)
    root=m.notes.parse(parts[path])
    edit(root)
    parts[path]=m.pub.xml_bytes(root)
    return m.pub.office.archive(parts.items())

class IntegratedPublicationTableTest(unittest.TestCase):
    def test_roundtrip(self):
        for sf,tf in (("epub","idml"),("idml","epub")):
            data=m.encode(MODEL,sf)
            self.assertEqual(m.decode(data,sf),MODEL)
            self.assertEqual(m.observe(data,sf),MODEL)
            report,files=m.run(data,sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(report["tableCount"],3)
            self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
            self.assertEqual(m.decode(files["target."+tf],tf),MODEL)
            self.assertEqual(m.decode(files["returned."+sf],sf),MODEL)

    def test_native_shape_and_projection(self):
        for fmt in m.pub.FORMATS:
            parts,projected,tables=m.project(m.encode(MODEL,fmt),fmt)
            self.assertEqual(tables,MODEL["tables"])
            self.assertEqual(m.previous.observe(projected,fmt),previous.MODEL)
            if fmt=="epub":
                root=m.notes.parse(parts[m.base.TEXT])
                node=root.find(".//"+m.H+"table")
                self.assertEqual(len(node.findall(m.H+"thead/"+m.H+"tr/"+m.H+"th")),2)
                self.assertEqual(len(node.findall(m.H+"tbody/"+m.H+"tr")),2)
            else:
                root=m.notes.parse(parts[m.base.story_path(owners[0])])
                node=root.find(".//Table")
                self.assertEqual(node.get("HeaderRowCount"),"1")
                self.assertEqual(node.get("BodyRowCount"),"2")
                self.assertEqual([c.get("Name") for c in node.findall("Cell")],
                                 ["0:0","1:0","0:1","1:1","0:2","1:2"])

    def test_invalid_model(self):
        for update in (dict(id="bad"),dict(after="absent"),dict(headerRows=True),dict(headerRows=3),
                       dict(rows=[["a"],["b","c"]]),dict(rows=[["a\nb"]]),dict(rows=[["x"]*33])):
            changed=copy.deepcopy(MODEL)
            changed["tables"][0].update(update)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"epub")
        changed=copy.deepcopy(MODEL)
        changed["tables"][1]["id"]=changed["tables"][0]["id"]
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")

    def test_epub_unsupported_markup(self):
        data=m.encode(MODEL,"epub")
        def colspan(root):
            root.find(".//"+m.H+"td").set("colspan","2")
        def scope(root):
            root.find(".//"+m.H+"th").set("scope","row")
        for edit in (colspan,scope):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,m.base.TEXT,edit),"epub")

    def test_idml_unsupported_markup(self):
        data=m.encode(MODEL,"idml")
        path=m.base.story_path(owners[0])
        def span(root):
            root.find(".//Table/Cell").set("ColumnSpan","2")
        def tracks(root):
            root.find(".//Table/Column").set("SingleColumnWidth","100")
        def count(root):
            root.find(".//Table").set("ColumnCount","999999")
        for edit in (span,tracks,count):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,path,edit),"idml")

    def test_empty_inventory(self):
        changed=copy.deepcopy(MODEL)
        changed["tables"]=[]
        for fmt in m.pub.FORMATS:
            self.assertEqual(m.encode(changed,fmt),m.previous.encode(previous.MODEL,fmt))
            self.assertEqual(m.observe(m.encode(changed,fmt),fmt),changed)

if __name__=="__main__":
    unittest.main()
