import importlib.util
import itertools
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import exchange_native_publication_multiparagraph_note_roundtrip_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("formatted_pub",ROOT/"scripts/run-exchange-publication-formatted-note-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

f=previous.f
EXTRA=previous.EXTRA
def edit(path,value,kind,fmt):
    # Independent native fixture edits, rather than converter outputs.
    if fmt=="epub" and path=="EPUB/text.xhtml":
        return value.replace("<p>Jegyzet &amp; forrás</p>","<p><b><i>Jegyzet</i></b> &amp; <u>forrás</u></p>").replace("<p>"+EXTRA+"</p>","<p><b><sup>Második</sup></b> – <sub>😀</sub></p>")
    if fmt=="idml" and (path=="Stories/Story_u000001.xml" and kind=="footnote" or path==m.multi.end.END_PATH and kind=="endnote"):
        marker="<?ACE 4?>" if kind=="endnote" else ""
        old="<CharacterStyleRange><Content>"+marker+"Jegyzet &amp; forrás</Content>"
        new='<CharacterStyleRange FontStyle="Bold Italic"><Content>'+marker+'Jegyzet</Content></CharacterStyleRange><CharacterStyleRange><Content> &amp; </Content></CharacterStyleRange><CharacterStyleRange Underline="true"><Content>forrás</Content>'
        value=value.replace(old,new)
        old="<CharacterStyleRange><Content>"+EXTRA+"</Content>"
        new='<CharacterStyleRange FontStyle="Bold" Position="Superscript"><Content>Második</Content></CharacterStyleRange><CharacterStyleRange><Content> – </Content></CharacterStyleRange><CharacterStyleRange Position="Subscript"><Content>😀</Content>'
        return value.replace(old,new)
    return value

FIXTURES={(kind,fmt):[(p,edit(p,v,kind,fmt)) for p,v in entries] for (kind,fmt),entries in previous.FIXTURES.items()}
def run(text,*marks):
    return dict(text=text,marks=list(marks))
def expected(kind):
    model=previous.expected(kind)
    for n in model["notes"]:
        n["paragraphs"]=[[run(p)] if p else [] for p in n["paragraphs"]]
    model["notes"][0]["paragraphs"]=[[run("Jegyzet","bold","italic"),run(" & "),run("forrás","underline")],[],[run("Második","bold","superscript"),run(" – "),run("😀","subscript")]]
    return model

class PublicationFormattedNoteTest(unittest.TestCase):
    def test_four_fixture_routes(self):
        for (kind,sf),entries in FIXTURES.items():
            tf="idml" if sf=="epub" else "epub"
            with self.subTest(kind=kind,route=(sf,tf)):
                source=f.archive(entries)
                report,files=m.run(source,sf,tf,kind)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["outcome"],"indeterminate")
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["fixtureOutcome"],"pass")
                    self.assertEqual([x["outcome"] for x in report[key]["checks"]],["pass"]*6+["indeterminate"]*4)
                target,returned=files["target."+tf],files["returned."+sf]
                for data,fmt in ((source,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(data,fmt,kind),expected(kind))
                self.assertEqual(report["artifacts"],dict(source=m.pub.ref.digest(source),intermediate=m.pub.ref.digest(files["intermediate.json"]),target=m.pub.ref.digest(target),returned=m.pub.ref.digest(returned)))
                self.assertEqual((report,files),m.run(source,sf,tf,kind))

    def test_all_combinations_for_each_class_and_direction(self):
        for flags in itertools.product((False,True),repeat=3):
            for vertical in (None,"superscript","subscript"):
                marks=[k for k,on in zip(m.MARKS[:3],flags) if on]+([vertical] if vertical else [])
                for kind in ("footnote","endnote"):
                    for sf,tf in (("epub","idml"),("idml","epub")):
                        with self.subTest(kind=kind,sf=sf,marks=marks):
                            model=expected(kind)
                            model["notes"][0]["paragraphs"]=[[dict(text="Á😀",marks=marks)]]
                            report,files=m.run(m.pub.office.archive(m.members(model,sf,kind)),sf,tf,kind)
                            self.assertEqual(report["fixtureOutcome"],"pass")
                            self.assertEqual(m.observe(files["target."+tf],tf,kind),model)

    def test_mark_shift_and_plain_text(self):
        for kind in ("footnote","endnote"):
            changed=f.change(FIXTURES[kind,"epub"],"EPUB/text.xhtml","<b><i>Jegyzet</i></b> &amp; ","<b><i>Jegyze</i></b>t &amp; ")
            checks={c["id"]:c["outcome"] for c in m.compare(expected(kind),m.observe(changed,"epub",kind))["checks"]}
            self.assertEqual(checks["note-text"],"pass")
            self.assertEqual(checks["note-paragraph-boundaries"],"pass")
            self.assertEqual(checks["note-inline-mark-ranges"],"fail")

    def test_idml_declaration_shift(self):
        for kind in ("footnote","endnote"):
            path="Stories/Story_u000001.xml" if kind=="footnote" else m.multi.end.END_PATH
            changed=f.change(FIXTURES[kind,"idml"],path,'FontStyle="Bold Italic"','FontStyle="Italic"')
            checks={c["id"]:c["outcome"] for c in m.compare(expected(kind),m.observe(changed,"idml",kind))["checks"]}
            self.assertEqual(checks["note-text"],"pass")
            self.assertEqual(checks["note-inline-mark-ranges"],"fail")

    def test_unsupported_markup_and_idml_attributes(self):
        for kind in ("footnote","endnote"):
            for old,new in (("<u>forrás</u>",'<u class="x">forrás</u>'),("<b><i>","<i><b>"),("<sub>😀</sub>","<sub><sup>😀</sup></sub>")):
                with self.subTest(kind=kind,new=new),self.assertRaises(m.body.ReviewError):
                    m.run(f.change(FIXTURES[kind,"epub"],"EPUB/text.xhtml",old,new),"epub","idml",kind)
            path="Stories/Story_u000001.xml" if kind=="footnote" else m.multi.end.END_PATH
            for old,new in (('FontStyle="Bold Italic"','FontStyle="Semibold"'),('Underline="true"','Underline="false"'),('Position="Superscript"','Position="Normal"')):
                with self.subTest(kind=kind,new=new),self.assertRaises(m.body.ReviewError):
                    m.run(f.change(FIXTURES[kind,"idml"],path,old,new),"idml","epub",kind)

    def test_conflicts_and_old_profile(self):
        model=expected("endnote")
        model["notes"][0]["paragraphs"][0][0]["marks"]=["superscript","subscript"]
        with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_NOTE_MARKS"):
            m.members(model,"idml","endnote")
        with self.assertRaises(m.multi.body.ReviewError):
            m.multi.run(f.archive(FIXTURES["footnote","epub"]),"epub","idml","footnote")

    def test_endnote_marker_and_relationship_rejected(self):
        for old,new in (("<?ACE 4?>","<?UNKNOWN 4?>"),('SourceEndnote="u000001-e1"','SourceEndnote="absent"')):
            with self.assertRaises(m.body.ReviewError):
                m.run(f.change(FIXTURES["endnote","idml"],m.multi.end.END_PATH,old,new),"idml","epub","endnote")

    def test_cli_writes_bound_files_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.epub";source.write_bytes(f.archive(FIXTURES["endnote","epub"]))
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-publication-formatted-note-roundtrip.py"),"epub","idml","endnote",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.pub.ref.digest((out/"target.idml").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),f.archive(FIXTURES["endnote","epub"]))

if __name__=="__main__":
    unittest.main()
