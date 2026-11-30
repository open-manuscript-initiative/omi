import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import exchange_native_publication_formatted_note_roundtrip_test as previous
from exchange_native_office_paragraph_note_roundtrip_test import STYLE,SECOND

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("paragraph_pub",ROOT/"scripts/run-exchange-publication-paragraph-note-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

f=previous.f
CSS1='style="text-align:justify;margin-left:36pt;margin-right:6pt;text-indent:-12pt;margin-top:2.05pt;margin-bottom:4pt;line-height:14pt"'
CSS2='style="text-align:center;margin-left:0pt;margin-right:0pt;text-indent:6.05pt;margin-top:0pt;margin-bottom:0pt;line-height:12.05pt"'
IDML1=' Justification="LeftJustified" LeftIndent="36" RightIndent="6" FirstLineIndent="-12" SpaceBefore="2.05" SpaceAfter="4"'
IDML2=' Justification="CenterAlign" LeftIndent="0" RightIndent="0" FirstLineIndent="6.05" SpaceBefore="0" SpaceAfter="0"'
LEAD1='<Properties><Leading type="unit">14</Leading></Properties>'
LEAD2='<Properties><Leading type="unit">12.05</Leading></Properties>'

def edit(path,value,kind,fmt):
    # Independently authored native declaration fixtures.
    if fmt=="epub" and path=="EPUB/text.xhtml":
        return value.replace('<p><b><i>Jegyzet',"<p "+CSS1+"><b><i>Jegyzet",1).replace("<p></p>","<p "+CSS2+"></p>",1)
    if fmt=="idml" and kind=="footnote" and path=="Stories/Story_u000001.xml":
        value=value.replace('<Footnote><ParagraphStyleRange>',"<Footnote><ParagraphStyleRange"+IDML1+">"+LEAD1,1)
        return value.replace('<ParagraphStyleRange><CharacterStyleRange><Content></Content>',"<ParagraphStyleRange"+IDML2+">"+LEAD2+"<CharacterStyleRange><Content></Content>",1)
    if fmt=="idml" and kind=="endnote" and path==m.multi.end.END_PATH:
        for attrs,content in ((' FontStyle="Bold Italic"','<?ACE 4?>Jegyzet'),('',' &amp; '),(' Underline="true"','forrás')):
            old='<CharacterStyleRange'+attrs+'><Content>'+content
            new='<CharacterStyleRange'+attrs+IDML1+'>'+LEAD1+'<Content>'+content
            value=value.replace(old,new,1)
        return value.replace('<CharacterStyleRange><Content></Content><Br/>',"<CharacterStyleRange"+IDML2+">"+LEAD2+"<Content></Content><Br/>",1)
    return value

FIXTURES={(kind,fmt):[(p,edit(p,v,kind,fmt)) for p,v in entries] for (kind,fmt),entries in previous.FIXTURES.items()}

def expected(kind):
    model=previous.expected(kind)
    for n in model["notes"]:
        n["paragraphs"]=[dict(runs=p,style={}) for p in n["paragraphs"]]
    model["notes"][0]["paragraphs"][0]["style"]=STYLE.copy()
    model["notes"][0]["paragraphs"][1]["style"]=SECOND.copy()
    return model

class PublicationParagraphNoteTest(unittest.TestCase):
    def test_four_fixture_routes(self):
        for (kind,sf),entries in FIXTURES.items():
            tf="idml" if sf=="epub" else "epub"
            with self.subTest(kind=kind,sf=sf):
                source=f.archive(entries)
                report,files=m.run(source,sf,tf,kind)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["fixtureOutcome"],"pass")
                    self.assertEqual([x["outcome"] for x in report[key]["checks"]],["pass"]*7+["indeterminate"]*4)
                target,returned=files["target."+tf],files["returned."+sf]
                for data,fmt in ((source,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(data,fmt,kind),expected(kind))
                self.assertEqual(report["artifacts"],dict(source=m.pub.ref.digest(source),intermediate=m.pub.ref.digest(files["intermediate.json"]),target=m.pub.ref.digest(target),returned=m.pub.ref.digest(returned)))
                self.assertEqual((report,files),m.run(source,sf,tf,kind))

    def test_alignment_indent_combinations(self):
        for alignment in m.ALIGN:
            for indent in (-241,0,121):
                for kind in ("footnote","endnote"):
                    for sf,tf in (("epub","idml"),("idml","epub")):
                        with self.subTest(alignment=alignment,indent=indent,kind=kind,sf=sf):
                            model=expected(kind)
                            model["notes"][0]["paragraphs"][0]["style"].update(alignment=alignment,firstLine=indent)
                            report,files=m.run(f.archive(m.members(model,sf,kind)),sf,tf,kind)
                            self.assertEqual(report["fixtureOutcome"],"pass")
                            self.assertEqual(m.observe(files["target."+tf],tf,kind),model)

    def test_changed_declarations_with_unchanged_text_and_marks(self):
        for kind in ("footnote","endnote"):
            changed=f.change(FIXTURES[kind,"epub"],"EPUB/text.xhtml","margin-top:2.05pt","margin-top:2.1pt")
            checks={c["id"]:c["outcome"] for c in m.compare(expected(kind),m.observe(changed,"epub",kind))["checks"]}
            self.assertEqual(checks["note-text"],"pass")
            self.assertEqual(checks["note-inline-mark-ranges"],"pass")
            self.assertEqual(checks["note-paragraph-declarations"],"fail")
            path="Stories/Story_u000001.xml" if kind=="footnote" else m.multi.end.END_PATH
            changed=f.change(FIXTURES[kind,"idml"],path,'SpaceBefore="2.05"','SpaceBefore="2.1"')
            checks={c["id"]:c["outcome"] for c in m.compare(expected(kind),m.observe(changed,"idml",kind))["checks"]}
            self.assertEqual(checks["note-inline-mark-ranges"],"pass")
            self.assertEqual(checks["note-paragraph-declarations"],"fail")

    def test_inconsistent_endnote_range_properties(self):
        entries=FIXTURES["endnote","idml"]
        changed=[(p,v.replace('SpaceBefore="2.05"','SpaceBefore="2.1"',1) if p==m.multi.end.END_PATH else v) for p,v in entries]
        with self.assertRaisesRegex(m.body.ReviewError,"INCONSISTENT_ENDNOTE_PARAGRAPH_DECLARATIONS"):
            m.run(f.archive(changed),"idml","epub","endnote")

    def test_unsupported_css_and_idml_properties(self):
        for kind in ("footnote","endnote"):
            for old,new in (("line-height:14pt","line-height:120%"),("margin-top:2.05pt","margin-top:2.01pt"),("line-height:14pt","line-height:14pt!important")):
                with self.subTest(kind=kind,new=new),self.assertRaises(m.body.ReviewError):
                    m.run(f.change(FIXTURES[kind,"epub"],"EPUB/text.xhtml",old,new),"epub","idml",kind)
            path="Stories/Story_u000001.xml" if kind=="footnote" else m.multi.end.END_PATH
            for old,new in (('Leading type="unit">14','Leading type="enum">Auto'),('SpaceBefore="2.05"','SpaceBefore="2.01"'),('Justification="LeftJustified"','Justification="FullyJustified"'),(LEAD1,LEAD1.replace("</Properties>","<Other/>"+" </Properties>"))):
                with self.subTest(kind=kind,new=new),self.assertRaises(m.body.ReviewError):
                    m.run(f.change(FIXTURES[kind,"idml"],path,old,new),"idml","epub",kind)

    def test_invalid_model_and_legacy_profile(self):
        for field,value in (("lineHeight",0),("left",-1),("before",True),("firstLine",14401),("alignment","distributed")):
            model=expected("endnote")
            model["notes"][0]["paragraphs"][0]["style"][field]=value
            with self.subTest(field=field),self.assertRaises(m.body.ReviewError):
                m.members(model,"idml","endnote")
        with self.assertRaises(m.formatted.body.ReviewError):
            m.formatted.run(f.archive(FIXTURES["footnote","epub"]),"epub","idml","footnote")

    def test_cli_writes_bound_files_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.epub";source.write_bytes(f.archive(FIXTURES["endnote","epub"]))
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-publication-paragraph-note-roundtrip.py"),"epub","idml","endnote",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.pub.ref.digest((out/"target.idml").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),f.archive(FIXTURES["endnote","epub"]))

if __name__=="__main__":
    unittest.main()
