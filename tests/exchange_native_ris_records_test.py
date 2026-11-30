import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"scripts/run-exchange-ris-records.py"
spec=importlib.util.spec_from_file_location("ris_records",SCRIPT)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

NATIVE="""TY  - JOUR
ID  - Article
AU  - Nagy, Éva
AU  - Institute and Archive,
TI  - Árvíztűrő
JF  - Historica
PY  - 2024
DA  - 2024/02/29/
VL  - 03
IS  - 2
SP  - 007
EP  - 019
SN  - 1234-5678
DO  - 10.0000/example
LA  - magyar
ER  -

TY  - BOOK
ID  - Book
A1  - Smith, John
T1  - Book
PB  - Example
CY  - London
PY  - 2025
ER  -

TY  - EDBOOK
ID  - Collection
A3  - Nagy, Éva
A4  - Smith, John
TI  - Quellen
PB  - Beispiel
SN  - 978-1-4028-9462-6
PY  - 2023
ER  -

TY  - CHAP
ID  - Chapter
AU  - Smith, John
A2  - Nagy, Éva
TI  - Chapter
T2  - Collected essays
PB  - Example
Y1  - 2022/05//
SP  - 42
ER  -

TY  - CPAPER
ID  - Paper
AU  - Smith, John
TI  - Paper
C3  - Proceedings
T2  - Conference
C1  - Budapest
SP  - 5
EP  - 9
PY  - 2025
ER  -

TY  - THES
ID  - Thesis
AU  - Kovács, Anna
TI  - Thesis
PB  - University
M3  - phdthesis
DA  - 2024/11/
ER  -

TY  - RPRT
ID  - Report
AU  - National Archive,
TI  - Report
PB  - Archive
M3  - techreport
SN  - 12
PY  - 2023
ER  -

TY  - ELEC
ID  - Web
AU  - Archive,
TI  - Catalog
UR  - https://example.org/items?q=1&lang=hu#ref
Y2  - 2026/11/30/
PY  - 2025
ER  -
""".encode()
def person(role,family,given):
    return dict(role=role,kind="person",family=family,given=given)
def org(literal):
    return dict(role="author",kind="organization",literal=literal)
def rec(ident,kind,contributors,**fields):
    return dict(id=ident,type=kind,contributors=contributors,fields=fields)
EXPECTED=[
 rec("Article","journal",[person("author","Nagy","Éva"),org("Institute and Archive")],title="Árvíztűrő",journal="Historica",publicationDate="2024-02-29",volume="03",issue="2",firstPage="007",lastPage="019",issn="1234-5678",doi="10.0000/example",languageLabel="magyar"),
 rec("Book","book",[person("author","Smith","John")],title="Book",publisher="Example",publisherPlace="London",year="2025"),
 rec("Collection","collection",[person("editor","Nagy","Éva"),person("translator","Smith","John")],title="Quellen",publisher="Beispiel",isbn="978-1-4028-9462-6",year="2023"),
 rec("Chapter","chapter",[person("author","Smith","John"),person("editor","Nagy","Éva")],title="Chapter",containerTitle="Collected essays",publisher="Example",publicationDate="2022-05",firstPage="42"),
 rec("Paper","conference-paper",[person("author","Smith","John")],title="Paper",containerTitle="Proceedings",eventTitle="Conference",publisherPlace="Budapest",firstPage="5",lastPage="9",year="2025"),
 rec("Thesis","thesis",[person("author","Kovács","Anna")],title="Thesis",institution="University",genre="phdthesis",publicationDate="2024-11"),
 rec("Report","report",[org("National Archive")],title="Report",institution="Archive",genre="techreport",issue="12",year="2023"),
 rec("Web","online",[org("Archive")],title="Catalog",url="https://example.org/items?q=1&lang=hu#ref",accessDate="2026-11-30",year="2025")]

