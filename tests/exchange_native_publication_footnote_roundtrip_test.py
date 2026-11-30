import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from exchange_native_publication_roundtrip_test import EPUB_PARTS,IDML_PARTS,archive,change

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_notes",ROOT/"scripts/run-exchange-publication-footnote-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Independent native fixture edits, rather than converter-produced inputs.
def anchor(ident,label):
    return '<a epub:type="noteref" href="#'+ident+'">'+label+'</a>'
def aside(ident,value):
    return '<aside id="'+ident+'" epub:type="footnote"><p>'+value+'</p></aside>'
def foot(value):
    return '<Footnote><ParagraphStyleRange><CharacterStyleRange><Content>'+value+'</Content></CharacterStyleRange></ParagraphStyleRange></Footnote>'
N1="Jegyzet &amp; forrás"
N2="Anmerkung – példa"
EPUB_NOTES=[(p,v.replace("Árvíz","Árvíz"+anchor("u000001-f1","1")).replace("Grüße","Grüße"+anchor("u000002-f1","2")).replace("</body>",aside("u000001-f1",N1)+aside("u000002-f1",N2)+"</body>") if p=="EPUB/text.xhtml" else v) for p,v in EPUB_PARTS]
IDML_NOTES=[(p,v.replace("Árvíz","Árvíz</Content>"+foot(N1)+"<Content>") if p=="Stories/Story_u000001.xml" else v.replace("Grüße","Grüße</Content>"+foot(N2)+"<Content>") if p=="Stories/Story_u000002.xml" else v) for p,v in IDML_PARTS]
EPUB=archive(EPUB_NOTES)
IDML=archive(IDML_NOTES)
EXPECTED={"records":[dict(id="u000001",text="Árvíztűrő & <szöveg>"),dict(id="u000002",text="Grüße – مرحبا")],
          "notes":[dict(id="u000001-f1",owner="u000001",offset=5,kind="footnote",text="Jegyzet & forrás"),
                   dict(id="u000002-f1",owner="u000002",offset=5,kind="footnote",text=N2)]}

class PublicationFootnoteRoundTripTest(unittest.TestCase):
    def test_both_routes(self):
        for sf,tf,source in (("epub","idml",EPUB),("idml","epub",IDML)):
            with self.subTest(route=(sf,tf)):
                report,files=m.run(source,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["noteCount"],2)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["fixtureOutcome"],"pass")
                    self.assertEqual(report[key]["outcome"],"indeterminate")
                    self.assertEqual([x["outcome"] for x in report[key]["checks"]],["pass"]*4+["indeterminate"]*4)
                target,returned=files["target."+tf],files["returned."+sf]
                for data,fmt in ((source,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(data,fmt),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.pub.ref.digest(source),intermediate=m.pub.ref.digest(files["intermediate.json"]),target=m.pub.ref.digest(target),returned=m.pub.ref.digest(returned)))
                self.assertEqual((report,files),m.run(source,sf,tf))

    def test_endnote_rejected_not_flattened(self):
        for source,sf,tf in (
            (change(EPUB_NOTES,"EPUB/text.xhtml",'epub:type="footnote"','epub:type="endnote"'),"epub","idml"),
            (change(EPUB_NOTES,"EPUB/text.xhtml",'epub:type="footnote"','epub:type="rearnote"'),"epub","idml"),
            (archive([(p,v.replace("<Footnote>","<Endnote>").replace("</Footnote>","</Endnote>") if p=="Stories/Story_u000001.xml" else v) for p,v in IDML_NOTES]),"idml","epub")):
            with self.subTest(sf=sf),self.assertRaisesRegex(m.body.ReviewError,"ENDNOTE_MAPPING_UNVERIFIED"):
                m.run(source,sf,tf)

    def test_independent_anchor_mutation(self):
        a=anchor("u000001-f1","1")
        modified=change(EPUB_NOTES,"EPUB/text.xhtml","Árvíz"+a,"Árví"+a+"z")
        result=m.compare(EXPECTED,m.observe(modified,"epub"))
        checks={c["id"]:c["outcome"] for c in result["checks"]}
        self.assertEqual(checks["text"],"pass")
        self.assertEqual(checks["note-anchor-order"],"fail")
        self.assertEqual(result["fixtureOutcome"],"fail")

    def test_independent_note_text_mutation(self):
        modified=change(IDML_NOTES,"Stories/Story_u000001.xml","Jegyzet","Másik")
        result=m.compare(EXPECTED,m.observe(modified,"idml"))
        self.assertEqual(next(c for c in result["checks"] if c["id"]=="note-text")["outcome"],"fail")

    def test_missing_duplicate_or_unsupported_ids(self):
        a=anchor("u000001-f1","1")
        for old,new,code in [(a,anchor("u000001-f2","1"),"UNRESOLVED_NOTE"),
                             (a,a+a,"UNSUPPORTED_NOTE_ID"),
                             ('u000001-f1','other-note',"UNSUPPORTED_NOTE_ID"),
                             (a,"","UNSUPPORTED_FOOTNOTE_FIXTURE")]:
            with self.subTest(code=code),self.assertRaisesRegex(m.body.ReviewError,code):
                m.run(change(EPUB_NOTES,"EPUB/text.xhtml",old,new),"epub","idml")

    def test_unsupported_content_and_inventory(self):
        for source,sf,tf in (
            (change(EPUB_NOTES,"EPUB/text.xhtml",N1,"<em>"+N1+"</em>"),"epub","idml"),
            (change(IDML_NOTES,"Stories/Story_u000001.xml","<Footnote>","<Footnote Self=\"custom\">"),"idml","epub"),
            (archive(EPUB_NOTES+[("EPUB/extra.xhtml","<extra/>")]),"epub","idml")):
            with self.assertRaises(m.body.ReviewError):
                m.run(source,sf,tf)

    def test_boundary_and_same_position(self):
        model=m.decode(EPUB,"epub")
        model["notes"][0]["offset"]=0
        model["notes"].insert(1,dict(id="u000001-f2",owner="u000001",offset=0,kind="footnote",text="Second note"))
        for sf,tf in (("epub","idml"),("idml","epub")):
            report,files=m.run(m.pub.office.archive(m.members(model,sf)),sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual([n["offset"] for n in m.observe(files["target."+tf],tf)["notes"]],[0,0,5])

    def test_cli_writes_bound_files_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.epub";source.write_bytes(EPUB)
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-publication-footnote-roundtrip.py"),"epub","idml",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.pub.ref.digest((out/"target.idml").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),EPUB)

if __name__=="__main__":
    unittest.main()
