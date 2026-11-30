import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"scripts/run-exchange-bibtex-records.py"
spec=importlib.util.spec_from_file_location("bibtex_records",SCRIPT)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

NATIVE="""@ARTICLE{Nagy2025,
 author = {Nagy, Éva and {Institute and Archive}},
 title = "Árvíztűrő tanulmány",
 journal = {Historica},
 year = 2025,
 volume = {03},
 number = {2},
 pages = {007--019},
 doi = {10.0000/example},
 issn = {1234-5678},
 language = {hu}
}
@book{Collection,
 editor = {Schmidt, Anna},
 translator = {Nagy, Éva},
 title = {Quellen},
 publisher = {Beispiel},
 address = {Berlin},
 year = {2024},
 isbn = {978-1-4028-9462-6},
 language = {de},
}
@incollection{Chapter,
 author = {Kovács, Judit},
 editor = {Smith, John},
 title = {Forrás},
 booktitle = {Collected essays},
 publisher = {Example},
 year = {2023},
 pages = {42},
 language = {en}
}
@book{Book,
 author = {{National Archive}},
 title = {Catalog},
 publisher = {Example},
 year = {2022},
 language = {en}
}
""".encode()
EXPECTED=[
 dict(id="Nagy2025",language="hu",type="journal",contributors=[
     dict(role="author",kind="person",family="Nagy",given="Éva"),
     dict(role="author",kind="organization",literal="Institute and Archive")],
     fields=dict(title="Árvíztűrő tanulmány",journal="Historica",year="2025",volume="03",issue="2",firstPage="007",lastPage="019",doi="10.0000/example",issn="1234-5678")),
 dict(id="Collection",language="de",type="collection",contributors=[
     dict(role="editor",kind="person",family="Schmidt",given="Anna"),
     dict(role="translator",kind="person",family="Nagy",given="Éva")],
     fields=dict(title="Quellen",publisher="Beispiel",publisherPlace="Berlin",year="2024",isbn="978-1-4028-9462-6")),
 dict(id="Chapter",language="en",type="chapter",contributors=[
     dict(role="author",kind="person",family="Kovács",given="Judit"),
     dict(role="editor",kind="person",family="Smith",given="John")],
     fields=dict(title="Forrás",containerTitle="Collected essays",publisher="Example",year="2023",firstPage="42")),
 dict(id="Book",language="en",type="book",contributors=[dict(role="author",kind="organization",literal="National Archive")],
     fields=dict(title="Catalog",publisher="Example",year="2022"))]

class BibtexRecordsTest(unittest.TestCase):
    def test_independent_native_import_and_model_export(self):
        self.assertEqual(m.decode(NATIVE),EXPECTED)
        for route,raw in (("import",NATIVE),("export",m.dump(EXPECTED))):
            report,files=m.run(raw,route)
            self.assertEqual(json.loads(files["records.json"]),EXPECTED)
            self.assertEqual(m.decode(files["bibliography.bib"]),EXPECTED)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(sum(c["outcome"]=="pass" for c in report["checks"]),5)
            self.assertEqual(sum(c["outcome"]=="indeterminate" for c in report["checks"]),3)
            self.assertEqual(report["artifacts"],dict(source=m.ref.digest(raw),**{k:m.ref.digest(v) for k,v in files.items()}))
        self.assertIn(b"pages = {007--019}",m.encode(EXPECTED))
        self.assertIn(b"author = {{National Archive}}",m.encode(EXPECTED))

    def test_language_fallback_and_uncited_database(self):
        raw=NATIVE.replace(b"language = {hu}",b"")
        with self.assertRaisesRegex(m.body.ReviewError,"EXPLICIT_LANGUAGE_REQUIRED"):
            m.decode(raw)
        records=m.decode(raw,"hu")
        self.assertEqual(records,EXPECTED)
        self.assertEqual(len(records),4)

    def test_reject_macros_directives_and_unknown_fields(self):
        for raw in (b"@string{foo = {Bar}}"+NATIVE,b"@preamble{{x}}"+NATIVE,
                    NATIVE.replace(b"journal = {Historica}",b"journal = foo"),
                    NATIVE.replace(b"journal = {Historica}",b"journal = {A} # {B}"),
                    NATIVE.replace(b"journal = {Historica}",b"journal = {"+b"\\input{foo}}"),
                    NATIVE.replace(b"journal = {Historica}",b"journal = {{Historica}}"),
                    NATIVE.replace(b"journal = {Historica}",b"journal = {Historica}, crossref = {Book}"),
                    NATIVE.replace(b"journal = {Historica}",b"journal = {Historica}, JOURNAL = {Other}")):
            with self.subTest(raw=raw[:80]),self.assertRaises(m.body.ReviewError):
                m.decode(raw)

    def test_ambiguous_names_and_duplicate_identity(self):
        for raw in (NATIVE.replace("Nagy, Éva".encode(),"Éva Nagy".encode()),
                    NATIVE.replace("Nagy, Éva".encode(),"Nagy, Jr., Éva".encode()),
                    NATIVE.replace(b"{Institute and Archive}",b"Institute and Archive"),
                    NATIVE.replace(b"@book{Book,",b"@book{nagy2025,")):
            with self.assertRaises(m.body.ReviewError):
                m.decode(raw)
        records=copy.deepcopy(EXPECTED)
        records[0]["contributors"][0]["given"]="Éva and Anna"
        with self.assertRaises(m.body.ReviewError):
            m.encode(records)

    def test_field_and_resource_rejections(self):
        for raw in (NATIVE.replace(b"007--019",b"1, 3, 5"),NATIVE.replace(b"2025",b"0000"),
                    NATIVE.replace(b"Historica",b"\xff"),NATIVE+b"@article{unclosed,",
                    b" "* (m.MAX_INPUT+1)):
            with self.assertRaises(m.body.ReviewError):
                m.decode(raw)
        records=copy.deepcopy(EXPECTED)
        records[0]["fields"]["title"]="Unsafe % TeX"
        with self.assertRaises(m.body.ReviewError):
            m.encode(records)

    def test_cli_exclusive_and_source_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"source.bib";out=Path(tmp)/"out"
            src.write_bytes(NATIVE)
            args=[sys.executable,str(SCRIPT),"import",str(src),str(out)]
            p=subprocess.run(args,capture_output=True,check=False)
            self.assertEqual(p.returncode,0,p.stdout)
            self.assertEqual(json.loads((out/"records.json").read_bytes()),EXPECTED)
            self.assertEqual(src.read_bytes(),NATIVE)
            self.assertNotEqual(subprocess.run(args,capture_output=True,check=False).returncode,0)

if __name__=="__main__":
    unittest.main()
