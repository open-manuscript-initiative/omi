import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import exchange_native_publication_footnote_roundtrip_test as f
import exchange_native_publication_endnote_roundtrip_test as e

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("multi_pub",ROOT/"scripts/run-exchange-publication-multiparagraph-note-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

EXTRA="Második – 😀"
def p(text):
    return "<p>"+text+"</p>"
def ip(text):
    return "<ParagraphStyleRange><CharacterStyleRange><Content>"+text+"</Content></CharacterStyleRange></ParagraphStyleRange>"
# Independent native fixture edits, not outputs of the new converter.
def foot_epub(path,value):
    if path=="EPUB/text.xhtml":
        return value.replace(p(f.N1),p(f.N1)+p("")+p(EXTRA)).replace(p(f.N2),p(f.N2)+p("Fin"))
    return value
def foot_idml(path,value):
    if path=="Stories/Story_u000001.xml":
        return value.replace("</Footnote>",ip("")+ip(EXTRA)+"</Footnote>")
    if path=="Stories/Story_u000002.xml":
        return value.replace("</Footnote>",ip("Fin")+"</Footnote>")
    return value
def end_epub(path,value):
    if path=="EPUB/text.xhtml":
        return value.replace(">"+e.N1+"</li>",">"+p(e.N1)+p("")+p(EXTRA)+"</li>").replace(">"+e.N2+"</li>",">"+p(e.N2)+p("Fin")+"</li>")
    return value
def end_idml(path,value):
    if path!=m.end.END_PATH:
        return value
    for original,extra in ((e.N1,["",EXTRA]),(e.N2,["Fin"])):
        old=original+"</Content></CharacterStyleRange></EndnoteRange>"
        new=original+"</Content><Br/></CharacterStyleRange>"
        new+="".join("<CharacterStyleRange><Content>"+v+"</Content>"+("<Br/>" if i<len(extra)-1 else "")+"</CharacterStyleRange>" for i,v in enumerate(extra))
        value=value.replace(old,new+"</EndnoteRange>")
    return value
FIXTURES={
    ("footnote","epub"):[(p,foot_epub(p,v)) for p,v in f.EPUB_NOTES],
    ("footnote","idml"):[(p,foot_idml(p,v)) for p,v in f.IDML_NOTES],
    ("endnote","epub"):[(p,end_epub(p,v)) for p,v in e.EPUB_NOTES],
    ("endnote","idml"):[(p,end_idml(p,v)) for p,v in e.IDML_NOTES],
}
def expected(kind):
    original=f.EXPECTED if kind=="footnote" else e.EXPECTED
    return dict(records=original["records"],notes=[dict(**{k:v for k,v in n.items() if k!="text"},paragraphs=[n["text"],*(["",EXTRA] if i==0 else ["Fin"])]) for i,n in enumerate(original["notes"])])

class PublicationMultiparagraphNoteTest(unittest.TestCase):
    def test_four_fixture_routes(self):
        for (kind,sf),entries in FIXTURES.items():
            tf="idml" if sf=="epub" else "epub"
            with self.subTest(kind=kind,route=(sf,tf)):
                source=f.archive(entries)
                report,files=m.run(source,sf,tf,kind)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["noteKind"],kind)
                self.assertEqual(report["noteCount"],2)
                self.assertEqual(report["noteParagraphCount"],5)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["fixtureOutcome"],"pass")
                    self.assertEqual(report[key]["outcome"],"indeterminate")
                    self.assertEqual([x["outcome"] for x in report[key]["checks"]],["pass"]*5+["indeterminate"]*4)
                target,returned=files["target."+tf],files["returned."+sf]
                for data,fmt in ((source,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(data,fmt,kind),expected(kind))
                self.assertEqual(report["artifacts"],dict(source=m.pub.ref.digest(source),intermediate=m.pub.ref.digest(files["intermediate.json"]),target=m.pub.ref.digest(target),returned=m.pub.ref.digest(returned)))
                self.assertEqual((report,files),m.run(source,sf,tf,kind))

    def test_empty_paragraph_loss_and_merge_detected(self):
        for kind in ("footnote","endnote"):
            entries=FIXTURES[kind,"epub"]
            changed=f.change(entries,"EPUB/text.xhtml",p(""),"")
            checks={c["id"]:c["outcome"] for c in m.compare(expected(kind),m.observe(changed,"epub",kind))["checks"]}
            self.assertEqual(checks["note-paragraph-boundaries"],"fail")
            self.assertEqual(checks["note-anchor-order"],"pass")
            changed=f.change(entries,"EPUB/text.xhtml",p("")+p(EXTRA),p(EXTRA))
            self.assertEqual(m.compare(expected(kind),m.observe(changed,"epub",kind))["fixtureOutcome"],"fail")

    def test_idml_endnote_break_and_link_rejection(self):
        entries=FIXTURES["endnote","idml"]
        for old,new in (("<Br/></CharacterStyleRange><CharacterStyleRange>","</CharacterStyleRange><CharacterStyleRange>"),
                        ('SourceEndnote="'+e.A+'"','SourceEndnote="absent"'),
                        ("<?ACE 4?>","<?UNKNOWN 4?>")):
            with self.subTest(old=old),self.assertRaises(m.body.ReviewError):
                m.run(f.change(entries,m.end.END_PATH,old,new),"idml","epub","endnote")

    def test_footnote_paragraph_order(self):
        entries=FIXTURES["footnote","idml"]
        changed=f.change(entries,"Stories/Story_u000001.xml",ip("")+ip(EXTRA),ip(EXTRA)+ip(""))
        result=m.compare(expected("footnote"),m.observe(changed,"idml","footnote"))
        self.assertEqual(result["fixtureOutcome"],"fail")
        self.assertEqual(next(c for c in result["checks"] if c["id"]=="note-paragraph-boundaries")["outcome"],"fail")

    def test_limits_and_mixed_notes(self):
        model=expected("endnote")
        model["notes"][0]["paragraphs"]=["x"]*17
        with self.assertRaisesRegex(m.body.ReviewError,"NOTE_PARAGRAPH_LIMIT"):
            m.members(model,"idml","endnote")
        model=expected("endnote")
        model["notes"][0]["paragraphs"]=["a\nb"]
        with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_NOTE_PARAGRAPH_TEXT"):
            m.members(model,"idml","endnote")
        model=expected("endnote")
        model["notes"][0]["kind"]="footnote"
        with self.assertRaisesRegex(m.body.ReviewError,"MIXED_NOTE_MAPPING_UNVERIFIED"):
            m.members(model,"idml","endnote")

    def test_unsupported_content_and_legacy_profiles(self):
        for kind in ("footnote","endnote"):
            entries=FIXTURES[kind,"epub"]
            data=f.change(entries,"EPUB/text.xhtml",p(EXTRA),p("<em>"+EXTRA+"</em>"))
            with self.assertRaises(m.body.ReviewError):
                m.run(data,"epub","idml",kind)
            adapter=m.adapter(kind)
            with self.assertRaises(adapter.body.ReviewError):
                adapter.run(f.archive(entries),"epub","idml")

    def test_cli_writes_bound_files_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.epub";source.write_bytes(f.archive(FIXTURES["endnote","epub"]))
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-publication-multiparagraph-note-roundtrip.py"),"epub","idml","endnote",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.pub.ref.digest((out/"target.idml").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),f.archive(FIXTURES["endnote","epub"]))

if __name__=="__main__":
    unittest.main()
