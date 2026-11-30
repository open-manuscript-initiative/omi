import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from exchange_native_office_note_roundtrip_test import WORD_PARTS,ODT_PARTS,EXPECTED as ORIGINAL,archive,change

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("formatted_notes",ROOT/"scripts/run-exchange-office-formatted-note-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Independently authored native XML and expected run ranges.
def wr(value,props=""):
    return '<w:r>'+('<w:rPr>'+props+'</w:rPr>' if props else '')+'<w:t xml:space="preserve">'+value+'</w:t></w:r>'
def wp(*runs):
    return '<w:p>'+''.join(runs)+'</w:p>'
def span(name,text):
    return '<text:span text:style-name="OMINote_'+name+'">'+text+'</text:span>'
def style(name,props):
    return '<style:style style:name="OMINote_'+name+'" style:family="text"><style:text-properties '+props+'/></style:style>'
STYLES='<office:automatic-styles>'+''.join([
    style("bold_italic",'fo:font-weight="bold" fo:font-style="italic"'),
    style("bold_superscript",'fo:font-weight="bold" style:text-position="super 58%"'),
    style("subscript",'style:text-position="sub 58%"'),
    style("underline",'style:text-underline-style="solid"'),
])+'</office:automatic-styles>'
FOOT_WORD=wp(wr("Lábjegyzet","<w:b/><w:i/>"),wr(" &amp; "),wr("forrás","<w:u w:val=\"single\"/>"))+wp(wr(""))+wp(wr("2😀","<w:b/><w:vertAlign w:val=\"superscript\"/>"),wr("x"),wr("3","<w:vertAlign w:val=\"subscript\"/>"))
END_WORD=wp(wr("Végjegyzet – példa","<w:b/><w:i/>"))
FOOT_ODT='<text:p>'+span("bold_italic","Lábjegyzet")+' &amp; '+span("underline","forrás")+'</text:p><text:p></text:p><text:p>'+span("bold_superscript","2😀")+'x'+span("subscript","3")+'</text:p>'
END_ODT='<text:p>'+span("bold_italic","Végjegyzet – példa")+'</text:p>'
WORD=[(p,v.replace(wp(wr("Lábjegyzet &amp; forrás")),FOOT_WORD) if p=="word/footnotes.xml" else
           v.replace(wp(wr("Végjegyzet – példa")),END_WORD) if p=="word/endnotes.xml" else v) for p,v in WORD_PARTS]
ODT=[(p,v.replace('office:version="1.3">','xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" office:version="1.3">'+STYLES).replace('<text:p>Lábjegyzet &amp; forrás</text:p>',FOOT_ODT).replace('<text:p>Végjegyzet – példa</text:p>',END_ODT) if p=="content.xml" else v) for p,v in ODT_PARTS]
def run(text,*marks):
    return dict(text=text,marks=list(marks))
FOOT=[[run("Lábjegyzet","bold","italic"),run(" & "),run("forrás","underline")],[],[run("2😀","bold","superscript"),run("x"),run("3","subscript")]]
END=[[run("Végjegyzet – példa","bold","italic")]]
EXPECTED=dict(paragraphs=ORIGINAL["paragraphs"],notes=[
    dict(**{k:v for k,v in n.items() if k!="text"},paragraphs=paras)
    for n,paras in zip(ORIGINAL["notes"],(FOOT,END))])

class OfficeFormattedNoteTest(unittest.TestCase):
    def test_both_real_routes(self):
        for sf,tf,entries in (("docx","odt",WORD),("odt","docx",ODT)):
            with self.subTest(route=(sf,tf)):
                source=archive(entries)
                report,files=m.run(source,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["outcome"],"indeterminate")
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["outcome"],"pass")
                    self.assertEqual(len(report[key]["checks"]),8)
                target,returned=files["target."+tf],files["returned."+sf]
                for data,fmt in ((source,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(data,fmt),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.ref.digest(source),intermediate=m.ref.digest(files["intermediate.json"]),target=m.ref.digest(target),returned=m.ref.digest(returned)))
                self.assertEqual((report,files),m.run(source,sf,tf))

    def test_mark_shift_preserves_text_but_fails_mark_range(self):
        changed=change(WORD,"word/footnotes.xml",wr("Lábjegyzet","<w:b/><w:i/>")+wr(" &amp; "),wr("Lábjegyze","<w:b/><w:i/>")+wr("t &amp; "))
        result=m.compare(EXPECTED,m.observe(changed,"docx"))
        checks={c["id"]:c["outcome"] for c in result["checks"]}
        self.assertEqual(checks["note-text"],"pass")
        self.assertEqual(checks["note-paragraph-boundaries"],"pass")
        self.assertEqual(checks["note-inline-mark-ranges"],"fail")

    def test_all_supported_combinations(self):
        import itertools
        for combination in itertools.product((False,True),repeat=3):
            for vertical in (None,"superscript","subscript"):
                marks=[k for k,on in zip(m.MARKS[:3],combination) if on]+([vertical] if vertical else [])
                model=json.loads(json.dumps(EXPECTED))
                model["notes"][0]["paragraphs"]=[[dict(text="Á😀",marks=marks)]]
                report,files=m.run(m.office.archive(m.members(model,"docx")),"docx","odt")
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(m.observe(files["target.odt"],"odt")["notes"][0]["paragraphs"],model["notes"][0]["paragraphs"])

    def test_style_declarations_not_inferred_from_name(self):
        for old,new in (('fo:font-weight="bold"','fo:font-weight="normal"'),
                        ('style:text-position="super 58%"','style:text-position="sub 58%"'),
                        ('text:style-name="OMINote_underline"','text:style-name="unknown"')):
            with self.subTest(old=old),self.assertRaises(m.body.ReviewError):
                m.run(change(ODT,"content.xml",old,new),"odt","docx")

    def test_unsupported_marks_and_nested_content(self):
        for data,fmt,target in (
            (change(WORD,"word/footnotes.xml","<w:b/>","<w:b w:val=\"0\"/>"),"docx","odt"),
            (change(WORD,"word/footnotes.xml","<w:i/>","<w:i/><w:color w:val=\"FF0000\"/>"),"docx","odt"),
            (change(ODT,"content.xml",span("underline","forrás"),span("underline",span("bold_italic","forrás"))),"odt","docx")):
            with self.subTest(fmt=fmt),self.assertRaises(m.body.ReviewError):
                m.run(data,fmt,target)

    def test_conflicting_marks_and_legacy_profile(self):
        model=json.loads(json.dumps(EXPECTED))
        model["notes"][0]["paragraphs"][0][0]["marks"]=["superscript","subscript"]
        with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_NOTE_MARKS"):
            m.members(model,"odt")
        with self.assertRaises(m.multi.body.ReviewError):
            m.multi.run(archive(WORD),"docx","odt")

    def test_cli_writes_bound_files_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.docx";source.write_bytes(archive(WORD))
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-office-formatted-note-roundtrip.py"),"docx","odt",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.ref.digest((out/"target.odt").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),archive(WORD))

if __name__=="__main__":
    unittest.main()
