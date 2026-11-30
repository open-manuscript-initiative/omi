import importlib.util
import unittest
from pathlib import Path
from exchange_native_body_test import docx,jats,archive,MANIFEST,m
from exchange_native_tables_media_test import word_table,jats_media,obs

spec=importlib.util.spec_from_file_location("grid",Path(__file__).resolve().parents[1]/"scripts/reconstruct-exchange-table-grid.py")
grid=importlib.util.module_from_spec(spec)
spec.loader.exec_module(grid)

def odt_table(rows):
    xml='<office:document-content xmlns:office="'+m.O[1:-1]+'" xmlns:text="'+m.T[1:-1]+'" xmlns:table="'+obs.TB[1:-1]+'"><office:body><office:text><table:table table:name="T">'+rows+'</table:table></office:text></office:body></office:document-content>'
    return archive([("mimetype",m.ODT_TYPE),("content.xml",xml),("META-INF/manifest.xml",MANIFEST)])

def jtable(rows):
    return jats(body='<table-wrap id="t"><table>'+rows+'</table></table-wrap>')

def word_raw(rows):
    return docx(body='<w:tbl><w:tblGrid><w:gridCol/><w:gridCol/></w:tblGrid>'+rows+'</w:tbl>')

def wcell(props="",text=""):
    return '<w:tc><w:tcPr>'+props+'</w:tcPr><w:p><w:r><w:t>'+text+'</w:t></w:r></w:p></w:tc>'

def wrow(cells):
    return '<w:tr>'+cells+'</w:tr>'

def orow(cells,attrs=""):
    return '<table:table-row '+attrs+'>'+cells+'</table:table-row>'

def ocell(text="",attrs=""):
    return '<table:table-cell '+attrs+'><text:p>'+text+'</text:p></table:table-cell>'

COVER='<table:covered-table-cell/>'

