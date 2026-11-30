"""Synthetic native-file extraction and cross-format comparison regression tests."""
import hashlib
import importlib.util
import io
import json
import subprocess
import unittest
import warnings
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("exchange_body", ROOT / "scripts/extract-exchange-body.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def archive(entries):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_STORED) as z:
        for name, data in entries:
            info = zipfile.ZipInfo(name, (2020, 1, 1, 0, 0, 0))
            z.writestr(info, data)
    return out.getvalue()

CT = '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Override PartName="/word/document.xml" ContentType="'+m.DOCX_TYPE+'"/></Types>'
RELS = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'
MANIFEST = '<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.3"><manifest:file-entry manifest:full-path="/" manifest:media-type="application/vnd.oasis.opendocument.text"/><manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/></manifest:manifest>'

def docx(text="Árvíztűrő", body=None, extra=()):
    if body is None:
        body = '<w:p w14:paraId="ABCDEF12"><w:r><w:t>'+text+'</w:t></w:r></w:p>'
    document = '<w:document xmlns:w="'+m.W[1:-1]+'" xmlns:w14="'+m.W14[1:-1]+'"><w:body>'+body+'</w:body></w:document>'
    return archive([("[Content_Types].xml", CT), ("_rels/.rels", RELS), ("word/document.xml", document), *extra])

def odt(text="Árvíztűrő", body=None):
    if body is None:
        body = '<text:p xml:id="ABCDEF12" xml:lang="hu">'+text+'</text:p>'
    document = '<office:document-content xmlns:office="'+m.O[1:-1]+'" xmlns:text="'+m.T[1:-1]+'" office:version="1.3"><office:body><office:text>'+body+'</office:text></office:body></office:document-content>'
    return archive([("mimetype", m.ODT_TYPE), ("content.xml", document), ("META-INF/manifest.xml", MANIFEST)])

def jats(text="Árvíztűrő", body=None):
    if body is None:
        body = '<p id="ABCDEF12">'+text+'</p>'
    return ('<article xml:lang="hu" dtd-version="1.4"><front/><body>'+body+'</body></article>').encode()

COMPARE = """
import Ajv2020 from 'ajv/dist/2020.js';
import {readFileSync} from 'node:fs';
import {compareExchangeSnapshots} from './static/tools/exchange-semantic-comparison-0.1.mjs';
const [a,b] = JSON.parse(readFileSync(0,'utf8'));
const validate = new Ajv2020({strict:true}).compile(JSON.parse(readFileSync('./static/schemas/omi-exchange-semantic-snapshot-0.1.schema.json','utf8')));
for (const s of [a,b]) if (!validate(s)) throw Error(JSON.stringify(validate.errors));
console.log(JSON.stringify(compareExchangeSnapshots(a,b)));
"""

def compare(a,b):
    return json.loads(subprocess.check_output(["node","--input-type=module","-e",COMPARE],input=json.dumps([a,b]).encode(),cwd=ROOT))

class ExchangeBodyTest(unittest.TestCase):
    def test_native_package_and_xml_bytes(self):
        for fmt, data in [("docx",docx()),("odt",odt()),("jats",jats())]:
            with self.subTest(fmt=fmt):
                result = m.extract(data, fmt)
                self.assertEqual(result["sourceDigest"], "sha256:"+hashlib.sha256(data).hexdigest())
                self.assertEqual(result["snapshot"]["blocks"][0]["text"], "Árvíztűrő")
                self.assertEqual(result["snapshot"]["coverage"], dict(blocks=True,items=False,links=False))

    def test_cross_format_text_and_identity_match_without_full_pass(self):
        a=m.extract(docx(),"docx")["snapshot"]
        for fmt,data in [("odt",odt()),("jats",jats())]:
            result=compare(a,m.extract(data,fmt)["snapshot"])
            self.assertEqual(result["outcome"],"indeterminate")
            self.assertEqual({i["id"]:i["outcome"] for i in result["invariants"]}["text"],"pass")

    def test_native_text_loss_detected(self):
        a=m.extract(docx(),"docx")["snapshot"]
        b=m.extract(odt("Árvíz"),"odt")["snapshot"]
        self.assertEqual(compare(a,b)["outcome"],"fail")

    def test_jats_nested_hierarchy_language(self):
        data=jats(body='<sec id="s" xml:lang="de"><title>Abschnitt</title><p id="p">Text</p><sec id="s2"><title>Unterabschnitt</title><p id="p2">Text</p></sec></sec>')
        blocks=m.extract(data,"jats")["snapshot"]["blocks"]
        self.assertEqual([x["parentId"] for x in blocks],[None,"s","s","s2"])
        self.assertTrue(all(x["language"]=="de" for x in blocks))

    def test_unsupported_content_never_establishes_complete_blocks(self):
        cases=[("docx",docx(body='<w:p w14:paraId="A"><w:r><w:t>a</w:t><w:tab/></w:r></w:p>')),
               ("odt",odt(body='<text:p xml:id="a">a<text:span>b</text:span></text:p>')),
               ("jats",jats(body='<p id="a">a<xref rid="n">1</xref></p>'))]
        for fmt,data in cases:
            with self.subTest(fmt=fmt):
                self.assertFalse(m.extract(data,fmt)["snapshot"]["coverage"]["blocks"])

    def test_missing_id_does_not_pass_identity(self):
        self.assertFalse(m.extract(jats(body="<p>Text</p>"),"jats")["snapshot"]["coverage"]["blocks"])

    def test_duplicate_identity_rejected(self):
        with self.assertRaisesRegex(m.ReviewError,"DUPLICATE_IDENTITY"):
            m.extract(jats(body='<p id="x">One</p><p id="x">Two</p>'),"jats")

    def test_unsafe_xml_and_encoding(self):
        for data,code in [(b'<!DOCTYPE article [<!ENTITY x SYSTEM "file:///private">]><article><body>&x;</body></article>',"UNSAFE_XML"),(b'<article><body>',"INVALID_XML"),("<article><body/></article>".encode("utf-16"),"UNSUPPORTED_XML_ENCODING")]:
            with self.assertRaisesRegex(m.ReviewError,code):
                m.extract(data,"jats")

    def test_unsafe_archive_and_duplicates(self):
        with self.assertRaisesRegex(m.ReviewError,"UNSAFE_ARCHIVE"):
            m.extract(docx(extra=[("../escape","x")]),"docx")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore",UserWarning)
            data=docx(extra=[("word/document.xml","x")])
        with self.assertRaisesRegex(m.ReviewError,"UNSAFE_ARCHIVE"):
            m.extract(data,"docx")

    def test_invalid_or_wrong_package(self):
        for data,fmt,code in [(b"PK","docx","INVALID_ARCHIVE"),(archive([("content.xml","x")]),"odt","MISSING_PACKAGE_PART"),(archive([("mimetype","wrong"),("content.xml","x")]),"odt","INVALID_PACKAGE_TYPE")]:
            with self.assertRaisesRegex(m.ReviewError,code):
                m.extract(data,fmt)

    def test_bounds_and_unknown_format(self):
        with self.assertRaisesRegex(m.ReviewError,"RESOURCE_LIMIT"):
            m.extract(b"x"*(m.MAX_BYTES+1),"jats")
        with self.assertRaisesRegex(m.ReviewError,"RESOURCE_LIMIT"):
            m.extract(jats(body="".join('<p id="p'+str(i)+'">a</p>' for i in range(257))),"jats")
        with self.assertRaisesRegex(m.ReviewError,"UNSUPPORTED_FORMAT"):
            m.extract(b"x","pdf")

if __name__ == "__main__":
    unittest.main()
