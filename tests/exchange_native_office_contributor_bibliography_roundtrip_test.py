import copy
import importlib.util
import json
import unittest
from pathlib import Path
from exchange_native_body_test import archive
import exchange_native_office_bibliography_roundtrip_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("office_contributors",ROOT/"scripts/run-exchange-office-contributor-bibliography-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

WORD_NAMES='<b:Author><b:Author><b:NameList><b:Person><b:Last>Nagy</b:Last><b:First>Éva</b:First><b:Middle>Anna</b:Middle></b:Person><b:Person><b:Last>Kiss</b:Last><b:First>Ádám</b:First><b:Middle></b:Middle></b:Person></b:NameList></b:Author><b:Editor><b:NameList><b:Person><b:Last>Kovács</b:Last><b:First>Judit</b:First><b:Middle></b:Middle></b:Person></b:NameList></b:Editor><b:Translator><b:NameList><b:Person><b:Last>Müller</b:Last><b:First>Max</b:First><b:Middle></b:Middle></b:Person></b:NameList></b:Translator></b:Author>'
SOURCE=previous.SOURCE.replace('<b:Author><b:Author><b:Corporate>Levéltár</b:Corporate></b:Author></b:Author>',WORD_NAMES)
ODF=previous.ODF.replace('text:author="Levéltár"','text:author="Nagy Éva Anna; Kiss Ádám" text:editor="Kovács Judit"')
SIDE='<c:contributors xmlns:c="urn:omi:profile:office-contributors:0.1.0" profile="urn:omi:profile:reference-office-contributor-bibliography-roundtrip:0.1.0"><c:record id="R2"><c:person role="author"><c:family>Nagy</c:family><c:given>Éva</c:given><c:middle>Anna</c:middle></c:person><c:person role="author"><c:family>Kiss</c:family><c:given>Ádám</c:given><c:middle/></c:person><c:person role="editor"><c:family>Kovács</c:family><c:given>Judit</c:given><c:middle/></c:person><c:person role="translator"><c:family>Müller</c:family><c:given>Max</c:given><c:middle/></c:person></c:record><c:record id="R1"><c:organization role="author"><c:literal>Archive</c:literal></c:organization></c:record></c:contributors>'
MANIFEST=m.office.MANIFEST.replace('</manifest:manifest>','<manifest:file-entry manifest:full-path="omi-bibliography-contributors.xml" manifest:media-type="text/xml"/></manifest:manifest>')
def odt(content=ODF,side=SIDE,manifest=MANIFEST):
    return archive([("mimetype",m.body.ODT_TYPE),("content.xml",content),("META-INF/manifest.xml",manifest),(m.SIDE,side)])
EXPECTED=copy.deepcopy(previous.EXPECTED)
for r in EXPECTED["bibliography"]:
    r.pop("author")
EXPECTED["bibliography"][0]["contributors"]=[
    dict(role="author",kind="person",family="Nagy",given="Éva",middle="Anna"),
    dict(role="author",kind="person",family="Kiss",given="Ádám",middle=""),
    dict(role="editor",kind="person",family="Kovács",given="Judit",middle=""),
    dict(role="translator",kind="person",family="Müller",given="Max",middle="")]
EXPECTED["bibliography"][1]["contributors"]=[dict(role="author",kind="organization",literal="Archive")]

class OfficeContributorTest(unittest.TestCase):
    def test_both_independent_routes(self):
        for sf,tf,data in (("docx","odt",previous.docx(source=SOURCE)),("odt","docx",odt())):
            with self.subTest(sf=sf):
                report,files=m.run(data,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(json.loads(files["intermediate.json"]),EXPECTED)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(len(report[key]["checks"]),13)
                    self.assertEqual(report[key]["outcome"],"pass")
                for raw,fmt in ((data,sf),(files["target."+tf],tf),(files["returned."+sf],sf)):
                    self.assertEqual(m.observe(raw,fmt),EXPECTED)

    def test_name_boundary_detected_with_same_display(self):
        altered=SIDE.replace('<c:given>Éva</c:given><c:middle>Anna</c:middle>','<c:given>Éva Anna</c:given><c:middle/>')
        observed=m.observe(odt(side=altered),"odt")
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,observed)["checks"]}
        self.assertEqual(checks["bibliography-author-literal"],"pass")
        self.assertEqual(checks["contributor-name-components"],"fail")

    def test_missing_conflicting_or_unregistered_context(self):
        for raw in (previous.odt(ODF),odt(content=ODF.replace("Nagy Éva Anna","Nagy Éva",1)),
                    odt(content=ODF.replace(' text:editor="Kovács Judit"','',1)),odt(manifest=m.office.MANIFEST),
                    odt(side=SIDE.replace('id="R1"','id="R2"')),odt(side=SIDE.replace('id="R1"','id="Unknown"'))):
            with self.assertRaises(m.body.ReviewError):
                m.run(raw,"odt","docx")

    def test_role_and_name_changes(self):
        model=copy.deepcopy(EXPECTED)
        model["bibliography"][0]["contributors"][3]["role"]="editor"
        report,files=m.run(m.encode(model,"docx"),"docx","odt")
        self.assertEqual(report["fixtureOutcome"],"pass")
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(files["target.odt"],"odt"))["checks"]}
        self.assertEqual(checks["contributor-role-order"],"fail")

    def test_unsupported_roles_mixed_names_and_limits(self):
        for change in (
            lambda a:a.append(dict(role="translator",kind="organization",literal="Office")),
            lambda a:a.insert(0,dict(role="author",kind="organization",literal="Office")),
            lambda a:a.reverse(),
            lambda a:a[0].update(given=""),
            lambda a:a[0].update(middle="x"*256),
            lambda a:a.extend(a*9),
        ):
            model=copy.deepcopy(EXPECTED)
            change(model["bibliography"][0]["contributors"])
            with self.assertRaises(m.body.ReviewError):
                m.encode(model,"docx")

    def test_unknown_native_structure_rejected(self):
        for changed in (SOURCE.replace("<b:Middle>Anna</b:Middle>","<b:Middle>Anna</b:Middle><b:Suffix>Jr.</b:Suffix>"),
                        SOURCE.replace("<b:Person>","<b:Person custom='x'>",1)):
            with self.assertRaises(m.body.ReviewError):
                m.run(previous.docx(source=changed),"docx","odt")
        with self.assertRaises(m.body.ReviewError):
            m.run(odt(side=SIDE.replace('role="translator"','role="unknown"')),"odt","docx")

if __name__=="__main__":
    unittest.main()
