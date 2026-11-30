import hashlib
import importlib.util
import unittest
from pathlib import Path
from exchange_native_body_test import docx, odt, jats, archive, MANIFEST, m

spec = importlib.util.spec_from_file_location("observe_media", Path(__file__).resolve().parents[1]/"scripts/observe-exchange-tables-media.py")
obs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(obs)

def word_table(value="Merged"):
    def tc(text, props=""):
        return '<w:tc><w:tcPr>'+props+'</w:tcPr><w:p><w:r><w:t>'+text+'</w:t></w:r></w:p></w:tc>'
    return docx(body='<w:tbl><w:tblGrid><w:gridCol/><w:gridCol/></w:tblGrid><w:tr>'+tc(value,'<w:gridSpan w:val="2"/><w:vMerge w:val="restart"/>')+'</w:tr><w:tr>'+tc('','<w:gridSpan w:val="2"/><w:vMerge/>')+'</w:tr></w:tbl>')

def word_media(blob=b"synthetic-media", target="media/image.png", mode="Internal"):
    rels='<Relationships xmlns="'+obs.REL[1:-1]+'"><Relationship Id="r1" Type="'+obs.R[1:-1]+'/image" Target="'+target+'" TargetMode="'+mode+'"/></Relationships>'
    drawing='<w:p w14:paraId="AA11"><w:r><w:drawing><wp:inline xmlns:wp="'+obs.WP[1:-1]+'" xmlns:a="'+obs.A[1:-1]+'" xmlns:r="'+obs.R[1:-1]+'"><wp:docPr id="1" name="Image" descr="Alt"/><a:graphic><a:blip r:embed="r1"/></a:graphic></wp:inline></w:drawing></w:r></w:p>'
    caption='<w:p w14:paraId="AA12"><w:pPr><w:pStyle w:val="Caption"/></w:pPr><w:r><w:t>Figure 1</w:t></w:r></w:p>'
    return docx(body=drawing+caption,extra=[("word/_rels/document.xml.rels",rels),("word/media/image.png",blob)])

def odt_media(blob=b"synthetic-media", target="Pictures/image.png"):
    xml='<office:document-content xmlns:office="'+m.O[1:-1]+'" xmlns:text="'+m.T[1:-1]+'" xmlns:table="'+obs.TB[1:-1]+'" xmlns:draw="'+obs.D[1:-1]+'" xmlns:svg="'+obs.SVG[1:-1]+'" xmlns:xlink="'+obs.XL[1:-1]+'" office:version="1.3"><office:body><office:text><table:table table:name="Table1"><table:table-row table:number-rows-repeated="2"><table:table-cell table:number-columns-spanned="2" table:number-rows-spanned="2"><text:p>Cell</text:p></table:table-cell><table:covered-table-cell/></table:table-row></table:table><text:p xml:id="p"><draw:frame draw:name="Image1"><draw:image xlink:href="'+target+'"/><svg:title>Title</svg:title><svg:desc>Alt</svg:desc></draw:frame></text:p></office:text></office:body></office:document-content>'
    return archive([("mimetype",m.ODT_TYPE),("content.xml",xml),("META-INF/manifest.xml",MANIFEST),("Pictures/image.png",blob)])

def jats_media():
    return ('<article xmlns:xlink="'+obs.XL[1:-1]+'"><body><table-wrap id="t1"><caption><p>Table caption</p></caption><table><thead><tr><th colspan="2">Header</th></tr></thead><tbody><tr><td rowspan="2">A</td><td>B</td></tr><tr><td>C</td></tr></tbody></table></table-wrap><fig id="f1"><caption><p>Figure caption</p></caption><alt-text>Alt</alt-text><graphic xlink:href="https://example.invalid/figure.png"/></fig></body></article>').encode()

