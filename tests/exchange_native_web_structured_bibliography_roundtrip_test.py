import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import exchange_native_web_bibliography_roundtrip_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("structured_bibliography",ROOT/"scripts/run-exchange-web-structured-bibliography-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Independent native markup and independent expected data. Identifier values
# are fixture strings, not assertions about real publications.
J1='<element-citation publication-type="journal"><person-group person-group-type="author"><name><surname>Müller</surname><given-names>Anna</given-names></name><name><surname>Kovács</surname><given-names>Éva</given-names></name></person-group><article-title>Geschichte &amp; Kultur</article-title><source>Historica</source><year>2019</year><publisher-name>Example Press</publisher-name><volume>07</volume><issue>2</issue><fpage>101</fpage><lpage>120</lpage><pub-id pub-id-type="doi">10.0000/Fixture.A</pub-id><issn>1234-5679</issn></element-citation>'
J2='<element-citation publication-type="book"><person-group person-group-type="author"><name><surname>Nagy</surname><given-names>Ádám</given-names></name></person-group><source>Egyháztörténet</source><year>2020</year><publisher-name>Példa Kiadó</publisher-name><isbn>978-1-4028-9462-6</isbn></element-citation>'
J3='<element-citation publication-type="book"><person-group person-group-type="author"><name><surname>علي</surname><given-names>نور</given-names></name></person-group><source>مرحبا – 😀</source><year>2021</year><publisher-name>دار</publisher-name></element-citation>'
H1='<span data-omi-biblio-type="journal"><span data-omi-role="author"><span data-omi-field="family">Müller</span><span data-omi-field="given">Anna</span></span><span data-omi-role="author"><span data-omi-field="family">Kovács</span><span data-omi-field="given">Éva</span></span><span data-omi-field="title">Geschichte &amp; Kultur</span><span data-omi-field="journal">Historica</span><span data-omi-field="year">2019</span><span data-omi-field="publisher">Example Press</span><span data-omi-field="volume">07</span><span data-omi-field="issue">2</span><span data-omi-field="firstPage">101</span><span data-omi-field="lastPage">120</span><span data-omi-field="doi">10.0000/Fixture.A</span><span data-omi-field="issn">1234-5679</span></span>'
H2='<span data-omi-biblio-type="book"><span data-omi-role="author"><span data-omi-field="family">Nagy</span><span data-omi-field="given">Ádám</span></span><span data-omi-field="title">Egyháztörténet</span><span data-omi-field="year">2020</span><span data-omi-field="publisher">Példa Kiadó</span><span data-omi-field="isbn">978-1-4028-9462-6</span></span>'
H3='<span data-omi-biblio-type="book"><span data-omi-role="author"><span data-omi-field="family">علي</span><span data-omi-field="given">نور</span></span><span data-omi-field="title">مرحبا – 😀</span><span data-omi-field="year">2021</span><span data-omi-field="publisher">دار</span></span>'
JATS=previous.JATS
HTML=previous.HTML
for old,j,h in zip(("Müller. Geschichte &amp; Kultur (2019).","Árvíz. Egyháztörténet (2020).","مرحبا – 2021"),(J1,J2,J3),(H1,H2,H3)):
    JATS=JATS.replace(("<mixed-citation>"+old+"</mixed-citation>").encode(),j.encode())
    HTML=HTML.replace(old.encode(),h.encode())
EXPECTED=dict(paragraphs=previous.EXPECTED["paragraphs"],citations=previous.EXPECTED["citations"],bibliography=[
    dict(id="r1",language="de",type="journal",authors=[dict(family="Müller",given="Anna"),dict(family="Kovács",given="Éva")],
         fields=dict(title="Geschichte & Kultur",journal="Historica",year="2019",publisher="Example Press",volume="07",issue="2",firstPage="101",lastPage="120",doi="10.0000/Fixture.A",issn="1234-5679")),
    dict(id="r2",language="hu",type="book",authors=[dict(family="Nagy",given="Ádám")],fields=dict(title="Egyháztörténet",year="2020",publisher="Példa Kiadó",isbn="978-1-4028-9462-6")),
    dict(id="r3",language="ar",type="book",authors=[dict(family="علي",given="نور")],fields=dict(title="مرحبا – 😀",year="2021",publisher="دار"))])

class StructuredBibliographyTest(unittest.TestCase):
    def test_both_real_routes(self):
        for sf,tf,source in (("jats","html",JATS),("html","jats",HTML)):
            with self.subTest(sf=sf):
                report,files=m.run(source,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["bibliographyCount"],3)
                self.assertEqual(report["citationCount"],4)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["outcome"],"pass")
                    self.assertEqual(len(report[key]["checks"]),12)
                target,returned=files["target."+m.EXT[tf]],files["returned."+m.EXT[sf]]
                for data,fmt in ((source,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(data,fmt),EXPECTED)
                self.assertEqual(json.loads(files["intermediate.json"]),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.ref.digest(source),intermediate=m.ref.digest(files["intermediate.json"]),target=m.ref.digest(target),returned=m.ref.digest(returned)))
                self.assertEqual((report,files),m.run(source,sf,tf))

    def test_author_boundary_shift_with_unchanged_lexical_text(self):
        changed=JATS.replace("<surname>Müller</surname><given-names>Anna</given-names>".encode(),"<surname>Mülle</surname><given-names>rAnna</given-names>".encode())
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(changed,"jats"))["checks"]}
        self.assertEqual(checks["bibliography-text"],"pass")
        self.assertEqual(checks["bibliography-author-order"],"fail")
        self.assertEqual(checks["citation-target-order"],"pass")

    def test_field_boundary_shift_with_unchanged_lexical_text(self):
        changed=HTML.replace(b'field="volume">07</span><span data-omi-field="issue">2',b'field="volume">0</span><span data-omi-field="issue">72')
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(changed,"html"))["checks"]}
        self.assertEqual(checks["bibliography-text"],"pass")
        self.assertEqual(checks["bibliography-structured-fields"],"fail")

    def test_author_order_and_identifiers(self):
        model=json.loads(json.dumps(EXPECTED))
        model["bibliography"][0]["authors"].reverse()
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(m.encode(model,"html"),"html"))["checks"]}
        self.assertEqual(checks["bibliography-author-order"],"fail")
        report,files=m.run(JATS,"jats","html")
        fields=m.observe(files["target.html"],"html")["bibliography"][0]["fields"]
        self.assertEqual(fields["doi"],"10.0000/Fixture.A")
        self.assertEqual(fields["volume"],"07")
        self.assertEqual(fields["issn"],"1234-5679")

    def test_reject_unknown_fields_or_markup(self):
        for old,new in ((b'pub-id-type="doi"',b'pub-id-type="pmid"'),(b'<year>2019</year>',b'<year>2019</year><year>2020</year>'),(b'<volume>07</volume>',b'<volume><bold>07</bold></volume>'),(b'person-group-type="author"',b'person-group-type="editor"')):
            with self.subTest(new=new),self.assertRaises(m.body.ReviewError):
                m.run(JATS.replace(old,new),"jats","html")
        with self.assertRaises(m.body.ReviewError):
            m.run(HTML.replace(b'data-omi-field="isbn"',b'data-omi-field="unknown"'),"html","jats")

    def test_type_rules_limits_and_optional_fields(self):
        for key,val in (("year","2020-2021"),("isbn","book-only"),("title",""),("lastPage","x"*4097)):
            model=json.loads(json.dumps(EXPECTED))
            model["bibliography"][0]["fields"][key]=val
            with self.subTest(key=key),self.assertRaises(m.body.ReviewError):
                m.encode(model,"jats")
        model=json.loads(json.dumps(EXPECTED))
        del model["bibliography"][0]["fields"]["firstPage"]
        with self.assertRaisesRegex(m.body.ReviewError,"INCOMPLETE_PAGE_RANGE"):
            m.encode(model,"html")
        model=json.loads(json.dumps(EXPECTED))
        model["bibliography"][0]["authors"]*=17
        with self.assertRaises(m.body.ReviewError):
            m.encode(model,"html")
        model=json.loads(json.dumps(EXPECTED))
        del model["bibliography"][0]["fields"]["doi"]
        report,files=m.run(m.encode(model,"html"),"html","jats")
        self.assertEqual(report["fixtureOutcome"],"pass")
        self.assertNotIn("doi",m.observe(files["target.xml"],"jats")["bibliography"][0]["fields"])

    def test_previous_plain_profile_and_bad_targets(self):
        with self.assertRaises(m.plain.body.ReviewError):
            m.plain.run(JATS,"jats","html")
        with self.assertRaises(m.body.ReviewError):
            m.run(HTML.replace(b'href="#r2"',b'href="#missing"'),"html","jats")

    def test_cli_writes_bound_files_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.xml";source.write_bytes(JATS)
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-web-structured-bibliography-roundtrip.py"),"jats","html",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.ref.digest((out/"target.html").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),JATS)

if __name__=="__main__":
    unittest.main()