class RISRecordsTest(unittest.TestCase):
    def test_native_import_export_and_biblatex_bridge(self):
        self.assertEqual(m.decode(NATIVE),EXPECTED)
        self.assertEqual(m.bl.decode(m.bl.encode(EXPECTED)),EXPECTED)
        for route,raw in (("import",NATIVE),("export",m.bib.dump(EXPECTED))):
            report,files=m.run(raw,route)
            self.assertEqual(json.loads(files["records.json"]),EXPECTED)
            self.assertEqual(m.decode(files["bibliography.ris"]),EXPECTED)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(sum(c["outcome"]=="pass" for c in report["checks"]),4)
            self.assertEqual(report["artifacts"],dict(source=m.ref.digest(raw),**{k:m.ref.digest(v) for k,v in files.items()}))
        self.assertEqual(m.decode(b"\xef\xbb\xbf"+NATIVE.replace(b"\n",b"\r\n")),EXPECTED)

    def test_generated_id_collision_and_source_identity(self):
        raw=NATIVE.replace(b"ID  - Article\n",b"").replace(b"ID  - Book",b"ID  - RIS1")
        report,files=m.run(raw,"import")
        self.assertEqual(report["identities"][0],dict(ordinal=1,id="ris1_",sourceId=None,generated=True))
        self.assertEqual(report["identities"][1],dict(ordinal=2,id="RIS1",sourceId="RIS1",generated=False))
        self.assertEqual(m.decode(files["bibliography.ris"])[0]["id"],"ris1_")
        with self.assertRaises(m.body.ReviewError):
            m.decode(NATIVE.replace(b"ID  - Book",b"ID  - article"))

    def test_aliases_and_type_specific_fields(self):
        self.assertEqual(m.decode(NATIVE.replace(b"JF  - Historica",b"T2  - Historica")),EXPECTED)
        self.assertEqual(m.decode(NATIVE.replace(b"A3  - Nagy",b"ED  - Nagy")),EXPECTED)
        self.assertEqual(m.decode(NATIVE.replace(b"TY  - EDBOOK",b"TY  - BOOK")),EXPECTED)
        for raw in (NATIVE.replace(b"JF  - Historica",b"JF  - Historica\nT2  - Historica"),
                    NATIVE.replace(b"JF  - Historica",b"JO  - Hist."),
                    NATIVE.replace(b"A3  - Nagy",b"A2  - Nagy"),
                    NATIVE.replace(b"TY  - CPAPER",b"TY  - CONF"),
                    NATIVE.replace(b"C3  - Proceedings",b"T2  - Proceedings")):
            with self.assertRaises(m.body.ReviewError):
                m.decode(raw)

    def test_date_precision_and_conflict(self):
        for raw in (NATIVE.replace(b"PY  - 2024",b"PY  - 2023",1),
                    NATIVE.replace(b"2024/02/29/",b"2023/02/29/"),
                    NATIVE.replace(b"2024/02/29/",b"2024///Spring"),
                    NATIVE.replace(b"2022/05//",b"2022//15/"),
                    NATIVE.replace(b"DA  - 2024/02/29/",b"DA  - 2024/02/29/\nY1  - 2024/02/29/")):
            with self.assertRaises(m.body.ReviewError):
                m.decode(raw)
        self.assertEqual(m.decode(NATIVE.replace(b"PY  - 2024\nDA  - 2024/02/29/",b"PY  - 2024/02/29/")),EXPECTED)

    def test_unsupported_content_and_invalid_boundaries(self):
        for raw in (NATIVE.replace(b"ER  -\n",b"",1),
                    NATIVE.replace(b"AU  - Smith, John",b"AU  - John Smith",1),
                    NATIVE.replace(b"TI  - Book",b"TI  - Book\nL1  - file:///secret.pdf"),
                    NATIVE.replace(b"T1  - Book",b"T1  - Book\nL1  - file:///secret.pdf"),
                    NATIVE.replace(b"T1  - Book",b"T1  - Book\nAB  - Abstract"),
                    NATIVE.replace(b"T1  - Book",b"T1  - Book\ncontinued"),
                    NATIVE.replace(b"T1  - Book",b"T1  - Book\nT1  - Duplicate"),
                    NATIVE.replace(b"T1  - Book",b"T1  - \xff"),
                    NATIVE+b"TY  - JOUR\n",b" "* (m.MAX_INPUT+1)):
            # Every case must actually mutate the fixture.
            if raw==NATIVE:
                continue
            with self.assertRaises(m.body.ReviewError):
                m.decode(raw)
        changed=copy.deepcopy(EXPECTED)
        changed[0]["fields"]["subtitle"]="Not representable"
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed)
        changed=copy.deepcopy(EXPECTED)
        changed[4]["contributors"].append(person("translator","Nagy","Éva"))
        with self.assertRaises(m.body.ReviewError):
            m.encode(changed)

    def test_cli_exclusive_and_source_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"source.ris";out=Path(tmp)/"out"
            src.write_bytes(NATIVE)
            args=[sys.executable,str(SCRIPT),"import",str(src),str(out)]
            p=subprocess.run(args,capture_output=True,check=False)
            self.assertEqual(p.returncode,0,p.stdout)
            self.assertEqual(json.loads((out/"records.json").read_bytes()),EXPECTED)
            self.assertEqual(src.read_bytes(),NATIVE)
            self.assertNotEqual(subprocess.run(args,capture_output=True,check=False).returncode,0)

if __name__=="__main__":
    unittest.main()
