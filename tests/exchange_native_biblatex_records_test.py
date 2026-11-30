import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"scripts/run-exchange-biblatex-records.py"
spec=importlib.util.spec_from_file_location("biblatex_records",SCRIPT)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

NATIVE="""@article{Article,
 author = {Nagy, Éva and {Institute and Archive}},
 title = {Árvíztűrő},
 subtitle = {Források},
 journaltitle = {Historica},
 date = {2024-02-29},
 volume = {03},
 number = {2},
 pages = {007--019},
 language = {magyar},
 langid = {german},
 doi = {10.0000/example}
}
@book{Book, author={Smith, John}, title={Book}, publisher={Example}, location={London}, year=2025, edition={2}}
@collection{Collection, editor={Nagy, Éva}, translator={Smith, John}, title={Quellen}, publisher={Beispiel}, date={2023}, isbn={978-1-4028-9462-6}}
@incollection{Chapter, author={Smith, John}, title={Chapter}, booktitle={Collected essays}, publisher={Example}, date={2022-05}, pages={42}}
@proceedings{Proceedings, editor={Nagy, Éva}, title={Proceedings}, eventtitle={Conference}, eventdate={2024-06-15}, venue={Budapest}, date={2025}}
@inproceedings{Paper, author={Smith, John}, title={Paper}, booktitle={Proceedings}, eventtitle={Conference}, pages={5--9}, date={2025}}
@thesis{Thesis, author={Kovács, Anna}, title={Thesis}, institution={University}, type={phdthesis}, date={2024-11}}
@report{Report, author={{National Archive}}, title={Report}, institution={Archive}, type={techreport}, number={12}, year={2023}}
@online{Web, author={{Archive}}, title={Catalog}, url={https://example.org/items?q=1&lang=hu#ref}, urldate={2026-11-30}, date={2025}}
""".encode()
def person(role,family,given):
    return dict(role=role,kind="person",family=family,given=given)
def org(literal):
    return dict(role="author",kind="organization",literal=literal)
def record(ident,kind,contributors,**fields):
    return dict(id=ident,type=kind,contributors=contributors,fields=fields)
EXPECTED=[
 record("Article","journal",[person("author","Nagy","Éva"),org("Institute and Archive")],title="Árvíztűrő",subtitle="Források",journal="Historica",publicationDate="2024-02-29",volume="03",issue="2",firstPage="007",lastPage="019",languageLabel="magyar",localizationId="german",doi="10.0000/example"),
 record("Book","book",[person("author","Smith","John")],title="Book",publisher="Example",publisherPlace="London",year="2025",edition="2"),
 record("Collection","collection",[person("editor","Nagy","Éva"),person("translator","Smith","John")],title="Quellen",publisher="Beispiel",publicationDate="2023",isbn="978-1-4028-9462-6"),
 record("Chapter","chapter",[person("author","Smith","John")],title="Chapter",containerTitle="Collected essays",publisher="Example",publicationDate="2022-05",firstPage="42"),
 record("Proceedings","proceedings",[person("editor","Nagy","Éva")],title="Proceedings",eventTitle="Conference",eventDate="2024-06-15",eventVenue="Budapest",publicationDate="2025"),
 record("Paper","conference-paper",[person("author","Smith","John")],title="Paper",containerTitle="Proceedings",eventTitle="Conference",firstPage="5",lastPage="9",publicationDate="2025"),
 record("Thesis","thesis",[person("author","Kovács","Anna")],title="Thesis",institution="University",genre="phdthesis",publicationDate="2024-11"),
 record("Report","report",[org("National Archive")],title="Report",institution="Archive",genre="techreport",issue="12",year="2023"),
 record("Web","online",[org("Archive")],title="Catalog",url="https://example.org/items?q=1&lang=hu#ref",accessDate="2026-11-30",publicationDate="2025")]

