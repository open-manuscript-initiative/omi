import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from exchange_native_body_test import archive,CT,RELS,MANIFEST,m as native

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("notes_runner",ROOT/"scripts/run-exchange-office-note-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Independently authored native fixtures. The two note namespaces may reuse 1.
W=native.W[1:-1]
W14=native.W14[1:-1]
REL="http://schemas.openxmlformats.org/package/2006/relationships"
TYPE="http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
CTYPE=CT.replace("</Types>",''.join('<Override PartName="/word/'+k+'s.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.'+k+'s+xml"/>' for k in ("footnote","endnote"))+"</Types>")
NOTE_RELS='<Relationships xmlns="'+REL+'">'+''.join('<Relationship Id="r-'+k+'" Type="'+TYPE+k+'s" Target="'+k+'s.xml"/>' for k in ("footnote","endnote"))+'</Relationships>'
def text_run(value):
    return '<w:r><w:rPr><w:lang w:val="hu"/></w:rPr><w:t xml:space="preserve">'+value+'</w:t></w:r>'
def call(kind):
    return '<w:r><w:'+kind+'Reference w:id="1"/></w:r>'
WORD='<w:document xmlns:w="'+W+'" xmlns:w14="'+W14+'"><w:body><w:p w14:paraId="12345612">'+text_run("Árvíz")+call("footnote")+text_run(" &amp; 😀")+call("endnote")+text_run(" próba")+'</w:p><w:p w14:paraId="12345613">'+text_run("Második")+'</w:p></w:body></w:document>'
def note_part(kind,value):
    return '<w:'+kind+'s xmlns:w="'+W+'"><w:'+kind+' w:id="1"><w:p><w:r><w:t xml:space="preserve">'+value+'</w:t></w:r></w:p></w:'+kind+'></w:'+kind+'s>'
WORD_PARTS=[("[Content_Types].xml",CTYPE),("_rels/.rels",RELS),("word/document.xml",WORD),
            ("word/_rels/document.xml.rels",NOTE_RELS),("word/footnotes.xml",note_part("footnote","Lábjegyzet &amp; forrás")),("word/endnotes.xml",note_part("endnote","Végjegyzet – példa"))]
def odf_note(kind,value):
    return '<text:note text:id="'+kind[0]+'1" text:note-class="'+kind+'"><text:note-citation>1</text:note-citation><text:note-body><text:p>'+value+'</text:p></text:note-body></text:note>'
ODF='<office:document-content xmlns:office="'+native.O[1:-1]+'" xmlns:text="'+native.T[1:-1]+'" office:version="1.3"><office:body><office:text><text:p xml:id="p12345612" xml:lang="hu">Árvíz'+odf_note("footnote","Lábjegyzet &amp; forrás")+' &amp; 😀'+odf_note("endnote","Végjegyzet – példa")+' próba</text:p><text:p xml:id="p12345613" xml:lang="hu">Második</text:p></office:text></office:body></office:document-content>'
ODT_PARTS=[("mimetype",native.ODT_TYPE),("content.xml",ODF),("META-INF/manifest.xml",MANIFEST)]
DOCX=archive(WORD_PARTS)
ODT=archive(ODT_PARTS)
EXPECTED={"paragraphs":[dict(id="p12345612",kind="paragraph",language="hu",text="Árvíz & 😀 próba"),dict(id="p12345613",kind="paragraph",language="hu",text="Második")],
          "notes":[dict(owner="p12345612",kind="footnote",id="1",offset=5,text="Lábjegyzet & forrás"),
                   dict(owner="p12345612",kind="endnote",id="1",offset=9,text="Végjegyzet – példa")]}
def change(parts,path,old,new):
    return archive([(p,v.replace(old,new) if p==path else v) for p,v in parts])

class OfficeNoteRoundTripTest(unittest.TestCase):
    def test_both_routes_with_independent_expected_notes(self):
        for sf,tf,source in (("docx","odt",DOCX),("odt","docx",ODT)):
            with self.subTest(route=(sf,tf)):
                report,files=m.run(source,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["noteCount"],2)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["outcome"],"pass")
                    self.assertEqual(len(report[key]["checks"]),6)
                target,returned=files["target."+tf],files["returned."+sf]
                for data,fmt in ((source,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(data,fmt),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.ref.digest(source),intermediate=m.ref.digest(files["intermediate.json"]),target=m.ref.digest(target),returned=m.ref.digest(returned)))
                self.assertEqual((report,files),m.run(source,sf,tf))

    def test_anchor_shift_detected_independently_of_text(self):
        changed=change(ODT_PARTS,"content.xml","Árvíz"+odf_note("footnote","Lábjegyzet &amp; forrás"),"Árví"+odf_note("footnote","Lábjegyzet &amp; forrás")+"z")
        result=m.compare(EXPECTED,m.observe(changed,"odt"))
        self.assertEqual(result["outcome"],"fail")
        checks={c["id"]:c["outcome"] for c in result["checks"]}
        self.assertEqual(checks["paragraph-text"],"pass")
        self.assertEqual(checks["note-anchor-order"],"fail")

    def test_note_text_mutation_detected(self):
        changed=change(WORD_PARTS,"word/footnotes.xml","Lábjegyzet","Másik")
        result=m.compare(EXPECTED,m.observe(changed,"docx"))
        self.assertEqual(next(c for c in result["checks"] if c["id"]=="note-text")["outcome"],"fail")

    def test_missing_duplicate_and_orphan_notes(self):
        cases=[(change(WORD_PARTS,"word/document.xml",'footnoteReference w:id="1"','footnoteReference w:id="2"'),"docx","UNRESOLVED_NOTE"),
               (change(WORD_PARTS,"word/document.xml",call("footnote"),call("footnote")*2),"docx","DUPLICATE_NOTE_REFERENCE"),
               (change(WORD_PARTS,"word/footnotes.xml","</w:footnotes>",'<w:footnote w:id="2"><w:p><w:r><w:t xml:space="preserve">Orphan</w:t></w:r></w:p></w:footnote></w:footnotes>'),"docx","UNSUPPORTED_NOTE_FIXTURE")]
        for data,fmt,code in cases:
            with self.subTest(code=code),self.assertRaisesRegex(m.body.ReviewError,code):
                m.run(data,fmt,"odt")

    def test_unsupported_formatting_and_relationships(self):
        for data,fmt in [(change(WORD_PARTS,"word/footnotes.xml","<w:r>","<w:r><w:rPr><w:b/></w:rPr>"),"docx"),
                         (change(WORD_PARTS,"word/_rels/document.xml.rels",'Target="footnotes.xml"','Target="https://example.invalid/notes.xml"'),"docx"),
                         (change(ODT_PARTS,"content.xml","<text:note-citation>1","<text:note-citation>2"),"odt"),
                         (change(ODT_PARTS,"content.xml","Lábjegyzet","<text:span>Lábjegyzet</text:span>"),"odt")]:
            with self.subTest(fmt=fmt),self.assertRaises(m.body.ReviewError):
                m.run(data,fmt,"odt" if fmt=="docx" else "docx")

    def test_extra_package_parts_and_limits(self):
        with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_PACKAGE_PART"):
            m.run(archive(WORD_PARTS+[("word/comments.xml","<comments/>")]),"docx","odt")
        with self.assertRaisesRegex(m.body.ReviewError,"UNSAFE_ARCHIVE"):
            m.run(archive(WORD_PARTS+[("../escape","x")]),"docx","odt")
        model=m.decode(DOCX,"docx")
        model["notes"][0]["offset"]=100
        with self.assertRaisesRegex(m.body.ReviewError,"INVALID_NOTE_OFFSET"):
            m.members(model,"odt")

    def test_boundary_and_same_position_anchors(self):
        model=m.decode(DOCX,"docx")
        model["notes"][0]["offset"]=0
        model["notes"][1]["offset"]=0
        for fmt,target in (("docx","odt"),("odt","docx")):
            data=m.office.archive(m.members(model,fmt))
            report,files=m.run(data,fmt,target)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual([n["offset"] for n in m.observe(files["target."+target],target)["notes"]],[0,0])

    def test_cli_writes_bound_artifacts_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.docx";source.write_bytes(DOCX)
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-office-note-roundtrip.py"),"docx","odt",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.ref.digest((out/"target.odt").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),DOCX)

if __name__=="__main__":
    unittest.main()
