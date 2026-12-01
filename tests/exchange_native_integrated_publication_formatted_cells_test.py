import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_publication_table_spans_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_formatted_cells",ROOT/"scripts/run-exchange-integrated-publication-formatted-cells.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def run(text,*marks):
    return dict(text=text,marks=list(marks))

MODEL=copy.deepcopy(previous.MODEL)
MODEL.update(profile=m.MODEL,cellParagraphs=[
    dict(tableId="omi-table-A",row=0,column=0,paragraphs=[[run("Fej","bold"),run("léc","italic")]]),
    dict(tableId="omi-table-A",row=1,column=0,paragraphs=[[run("Á","bold","italic")],[],[run("😀","underline")]]),
    dict(tableId="omi-table-A",row=1,column=2,paragraphs=[[run("20","superscript"),run("26","subscript")]]),
    dict(tableId="omi-table-A",row=1,column=3,paragraphs=[[],[]]),
    dict(tableId="omi-table-A",row=3,column=1,paragraphs=[[run("adat")]])])

def edit_part(data,path,edit):
    parts=m.pub.read_members(data)
    root=m.notes.parse(parts[path])
    edit(root)
    parts[path]=m.pub.xml_bytes(root)
    return m.pub.office.archive(parts.items())

class IntegratedPublicationFormattedCellTest(unittest.TestCase):
    def test_roundtrip(self):
        for sf,tf in (("epub","idml"),("idml","epub")):
            data=m.encode(MODEL,sf)
            self.assertEqual(m.decode(data,sf),MODEL)
            self.assertEqual(m.observe(data,sf),MODEL)
            report,files=m.run(data,sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(report["formattedCellCount"],5)
            self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
            self.assertEqual(m.decode(files["target."+tf],tf),MODEL)
            self.assertEqual(m.decode(files["returned."+sf],sf),MODEL)

    def test_native_shapes_and_projection(self):
        for fmt in m.pub.FORMATS:
            parts,projected,rows=m.project(m.encode(MODEL,fmt),fmt)
            self.assertEqual(rows,MODEL["cellParagraphs"])
            self.assertEqual(m.previous.observe(projected,fmt),m.primary(MODEL))
            if fmt=="epub":
                root=m.notes.parse(parts[m.base.TEXT])
                n=root.find(".//"+m.H+"table")
                head=n.find(m.H+"thead/"+m.H+"tr/"+m.H+"th")
                self.assertEqual(head.get("colspan"),"2")
                self.assertEqual(head.find(m.H+"p/"+m.H+"b").text,"Fej")
                cell=n.find(m.H+"tbody/"+m.H+"tr/"+m.H+"td")
                self.assertEqual(len(cell),3)
                self.assertEqual(cell.get("rowspan"),"2")
                self.assertEqual(cell[2].find(m.H+"u").text,"😀")
            else:
                root=m.notes.parse(parts[m.base.story_path(previous.previous.owners[0])])
                cells={c.get("Name"):c for c in root.find(".//Table").findall("Cell")}
                cell=cells["0:1"]
                self.assertEqual(cell.get("RowSpan"),"2")
                self.assertEqual(len(cell),3)
                self.assertEqual(cell[0][0].get("FontStyle"),"Bold Italic")
                self.assertEqual(cell[2][0].get("Underline"),"true")
                self.assertEqual(cell[2][0].findtext("Content"),"😀")
                self.assertEqual(cells["2:1"][0][0].get("Position"),"Superscript")

    def test_invalid_model(self):
        for update in (dict(tableId="missing"),dict(row=True),dict(column=1),
                       dict(paragraphs=[]),dict(paragraphs=[[run("wrong")]]),
                       dict(paragraphs=[[run("Fejléc","superscript","subscript")]]),
                       dict(paragraphs=[[run("Fej","bold"),run("léc","bold")]])):
            changed=copy.deepcopy(MODEL)
            changed["cellParagraphs"][0].update(update)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"epub")
        changed=copy.deepcopy(MODEL)
        changed["cellParagraphs"].reverse()
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")

    def test_epub_tampering(self):
        data=m.encode(MODEL,"epub")
        def bad_style(root):
            root.find(".//"+m.H+"th/"+m.H+"p").set("style","color:red")
        def mixed(root):
            root.find(".//"+m.H+"th").text="unexpected"
        def nested(root):
            p=root.find(".//"+m.H+"th/"+m.H+"p")
            m.ET.SubElement(p,m.H+"table")
        for edit in (bad_style,mixed,nested):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,m.base.TEXT,edit),"epub")

    def test_idml_tampering(self):
        data=m.encode(MODEL,"idml")
        path=m.base.story_path(previous.previous.owners[0])
        def bad_style(root):
            root.find(".//Table/Cell/"+m.PARA+"/"+m.CHAR).set("FontStyle","Light")
        def extra(root):
            ch=root.find(".//Table/Cell/"+m.PARA+"/"+m.CHAR)
            m.ET.SubElement(ch,"Br")
        def bad_paragraph(root):
            root.find(".//Table/Cell/"+m.PARA).set("AppliedParagraphStyle","other")
        for edit in (bad_style,extra,bad_paragraph):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,path,edit),"idml")

    def test_empty_inventory(self):
        changed=copy.deepcopy(previous.MODEL)
        changed.update(profile=m.MODEL,cellParagraphs=[])
        for fmt in m.pub.FORMATS:
            self.assertEqual(m.encode(changed,fmt),m.previous.encode(previous.MODEL,fmt))
            self.assertEqual(m.observe(m.encode(changed,fmt),fmt),changed)

if __name__=="__main__":
    unittest.main()
