import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_publication_figures_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_spans",ROOT/"scripts/run-exchange-integrated-publication-table-spans.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

MODEL=copy.deepcopy(previous.MODEL)
MODEL["tables"][0].update(headerRows=1,rows=[
    ["Fejléc","","Év","Jel"],
    ["Á😀","","2026",""],
    ["","","2027",""],
    ["alsó","adat","",""]])
MODEL.update(profile=m.MODEL,tableSpans=[
    dict(tableId="omi-table-A",row=0,column=0,rowSpan=1,columnSpan=2),
    dict(tableId="omi-table-A",row=1,column=0,rowSpan=2,columnSpan=2),
    dict(tableId="omi-table-A",row=1,column=3,rowSpan=2,columnSpan=1),
    dict(tableId="omi-table-A",row=3,column=2,rowSpan=1,columnSpan=2)])

def edit_part(data,path,edit):
    parts=m.pub.read_members(data)
    root=m.notes.parse(parts[path])
    edit(root)
    parts[path]=m.pub.xml_bytes(root)
    return m.pub.office.archive(parts.items())

class IntegratedPublicationSpanTest(unittest.TestCase):
    def test_roundtrip(self):
        for sf,tf in (("epub","idml"),("idml","epub")):
            data=m.encode(MODEL,sf)
            self.assertEqual(m.decode(data,sf),MODEL)
            self.assertEqual(m.observe(data,sf),MODEL)
            report,files=m.run(data,sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(report["spanCount"],4)
            self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
            self.assertEqual(m.decode(files["target."+tf],tf),MODEL)
            self.assertEqual(m.decode(files["returned."+sf],sf),MODEL)

    def test_native_shapes_and_projection(self):
        for fmt in m.pub.FORMATS:
            parts,projected,rows=m.project(m.encode(MODEL,fmt),fmt)
            self.assertEqual(rows,MODEL["tableSpans"])
            self.assertEqual(m.previous.observe(projected,fmt),m.primary(MODEL))
            if fmt=="epub":
                root=m.notes.parse(parts[m.base.TEXT])
                table=root.find(".//"+m.H+"table")
                head=table.find(m.H+"thead/"+m.H+"tr/"+m.H+"th")
                self.assertEqual(head.get("colspan"),"2")
                tr=table.findall(m.H+"tbody/"+m.H+"tr")
                self.assertEqual([len(x) for x in tr],[3,1,3])
                self.assertEqual(tr[0][0].get("rowspan"),"2")
                self.assertEqual(tr[0][0].get("colspan"),"2")
                self.assertEqual(tr[1][0].text,"2027")
            else:
                root=m.notes.parse(parts[m.base.story_path(previous.owners[0])])
                n=root.find(".//Table")
                cells={c.get("Name"):c for c in n.findall("Cell")}
                self.assertEqual(len(cells),10)
                self.assertEqual(cells["0:1"].get("RowSpan"),"2")
                self.assertEqual(cells["0:1"].get("ColumnSpan"),"2")
                self.assertNotIn("1:2",cells)
                self.assertEqual(cells["2:2"].findtext(m.PARA+"/"+m.CHAR+"/Content"),"2027")

    def test_invalid_span_model(self):
        for update in (dict(tableId="missing"),dict(row=True),dict(column=-1),dict(rowSpan=2),
                       dict(columnSpan=5),dict(rowSpan=1,columnSpan=1)):
            changed=copy.deepcopy(MODEL)
            changed["tableSpans"][0].update(update)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"epub")
        changed=copy.deepcopy(MODEL)
        changed["tables"][0]["rows"][1][1]="would be lost"
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")
        changed=copy.deepcopy(MODEL)
        changed["tableSpans"].insert(2,dict(tableId="omi-table-A",row=1,column=1,rowSpan=1,columnSpan=2))
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")

    def test_epub_tampering(self):
        data=m.encode(MODEL,"epub")
        def invalid(root):
            root.find(".//"+m.H+"th").set("rowspan","2")
        def extra(root):
            root.find(".//"+m.H+"td").set("style","color:red")
        def out_of_range(root):
            root.find(".//"+m.H+"td").set("colspan","33")
        for edit in (invalid,extra,out_of_range):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,m.base.TEXT,edit),"epub")

    def test_idml_tampering(self):
        data=m.encode(MODEL,"idml")
        path=m.base.story_path(previous.owners[0])
        def duplicate(root):
            table=root.find(".//Table")
            table.append(copy.deepcopy(table.find("Cell")))
        def missing(root):
            table=root.find(".//Table")
            table.remove(table.findall("Cell")[-1])
        def size(root):
            root.find(".//Table/Column").set("SingleColumnWidth","101")
        for edit in (duplicate,missing,size):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,path,edit),"idml")

    def test_empty_inventory(self):
        changed=copy.deepcopy(previous.MODEL)
        changed.update(profile=m.MODEL,tableSpans=[])
        for fmt in m.pub.FORMATS:
            self.assertEqual(m.encode(changed,fmt),m.previous.encode(previous.MODEL,fmt))
            self.assertEqual(m.observe(m.encode(changed,fmt),fmt),changed)

if __name__=="__main__":
    unittest.main()
