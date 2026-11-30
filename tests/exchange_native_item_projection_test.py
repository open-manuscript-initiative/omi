import hashlib
import io
import zipfile
import importlib.util
import unittest
from pathlib import Path
from exchange_native_body_test import docx, odt, compare, archive, m as native_body
from exchange_native_references_test import word_notes, jats_refs
from exchange_native_tables_media_test import word_media, odt_media, jats_media
from exchange_native_html_test import html
from exchange_native_epub_test import epub
from exchange_native_idml_test import idml

spec=importlib.util.spec_from_file_location("items",Path(__file__).resolve().parents[1]/"scripts/project-exchange-native-items.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
PAIR=[dict(source="item-1",returned="item-1")]

class ItemProjectionTest(unittest.TestCase):
    def test_docx_distinct_note_types_and_calls(self):
        a=m.project(word_notes(),"docx")
        s=a["snapshot"]
        self.assertEqual([(r["kind"],r["value"]) for r in s["items"]],[("note","Lábjegyzet"),("note","Végjegyzet")])
        self.assertEqual(s["links"],[{"from":"observation-1","to":"item-1","kind":"note"},{"from":"observation-1","to":"item-2","kind":"note"}])
        self.assertEqual([p["location"]["nativeKind"] for p in a["provenance"] if p["id"].startswith("item-")],["footnote","endnote"])

    def test_odt_note_projection(self):
        a=m.project(odt(body='<text:p xml:id="p" xml:lang="hu">Text<text:note text:id="n" text:note-class="footnote"><text:note-body><text:p>Jegyzet</text:p></text:note-body></text:note></text:p>'),"odt")
        self.assertEqual(a["snapshot"]["items"],[dict(id="item-1",kind="note",value="Jegyzet",language="hu")])
        self.assertEqual(a["snapshot"]["links"][0]["to"],"item-1")

    def test_jats_multiple_citation_targets(self):
        a=m.project(jats_refs(),"jats")["snapshot"]
        self.assertEqual([r["kind"] for r in a["items"]],["note","bibliography","bibliography"])
        self.assertEqual([r["kind"] for r in a["links"]],["note","citation","citation"])
        self.assertEqual([r["to"] for r in a["links"]],["item-1","item-2","item-3"])

    def test_html_explicit_note_bibliography_and_cross_reference(self):
        a=m.project(html('<p id="p"><a role="doc-noteref" href="#n">1</a><a role="doc-biblioref" href="#r">2</a><a href="#q">See</a></p><p id="q">Target</p><aside role="doc-footnote" id="n">Note<a role="doc-backlink" href="#p">Back</a></aside><div role="doc-biblioentry" id="r">Ref</div>'),"html")
        self.assertEqual([l["kind"] for l in a["snapshot"]["links"]],["note","citation","cross-reference"])
        self.assertEqual(a["snapshot"]["links"][-1]["to"],"observation-2")
        self.assertIn("BACKLINK_NOT_PROJECTED",a["diagnostics"])

    def test_missing_and_wrong_kind_endpoints(self):
        a=m.project(jats_refs("absent"),"jats")
        self.assertEqual([l["kind"] for l in a["snapshot"]["links"]],["citation","citation"])
        self.assertIn("UNPROJECTED_LINK_ENDPOINT",a["diagnostics"])
        b=m.project(html('<p id="p"><a role="doc-noteref" href="#q">1</a></p><p id="q">Not a note</p>'),"html")
        self.assertEqual(b["snapshot"]["links"],[])
        self.assertIn("UNPROJECTED_LINK_ENDPOINT",b["diagnostics"])

    def test_unprojected_or_ambiguous_native_paragraph_not_linked(self):
        body='<w:p w14:paraId="A"><w:r><w:t>Main</w:t></w:r></w:p><w:tbl><w:tr><w:tc><w:p w14:paraId="A"><w:r><w:footnoteReference w:id="1"/></w:r></w:p></w:tc></w:tr></w:tbl>'
        # Keep a valid note target, but duplicate its source ID in an
        # unprojected nested paragraph. No link may be guessed.
        with zipfile.ZipFile(io.BytesIO(word_notes())) as original:
            entries=[(name,original.read(name)) for name in original.namelist() if name!="word/document.xml"]
        document='<w:document xmlns:w="'+native_body.W[1:-1]+'" xmlns:w14="'+native_body.W14[1:-1]+'"><w:body>'+body+'</w:body></w:document>'
        data=archive(entries+[("word/document.xml",document)])
        a=m.project(data,"docx")
        self.assertEqual(len(a["snapshot"]["items"]),2)
        self.assertEqual(a["snapshot"]["links"],[])
        self.assertIn("UNPROJECTED_LINK_ENDPOINT",a["diagnostics"])
        self.assertEqual(m.native_source_counts(data,"docx")["A"],2)

    def test_digest_backed_asset_projection(self):
        for fmt,data in [("docx",word_media()),("odt",odt_media()),("epub",epub())]:
            with self.subTest(fmt=fmt):
                a=m.project(data,fmt)
                item=a["snapshot"]["items"][0]
                self.assertEqual(item["kind"],"asset")
                blob=b"fixture-bytes" if fmt=="epub" else b"synthetic-media"
                self.assertEqual(item["value"],"sha256:"+hashlib.sha256(blob).hexdigest())
                self.assertEqual(item["language"],"und")

    def test_external_paths_and_unavailable_media_not_projected(self):
        for fmt,data in [("docx",word_media(target="https://example.invalid/SECRET",mode="External")),
                         ("odt",odt_media(target="https://example.invalid/SECRET")),
                         ("jats",jats_media()),
                         ("html",html('<p><img src="https://example.invalid/SECRET" alt="Image"></p>')),
                         ("idml",idml())]:
            with self.subTest(fmt=fmt):
                a=m.project(data,fmt)
                self.assertFalse(any(i["kind"]=="asset" for i in a["snapshot"]["items"]))
                self.assertNotIn("SECRET",str(a))

    def test_selected_item_comparison_and_kind_mismatch(self):
        a=m.project(word_notes(),"docx")
        b=m.project(html('<aside role="doc-footnote" id="n">Lábjegyzet</aside>'),"html")
        c=m.compare_items(a,b,PAIR)
        self.assertEqual(c["observations"][0]["value"],"equal")
        self.assertEqual(c["outcome"],"indeterminate")
        self.assertEqual(c["unpairedSource"],1)
        d=m.project(word_notes(text="Changed"),"docx")
        self.assertEqual(m.compare_items(a,d,PAIR)["observations"][0]["value"],"different")
        e=m.project(word_media(),"docx")
        self.assertEqual(m.compare_items(a,e,PAIR)["observations"][0]["value"],"unknown")
        with self.assertRaisesRegex(m.body.ReviewError,"INVALID_CORRESPONDENCE"):
            m.compare_items(a,b,PAIR*2)

    def test_snapshot_schema_and_partial_coverage_all_formats(self):
        for fmt,data in [("docx",word_notes()),("odt",odt_media()),("jats",jats_refs()),
                         ("html",html('<p id="p">Text</p>')),("epub",epub()),("idml",idml())]:
            with self.subTest(fmt=fmt):
                a=m.project(data,fmt)
                s=a["snapshot"]
                self.assertEqual(s["coverage"],dict(blocks=False,items=False,links=False))
                self.assertEqual(compare(s,s)["outcome"],"indeterminate")
                self.assertEqual(a,m.project(data,fmt))
                ids={r["id"] for r in s["blocks"]+s["items"]}
                self.assertEqual(ids,{p["id"] for p in a["provenance"]})
                self.assertTrue(all(l["from"] in ids and l["to"] in ids for l in s["links"]))

    def test_aggregate_item_inventory_bound(self):
        # Observer limits and shared projection limits both fail closed.
        body='<article><body><p id="p">Text</p></body><back><fn-group>'+''.join('<fn id="n'+str(i)+'"><p>N</p></fn>' for i in range(257))+'</fn-group></back></article>'
        with self.assertRaisesRegex(m.body.ReviewError,"RESOURCE_LIMIT"):
            m.project(body.encode(),"jats")

if __name__=="__main__":
    unittest.main()
