import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_web_bibliography_roundtrip_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("contributors",ROOT/"scripts/run-exchange-web-contributor-bibliography-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Independently authored XML and HTML, with separate semantic expectations.
J1='<element-citation publication-type="book"><person-group person-group-type="author"><name><surname>Nagy</surname><given-names>Éva</given-names></name><collab>Levéltár</collab></person-group><person-group person-group-type="editor"><name><surname>Kiss</surname><given-names>Anna</given-names></name></person-group><person-group person-group-type="translator"><name><surname>Müller</surname><given-names>Max</given-names></name></person-group><part-title>Fejezet</part-title><source>Tanulmányok</source><year>2025</year><publisher-name>Példa</publisher-name><publisher-loc>Budapest</publisher-loc><fpage>007</fpage><lpage>019</lpage><isbn>978-1-4028-9462-6</isbn></element-citation>'
J2='<element-citation publication-type="book"><person-group person-group-type="editor"><collab>Kutatócsoport</collab><name><surname>Kovács</surname><given-names>Ádám</given-names></name></person-group><source>Gyűjtemény</source><year>2024</year><publisher-name>Példa</publisher-name></element-citation>'
J3='<element-citation publication-type="journal"><person-group person-group-type="author"><collab>Archive</collab></person-group><article-title>Article 😀</article-title><source>Historica</source><year>2023</year></element-citation>'
H1='<span data-omi-biblio-type="chapter"><span data-omi-role="author" data-omi-kind="person"><span data-omi-field="family">Nagy</span><span data-omi-field="given">Éva</span></span><span data-omi-role="author" data-omi-kind="organization"><span data-omi-field="literal">Levéltár</span></span><span data-omi-role="editor" data-omi-kind="person"><span data-omi-field="family">Kiss</span><span data-omi-field="given">Anna</span></span><span data-omi-role="translator" data-omi-kind="person"><span data-omi-field="family">Müller</span><span data-omi-field="given">Max</span></span><span data-omi-field="title">Fejezet</span><span data-omi-field="containerTitle">Tanulmányok</span><span data-omi-field="year">2025</span><span data-omi-field="publisher">Példa</span><span data-omi-field="publisherPlace">Budapest</span><span data-omi-field="firstPage">007</span><span data-omi-field="lastPage">019</span><span data-omi-field="isbn">978-1-4028-9462-6</span></span>'
H2='<span data-omi-biblio-type="collection"><span data-omi-role="editor" data-omi-kind="organization"><span data-omi-field="literal">Kutatócsoport</span></span><span data-omi-role="editor" data-omi-kind="person"><span data-omi-field="family">Kovács</span><span data-omi-field="given">Ádám</span></span><span data-omi-field="title">Gyűjtemény</span><span data-omi-field="year">2024</span><span data-omi-field="publisher">Példa</span></span>'
H3='<span data-omi-biblio-type="journal"><span data-omi-role="author" data-omi-kind="organization"><span data-omi-field="literal">Archive</span></span><span data-omi-field="title">Article 😀</span><span data-omi-field="journal">Historica</span><span data-omi-field="year">2023</span></span>'
JATS=previous.JATS
HTML=previous.HTML
for old,j,h in zip(("Müller. Geschichte &amp; Kultur (2019).","Árvíz. Egyháztörténet (2020).","مرحبا – 2021"),(J1,J2,J3),(H1,H2,H3)):
    JATS=JATS.replace(("<mixed-citation>"+old+"</mixed-citation>").encode(),j.encode())
    HTML=HTML.replace(old.encode(),h.encode())

def person(role,family,given):
    return dict(role=role,kind="person",family=family,given=given)

def organization(role,literal):
    return dict(role=role,kind="organization",literal=literal)

EXPECTED=dict(paragraphs=previous.EXPECTED["paragraphs"],citations=previous.EXPECTED["citations"],bibliography=[
    dict(id="r1",language="de",type="chapter",contributors=[person("author","Nagy","Éva"),organization("author","Levéltár"),person("editor","Kiss","Anna"),person("translator","Müller","Max")],
         fields=dict(title="Fejezet",containerTitle="Tanulmányok",year="2025",publisher="Példa",publisherPlace="Budapest",firstPage="007",lastPage="019",isbn="978-1-4028-9462-6")),
    dict(id="r2",language="hu",type="collection",contributors=[organization("editor","Kutatócsoport"),person("editor","Kovács","Ádám")],
         fields=dict(title="Gyűjtemény",year="2024",publisher="Példa")),
    dict(id="r3",language="ar",type="journal",contributors=[organization("author","Archive")],
         fields=dict(title="Article 😀",journal="Historica",year="2023"))])

class ContributorBibliographyTest(unittest.TestCase):
    def test_both_native_routes(self):
        for sf,tf,source in (("jats","html",JATS),("html","jats",HTML)):
            with self.subTest(sf=sf):
                report,files=m.run(source,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["citationCount"],4)
                self.assertEqual(report["bibliographyCount"],3)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["outcome"],"pass")
                    self.assertEqual(len(report[key]["checks"]),12)
                target,returned=files["target."+m.EXT[tf]],files["returned."+m.EXT[sf]]
                for data,fmt in ((source,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(data,fmt),EXPECTED)
                self.assertEqual(json.loads(files["intermediate.json"]),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.ref.digest(source),intermediate=m.ref.digest(files["intermediate.json"]),target=m.ref.digest(target),returned=m.ref.digest(returned)))

    def test_role_change_without_lexical_change(self):
        changed=JATS.replace(b'person-group-type="translator"',b'person-group-type="editor"')
        # A duplicate editor group is outside the profile; merge adjacent groups
        # to construct a valid but semantically different native observation.
        changed=changed.replace(b'</person-group><person-group person-group-type="editor"><name><surname>M',b'<name><surname>M')
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(changed,"jats"))["checks"]}
        self.assertEqual(checks["bibliography-text"],"pass")
        self.assertEqual(checks["bibliography-contributor-order-and-roles"],"fail")

    def test_chapter_boundary_change(self):
        changed=HTML.replace(b'field="title">Fejezet</span><span data-omi-field="containerTitle">Tanulm',b'field="title">Fejeze</span><span data-omi-field="containerTitle">tTanulm')
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(changed,"html"))["checks"]}
        self.assertEqual(checks["bibliography-text"],"pass")
        self.assertEqual(checks["bibliography-structured-fields"],"fail")

    def test_invalid_type_and_role_rules(self):
        for change in (
            lambda r:r["fields"].pop("containerTitle"),
            lambda r:r["fields"].update(journal="wrong"),
            lambda r:r["contributors"].reverse(),
            lambda r:r["contributors"][0].update(role="unknown"),
            lambda r:r["contributors"][1].update(literal=""),
            lambda r:r["contributors"].extend(r["contributors"]*9),
            lambda r:r["fields"].pop("firstPage"),
        ):
            model=copy.deepcopy(EXPECTED)
            change(model["bibliography"][0])
            with self.assertRaises(m.body.ReviewError):
                m.encode(model,"html")
        model=copy.deepcopy(EXPECTED)
        model["bibliography"][1]["contributors"][0]["role"]="author"
        with self.assertRaises(m.body.ReviewError):
            m.encode(model,"jats")

    def test_native_unknown_markup(self):
        for old,new in ((b'<part-title>',b'<chapter-title>'),(b'<collab>',b'<collab extra="x">'),
                        (b'person-group-type="translator"',b'person-group-type="unknown"'),
                        (b'<year>2025</year>',b'<year>2025</year><year>2026</year>')):
            with self.subTest(new=new),self.assertRaises(m.body.ReviewError):
                m.run(JATS.replace(old,new),"jats","html")
        with self.assertRaises(m.body.ReviewError):
            m.run(HTML.replace(b'data-omi-kind="organization"',b'data-omi-kind="other"'),"html","jats")

    def test_authored_book_and_optional_fields(self):
        model=copy.deepcopy(EXPECTED)
        record=model["bibliography"][0]
        record["type"]="book"
        record["fields"].pop("containerTitle")
        record["fields"].pop("isbn")
        report,files=m.run(m.encode(model,"html"),"html","jats")
        self.assertEqual(report["fixtureOutcome"],"pass")
        self.assertEqual(m.observe(files["target.xml"],"jats"),model)

if __name__=="__main__":
    unittest.main()
