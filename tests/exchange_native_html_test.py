import hashlib
import importlib.util
import unittest
from pathlib import Path

spec=importlib.util.spec_from_file_location("html_observer",Path(__file__).resolve().parents[1]/"scripts/observe-exchange-html.py")
h=importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)

def html(content,attrs='lang="hu"',head=""):
    return ('<!doctype html><html '+attrs+'><head>'+head+'</head><body>'+content+'</body></html>').encode()

class HtmlObservationTest(unittest.TestCase):
    def test_sections_headings_and_language(self):
        report=h.observe(html('<article id="a"><section id="s" lang="de"><h2 id="h">Titel</h2><p id="p">Text</p></section><p id="q">Magyar</p></article>'))
        self.assertEqual([(b["id"],b["sectionId"],b["language"]) for b in report["blocks"]],[("h","s","de"),("p","s","de"),("q","a","hu")])
        self.assertEqual(report["blocks"][0]["kind"],"heading")

    def test_inline_marks_language_direction_and_entities(self):
        b=h.observe(html('<p id="p">A &amp; <strong lang="ar" dir="rtl">ب<em>ج</em></strong><br>vége</p>'))["blocks"][0]
        self.assertEqual(b["text"],"A & بج\nvége")
        self.assertEqual([x["text"] for x in b["inline"]],["A & ","ب","ج","\n","vége"])
        self.assertEqual(b["inline"][2]["marks"],["strong","em"])
        self.assertEqual(b["inline"][2]["direction"],"rtl")
        self.assertEqual(b["inline"][-1]["language"],"hu")

    def test_nested_blocks_not_flattened(self):
        a=h.observe(html('<blockquote id="q"><p id="p">Inner</p></blockquote>'))
        self.assertEqual(a["blocks"][0]["text"],"")
        self.assertEqual(a["blocks"][1]["parentBlockIndex"],0)
        self.assertIn("NESTED_BLOCK_STRUCTURE_NOT_RESOLVED",a["diagnostics"])

    def test_explicit_note_and_bibliography_roles(self):
        a=h.observe(html('<p id="p">Text<a role="doc-noteref" href="#n">1</a><a role="doc-biblioref" href="#r">2</a></p><aside role="doc-footnote" id="n"><p>Note</p></aside><ol><li role="doc-biblioentry" id="r">Reference</li></ol>'))
        self.assertEqual([(i["id"],i["kind"],i["text"]) for i in a["items"]],[("n","note","Note"),("r","bibliography","Reference")])
        self.assertEqual([(l["kind"],l["targetId"]) for l in a["links"]],[("note","n"),("citation","r")])
        self.assertNotIn("UNRESOLVED_FRAGMENT",a["diagnostics"])
        self.assertEqual(len(a["blocks"]),1)

    def test_unresolved_and_wrong_role(self):
        a=h.observe(html('<p id="p"><a role="doc-noteref" href="#missing">1</a><a role="doc-biblioref" href="#p">2</a></p>'))
        self.assertIn("UNRESOLVED_FRAGMENT",a["diagnostics"])
        self.assertIn("REFERENCE_ROLE_MISMATCH",a["diagnostics"])

    def test_external_links_and_image_urls_not_copied(self):
        a=h.observe(html('<p id="p"><a href="https://example.invalid/?secret=xyz">link</a><img src="data:image/png;base64,SECRET" alt="Kép"></p>'))
        self.assertEqual(a["links"],[])
        self.assertEqual(a["media"][0]["alternativeText"],"Kép")
        self.assertEqual(a["media"][0]["targetKind"],"unresolved")
        self.assertNotIn("SECRET",str(a))
        self.assertNotIn("secret=xyz",str(a))

    def test_active_content_not_observed_as_text(self):
        a=h.observe(html('<p id="p">A<script>secret()</script><style>private</style>B</p>'))
        self.assertEqual(a["blocks"][0]["text"],"AB")
        self.assertIn("ACTIVE_OR_UNSUPPORTED_CONTENT_NOT_ASSESSED",a["diagnostics"])

    def test_missing_and_duplicate_ids(self):
        self.assertIn("MISSING_BLOCK_ID",h.observe(html("<p>x</p>"))["diagnostics"])
        with self.assertRaisesRegex(h.body.ReviewError,"DUPLICATE_IDENTITY"):
            h.observe(html('<p id="a">x</p><p id="a">y</p>'))

    def test_balanced_subset_rejects_unclosed_or_mismatched_tags(self):
        for data in [html("<p>x"),html("<p><b>x</p></b>"),html("<p/>")]:
            with self.assertRaisesRegex(h.body.ReviewError,"UNSUPPORTED_HTML"):
                h.observe(data)

    def test_limits_and_encoding(self):
        for data,code in [(b"\xff","UNSUPPORTED_HTML_ENCODING"),(b"x"*(h.body.MAX_BYTES+1),"RESOURCE_LIMIT"),
                          (html("<div>"*50+"</div>"*50),"RESOURCE_LIMIT"),(html("<p>x</p>"*257),"RESOURCE_LIMIT")]:
            with self.assertRaisesRegex(h.body.ReviewError,code):
                h.observe(data)

    def test_partial_comparison_and_digest(self):
        data=html('<p id="p">A</p>')
        a=h.observe(data)
        self.assertEqual(a["sourceDigest"],"sha256:"+hashlib.sha256(data).hexdigest())
        self.assertEqual(a["coverage"],"partial")
        self.assertEqual(h.compare(a,a)["outcome"],"indeterminate")
        self.assertEqual(h.compare(a,h.observe(html('<p id="p">B</p>')))["observedDifferences"],["blocks"])

if __name__=="__main__":
    unittest.main()
