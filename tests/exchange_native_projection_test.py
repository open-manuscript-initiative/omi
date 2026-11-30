import hashlib
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from exchange_native_body_test import docx, odt, jats, compare
from exchange_native_html_test import html
from exchange_native_epub_test import epub
from exchange_native_idml_test import idml, STORY

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("projection",ROOT/"scripts/project-exchange-native-snapshot.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
TEXT="Árvíztűrő"
PAIR=[dict(source="observation-1",returned="observation-1")]

def samples():
    return [
        ("docx",docx()),("odt",odt()),("jats",jats()),
        ("html",html('<p id="ABCDEF12">'+TEXT+'</p>')),
        ("epub",epub(chapter='<p id="ABCDEF12">'+TEXT+'</p>',spine='<itemref idref="c1"/>')),
        ("idml",idml(story=STORY.replace("<Br/><Content>Tükörfúrógép</Content>",""))),
    ]

class ProjectionTest(unittest.TestCase):
    def test_all_six_native_formats_match_pinned_schema(self):
        for fmt,data in samples():
            with self.subTest(fmt=fmt):
                a=m.project(data,fmt)
                self.assertEqual(a["sourceDigest"],"sha256:"+hashlib.sha256(data).hexdigest())
                self.assertEqual(a["snapshot"]["blocks"][0]["text"],TEXT)
                self.assertEqual(a["snapshot"]["coverage"],dict(blocks=False,items=False,links=False))
                self.assertEqual(compare(a["snapshot"],a["snapshot"])["outcome"],"indeterminate")
                self.assertEqual(a,m.project(data,fmt))
                self.assertEqual(a["provenance"][0]["id"],a["snapshot"]["blocks"][0]["id"])

    def test_explicit_correspondence_across_six_formats(self):
        a=m.project(docx(),"docx")
        for fmt,data in samples():
            with self.subTest(fmt=fmt):
                result=m.compare_selected(a,m.project(data,fmt),PAIR)
                self.assertEqual(result["outcome"],"indeterminate")
                self.assertEqual(result["observations"][0]["text"],"equal")
                self.assertEqual(result["observations"][0]["language"],"unknown")

    def test_text_loss_and_known_language_change_are_observable(self):
        a=m.project(odt(),"odt")
        b=m.project(html('<p id="p">Árvíz</p>',attrs='lang="de"'),"html")
        result=m.compare_selected(a,b,PAIR)["observations"][0]
        self.assertEqual(result["text"],"different")
        self.assertEqual(result["language"],"different")
        self.assertEqual(result["kind"],"equal")

    def test_explicit_unicode_normalization_only(self):
        a=m.project(jats(),"jats")
        b=m.project(html('<p>'+m.unicodedata.normalize("NFD",TEXT)+'</p>'),"html")
        self.assertEqual(m.compare_selected(a,b,PAIR)["observations"][0]["text"],"different")
        self.assertEqual(m.compare_selected(a,b,PAIR,"unicode-nfc")["observations"][0]["text"],"equal")

    def test_missing_ids_and_parent_mapping(self):
        a=m.project(html('<blockquote id="q"><p>Text</p></blockquote>'),"html")
        self.assertEqual(a["snapshot"]["blocks"][1]["parentId"],"observation-1")
        self.assertIsNone(a["provenance"][1]["nativeId"])
        self.assertIn("MISSING_NATIVE_BLOCK_ID",a["diagnostics"])
        b=m.project(jats(body='<sec id="s"><title>Heading</title><p id="p">Text</p></sec>'),"jats")
        self.assertEqual(b["snapshot"]["blocks"][1]["parentId"],"observation-1")
        self.assertEqual(b["provenance"][0]["nativeId"],"s")

    def test_epub_spine_only_and_repeated_document_occurrences(self):
        a=m.project(epub(spine='<itemref idref="c2"/><itemref idref="c1" linear="no"/><itemref idref="c2"/>'),"epub")
        self.assertEqual([p["location"]["spineIndex"] for p in a["provenance"]],[0,2])
        self.assertEqual([b["text"] for b in a["snapshot"]["blocks"]],["Második","Második"])
        self.assertIn("NONLINEAR_SPINE_NOT_PROJECTED",a["diagnostics"])
        self.assertEqual(len({b["id"] for b in a["snapshot"]["blocks"]}),2)

    def test_idml_declared_story_order_not_page_order(self):
        a=m.project(idml(),"idml")
        self.assertEqual(a["provenance"][0]["location"],dict(storyIndex=0,storyId="a",paragraphIndex=0))
        self.assertIsNone(a["provenance"][0]["nativeId"])
        self.assertEqual(a["snapshot"]["blocks"][0]["language"],"und")
        self.assertIn("IDML_DECLARED_STORY_ORDER_ONLY",a["diagnostics"])

    def test_correspondence_rejects_duplicates_unknowns_and_empty(self):
        a=m.project(docx(),"docx")
        for pairs in ([],PAIR*2,[dict(source="missing",returned="observation-1")],[dict(source=1,returned="observation-1")]):
            with self.subTest(pairs=pairs),self.assertRaisesRegex(m.body.ReviewError,"INVALID_CORRESPONDENCE"):
                m.compare_selected(a,a,pairs)
        with self.assertRaisesRegex(m.body.ReviewError,"UNKNOWN_NORMALIZATION"):
            m.compare_selected(a,a,PAIR,"trim")

    def test_unpaired_counts_not_loss_claims(self):
        a=m.project(html("<p>A</p><p>B</p>"),"html")
        b=m.project(html("<p>A</p>"),"html")
        result=m.compare_selected(a,b,PAIR)
        self.assertEqual((result["unpairedSource"],result["unpairedReturned"]),(1,0))
        self.assertEqual(result["outcome"],"indeterminate")

    def test_native_errors_propagate_and_empty_scope_remains_partial(self):
        for fmt,data in [("html",b"<p>"),("epub",b"bad"),("idml",b"bad")]:
            with self.subTest(fmt=fmt),self.assertRaises(m.body.ReviewError):
                m.project(data,fmt)
        self.assertIn("NO_OBSERVED_BLOCKS",m.project(html(""),"html")["diagnostics"])

    def test_cli_success_and_stable_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"sample.html"
            p.write_bytes(html("<p>Text</p>"))
            args=["python3","-B",str(ROOT/"scripts/project-exchange-native-snapshot.py")]
            ok=subprocess.run(args+["html",str(p)],capture_output=True,check=True)
            self.assertEqual(json.loads(ok.stdout)["snapshot"]["blocks"][0]["text"],"Text")
            fail=subprocess.run(args+["pdf",str(p)],capture_output=True)
            self.assertEqual(fail.returncode,1)
            self.assertEqual(json.loads(fail.stdout),{"code":"UNSUPPORTED_FORMAT"})

if __name__=="__main__":
    unittest.main()
