import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_office_formatted_visual_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("office_hierarchy",ROOT/"scripts/run-exchange-integrated-office-hierarchical-tables.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def p(value="",*marks):
    return dict(kind="paragraph",runs=[dict(text=value,marks=list(marks))] if value else [])

def cell(row,column,rs,cs,blocks):
    return dict(row=row,column=column,rowSpan=rs,columnSpan=cs,blocks=blocks)

def nested(ident="tblInner"):
    return dict(kind="table",table=dict(id=ident,rowCount=2,columnCount=2,cells=[
        cell(0,0,1,2,[p("X","bold"),p("Y")]),
        cell(1,0,1,1,[p("Z","underline")]),
        cell(1,1,1,1,[p()])]))

def model(all_notes=False):
    x=previous.model(all_notes)
    x["tables"][0]["cells"][2]["text"]="B after"
    x.update(profile=m.MODEL,cellBlocks=[dict(tableId="tbl1",row=1,column=1,
        blocks=[p("B","italic"),p(),nested(),p(" after","bold")])])
    return x

PAYLOADS=previous.PAYLOADS

class OfficeHierarchyTest(unittest.TestCase):
    def test_both_routes(self):
        for all_notes in (False,True):
            x=model(all_notes)
            for sf,tf in (("docx","odt"),("odt","docx")):
                with self.subTest(sf=sf,all_notes=all_notes):
                    source=m.encode(x,sf,PAYLOADS)
                    self.assertEqual(m.decode(source,sf),(x,PAYLOADS))
                    self.assertEqual(m.observe(source,sf),(x,PAYLOADS))
                    report,files=m.run(source,sf,tf)
                    self.assertEqual(report["fixtureOutcome"],"pass")
                    self.assertEqual(report["coverage"],"incomplete")
                    self.assertEqual(json.loads(files["intermediate.json"])["document"],x)
                    self.assertEqual(m.observe(files["target."+tf],tf),(x,PAYLOADS))
                    self.assertEqual(m.observe(files["returned."+sf],sf),(x,PAYLOADS))

    def test_native_parent_and_lexical_projection(self):
        x=model()
        for fmt in m.base.FORMATS:
            source=m.encode(x,fmt,PAYLOADS)
            _,projected,rows=m.project(source,fmt)
            self.assertEqual(rows,x["cellBlocks"])
            self.assertEqual(m.rich.observe(projected,fmt),(m.primary(x),PAYLOADS))
            self.assertEqual(m.native_grids(source,fmt)["tbl1"]["cells"][2]["text"],"B\n\n after")
            self.assertEqual(m.native_grids(source,fmt)["tblInner"]["cells"][0]["text"],"X\nY")
            m.hierarchy_evidence(source,fmt,x)
        self.assertEqual(m.table_inventory(x)[0],[dict(id="tbl1",parent=None),dict(id="tblInner",parent=("tbl1",1,1))])

    def test_multiple_nesting_and_order(self):
        x=model()
        blocks=x["cellBlocks"][0]["blocks"]
        blocks[2]["table"]["cells"][0]["blocks"].insert(1,nested("tblDeep"))
        blocks.insert(3,nested("tblSibling"))
        for fmt in m.base.FORMATS:
            self.assertEqual(m.observe(m.encode(x,fmt,PAYLOADS),fmt),(x,PAYLOADS))
        y=copy.deepcopy(x)
        b=y["cellBlocks"][0]["blocks"]
        b[2],b[3]=b[3],b[2]
        self.assertEqual(m.compare((x,PAYLOADS),(y,PAYLOADS))["outcome"],"fail")

    def test_invalid_depth_grid_and_ids(self):
        for edit in (lambda t:t.update(id="tbl1"),
                     lambda t:t["cells"][0].update(columnSpan=3),
                     lambda t:t["cells"].pop(),
                     lambda t:t["cells"][0].update(row=True)):
            x=model();edit(x["cellBlocks"][0]["blocks"][2]["table"])
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"docx",PAYLOADS)
        x=model()
        b=x["cellBlocks"][0]["blocks"][2]
        for i in range(4):
            n=nested("tblDepth"+str(i))
            b["table"]["cells"][0]["blocks"].insert(1,n)
            b=n
        with self.assertRaisesRegex(m.body.ReviewError,"TABLE_NESTING_LIMIT"):
            m.encode(x,"odt",PAYLOADS)

    def test_invalid_slot_text_and_final_paragraph(self):
        for edit in (lambda x:x["cellBlocks"][0].update(row=True),
                     lambda x:x["cellBlocks"][0].update(column=0),
                     lambda x:x["cellBlocks"][0]["blocks"][0]["runs"][0].update(text="Wrong"),
                     lambda x:x["cellBlocks"][0]["blocks"][0]["runs"][0].update(marks=["superscript","subscript"]),
                     lambda x:x["cellBlocks"][0]["blocks"].append(nested("tblLast")),
                     lambda x:x["cellBlocks"].append(copy.deepcopy(x["cellBlocks"][0]))):
            x=model();edit(x)
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"docx",PAYLOADS)

    def test_native_tampering_and_old_profile(self):
        for fmt in m.base.FORMATS:
            x=model()
            source=m.encode(x,fmt,PAYLOADS)
            parts=m.visual.read_parts(source,fmt)
            root=m.base.parse(parts[m.base.path(fmt)])
            tag=m.W+"tbl" if fmt=="docx" else m.TB+"table"
            n=next(n for n in root.iter(tag) if n.get(m.X+"id")=="tblInner")
            n.set("unexpected","value")
            parts[m.base.path(fmt)]=m.base.base.xml(root)
            with self.assertRaises(m.body.ReviewError):
                m.decode(m.base.office.archive(parts.items()),fmt)
            with self.assertRaises(m.rich.body.ReviewError):
                m.rich.decode(source,fmt)
            y=copy.deepcopy(previous.model())
            y.update(profile=m.MODEL,cellBlocks=[])
            self.assertEqual(m.observe(m.encode(y,fmt,PAYLOADS),fmt),(y,PAYLOADS))

if __name__=="__main__":
    unittest.main()
