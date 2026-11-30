import hashlib
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from exchange_native_office_formatted_note_roundtrip_test import WORD,ODT,FOOT_WORD,FOOT_ODT,END_WORD,END_ODT,EXPECTED,archive,change

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("paragraph_notes",ROOT/"scripts/run-exchange-office-paragraph-note-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

STYLE=dict(alignment="justify",left=720,right=120,firstLine=-240,before=41,after=80,lineHeight=280)
SECOND=dict(alignment="center",left=0,right=0,firstLine=121,before=0,after=0,lineHeight=241)
def ident(style):
    return "OMIPara_"+hashlib.sha256(json.dumps(style,sort_keys=True,separators=(",",":")).encode()).hexdigest()[:24]
WORD_PROPS='<w:pPr><w:spacing w:before="41" w:after="80" w:line="280" w:lineRule="exact"/><w:ind w:left="720" w:right="120" w:hanging="240"/><w:jc w:val="both"/></w:pPr>'
SECOND_PROPS='<w:pPr><w:spacing w:before="0" w:after="0" w:line="241" w:lineRule="exact"/><w:ind w:left="0" w:right="0" w:firstLine="121"/><w:jc w:val="center"/></w:pPr>'
def odf(name,props):
    return '<style:style style:name="'+name+'" style:family="paragraph"><style:paragraph-properties '+props+'/></style:style>'
ODF_STYLES={
    ident(STYLE):odf(ident(STYLE),'fo:text-align="justify" fo:margin-left="36pt" fo:margin-right="6pt" fo:text-indent="-12pt" fo:margin-top="2.05pt" fo:margin-bottom="4pt" fo:line-height="14pt"'),
    ident(SECOND):odf(ident(SECOND),'fo:text-align="center" fo:margin-left="0pt" fo:margin-right="0pt" fo:text-indent="6.05pt" fo:margin-top="0pt" fo:margin-bottom="0pt" fo:line-height="12.05pt"')
}
WORD_STYLED=[(p,v.replace(FOOT_WORD,FOOT_WORD.replace("<w:p>","<w:p>"+WORD_PROPS,1).replace("<w:p><w:r><w:t xml:space=\"preserve\"></w:t>","<w:p>"+SECOND_PROPS+"<w:r><w:t xml:space=\"preserve\"></w:t>")) if p=="word/footnotes.xml" else v) for p,v in WORD]
ODT_STYLED=[(p,v.replace("</office:automatic-styles>","".join(ODF_STYLES[k] for k in sorted(ODF_STYLES))+"</office:automatic-styles>").replace(FOOT_ODT,FOOT_ODT.replace("<text:p>",'<text:p text:style-name="'+ident(STYLE)+'">',1).replace("<text:p></text:p>",'<text:p text:style-name="'+ident(SECOND)+'"></text:p>')) if p=="content.xml" else v) for p,v in ODT]
def expected():
    model=json.loads(json.dumps(EXPECTED))
    for n in model["notes"]:
        n["paragraphs"]=[dict(runs=p,style={}) for p in n["paragraphs"]]
    model["notes"][0]["paragraphs"][0]["style"]=STYLE.copy()
    model["notes"][0]["paragraphs"][1]["style"]=SECOND.copy()
    return model

class OfficeParagraphNoteTest(unittest.TestCase):
    def test_both_real_routes(self):
        for sf,tf,entries in (("docx","odt",WORD_STYLED),("odt","docx",ODT_STYLED)):
            with self.subTest(sf=sf):
                source=archive(entries)
                report,files=m.run(source,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["outcome"],"pass")
                    self.assertEqual(len(report[key]["checks"]),9)
                target,returned=files["target."+tf],files["returned."+sf]
                for data,fmt in ((source,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(data,fmt),expected())
                self.assertEqual(report["artifacts"],dict(source=m.ref.digest(source),intermediate=m.ref.digest(files["intermediate.json"]),target=m.ref.digest(target),returned=m.ref.digest(returned)))
                self.assertEqual((report,files),m.run(source,sf,tf))

    def test_declaration_change_does_not_change_text_or_marks(self):
        changed=change(WORD_STYLED,"word/footnotes.xml",'w:before="41"','w:before="42"')
        checks={c["id"]:c["outcome"] for c in m.compare(expected(),m.observe(changed,"docx"))["checks"]}
        self.assertEqual(checks["note-text"],"pass")
        self.assertEqual(checks["note-inline-mark-ranges"],"pass")
        self.assertEqual(checks["note-paragraph-declarations"],"fail")

    def test_alignments_and_indent_signs(self):
        for alignment in m.ALIGN:
            for indent in (-241,0,121):
                model=m.decode(archive(WORD_STYLED),"docx")
                style=model["notes"][0]["paragraphs"][0]["style"]
                style.update(alignment=alignment,firstLine=indent)
                for sf,tf in (("docx","odt"),("odt","docx")):
                    with self.subTest(alignment=alignment,indent=indent,sf=sf):
                        report,files=m.run(archive(m.members(model,sf)),sf,tf)
                        self.assertEqual(report["fixtureOutcome"],"pass")
                        self.assertEqual(m.observe(files["target."+tf],tf)["notes"][0]["paragraphs"][0]["style"],style)

    def test_unrepresentable_word_rules(self):
        for old,new in (('w:lineRule="exact"','w:lineRule="auto"'),('w:lineRule="exact"','w:lineRule="atLeast"'),('w:hanging="240"','w:hanging="240" w:firstLine="120"'),('w:before="41"','w:before="41" w:beforeAutospacing="1"')):
            with self.subTest(new=new),self.assertRaises(m.body.ReviewError):
                m.run(change(WORD_STYLED,"word/footnotes.xml",old,new),"docx","odt")

    def test_unresolved_or_changed_odf_style(self):
        for old,new in (('fo:line-height="14pt"','fo:line-height="120%"'),('fo:margin-top="2.05pt"','fo:margin-top="2.01pt"'),('fo:margin-left="36pt"','fo:margin-left="37pt"'),('text:style-name="'+ident(STYLE)+'"','text:style-name="unknown"')):
            with self.subTest(new=new),self.assertRaises(m.body.ReviewError):
                m.run(change(ODT_STYLED,"content.xml",old,new),"odt","docx")

    def test_invalid_model_and_legacy_profile(self):
        for field,value in (("lineHeight",0),("left",-1),("before",True),("firstLine",14401),("alignment","distributed")):
            model=m.decode(archive(WORD_STYLED),"docx")
            model["notes"][0]["paragraphs"][0]["style"][field]=value
            with self.subTest(field=field),self.assertRaises(m.body.ReviewError):
                m.members(model,"odt")
        with self.assertRaises(m.formatted.body.ReviewError):
            m.formatted.run(archive(WORD_STYLED),"docx","odt")

    def test_cli_writes_bound_files_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.docx";source.write_bytes(archive(WORD_STYLED))
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-office-paragraph-note-roundtrip.py"),"docx","odt",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.ref.digest((out/"target.odt").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),archive(WORD_STYLED))

if __name__=="__main__":
    unittest.main()
