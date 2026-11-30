import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from exchange_native_office_note_roundtrip_test import WORD_PARTS,ODT_PARTS,EXPECTED as ORIGINAL,archive,change

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("multi_notes",ROOT/"scripts/run-exchange-office-multiparagraph-note-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Independently authored native paragraphs, including an explicit empty one.
def word_p(text):
    return '<w:p><w:r><w:t xml:space="preserve">'+text+'</w:t></w:r></w:p>'
def odt_p(text):
    return '<text:p>'+text+'</text:p>'
FOOT=["Lábjegyzet & forrás","","Második bekezdés – 😀"]
END=["Végjegyzet – példa","Grüße – مرحبا"]
def extra_word(texts):
    return ''.join(word_p(t) for t in texts)
def extra_odt(texts):
    return ''.join(odt_p(t) for t in texts)
WORD=[(p,v.replace("</w:footnote>",extra_word(FOOT[1:])+"</w:footnote>") if p=="word/footnotes.xml" else
           v.replace("</w:endnote>",extra_word(END[1:])+"</w:endnote>") if p=="word/endnotes.xml" else v) for p,v in WORD_PARTS]
ODT=[(p,v.replace(odt_p("Lábjegyzet &amp; forrás"),odt_p("Lábjegyzet &amp; forrás")+extra_odt(FOOT[1:])).replace(odt_p(END[0]),odt_p(END[0])+extra_odt(END[1:])) if p=="content.xml" else v) for p,v in ODT_PARTS]
EXPECTED=dict(paragraphs=ORIGINAL["paragraphs"],notes=[
    dict(**{k:v for k,v in n.items() if k!="text"},paragraphs=paras)
    for n,paras in zip(ORIGINAL["notes"],(FOOT,END))])

class OfficeMultiparagraphNoteTest(unittest.TestCase):
    def test_both_real_routes(self):
        for sf,tf,entries in (("docx","odt",WORD),("odt","docx",ODT)):
            with self.subTest(route=(sf,tf)):
                source=archive(entries)
                report,files=m.run(source,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["noteCount"],2)
                self.assertEqual(report["noteParagraphCount"],5)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["outcome"],"pass")
                    self.assertEqual(len(report[key]["checks"]),7)
                target,returned=files["target."+tf],files["returned."+sf]
                for data,fmt in ((source,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(data,fmt),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.ref.digest(source),intermediate=m.ref.digest(files["intermediate.json"]),target=m.ref.digest(target),returned=m.ref.digest(returned)))
                self.assertEqual((report,files),m.run(source,sf,tf))

    def test_empty_paragraph_loss_detected(self):
        modified=change(ODT,"content.xml",odt_p(""),"")
        result=m.compare(EXPECTED,m.observe(modified,"odt"))
        checks={c["id"]:c["outcome"] for c in result["checks"]}
        self.assertEqual(checks["note-paragraph-boundaries"],"fail")
        self.assertEqual(checks["paragraph-text"],"pass")
        self.assertEqual(checks["note-anchor-order"],"pass")

    def test_paragraph_order_mutation(self):
        old=word_p("")+word_p(FOOT[2])
        modified=change(WORD,"word/footnotes.xml",old,word_p(FOOT[2])+word_p(""))
        result=m.compare(EXPECTED,m.observe(modified,"docx"))
        self.assertEqual(result["outcome"],"fail")
        self.assertEqual(next(c for c in result["checks"] if c["id"]=="note-paragraph-boundaries")["outcome"],"fail")

    def test_dedicated_boundary_check_distinct_from_joined_text(self):
        a=json.loads(json.dumps(EXPECTED))
        b=json.loads(json.dumps(EXPECTED))
        # Comparison intentionally sees explicit arrays, even if an external
        # producer supplies ambiguous lexical newlines (not valid fixture inputs).
        b["notes"][0]["paragraphs"]=["\n".join(FOOT)]
        result=m.compare(a,b)
        checks={c["id"]:c["outcome"] for c in result["checks"]}
        self.assertEqual(checks["note-text"],"pass")
        self.assertEqual(checks["note-paragraph-boundaries"],"fail")

    def test_unsupported_formatting_and_nested_content(self):
        for data,fmt,target in (
            (change(WORD,"word/footnotes.xml","<w:r>","<w:r><w:rPr><w:b/></w:rPr>"),"docx","odt"),
            (change(ODT,"content.xml",FOOT[2],"<text:span>"+FOOT[2]+"</text:span>"),"odt","docx"),
            (change(ODT,"content.xml",odt_p(""),"<text:list/>"),"odt","docx")):
            with self.subTest(fmt=fmt),self.assertRaises(m.body.ReviewError):
                m.run(data,fmt,target)

    def test_note_limits_and_legacy_profile_remains_strict(self):
        model=m.decode(archive(WORD),"docx")
        model["notes"][0]["paragraphs"]=["x"]*17
        with self.assertRaisesRegex(m.body.ReviewError,"NOTE_PARAGRAPH_LIMIT"):
            m.members(model,"odt")
        model=m.decode(archive(WORD),"docx")
        model["notes"][0]["paragraphs"]=["a\nb"]
        with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_NOTE_PARAGRAPH_TEXT"):
            m.members(model,"odt")
        with self.assertRaises(m.base.body.ReviewError):
            m.base.run(archive(WORD),"docx","odt")

    def test_cli_writes_bound_files_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.docx";source.write_bytes(archive(WORD))
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-office-multiparagraph-note-roundtrip.py"),"docx","odt",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.ref.digest((out/"target.odt").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),archive(WORD))

if __name__=="__main__":
    unittest.main()