class TableMediaTest(unittest.TestCase):
    def test_word_grid_span_and_vertical_merge_markers(self):
        report=obs.observe(word_table(),"docx")
        table=report["tables"][0]
        self.assertEqual(table["declaredGridColumns"],2)
        self.assertEqual(table["rows"][0][0],dict(text="Merged",columnSpan=2,verticalMerge="restart"))
        self.assertEqual(table["rows"][1][0]["verticalMerge"],"continue")
        self.assertIn("WORD_VERTICAL_MERGE_TOPOLOGY_NOT_RESOLVED",report["diagnostics"])

    def test_word_media_digest_and_caption_candidate(self):
        report=obs.observe(word_media(),"docx")
        self.assertEqual(report["media"][0]["digest"],"sha256:"+hashlib.sha256(b"synthetic-media").hexdigest())
        self.assertEqual(report["media"][0]["alternativeText"],"Alt")
        self.assertEqual(report["captions"][0]["association"],"unresolved-style-candidate")

    def test_word_external_relationship_not_read(self):
        report=obs.observe(word_media(target="https://example.invalid/a.png",mode="External"),"docx")
        self.assertIsNone(report["media"][0]["digest"])
        self.assertIn("UNSUPPORTED_MEDIA_RELATIONSHIP",report["diagnostics"])

    def test_word_traversal_target_not_read(self):
        report=obs.observe(word_media(target="media/../document.xml"),"docx")
        self.assertIsNone(report["media"][0]["digest"])
        self.assertIn("UNSUPPORTED_MEDIA_TARGET",report["diagnostics"])

    def test_odt_spans_repetitions_and_covered_cells(self):
        report=obs.observe(odt_media(),"odt")
        row=report["tables"][0]["rows"][0]
        self.assertEqual(row["repeated"],2)
        self.assertEqual(row["cells"][0]["columnSpan"],2)
        self.assertEqual(row["cells"][0]["rowSpan"],2)
        self.assertTrue(row["cells"][1]["covered"])
        self.assertEqual(report["media"][0]["title"],"Title")
        self.assertEqual(report["media"][0]["digest"],"sha256:"+hashlib.sha256(b"synthetic-media").hexdigest())

    def test_odt_missing_or_remote_media(self):
        for target,code in [("Pictures/missing.png","MISSING_MEDIA_PART"),("https://example.invalid/x","UNSUPPORTED_MEDIA_TARGET")]:
            report=obs.observe(odt_media(target=target),"odt")
            self.assertIsNone(report["media"][0]["digest"])
            self.assertIn(code,report["diagnostics"])

    def test_jats_table_headers_spans_and_caption_association(self):
        report=obs.observe(jats_media(),"jats")
        table=report["tables"][0]
        self.assertEqual(table["caption"],"Table caption")
        self.assertTrue(table["rows"][0]["cells"][0]["header"])
        self.assertEqual(table["rows"][1]["cells"][0]["rowSpan"],2)
        self.assertEqual(report["captions"][0],dict(nativeId="f1",text="Figure caption",association="figure"))
        self.assertEqual(report["media"][0]["alternativeText"],"Alt")
        self.assertIsNone(report["media"][0]["digest"])

    def test_invalid_span_rejected(self):
        data=jats(body='<table-wrap id="t"><table><tr><td rowspan="9999">x</td></tr></table></table-wrap>')
        with self.assertRaisesRegex(obs.body.ReviewError,"INVALID_OR_UNSUPPORTED_SPAN"):
            obs.observe(data,"jats")

    def test_changed_media_or_table_identified_without_equivalence_claim(self):
        a=obs.observe(word_media(),"docx")
        b=obs.observe(word_media(blob=b"changed"),"docx")
        self.assertEqual(obs.compare_observations(a,b)["observedDifferences"],["media"])
        self.assertEqual(obs.compare_observations(a,a)["outcome"],"indeterminate")
        self.assertEqual(obs.compare_observations(obs.observe(word_table(),"docx"),obs.observe(word_table("changed"),"docx"))["observedDifferences"],["tables"])

    def test_all_observations_are_partial_and_digest_bound(self):
        for fmt,data in [("docx",word_table()),("odt",odt_media()),("jats",jats_media())]:
            result=obs.observe(data,fmt)
            self.assertEqual(result["coverage"],"partial")
            self.assertEqual(result["sourceDigest"],"sha256:"+hashlib.sha256(data).hexdigest())

if __name__=="__main__":
    unittest.main()
