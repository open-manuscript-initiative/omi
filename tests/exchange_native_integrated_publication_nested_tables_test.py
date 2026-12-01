import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_publication_formatted_cells_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_nested_tables",ROOT/"scripts/run-exchange-integrated-publication-nested-tables.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def run(text,*marks):
    return dict(text=text,marks=list(marks))

def entry(parent,r,c,after,ident,grid,header=0,spans=None,paragraphs=None):
    return dict(parentTableId=parent,row=r,column=c,afterParagraph=after,
                table=dict(id=ident,headerRows=header,rows=grid),
                tableSpans=spans or [],cellParagraphs=paragraphs or [])

MODEL=copy.deepcopy(previous.MODEL)
MODEL.update(profile=m.MODEL,nestedTables=[
    entry("omi-table-A",0,0,0,"omi-table-D",[["előtte"]]),
    entry("omi-table-A",1,0,1,"omi-table-E",[["belső",""],["Á😀","adat"]],1,
          [dict(tableId="omi-table-E",row=0,column=0,rowSpan=1,columnSpan=2)],
          [dict(tableId="omi-table-E",row=1,column=0,paragraphs=[[run("Á","bold")],[],[run("😀","italic")]])]),
    entry("omi-table-E",1,0,2,"omi-table-F",[["mélyebb"]]),
    entry("omi-table-A",1,0,1,"omi-table-G",[["második"]]),
    entry("omi-table-A",1,0,3,"omi-table-H",[["utána"]])])

def edit_part(data,path,edit):
    parts=m.pub.read_members(data)
    root=m.notes.parse(parts[path])
    edit(root)
    parts[path]=m.pub.xml_bytes(root)
    return m.pub.office.archive(parts.items())

class IntegratedPublicationNestedTableTest(unittest.TestCase):
    def test_roundtrip(self):
        for sf,tf in (("epub","idml"),("idml","epub")):
            data=m.encode(MODEL,sf)
            self.assertEqual(m.decode(data,sf),MODEL)
            self.assertEqual(m.observe(data,sf),MODEL)
            report,files=m.run(data,sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(report["nestedTableCount"],5)
            self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
            self.assertEqual(m.decode(files["target."+tf],tf),MODEL)
            self.assertEqual(m.decode(files["returned."+sf],sf),MODEL)

    def test_native_shapes_and_projection(self):
        for fmt in m.pub.FORMATS:
            parts,projected,rows=m.project(m.encode(MODEL,fmt),fmt)
            self.assertEqual(rows,MODEL["nestedTables"])
            self.assertEqual(m.previous.observe(projected,fmt),m.primary(MODEL))
            if fmt=="epub":
                root=m.notes.parse(parts[m.base.TEXT])
                node=root.find(".//"+m.H+"table[@id='omi-table-E']")
                self.assertEqual(node.find(m.H+"thead/"+m.H+"tr/"+m.H+"th").get("colspan"),"2")
                cell=node.find(m.H+"tbody/"+m.H+"tr/"+m.H+"td")
                self.assertEqual([x.tag for x in cell],[m.H+"p",m.H+"p",m.H+"table",m.H+"p"])
                self.assertEqual(cell[2].get("id"),"omi-table-F")
                self.assertEqual(cell[3].find(m.H+"i").text,"😀")
            else:
                root=m.notes.parse(parts[m.base.story_path(previous.previous.previous.owners[0])])
                node=root.find(".//Table[@Self='omi-table-E']")
                self.assertEqual(node.find("Cell[@Name='0:0']").get("ColumnSpan"),"2")
                cell=node.find("Cell[@Name='0:1']")
                self.assertEqual(len(cell),4)
                self.assertEqual(cell[2].find(m.CHAR+"/Table").get("Self"),"omi-table-F")
                self.assertEqual(cell[3][0].get("FontStyle"),"Italic")

    def test_invalid_parent_order_and_depth(self):
        for update in (dict(parentTableId="missing"),dict(row=True),dict(column=1),dict(afterParagraph=2)):
            changed=copy.deepcopy(MODEL)
            changed["nestedTables"][0].update(update)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"epub")
        changed=copy.deepcopy(MODEL)
        changed["nestedTables"][1]["table"]["id"]="omi-table-A"
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")
        changed=copy.deepcopy(MODEL)
        changed["nestedTables"][3:5]=reversed(changed["nestedTables"][3:5])
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"idml")
        changed=copy.deepcopy(MODEL)
        changed["nestedTables"][2]["cellParagraphs"]=[dict(tableId="omi-table-F",row=0,column=0,paragraphs=[[run("mélyebb")]])]
        changed["nestedTables"].insert(3,entry("omi-table-F",0,0,1,"omi-table-I",[["negyedik"]],paragraphs=[
            dict(tableId="omi-table-I",row=0,column=0,paragraphs=[[run("negyedik")]])]))
        self.assertEqual(m.decode(m.encode(changed,"epub"),"epub"),changed)
        changed["nestedTables"].insert(4,entry("omi-table-I",0,0,1,"omi-table-J",[["ötödik"]]))
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed,"epub")

    def test_epub_tampering(self):
        data=m.encode(MODEL,"epub")
        def bad_span(root):
            node=root.find(".//"+m.H+"table[@id='omi-table-E']")
            node.find(m.H+"thead/"+m.H+"tr/"+m.H+"th").set("rowspan","2")
        def extra(root):
            root.find(".//"+m.H+"table[@id='omi-table-E']").set("style","color:red")
        def bad_host(root):
            table=root.find(".//"+m.H+"table[@id='omi-table-A']")
            cell=table.find(m.H+"thead/"+m.H+"tr/"+m.H+"th")
            for child in list(cell):
                if child.tag==m.H+"p":
                    cell.remove(child)
        for edit in (bad_span,extra,bad_host):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,m.base.TEXT,edit),"epub")

    def test_idml_tampering(self):
        data=m.encode(MODEL,"idml")
        path=m.base.story_path(previous.previous.previous.owners[0])
        def bad_span(root):
            root.find(".//Table[@Self='omi-table-E']/Cell[@Name='0:0']").set("RowSpan","2")
        def extra(root):
            root.find(".//Table[@Self='omi-table-F']").set("ColumnCount","2")
        def bad_style(root):
            root.find(".//Table[@Self='omi-table-E']/Cell[@Name='0:1']/"+m.PARA+"/"+m.CHAR).set("FontStyle","Light")
        for edit in (bad_span,extra,bad_style):
            with self.assertRaises(m.body.ReviewError):
                m.decode(edit_part(data,path,edit),"idml")

    def test_empty_inventory(self):
        changed=copy.deepcopy(previous.MODEL)
        changed.update(profile=m.MODEL,nestedTables=[])
        for fmt in m.pub.FORMATS:
            self.assertEqual(m.encode(changed,fmt),m.previous.encode(previous.MODEL,fmt))
            self.assertEqual(m.observe(m.encode(changed,fmt),fmt),changed)

if __name__=="__main__":
    unittest.main()
