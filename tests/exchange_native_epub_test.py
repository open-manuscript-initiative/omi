import hashlib
import importlib.util
import unittest
from pathlib import Path
from exchange_native_body_test import archive

spec=importlib.util.spec_from_file_location("epub_observer",Path(__file__).resolve().parents[1]/"scripts/observe-exchange-epub.py")
e=importlib.util.module_from_spec(spec)
spec.loader.exec_module(e)

def xhtml(content,attrs='xml:lang="hu"'):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE html>\n<html xmlns="'+e.H[1:-1]+'" xmlns:epub="'+e.E[1:-1]+'" '+attrs+'><head><title>T</title></head><body>'+content+'</body></html>').encode()

MANIFEST='<item id="c1" href="text/ch1.xhtml" media-type="application/xhtml+xml"/><item id="c2" href="text/ch2.xhtml" media-type="application/xhtml+xml"/><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/><item id="img" href="images/a.png" media-type="image/png"/>'
SPINE='<itemref idref="c2"/><itemref idref="c1" linear="no"/>'
CH1='<section id="s" xml:lang="de"><h1 id="h">Titel</h1><p id="p" dir="rtl">A<br/>B<a href="ch2.xhtml#q">2</a><img src="../images/a.png" alt="Kép"/></p></section>'
NAV='<nav epub:type="toc"><ol><li><a href="text/ch2.xhtml#q">Two</a><ol><li><a href="text/ch1.xhtml#h">One</a></li></ol></li></ol></nav>'

def epub(manifest=MANIFEST,spine=SPINE,chapter=CH1,nav=NAV,media=b"fixture-bytes",extra=(),missing=(),version="3.0",rootfile="EPUB/book.opf",mimetype=b"application/epub+zip"):
    cx='<container xmlns="'+e.C[1:-1]+'" version="1.0"><rootfiles><rootfile full-path="'+rootfile+'" media-type="application/oebps-package+xml"/></rootfiles></container>'
    opf='<package xmlns="'+e.P[1:-1]+'" xmlns:dc="'+e.D[1:-1]+'" version="'+version+'" unique-identifier="uid"><metadata><dc:identifier id="uid">urn:example:book</dc:identifier><dc:title>Próba</dc:title><dc:language>hu</dc:language></metadata><manifest>'+manifest+'</manifest><spine page-progression-direction="rtl">'+spine+'</spine></package>'
    entries=[("mimetype",mimetype),("META-INF/container.xml",cx),("EPUB/book.opf",opf),("EPUB/text/ch1.xhtml",xhtml(chapter)),("EPUB/text/ch2.xhtml",xhtml('<p id="q">Második</p>')),("EPUB/nav.xhtml",xhtml(nav)),("EPUB/images/a.png",media),*extra]
    return archive([(p,d) for p,d in entries if p not in missing])

