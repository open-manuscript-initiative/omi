import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_web_formatted_visual_test as previous
from exchange_native_integrated_web_assets_test import ASSETS

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("hierarchical",ROOT/"scripts/run-exchange-integrated-web-hierarchical-tables.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def p(value="",*marks):
    return dict(kind="paragraph",runs=[dict(text=value,marks=list(marks))] if value else [])

def cell(blocks,header=False,rs=1,cs=1):
    return dict(blocks=blocks,header=header,rowSpan=rs,columnSpan=cs)

def nested(ident="nested1"):
    return dict(kind="table",table=dict(id=ident,caption=[dict(text="Inner",marks=["italic"])],groups=[
        dict(section="tbody",rows=[[cell([p("X","bold"),p("Y")],cs=2)],[cell([p("Z")]),cell([p()])]])]))

MODEL=copy.deepcopy(previous.MODEL)
MODEL.update(profile=m.MODEL,cellBlocks=[dict(slot=["table1","cell",2,1,2],blocks=[p("B","italic"),p(),nested(),p(" after")])])
MODEL["tables"][0]["groups"][1]["rows"][0][1]["text"]="B after"

JATS=previous.JATS.replace(b"<td>B</td>",b'<td><p><italic>B</italic></p><p></p><table-wrap id="nested1"><caption><p><italic>Inner</italic></p></caption><table><tbody><tr><td colspan="2"><p><bold>X</bold></p><p>Y</p></td></tr><tr><td><p>Z</p></td><td><p></p></td></tr></tbody></table></table-wrap><p> after</p></td>')
HTML=previous.HTML.replace(b"<td>B</td>",b'<td><p><i>B</i></p><p></p><table id="nested1"><caption><i>Inner</i></caption><tbody><tr><td colspan="2"><p><b>X</b></p><p>Y</p></td></tr><tr><td><p>Z</p></td><td><p></p></td></tr></tbody></table><p> after</p></td>')

class HierarchicalTablesTest(unittest.TestCase):
    def test_native_both_routes_and_asset_bytes(self):
        for doc,sf,tf in ((JATS,"jats","html"),(HTML,"html","jats")):
            with self.subTest(sf=sf):
                self.assertEqual(m.decode(doc,sf),MODEL)
                self.assertEqual(m.observe(doc,sf),MODEL)
                report,files=m.run(m.pack(doc,sf,ASSETS),sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(len(report["forward"]["checks"]),16)
                self.assertEqual(json.loads(files["intermediate.json"])["document"],MODEL)
                for raw,fmt in ((files["target.zip"],tf),(files["returned.zip"],sf)):
                    actual,model,payloads,_=m.unpack(raw,fmt)
                    self.assertEqual(model,MODEL)
                    self.assertEqual(m.observe(actual,fmt),MODEL)
                    self.assertEqual(payloads,ASSETS)

    def test_projection_and_parent_scope(self):
        for doc,fmt in ((JATS,"jats"),(HTML,"html")):
            projected,rows=m.project(doc,fmt)
            self.assertEqual(rows,MODEL["cellBlocks"])
            self.assertEqual(m.rich.observe(projected,fmt),m.primary(MODEL))
            self.assertEqual(m.direct_text(rows[0]["blocks"]),"B after")
        self.assertEqual(m.hierarchy_model(MODEL),[
            dict(id="table1",parentTableIndex=None,parentCellOrdinal=None),
            dict(id="nested1",parentTableIndex=0,parentCellOrdinal=2)])
        m.hierarchy_evidence(JATS,MODEL)

    def test_multiple_depths_and_sibling_order(self):
        x=copy.deepcopy(MODEL)
        t=x["cellBlocks"][0]["blocks"][2]["table"]
        t["groups"][0]["rows"][0][0]["blocks"].append(nested("nested2"))
        x["cellBlocks"][0]["blocks"].append(nested("nested3"))
        for fmt in m.base.FORMATS:
            self.assertEqual(m.observe(m.encode(x,fmt),fmt),x)
        y=copy.deepcopy(x)
        y["cellBlocks"][0]["blocks"][2],y["cellBlocks"][0]["blocks"][-1]=y["cellBlocks"][0]["blocks"][-1],y["cellBlocks"][0]["blocks"][2]
        self.assertEqual(m.compare(x,y)["outcome"],"fail")

    def test_invalid_identity_grid_and_depth(self):
        for update in (lambda t:t.update(id="table1"),
                       lambda t:t.update(id="figure1"),
                       lambda t:t["groups"][0]["rows"][0][0].update(columnSpan=3),
                       lambda t:t["groups"][0]["rows"][1][0].update(rowSpan=2)):
            x=copy.deepcopy(MODEL);update(x["cellBlocks"][0]["blocks"][2]["table"])
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"jats")
        x=copy.deepcopy(MODEL)
        b=x["cellBlocks"][0]["blocks"][2]
        for i in range(5):
            n=nested("deep"+str(i))
            b["table"]["groups"][0]["rows"][0][0]["blocks"].append(n)
            b=n
        with self.assertRaisesRegex(m.body.ReviewError,"TABLE_NESTING_LIMIT"):
            m.encode(x,"html")

    def test_invalid_slots_and_lexical_content(self):
        for update in (lambda x:x["cellBlocks"][0].update(slot=["table1","cell",2,1,1]),
                       lambda x:x["cellBlocks"][0].update(slot=["table1","cell",True,1,2]),
                       lambda x:x["cellBlocks"][0]["blocks"][0]["runs"][0].update(text="wrong"),
                       lambda x:x["cellBlocks"].append(copy.deepcopy(x["cellBlocks"][0])),
                       lambda x:x["cellBlocks"][0]["blocks"][0]["runs"][0].update(marks=["superscript","subscript"])):
            x=copy.deepcopy(MODEL);update(x)
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"jats")

    def test_unsupported_native_structure_and_old_codec(self):
        for doc,fmt in ((JATS.replace(b"<p> after</p>",b"<p id='bad'> after</p>"),"jats"),
                        (JATS.replace(b'<table-wrap id="nested1">',b'<table-wrap id="nested1" extra="bad">'),"jats"),
                        (HTML.replace(b"<p> after</p>",b"unwrapped"),"html"),
                        (HTML.replace(b"<p></p><table",b"<p></p>tail<table"),"html")):
            with self.subTest(fmt=fmt),self.assertRaises(m.body.ReviewError):
                m.decode(doc,fmt)
        with self.assertRaises(m.rich.body.ReviewError):
            m.rich.decode(JATS,"jats")

if __name__=="__main__":
    unittest.main()