class BiblatexRecordsTest(unittest.TestCase):
    def test_native_import_and_model_export(self):
        self.assertEqual(m.decode(NATIVE),EXPECTED)
        for route,source in (("import",NATIVE),("export",m.bib.dump(EXPECTED))):
            report,files=m.run(source,route)
            self.assertEqual(json.loads(files["records.json"]),EXPECTED)
            self.assertEqual(m.decode(files["bibliography.bib"]),EXPECTED)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(sum(c["outcome"]=="pass" for c in report["checks"]),4)
            self.assertEqual(sum(c["outcome"]=="indeterminate" for c in report["checks"]),4)
            self.assertEqual(report["artifacts"],dict(source=m.ref.digest(source),**{k:m.ref.digest(v) for k,v in files.items()}))
        self.assertIn(b"@collection{Collection,",m.encode(EXPECTED))
        self.assertIn(b"langid = {german}",m.encode(EXPECTED))

    def test_aliases_and_explicit_core_projection(self):
        self.assertEqual(m.decode(NATIVE.replace(b"journaltitle =",b"journal =").replace(b"location=",b"address=")),EXPECTED)
        for raw in (NATIVE.replace(b"journaltitle = {Historica}",b"journaltitle = {Historica}, journal={Historica}"),
                    NATIVE.replace(b"location={London}",b"location={London}, address={London}")):
            with self.assertRaisesRegex(m.body.ReviewError,"DUPLICATE_BIBLATEX_ALIAS"):
                m.decode(raw)
        simple=record("Core","book",[person("author","Smith","John")],title="Book",publisher="Example",publicationDate="2025")
        projected=m.core_projection([simple],"hu")
        self.assertEqual(projected[0]["language"],"hu")
        self.assertEqual(projected[0]["fields"]["year"],"2025")
        self.assertEqual(m.bib.decode(m.bib.encode(projected)),projected)
        for rows in ([EXPECTED[0]],[EXPECTED[6]],[EXPECTED[3]],[EXPECTED[8]]):
            with self.assertRaises(m.body.ReviewError):
                m.core_projection(rows,"hu")

    def test_dates_language_and_localization_independent(self):
        for old,new in ((b"2024-02-29",b"2023-02-29"),(b"2024-02-29",b"2024-00-01"),
                        (b"2024-02-29",b"2024-02-00"),(b"2024-02-29",b"2024/2025"),
                        (b"2024-02-29",b"2024-13"),(b"2024-02-29",b"0000"),
                        (b"date = {2024-02-29}",b"date = {2024-02-29},year={2024}"),
                        (b"language = {magyar}",b"language = {magyar and german}")):
            with self.assertRaises(m.body.ReviewError):
                m.decode(NATIVE.replace(old,new))
        records=m.decode(NATIVE)
        self.assertEqual(records[0]["fields"]["languageLabel"],"magyar")
        self.assertEqual(records[0]["fields"]["localizationId"],"german")
        self.assertNotIn("language",records[0])

    def test_types_and_url_restrictions(self):
        for raw in (NATIVE.replace(b"institution={University}",b"publisher={University}"),
                    NATIVE.replace(b"@thesis{Thesis",b"@misc{Thesis"),
                    NATIVE.replace(b"editor={Nagy, "+'Éva'.encode()+b"}",b"author={Nagy, "+'Éva'.encode()+b"}",1),
                    NATIVE.replace(b"https://example.org/items?q=1&lang=hu#ref",b"javascript:alert(1)"),
                    NATIVE.replace(b"https://example.org/items?q=1&lang=hu#ref",b"https://user:pass@example.org/"),
                    NATIVE.replace(b"url={https://example.org/items?q=1&lang=hu#ref}, ",b"")):
            with self.assertRaises(m.body.ReviewError):
                m.decode(raw)

    def test_unsupported_syntax_and_legacy_parser_isolation(self):
        for raw in (b"@string{foo={bar}}"+NATIVE,NATIVE.replace(b"title={Book}",b"title=foo"),
                    NATIVE.replace(b"title={Book}",b"title={Book}, crossref={Collection}"),
                    NATIVE.replace(b"title={Book}",b"title={Book}, xdata={Collection}"),
                    NATIVE.replace(b"title={Book}",b"title={Book}, abstract={Text}"),
                    NATIVE.replace(b"title={Book}",b"title={\\input{file}}"),
                    NATIVE.replace(b"@book{Book,",b"@book{article,"),
                    NATIVE.replace(b"pages = {007--019}",b"pages = {1, 2, 5}")):
            with self.assertRaises(m.body.ReviewError):
                m.decode(raw)
        with self.assertRaises(m.body.ReviewError):
            m.bib.decode(NATIVE)
        with self.assertRaises(m.body.ReviewError):
            m.run(b'{"id":1,"id":2}',"export")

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