class NativeGridTest(unittest.TestCase):
    def test_word_resolves_horizontal_and_vertical_span(self):
        result=grid.reconstruct(word_table(),"docx")
        self.assertEqual(result["outcome"],"resolved-within-scope")
        self.assertEqual(result["tables"][0]["grid"],dict(rowCount=2,columnCount=2,cells=[dict(row=0,column=0,rowSpan=2,columnSpan=2,text="Merged")]))

    def test_word_orphan_and_mismatched_continuation(self):
        a=word_raw(wrow(wcell('<w:gridSpan w:val="2"/><w:vMerge/>')))
        b=word_raw(wrow(wcell('<w:gridSpan w:val="2"/><w:vMerge w:val="restart"/>'))+wrow(wcell('<w:vMerge/>')+wcell()))
        for data,code in [(a,"WORD_ORPHAN_VERTICAL_MERGE"),(b,"WORD_MERGE_SPAN_MISMATCH")]:
            result=grid.reconstruct(data,"docx")
            self.assertEqual(result["outcome"],"invalid")
            self.assertIn(code,result["tables"][0]["diagnostics"])

    def test_word_missing_grid_or_offset_never_claims_resolved(self):
        result=grid.reconstruct(docx(body='<w:tbl>'+wrow(wcell())+'</w:tbl>'),"docx")
        self.assertEqual(result["outcome"],"indeterminate")
        data=word_raw('<w:tr><w:trPr><w:gridBefore w:val="1"/></w:trPr>'+wcell()+'</w:tr>')
        self.assertIn("WORD_GRID_OFFSETS_NOT_ASSESSED",grid.reconstruct(data,"docx")["diagnostics"])

    def test_odt_covered_cells_and_explicit_spans(self):
        rows=orow(ocell("Merged",'table:number-columns-spanned="2" table:number-rows-spanned="2"')+COVER)+orow(COVER+COVER)
        result=grid.reconstruct(odt_table(rows),"odt")
        self.assertEqual(result["outcome"],"resolved-within-scope")
        self.assertEqual(result["tables"][0]["grid"],grid.reconstruct(word_table(),"docx")["tables"][0]["grid"])

    def test_odt_repetition_expansion(self):
        data=odt_table(orow(ocell("x",'table:number-columns-repeated="3"'),'table:number-rows-repeated="2"'))
        g=grid.reconstruct(data,"odt")["tables"][0]["grid"]
        self.assertEqual((g["rowCount"],g["columnCount"],len(g["cells"])),(2,3,6))
        self.assertEqual(g["cells"][-1]["column"],2)

    def test_odt_overlap_or_orphan_or_missing_covered_cell(self):
        cases=[(orow(COVER),"ODT_ORPHAN_COVERED_CELL"),
               (orow(ocell("a",'table:number-columns-spanned="2"')),"ODT_MISSING_COVERED_CELL"),
               (orow(ocell("a",'table:number-columns-spanned="2"')+ocell("b")),"OVERLAPPING_CELLS")]
        for rows,code in cases:
            result=grid.reconstruct(odt_table(rows),"odt")
            self.assertEqual(result["outcome"],"invalid")
            self.assertIn(code,result["tables"][0]["diagnostics"])

    def test_jats_rowspan_and_headers(self):
        result=grid.reconstruct(jats_media(),"jats")
        self.assertEqual(result["outcome"],"resolved-within-scope")
        g=result["tables"][0]["grid"]
        self.assertEqual((g["rowCount"],g["columnCount"]),(3,2))
        self.assertTrue(g["cells"][0]["header"])
        self.assertEqual((g["cells"][-1]["row"],g["cells"][-1]["column"]),(2,1))

    def test_jats_rowspan_cannot_cross_distinct_same_kind_groups(self):
        data=jtable('<tbody><tr><td rowspan="2">a</td></tr></tbody><tbody><tr><td>b</td></tr></tbody>')
        result=grid.reconstruct(data,"jats")
        self.assertEqual(result["outcome"],"invalid")
        self.assertIn("JATS_SPAN_CROSSES_ROW_GROUP",result["tables"][0]["diagnostics"])

    def test_jats_overlapping_rectangle_and_out_of_bounds(self):
        cases=[('<tr><td>a</td><td rowspan="2">b</td></tr><tr><td colspan="2">c</td></tr>',"OVERLAPPING_CELLS"),
               ('<tr><td rowspan="2">x</td></tr>',"SPAN_OUTSIDE_GRID")]
        for rows,code in cases:
            result=grid.reconstruct(jtable(rows),"jats")
            self.assertEqual(result["outcome"],"invalid")
            self.assertIn(code,result["tables"][0]["diagnostics"])

    def test_nested_table_does_not_claim_resolved_topology(self):
        data=jtable('<tr><td><table><tr><td>x</td></tr></table></td></tr>')
        result=grid.reconstruct(data,"jats")
        self.assertEqual(result["outcome"],"indeterminate")
        self.assertIn("NESTED_TABLE_STRUCTURE_NOT_ASSESSED",result["diagnostics"])

    def test_repetition_resource_bound(self):
        data=odt_table(orow(ocell("x",'table:number-columns-repeated="256"'),'table:number-rows-repeated="256"'))
        result=grid.reconstruct(data,"odt")
        self.assertEqual(result["outcome"],"indeterminate")
        self.assertIn("GRID_RESOURCE_LIMIT",result["tables"][0]["diagnostics"])

    def test_positional_cross_format_comparison_only(self):
        a=grid.reconstruct(word_table(),"docx")
        b=grid.reconstruct(jtable('<tr><td rowspan="2" colspan="2">Merged</td></tr><tr/>'),"jats")
        result=grid.compare(a,b)
        self.assertTrue(result["observedGeometryAndTextEqual"])
        self.assertEqual(result["outcome"],"indeterminate")
        c=grid.reconstruct(jtable('<tr><td rowspan="2" colspan="2">Changed</td></tr><tr/>'),"jats")
        self.assertFalse(grid.compare(a,c)["observedGeometryAndTextEqual"])

if __name__=="__main__":
    unittest.main()
