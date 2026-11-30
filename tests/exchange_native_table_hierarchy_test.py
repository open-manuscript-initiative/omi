import importlib.util
import unittest
from pathlib import Path
from exchange_native_body_test import docx,jats
from exchange_native_table_topology_test import odt_table,orow,ocell

spec=importlib.util.spec_from_file_location("hierarchy",Path(__file__).resolve().parents[1]/"scripts/observe-exchange-table-hierarchy.py")
h=importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)

def word(inner="inner",bold="1"):
    return docx(body='<w:tbl><w:tr><w:tc><w:p><w:pPr><w:bidi/></w:pPr><w:r><w:rPr><w:b w:val="'+bold+'"/><w:i/><w:lang w:val="hu" w:bidi="ar-SA"/><w:rtl/></w:rPr><w:t>outer</w:t><w:tab/></w:r></w:p><w:tbl><w:tr><w:tc><w:p><w:r><w:t>'+inner+'</w:t></w:r></w:p></w:tc></w:tr></w:tbl><w:p><w:r><w:t>after</w:t></w:r></w:p></w:tc></w:tr></w:tbl>')

def odt_nested():
    return odt_table(orow('<table:table-cell><text:p xml:lang="hu">before<text:span text:style-name="Strong">bold</text:span>after</text:p><table:table table:name="Nested">'+orow(ocell("inner"))+'</table:table><text:p>end</text:p></table:table-cell>'))

def jats_nested():
    return jats(body='<table-wrap id="wrap"><table id="outer"><tbody><tr><td>before<bold xml:lang="de">bold<italic>italic</italic></bold><table id="inner"><tr><th>inner</th></tr></table>after</td></tr></tbody></table></table-wrap>')

def texts(cell):
    return [e["text"] for e in cell["content"] if e["kind"]=="text"]

class HierarchyTest(unittest.TestCase):
    def test_nested_tables_have_parent_cell_and_order(self):
        for fmt,data in [("docx",word()),("odt",odt_nested()),("jats",jats_nested())]:
            with self.subTest(fmt=fmt):
                a=h.observe(data,fmt)
                self.assertEqual(len(a["tables"]),2)
                self.assertEqual(a["tables"][1]["parentTableIndex"],0)
                self.assertEqual(a["tables"][1]["parentCellIndex"],0)
                self.assertEqual(a["cells"][1]["tableIndex"],1)
                self.assertNotIn("inner",texts(a["cells"][0]))
                self.assertEqual(texts(a["cells"][1]),["inner"])
                self.assertEqual([e["tableIndex"] for e in a["cells"][0]["content"] if e["kind"]=="nested-table"],[1])

    def test_word_direct_marks_language_and_direction(self):
        a=h.observe(word(),"docx")
        e=next(e for e in a["cells"][0]["content"] if e["kind"]=="run-start")
        self.assertEqual(e["properties"],dict(b=True,i=True,rtl=True,language=dict(val="hu",bidi="ar-SA")))
        self.assertEqual(texts(a["cells"][0]),["outer","after"])
        self.assertTrue(any(e["kind"]=="control" and e["name"]=="tab" for e in a["cells"][0]["content"]))
        self.assertTrue(any(e["kind"]=="paragraph-property" and e["name"]=="bidi" for e in a["cells"][0]["content"]))

    def test_word_false_mark_preserved(self):
        a=h.observe(word(bold="0"),"docx")
        e=next(e for e in a["cells"][0]["content"] if e["kind"]=="run-start")
        self.assertIs(e["properties"]["b"],False)

    def test_odt_style_reference_and_text_order(self):
        a=h.observe(odt_nested(),"odt")
        self.assertEqual(texts(a["cells"][0]),["before","bold","after","end"])
        e=next(e for e in a["cells"][0]["content"] if e["kind"]=="inline-start")
        self.assertEqual(e["style"],"Strong")
        self.assertIn("STYLE_CASCADE_NOT_RESOLVED",a["diagnostics"])

    def test_jats_nested_marks_preserve_order_and_header(self):
        a=h.observe(jats_nested(),"jats")
        events=a["cells"][0]["content"]
        self.assertEqual(texts(a["cells"][0]),["before","bold","italic","after"])
        self.assertEqual([(e["kind"],e["name"]) for e in events if e["kind"] in ("inline-start","inline-end")],
                         [("inline-start","bold"),("inline-start","italic"),("inline-end","italic"),("inline-end","bold")])
        self.assertTrue(a["cells"][1]["header"])

    def test_three_level_nesting_and_sibling_tables(self):
        a=h.observe(jats(body='<table><tr><td><table><tr><td><table><tr><td>x</td></tr></table></td></tr></table><table><tr><td>y</td></tr></table></td></tr></table>'),"jats")
        self.assertEqual([t["parentTableIndex"] for t in a["tables"]],[None,0,1,0])
        self.assertEqual([t["parentCellIndex"] for t in a["tables"]],[None,0,1,0])

    def test_odt_group_and_repeat_are_not_expanded(self):
        a=h.observe(odt_table('<table:table-header-rows>'+orow(ocell("x",'table:number-columns-repeated="2"'))+'</table:table-header-rows>'),"odt")
        self.assertEqual(a["cells"][0]["rowGroup"],"table-header-rows")
        self.assertEqual(a["cells"][0]["columnRepeat"],"2")
        self.assertIn("REPEATED_CELL_HIERARCHY_NOT_EXPANDED",a["diagnostics"])

    def test_compare_changes_without_full_equivalence(self):
        a=h.observe(word(),"docx")
        b=h.observe(word(inner="changed"),"docx")
        self.assertEqual(h.compare(a,b)["observedDifferences"],["cells"])
        self.assertEqual(h.compare(a,a)["outcome"],"indeterminate")
        self.assertEqual(h.compare(a,h.observe(odt_nested(),"odt"))["diagnostics"],["INCOMPATIBLE_OBSERVATION_SCOPE"])

    def test_duplicate_native_id_diagnostic(self):
        a=h.observe(jats(body='<table id="same"><tr><td>x</td></tr></table><table id="same"><tr><td>y</td></tr></table>'),"jats")
        self.assertIn("DUPLICATE_NATIVE_ID",a["diagnostics"])

    def test_table_count_bounded(self):
        data=jats(body='<table><tr><td>x</td></tr></table>'*257)
        with self.assertRaisesRegex(h.native.body.ReviewError,"RESOURCE_LIMIT"):
            h.observe(data,"jats")

if __name__=="__main__":
    unittest.main()
