import importlib.util
import unittest
from pathlib import Path
from exchange_native_body_test import docx, jats, archive, MANIFEST, m

spec=importlib.util.spec_from_file_location("cascade",Path(__file__).resolve().parents[1]/"scripts/observe-exchange-style-cascade.py")
c=importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)

def word(styles, body=None, linked=True):
    if body is None:
        body='<w:p w14:paraId="A"><w:pPr><w:pStyle w:val="Child"/></w:pPr><w:r><w:rPr><w:rStyle w:val="Em"/><w:b w:val="0"/><w:lang w:val="de"/></w:rPr><w:t>Text</w:t></w:r></w:p>'
    stylexml='<w:styles xmlns:w="'+m.W[1:-1]+'">'+styles+'</w:styles>'
    rel='<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>'
    return docx(body=body,extra=[("word/styles.xml",stylexml)]+([("word/_rels/document.xml.rels",rel)] if linked else []))

def ws(ident,family,props,parent=None,default=False):
    return '<w:style w:type="'+family+'" w:styleId="'+ident+'"'+(' w:default="1"' if default else '')+'>'+('<w:basedOn w:val="'+parent+'"/>' if parent else '')+props+'</w:style>'

STYLES='<w:docDefaults><w:rPrDefault><w:rPr><w:lang w:val="en" w:eastAsia="ja"/></w:rPr></w:rPrDefault></w:docDefaults>'+ws("Base","paragraph",'<w:rPr><w:sz w:val="24"/><w:b/><w:i/></w:rPr>')+ws("Child","paragraph",'<w:pPr><w:bidi/></w:pPr><w:rPr><w:lang w:val="hu"/></w:rPr>',"Base")+ws("Em","character",'<w:rPr><w:vertAlign w:val="superscript"/><w:lang w:bidi="ar-SA"/></w:rPr>')

def odt(styles,content):
    ns=' xmlns:office="'+m.O[1:-1]+'" xmlns:text="'+m.T[1:-1]+'" xmlns:style="'+c.S[1:-1]+'" xmlns:fo="'+c.FO[1:-1]+'"'
    sx='<office:document-styles'+ns+'><office:styles>'+styles+'</office:styles></office:document-styles>'
    cx='<office:document-content'+ns+'><office:body><office:text>'+content+'</office:text></office:body></office:document-content>'
    return archive([("mimetype",m.ODT_TYPE),("content.xml",cx),("styles.xml",sx),("META-INF/manifest.xml",MANIFEST)])

def os(name,family,props,parent=None):
    return '<style:style style:name="'+name+'" style:family="'+family+'"'+(' style:parent-style-name="'+parent+'"' if parent else '')+'>'+props+'</style:style>'

ODT_STYLES='<style:default-style style:family="paragraph"><style:text-properties fo:language="en" fo:country="GB"/></style:default-style>'+os("Base","paragraph",'<style:text-properties fo:font-weight="bold"/>')+os("Child","paragraph",'<style:paragraph-properties style:writing-mode="rl-tb"/><style:text-properties fo:language="hu" fo:country="HU"/>',"Base")+os("Em","text",'<style:text-properties fo:font-style="italic" fo:language="de"/>')

class StyleCascadeTest(unittest.TestCase):
    def test_word_provenance_and_direct_override(self):
        rec=c.observe(word(STYLES),"docx")["records"][0]
        self.assertEqual(rec["declarations"]["sz"],"24")
        self.assertEqual(rec["sources"]["sz"],"word-style:Base")
        self.assertEqual(rec["declarations"]["language:val"],"de")
        self.assertEqual(rec["declarations"]["language:eastAsia"],"ja")
        self.assertEqual(rec["declarations"]["language:bidi"],"ar-SA")
        self.assertTrue(rec["declarations"]["bidi"])
        self.assertFalse(rec["declarations"]["b"])
        self.assertNotIn("i",rec["declarations"])
        self.assertIn("i",rec["unresolved"])
        self.assertNotIn("b",rec["unresolved"])

    def test_word_missing_relationship_not_trusted(self):
        report=c.observe(word(STYLES,linked=False),"docx")
        self.assertIn("WORD_STYLE_PART_NOT_RESOLVED",report["diagnostics"])
        self.assertNotIn("sz",report["records"][0]["declarations"])

    def test_word_missing_parent_and_cycle(self):
        for parent,code in [("Child","STYLE_INHERITANCE_CYCLE"),("Missing","MISSING_STYLE_REFERENCE")]:
            report=c.observe(word(ws("Child","paragraph",'<w:rPr><w:sz w:val="24"/></w:rPr>',parent)),"docx")
            self.assertIn(code,report["diagnostics"])
            self.assertIn("style-chain",report["records"][0]["unresolved"])

    def test_word_default_paragraph(self):
        data=word(ws("Normal","paragraph",'<w:rPr><w:sz w:val="22"/></w:rPr>',default=True),body='<w:p w14:paraId="A"><w:r><w:t>Text</w:t></w:r></w:p>')
        self.assertEqual(c.observe(data,"docx")["records"][0]["declarations"]["sz"],"22")

    def test_odt_inheritance_and_span_tail(self):
        data=odt(ODT_STYLES,'<text:p text:style-name="Child">before<text:span text:style-name="Em">middle</text:span>after</text:p>')
        a,b,z=c.observe(data,"odt")["records"]
        self.assertEqual([x["text"] for x in (a,b,z)],["before","middle","after"])
        self.assertEqual(a["declarations"]["font-weight"],"bold")
        self.assertEqual(b["declarations"]["font-style"],"italic")
        self.assertEqual(b["declarations"]["language"],"de")
        self.assertEqual(z["declarations"]["language"],"hu")
        self.assertNotIn("font-style",z["declarations"])
        self.assertEqual(a["declarations"]["writing-mode"],"rl-tb")

    def test_odt_duplicate_style_rejected(self):
        with self.assertRaisesRegex(c.body.ReviewError,"DUPLICATE_STYLE_ID"):
            c.observe(odt(ODT_STYLES+ODT_STYLES[ODT_STYLES.index('<style:style'):],'<text:p>x</text:p>'),"odt")

    def test_jats_language_direction_and_marks(self):
        report=c.observe(jats(body='<p id="p" xml:lang="ar" dir="rtl">أ<bold xml:lang="de">B<italic>C</italic></bold>D</p>'),"jats")
        a,b,z,d=report["records"]
        self.assertEqual([x["text"] for x in (a,b,z,d)],["أ","B","C","D"])
        self.assertEqual(z["declarations"],{"xml:lang":"de","direction":"rtl","mark:bold":True,"mark:italic":True})
        self.assertEqual(d["declarations"],{"xml:lang":"ar","direction":"rtl"})

    def test_partial_and_digest_bound(self):
        for fmt,data in [("docx",word(STYLES)),("odt",odt(ODT_STYLES,'<text:p>x</text:p>')),("jats",jats())]:
            report=c.observe(data,fmt)
            self.assertEqual(report["coverage"],"partial")
            self.assertEqual(report["sourceDigest"],m.extract(data,fmt)["sourceDigest"])

    def test_record_limit(self):
        data=jats(body='<p id="p">'+'<bold>x</bold>'*4097+'</p>')
        with self.assertRaisesRegex(c.body.ReviewError,"RESOURCE_LIMIT"):
            c.observe(data,"jats")

if __name__=="__main__":
    unittest.main()
