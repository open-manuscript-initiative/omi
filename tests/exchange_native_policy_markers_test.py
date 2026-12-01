import importlib.util
import io
import unittest
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("policy_markers",ROOT/"scripts/check-exchange-policy-markers.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def pack(entries):
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for path,raw in entries:
            i=zipfile.ZipInfo(path)
            i.external_attr=0o100600<<16
            z.writestr(i,raw)
    return out.getvalue()

def docx(extra):
    return pack([("word/document.xml",b'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body/></w:document>'),*extra])

def html(body,lang=' lang="hu"'):
    return ('<html xmlns="http://www.w3.org/1999/xhtml"'+lang+'><body>'+body+'</body></html>').encode()

class PolicyMarkerTest(unittest.TestCase):
    def test_scoped_web_pass_not_conformance(self):
        raw=html('<img src="local.png" alt=""/><a href="https://example.invalid/">Link</a>')
        r=m.execute(raw,"html","xhtml-1","excluded","2026-12-01T00:00:00Z")
        self.assertTrue(all(c["status"]=="pass" for c in r["report"]["checks"]))
        self.assertTrue(r["report"]["exclusions"])
        self.assertEqual(r["report"]["subject"]["stateDigest"]["value"],m.sha(raw))
        self.assertEqual(m.execute(raw,"html","xhtml-1","excluded","2026-12-01T00:00:00Z"),r)

    def test_active_markers_and_remote_resource(self):
        raw=html('<script>PRIVATE</script><img src="https://example.invalid/private.png" alt="x" onload="PRIVATE"/><a href="java&#x09;script:PRIVATE">link</a>')
        r=m.scan(raw,"html")
        self.assertEqual(r["active-content-markers"],("fail",["ACTIVE_EVENT_HANDLER","ACTIVE_MARKUP","ACTIVE_URI"]))
        self.assertEqual(r["external-resource-markers"],("fail",["EXTERNAL_RESOURCE_REFERENCE"]))
        self.assertNotIn("PRIVATE",str(r))

    def test_alternative_text_and_language(self):
        r=m.scan(html('<img src="a.png"/>',lang=""),"html")
        self.assertEqual(r["accessibility-markers"],("fail",["DOCUMENT_LANGUAGE_MISSING","IMAGE_ALT_ATTRIBUTE_MISSING"]))
        self.assertEqual(m.scan(html('<img alt=""/>'),"html")["accessibility-markers"],("pass",[]))

    def test_epub_xhtml_observation(self):
        raw=pack([("mimetype",b"application/epub+zip"),("EPUB/a.xhtml",html('<img src="a.png"/>'))])
        r=m.scan(raw,"epub")
        self.assertEqual(r["accessibility-markers"],("fail",["IMAGE_ALT_ATTRIBUTE_MISSING"]))

    def test_docx_relationship_and_private_constructs(self):
        rel=b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="https://example.invalid/a" Type="urn:example/image" TargetMode="External"/></Relationships>'
        raw=docx([("word/_rels/document.xml.rels",rel),("word/comments.xml",b"<comments/>"),("word/vbaProject.bin",b"PRIVATE")])
        r=m.scan(raw,"docx")
        self.assertEqual(r["active-content-markers"],("fail",["OFFICE_ACTIVE_OR_EMBEDDED_PAYLOAD"]))
        self.assertEqual(r["external-resource-markers"],("fail",["EXTERNAL_PACKAGE_RESOURCE"]))
        self.assertEqual(r["privacy-markers"],("skipped",["POTENTIAL_PRIVATE_METADATA","PRIVACY_CLASSIFICATION_REQUIRED"]))
        self.assertEqual(r["accessibility-markers"][0],"skipped")

    def test_odt_and_other_format_scopes(self):
        raw=pack([("meta.xml",b"<meta/>"),("Basic/script.xml",b"<script/>")])
        r=m.scan(raw,"odt")
        self.assertEqual(r["active-content-markers"][0],"fail")
        self.assertEqual(r["privacy-markers"][0],"skipped")
        for fmt,raw in [("jats",b"<article><body/></article>"),("idml",pack([("designmap.xml",b"<Document/>")]))]:
            self.assertEqual(m.scan(raw,fmt)["accessibility-markers"][0],"skipped")

    def test_unsupported_markup_and_package(self):
        raw=b'<!DOCTYPE article [<!ENTITY x SYSTEM "file:///PRIVATE">]><article>&x;</article>'
        r=m.scan(raw,"jats")
        self.assertTrue(all(status=="skipped" for status,_ in r.values()))
        self.assertNotIn("PRIVATE",str(r))
        self.assertTrue(all(status=="skipped" for status,_ in m.scan(b"not a zip","docx").values()))
        with self.assertRaisesRegex(ValueError,"RESOURCE_LIMIT"):
            m.scan(b"x"*(m.MAX_BYTES+1),"jats")

if __name__=="__main__":
    unittest.main()