class EpubObservationTest(unittest.TestCase):
    def test_metadata_manifest_and_reading_order(self):
        a=e.observe(epub())
        self.assertEqual(a["packagePath"],"EPUB/book.opf")
        self.assertEqual(a["spine"],[dict(idref="c2",linear="yes"),dict(idref="c1",linear="no")])
        self.assertEqual([d["id"] for d in a["documents"]],["c2","c1","nav"])
        self.assertEqual(a["pageProgressionDirection"],"rtl")
        self.assertEqual([m["text"] for m in a["metadata"]],["urn:example:book","Próba","hu"])

    def test_nested_toc_and_cross_document_targets(self):
        a=e.observe(epub())
        self.assertEqual([(n["parentIndex"],n["path"],n["fragment"]) for n in a["navigation"]],[(None,"EPUB/text/ch2.xhtml","q"),(0,"EPUB/text/ch1.xhtml","h")])
        self.assertNotIn("UNRESOLVED_XHTML_FRAGMENT",a["diagnostics"])
        self.assertNotIn("UNRESOLVED_PACKAGE_TARGET",a["diagnostics"])

    def test_xhtml_language_direction_and_media(self):
        a=e.observe(epub())
        d=a["documents"][1]
        self.assertEqual(d["blocks"][0]["language"],"de")
        self.assertEqual(d["blocks"][1]["direction"],"rtl")
        self.assertEqual(d["blocks"][1]["text"],"A\nB2")
        self.assertEqual(d["links"][1]["text"],"Kép")
        self.assertEqual(a["assets"][0]["digest"],"sha256:"+hashlib.sha256(b"fixture-bytes").hexdigest())

    def test_missing_manifest_part_and_fragment(self):
        a=e.observe(epub(missing=("EPUB/images/a.png",),nav=NAV.replace("#q","#absent")))
        self.assertIn("MISSING_MANIFEST_PART",a["diagnostics"])
        self.assertIn("UNRESOLVED_PACKAGE_TARGET",a["diagnostics"])
        self.assertIn("UNRESOLVED_XHTML_FRAGMENT",a["diagnostics"])
        self.assertIsNone(a["assets"][0]["digest"])

    def test_external_and_escape_targets_not_followed(self):
        a=e.observe(epub(chapter='<p><a href="https://example.invalid/private?token=SECRET">a</a><img src="../../../outside.png"/></p>'))
        self.assertIn("UNSUPPORTED_CONTENT_TARGET",a["diagnostics"])
        self.assertNotIn("SECRET",str(a))
        self.assertTrue(all(l["path"] is None for l in a["documents"][1]["links"]))
        self.assertIsNone(e.resolve("EPUB/book.opf","../../outside"))
        self.assertEqual(e.resolve("EPUB/text/a.xhtml","../images/a.png"),("EPUB/images/a.png",None))

    def test_invalid_spine_or_duplicate_manifest(self):
        for data,code in [(epub(spine='<itemref idref="unknown"/>'),"UNRESOLVED_SPINE_IDREF"),
                          (epub(manifest=MANIFEST+MANIFEST),"DUPLICATE_OR_MISSING_MANIFEST_ID"),
                          (epub(spine='<itemref idref="c1" linear="maybe"/>'),"INVALID_SPINE_LINEAR")]:
            with self.assertRaisesRegex(e.body.ReviewError,code):
                e.observe(data)

    def test_invalid_package_or_rootfile(self):
        for data,code in [(epub(version="2.0"),"UNSUPPORTED_PACKAGE_VERSION"),
                          (epub(mimetype=b"wrong"),"INVALID_PACKAGE_TYPE"),
                          (epub(rootfile="../outside.opf"),"INVALID_ROOTFILE"),
                          (epub(extra=[("../escape","x")]),"UNSAFE_ARCHIVE")]:
            with self.assertRaisesRegex(e.body.ReviewError,code):
                e.observe(data)

    def test_protected_resources_and_unsafe_xml_rejected(self):
        with self.assertRaisesRegex(e.body.ReviewError,"ENCRYPTED_OR_OBFUSCATED"):
            e.observe(epub(extra=[("META-INF/encryption.xml","<encryption/>")]))
        with self.assertRaisesRegex(e.body.ReviewError,"UNSAFE_XML"):
            e.observe(epub(chapter='<!ENTITY x SYSTEM "file:///private"><p>&x;</p>'))
        with self.assertRaisesRegex(e.body.ReviewError,"UNSUPPORTED_DOCUMENT_BASE"):
            e.observe(epub(chapter='<p xml:base="../">A</p>'))

    def test_duplicate_fragment_identity(self):
        with self.assertRaisesRegex(e.body.ReviewError,"DUPLICATE_OR_OVERSIZED_XHTML_ID"):
            e.observe(epub(chapter='<p id="p">A</p><p id="p">B</p>'))

    def test_media_and_order_difference_remain_partial(self):
        data=epub()
        a=e.observe(data)
        self.assertEqual(a["sourceDigest"],"sha256:"+hashlib.sha256(data).hexdigest())
        self.assertEqual(a["coverage"],"partial")
        self.assertEqual(e.compare(a,a)["outcome"],"indeterminate")
        self.assertEqual(e.compare(a,e.observe(epub(media=b"different")))["observedDifferences"],["assets"])
        self.assertIn("spine",e.compare(a,e.observe(epub(spine='<itemref idref="c1"/><itemref idref="c2"/>')))["observedDifferences"])

    def test_record_bound(self):
        with self.assertRaisesRegex(e.body.ReviewError,"RESOURCE_LIMIT"):
            e.observe(epub(chapter="<p>x</p>"*257))

if __name__=="__main__":
    unittest.main()
