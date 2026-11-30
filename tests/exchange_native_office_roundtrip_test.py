import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from exchange_native_body_test import archive,docx,odt,m as native

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("office_runner",ROOT/"scripts/run-exchange-office-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Independently authored native package fixtures.
ROWS=[("12345612","hu","Árvíztűrő &amp; &lt;szöveg&gt;"),
      ("12345613","de","Grüße – Beispiel"),
      ("12345614","ar","مرحبا بالعالم")]
WORD=''.join('<w:p w14:paraId="'+i+'"><w:r><w:rPr><w:lang w:val="'+l+'"/></w:rPr><w:t xml:space="preserve">'+t+'</w:t></w:r></w:p>' for i,l,t in ROWS)
ODF=''.join('<text:p xml:id="p'+i+'" xml:lang="'+l+'">'+t+'</text:p>' for i,l,t in ROWS)
DOCX=docx(body=WORD)
ODT=odt(body=ODF)

class OfficeRoundTripTest(unittest.TestCase):
    def test_both_real_package_routes(self):
        for sf,tf,data in [("docx","odt",DOCX),("odt","docx",ODT)]:
            with self.subTest(route=(sf,tf)):
                report,files=m.run(data,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["paragraphCount"],3)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["outcome"],"pass")
                    self.assertEqual(len(report[key]["checks"]),4)
                target,returned=files["target."+tf],files["returned."+sf]
                self.assertNotEqual(data,target)
                self.assertEqual(m.observe(data,sf),m.observe(target,tf))
                self.assertEqual(m.observe(data,sf),m.observe(returned,sf))
                self.assertEqual(report["artifacts"],dict(source=m.ref.digest(data),intermediate=m.ref.digest(files["intermediate.json"]),target=m.ref.digest(target),returned=m.ref.digest(returned)))

    def test_determinism_and_package_layout(self):
        report,files=m.run(DOCX,"docx","odt")
        self.assertEqual((report,files),m.run(DOCX,"docx","odt"))
        with m.zipfile.ZipFile(m.io.BytesIO(files["target.odt"])) as z:
            self.assertEqual(z.namelist(),list(m.PARTS["odt"]))
            self.assertEqual(z.infolist()[0].compress_type,m.zipfile.ZIP_STORED)
            self.assertEqual(z.read("mimetype"),native.ODT_TYPE)
        rows=json.loads(files["intermediate.json"])["paragraphs"]
        self.assertEqual(rows[0]["text"],"Árvíztűrő & <szöveg>")
        self.assertEqual(rows[0]["id"],"p12345612")
        self.assertEqual(m.observe(DOCX,"docx")[0]["id"],"p12345612")
        self.assertEqual([r["language"] for r in rows],["hu","de","ar"])

    def test_independent_observer_detects_mutations(self):
        source=m.observe(DOCX,"docx")
        for changed,feature in [(WORD.replace('12345612','12345615'),"identity-order"),
                                (WORD.replace('w:val="hu"','w:val="en"'),"language"),
                                (WORD.replace('Árvíztűrő','Changed'),"text")]:
            result=m.ref.compare_observations(source,m.observe(docx(body=changed),"docx"))
            self.assertEqual(result["outcome"],"fail")
            self.assertEqual(next(c for c in result["checks"] if c["id"]==feature)["outcome"],"fail")
        self.assertEqual(m.ref.compare_observations(source,list(reversed(source)))["outcome"],"fail")

    def test_extra_parts_rejected(self):
        for name in ("word/comments.xml","word/media/image.png","word/vbaProject.bin"):
            with self.subTest(name=name),self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_PACKAGE_PART"):
                m.run(docx(body=WORD,extra=[(name,b"unsupported")]),"docx","odt")

    def test_unsupported_content_rejected(self):
        for data,fmt in [(docx(body=WORD.replace('<w:rPr>','<w:rPr><w:b/>')),"docx"),
                         (docx(body=WORD+'<w:sectPr/>'),"docx"),
                         (docx(body=WORD.replace('xml:space="preserve"','xml:space="default"')),"docx"),
                         (odt(body=ODF.replace('Árvíztűrő','<text:span>Árvíztűrő</text:span>')),"odt"),
                         (odt(body=ODF+'<text:h>Heading</text:h>'),"odt")]:
            with self.subTest(fmt=fmt),self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_FIXTURE_STRUCTURE"):
                m.run(data,fmt,"odt" if fmt=="docx" else "docx")

    def test_ids_languages_and_whitespace(self):
        for changed,code in [(ODF.replace("12345613","12345612"),"DUPLICATE_IDENTITY"),
                             (ODF.replace("p12345612","p1"),"UNSUPPORTED_OFFICE_ID"),
                             (ODF.replace('xml:lang="hu"','xml:lang="und"'),"INVALID_FIXTURE_ID_OR_LANGUAGE"),
                             (ODF.replace("Grüße –","Grüße  –"),"UNSUPPORTED_OFFICE_WHITESPACE"),
                             (ODF.replace("Grüße –","Grüße\t–"),"UNSUPPORTED_OFFICE_WHITESPACE")]:
            with self.subTest(code=code),self.assertRaisesRegex(m.body.ReviewError,code):
                m.run(odt(body=changed),"odt","docx")

    def test_unsafe_archive_and_markup(self):
        for data,code in [(docx(body=WORD,extra=[("../escape",b"x")]),"UNSAFE_ARCHIVE"),
                          (docx(body=WORD.replace("<w:p ","<!--ignored--><w:p ",1)),"UNSUPPORTED_FIXTURE_MARKUP"),
                          (b"x"*(m.body.MAX_BYTES+1),"RESOURCE_LIMIT")]:
            with self.assertRaisesRegex(m.body.ReviewError,code):
                m.run(data,"docx","odt")
        with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_ROUTE"):
            m.run(DOCX,"docx","html")

    def test_manifest_and_odt_mimetype_order(self):
        with m.zipfile.ZipFile(m.io.BytesIO(ODT)) as z:
            entries=[(n,z.read(n)) for n in z.namelist()]
        with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_ODT_MIMETYPE_ENTRY"):
            m.run(archive(list(reversed(entries))),"odt","docx")
        changed=[(n,v.replace(b'content.xml',b'other.xml') if n=="META-INF/manifest.xml" else v) for n,v in entries]
        with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_PACKAGE_METADATA"):
            m.run(archive(changed),"odt","docx")

    def test_cli_writes_new_package_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.docx";source.write_bytes(DOCX)
            dest=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-office-roundtrip.py"),"docx","odt",str(source),str(dest)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((dest/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.ref.digest((dest/"target.odt").read_bytes()))
            self.assertEqual(source.read_bytes(),DOCX)
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),DOCX)

if __name__=="__main__":
    unittest.main()
