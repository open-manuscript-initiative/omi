import importlib.util
import io
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("local_native", ROOT / "scripts/check-local-native-structure.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def xml(tag, ns=None, children=""):
    return ('<'+tag+(' xmlns="'+ns+'"' if ns else '')+'>'+children+'</'+tag+'>').encode()


def pack(entries, compression=zipfile.ZIP_STORED):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for name, value in entries:
            i = zipfile.ZipInfo(name)
            i.compress_type = compression
            i.external_attr = 0o100600 << 16
            z.writestr(i, value)
    return out.getvalue()


def fixture(fmt):
    ns = lambda value: value[1:-1]
    if fmt == "jats":
        return b"<article><body><p>Text</p></body></article>"
    if fmt == "html":
        return xml("html", ns(m.XHTML), "<body><p>Text</p></body>")
    if fmt == "docx":
        ct = xml("Types", ns(m.body.CT), '<Override PartName="/word/document.xml" ContentType="'+m.body.DOCX_TYPE+'"/>')
        rel = xml("Relationships", ns(m.REL), '<Relationship Id="r1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>')
        return pack([("[Content_Types].xml",ct),("_rels/.rels",rel),
                     ("word/document.xml",xml("document",ns(m.body.W),"<body/>"))])
    if fmt == "odt":
        return pack([("mimetype",m.body.ODT_TYPE),
                     ("META-INF/manifest.xml",xml("manifest",ns(m.MANIFEST))),
                     ("content.xml",xml("document-content",ns(m.body.O),"<body><text/></body>"))])
    if fmt == "epub":
        c = xml("container",ns(m.CONTAINER),'<rootfiles><rootfile full-path="EPUB/book.opf" media-type="application/oebps-package+xml"/></rootfiles>')
        return pack([("mimetype",b"application/epub+zip"),("META-INF/container.xml",c),
                     ("EPUB/book.opf",xml("package",ns(m.OPF),"<manifest/><spine/>"))])
    if fmt == "idml":
        d = ('<Document xmlns:idPkg="'+ns(m.IDML)+'"><idPkg:Story src="Stories/Story_1.xml"/></Document>').encode()
        return pack([("mimetype",b"application/vnd.adobe.indesign-idml-package"),
                     ("designmap.xml",d),("Stories/Story_1.xml",xml("Story",ns(m.IDML)))])
    raise AssertionError(fmt)


class LocalNativeStructureTest(unittest.TestCase):
    def test_six_bounded_structures(self):
        for fmt in m.FORMATS:
            with self.subTest(fmt=fmt):
                data = fixture(fmt)
                self.assertEqual(m.inspect(data,fmt),
                                 {"status":"pass","code":"BOUNDED_STRUCTURE_CHECK_PASSED"})
                self.assertEqual(m.inspect(data,fmt),m.inspect(data,fmt))

    def test_wrong_document_root(self):
        for fmt in ("jats","html"):
            self.assertEqual(m.inspect(b"<wrong/>",fmt)["status"],"fail")
        self.assertEqual(m.inspect(fixture("docx"),"odt")["status"],"fail")

    def test_unsafe_archive_and_missing_parts(self):
        self.assertEqual(m.inspect(pack([("../PRIVATE",b"x")]),"docx"),
                         {"status":"fail","code":"UNSAFE_ARCHIVE"})
        self.assertEqual(m.inspect(pack([("unrelated",b"x")]),"docx")["code"],"MISSING_PACKAGE_PART")
        self.assertEqual(m.inspect(b"not a zip","epub")["status"],"fail")
        self.assertEqual(m.inspect(pack([("mimetype",m.body.ODT_TYPE)],zipfile.ZIP_DEFLATED),"odt")["status"],"fail")

    def test_unsupported_syntax_and_resource_limits(self):
        for data in (b'<!DOCTYPE article [<!ENTITY x SYSTEM "file:///PRIVATE">]><article><body>&x;</body></article>',
                     b'<?xml version="1.0" encoding="ISO-8859-1"?><article><body/></article>'):
            r=m.inspect(data,"jats")
            self.assertEqual(r["status"],"skipped")
            self.assertNotIn("PRIVATE",str(r))
        self.assertEqual(m.inspect(b"x"*(m.MAX_BYTES+1),"jats")["code"],"RESOURCE_LIMIT")
        self.assertEqual(m.inspect(b"<root/>","pdf")["status"],"skipped")

    def test_all_package_payloads_read(self):
        with zipfile.ZipFile(io.BytesIO(fixture("docx"))) as z:
            entries=[(i.filename,z.read(i)) for i in z.infolist()]
        data=bytearray(pack([*entries,("extra.bin",b"UNIQUE_PAYLOAD")]))
        data[data.index(b"UNIQUE_PAYLOAD")] ^= 1
        self.assertEqual(m.inspect(bytes(data),"docx")["status"],"fail")

if __name__ == "__main__":
    unittest.main()
