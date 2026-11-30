import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from exchange_native_publication_roundtrip_test import EPUB_PARTS,IDML_PARTS,archive,change,NS

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_endnotes",ROOT/"scripts/run-exchange-publication-endnote-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Independently authored changes to the earlier plain-text fixtures.
def anchor(ident,label):
    return '<a epub:type="noteref" href="#'+ident+'">'+label+'</a>'
def source(ident):
    return '<Endnote Self="'+ident+'" EndnoteTextRange="r-'+ident+'"/>'
N1="Jegyzet &amp; forrás"
N2="Anmerkung – példa"
A="u000001-e1"
B="u000002-e1"
SECTION='<section epub:type="endnotes" role="doc-endnotes"><h2>Endnotes</h2><ol><li id="'+A+'">'+N1+'</li><li id="'+B+'">'+N2+'</li></ol></section>'
EPUB_NOTES=[(p,v.replace("Árvíz","Árvíz"+anchor(A,"1")).replace("Grüße","Grüße"+anchor(B,"2")).replace("</body>",SECTION+"</body>") if p=="EPUB/text.xhtml" else v) for p,v in EPUB_PARTS]
def span(ident,text):
    return '<ParagraphStyleRange><EndnoteRange Self="r-'+ident+'" SourceEndnote="'+ident+'"><CharacterStyleRange><Content><?ACE 4?>'+text+'</Content></CharacterStyleRange></EndnoteRange><CharacterStyleRange><Br/></CharacterStyleRange></ParagraphStyleRange>'
END='<idPkg:Story xmlns:idPkg="'+NS+'" DOMVersion="20.0"><Story Self="fixture-endnotes" IsEndnoteStory="true">'+span(A,N1)+span(B,N2)+'</Story></idPkg:Story>'
def edit_idml(p,v):
    if p=="designmap.xml":
        return v.replace('StoryList="u000001 u000002"','StoryList="u000001 u000002 fixture-endnotes"').replace("</Document>",'<idPkg:Story src="Stories/Story_fixture-endnotes.xml"/></Document>')
    if p=="Spreads/Spread_fixture.xml":
        return v.replace("</Spread>",'<EndnoteTextFrame Self="fixture-endnote-frame" ParentStory="fixture-endnotes" PreviousTextFrame="n" NextTextFrame="n"/></Spread>')
    if p=="Stories/Story_u000001.xml":
        return v.replace("Árvíz","Árvíz</Content>"+source(A)+"<Content>")
    if p=="Stories/Story_u000002.xml":
        return v.replace("Grüße","Grüße</Content>"+source(B)+"<Content>")
    return v
IDML_NOTES=[(p,edit_idml(p,v)) for p,v in IDML_PARTS]+[("Stories/Story_fixture-endnotes.xml",END)]
EPUB=archive(EPUB_NOTES)
IDML=archive(IDML_NOTES)
EXPECTED={"records":[dict(id="u000001",text="Árvíztűrő & <szöveg>"),dict(id="u000002",text="Grüße – مرحبا")],
          "notes":[dict(id=A,owner="u000001",offset=5,kind="endnote",text="Jegyzet & forrás"),
                   dict(id=B,owner="u000002",offset=5,kind="endnote",text=N2)]}

class PublicationEndnoteRoundTripTest(unittest.TestCase):
    def test_both_fixture_routes(self):
        for sf,tf,data in (("epub","idml",EPUB),("idml","epub",IDML)):
            with self.subTest(route=(sf,tf)):
                report,files=m.run(data,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["noteCount"],2)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["fixtureOutcome"],"pass")
                    self.assertEqual(report[key]["outcome"],"indeterminate")
                    self.assertEqual([x["outcome"] for x in report[key]["checks"]],["pass"]*4+["indeterminate"]*4)
                target,returned=files["target."+tf],files["returned."+sf]
                for native,fmt in ((data,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(native,fmt),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.pub.ref.digest(data),intermediate=m.pub.ref.digest(files["intermediate.json"]),target=m.pub.ref.digest(target),returned=m.pub.ref.digest(returned)))
                self.assertEqual((report,files),m.run(data,sf,tf))

    def test_independent_anchor_and_text_changes(self):
        a=anchor(A,"1")
        modified=change(EPUB_NOTES,"EPUB/text.xhtml","Árvíz"+a,"Árví"+a+"z")
        result=m.compare(EXPECTED,m.observe(modified,"epub"))
        self.assertEqual(result["fixtureOutcome"],"fail")
        checks={c["id"]:c["outcome"] for c in result["checks"]}
        self.assertEqual(checks["text"],"pass")
        self.assertEqual(checks["note-anchor-order"],"fail")
        modified=change(IDML_NOTES,m.END_PATH,"Jegyzet","Másik")
        result=m.compare(EXPECTED,m.observe(modified,"idml"))
        self.assertEqual(next(c for c in result["checks"] if c["id"]=="note-text")["outcome"],"fail")

    def test_reciprocal_and_frame_evidence_rejected(self):
        for path,old,new in (
            (m.END_PATH,'SourceEndnote="'+A+'"','SourceEndnote="absent"'),
            ("Spreads/Spread_fixture.xml",'ParentStory="fixture-endnotes"','ParentStory="u000001"'),
            (m.END_PATH,'IsEndnoteStory="true"','IsEndnoteStory="false"'),
            (m.END_PATH,"<?ACE 4?>","<?UNKNOWN 4?>")):
            data=change(IDML_NOTES,path,old,new)
            with self.subTest(path=path,old=old),self.assertRaises(m.body.ReviewError):
                m.observe(data,"idml")
            with self.assertRaises(m.body.ReviewError):
                m.run(data,"idml","epub")

    def test_orphan_duplicate_mixed_and_extra_content(self):
        for data,fmt,target in (
            (change(EPUB_NOTES,"EPUB/text.xhtml",anchor(A,"1"),""),"epub","idml"),
            (change(EPUB_NOTES,"EPUB/text.xhtml",anchor(A,"1"),anchor(A,"1")*2),"epub","idml"),
            (change(EPUB_NOTES,"EPUB/text.xhtml",'epub:type="endnotes"','epub:type="footnotes"'),"epub","idml"),
            (archive(IDML_NOTES+[("Resources/extra.xml","<extra/>")]),"idml","epub"),
            (change(IDML_NOTES,m.END_PATH,N1,"<TextVariableInstance Self=\"u900\"/>"),"idml","epub")):
            with self.subTest(fmt=fmt),self.assertRaises(m.body.ReviewError):
                m.run(data,fmt,target)

    def test_unsafe_archive_and_model_limits(self):
        with self.assertRaisesRegex(m.body.ReviewError,"UNSAFE_ARCHIVE"):
            m.run(archive(EPUB_NOTES+[("../escape","x")]),"epub","idml")
        model=m.decode(EPUB,"epub")
        model["notes"][0]["kind"]="footnote"
        with self.assertRaisesRegex(m.body.ReviewError,"MIXED_NOTE_MAPPING_UNVERIFIED"):
            m.members(model,"idml")
        model=m.decode(EPUB,"epub")
        model["notes"][0]["offset"]=999
        with self.assertRaisesRegex(m.body.ReviewError,"INVALID_NOTE_ANCHOR"):
            m.members(model,"idml")

    def test_cli_writes_bound_files_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.epub";source.write_bytes(EPUB)
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-publication-endnote-roundtrip.py"),"epub","idml",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.pub.ref.digest((out/"target.idml").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),EPUB)

if __name__=="__main__":
    unittest.main()
