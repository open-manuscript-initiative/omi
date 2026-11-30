import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.sax.saxutils import escape,quoteattr
from exchange_native_body_test import archive,docx,CT,RELS

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"scripts/observe-exchange-docx-citation-managers.py"
spec=importlib.util.spec_from_file_location("managers",SCRIPT)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

ZOTERO={"citationID":"z-1","properties":{"formattedCitation":"cached","noteIndex":0},
        "citationItems":[{"id":7,"uris":["https://www.zotero.org/users/1/items/ABCDEF12"],
                          "itemData":{"id":7,"type":"book","title":"Források","author":[{"family":"Nagy","given":"Éva"}]},
                          "locator":"42r","label":"folio","prefix":"Vö. "},
                         {"id":"r2","itemData":{"id":"r2","type":"article-journal","title":"Grüße & 😀","DOI":"10.0000/example"},"suffix":", ên"}]}
MENDELEY={"citationID":"m-1","mendeley":{"opaque":"retained"},
          "citationItems":[{"id":7,"itemData":{"id":7,"type":"book","title":"Other manager"}}]}
def run(text):
    return "<w:r><w:t xml:space='preserve'>"+escape(text)+"</w:t></w:r>"
def marker(kind):
    return '<w:r><w:fldChar w:fldCharType="'+kind+'"/></w:r>'
def instr(text):
    return "<w:r><w:instrText xml:space='preserve'>"+escape(text)+"</w:instrText></w:r>"
def code(payload,vendor="zotero"):
    return (" ADDIN ZOTERO_ITEM CSL_CITATION " if vendor=="zotero" else " ADDIN CSL_CITATION ")+json.dumps(payload,ensure_ascii=False)+" "
def complex_field(instruction,label):
    # Split the JSON and even the marker token across native instruction runs.
    return marker("begin")+instr(instruction[:12])+instr(instruction[12:])+marker("separate")+run(label[:2])+run(label[2:])+marker("end")
def simple_field(instruction,label):
    return "<w:fldSimple w:instr="+quoteattr(instruction)+">"+run(label)+"</w:fldSimple>"
def para(content):
    return '<w:p w14:paraId="ABCDEF12">'+content+'</w:p>'
def sample():
    return docx(body=para(run("Á😀")+complex_field(code(ZOTERO),"[1,2]")+simple_field(code(MENDELEY,"mendeley"),"[3]")+run(" forrás.")))

class CitationManagerInventoryTest(unittest.TestCase):
    def test_native_mixed_fields_and_offsets(self):
        data=sample()
        report=m.scan(data)
        self.assertEqual(report["sourceDigest"],m.digest(data))
        self.assertEqual(report["coverage"],"incomplete")
        self.assertEqual(report["outcome"],"indeterminate")
        self.assertEqual(report["paragraphs"][0]["text"],"Á😀 forrás.")
        self.assertEqual([c["offset"] for c in report["citations"]],[2,2])
        self.assertEqual([c["manager"] for c in report["citations"]],["zotero","mendeley-legacy-compatible"])
        self.assertEqual([c["fieldKind"] for c in report["citations"]],["complex","simple"])
        self.assertEqual([c["cachedLabel"] for c in report["citations"]],["[1,2]","[3]"])
        self.assertEqual([c["payload"] for c in report["citations"]],[ZOTERO,MENDELEY])
        self.assertEqual([c["sourceId"] for c in report["itemCandidates"]],[7,"r2",7])
        self.assertNotIn("CONFLICTING_EMBEDDED_ITEM_DATA",report["diagnostics"])

    def test_notes_part_and_explicit_location(self):
        w=m.W[1:-1]
        main='<w:document xmlns:w="'+w+'"><w:body>'+para(run("body")).replace(' w14:paraId="ABCDEF12"','')+'</w:body></w:document>'
        notes='<w:footnotes xmlns:w="'+w+'"><w:footnote w:type="separator" w:id="-1"/><w:footnote w:id="4"><w:p>'+complex_field(code(ZOTERO),"[1,2]")+'</w:p></w:footnote></w:footnotes>'
        ct=CT.replace("</Types>",'<Override PartName="/word/footnotes.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml"/></Types>')
        rel='<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footnotes" Target="footnotes.xml"/></Relationships>'
        entries=[("[Content_Types].xml",ct),("_rels/.rels",RELS),("word/document.xml",main),("word/footnotes.xml",notes),("word/_rels/document.xml.rels",rel)]
        r=m.scan(archive(entries))
        self.assertEqual(r["citations"][0]["noteId"],"4")
        self.assertEqual(r["citations"][0]["part"],"word/footnotes.xml")
        self.assertEqual(r["citations"][0]["offset"],0)
        with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_NOTE_RELATIONSHIP"):
            m.scan(archive([(k,v.replace('Target="footnotes.xml"','Target="https://example.org" TargetMode="External"') if k.endswith("document.xml.rels") else v) for k,v in entries]))

    def test_missing_and_conflicting_records_are_not_merged(self):
        other=copy.deepcopy(ZOTERO)
        other["citationItems"][0]["itemData"]["title"]="Changed"
        other["citationItems"][1].pop("itemData")
        r=m.scan(docx(body=para(complex_field(code(ZOTERO),"[1]")+complex_field(code(other),"[2]"))))
        self.assertEqual(len(r["itemCandidates"]),4)
        self.assertIn("CONFLICTING_EMBEDDED_ITEM_DATA",r["diagnostics"])
        self.assertIn("MISSING_EMBEDDED_ITEM_DATA",r["diagnostics"])
        self.assertEqual(r["citations"][1]["payload"],other)

    def test_invalid_json_and_field_structures(self):
        for raw in ('ADDIN ZOTERO_ITEM CSL_CITATION {"citationItems":[]}',
                    'ADDIN CSL_CITATION {"citationItems":[{"id":1,"id":2}]}',
                    'ADDIN CSL_CITATION {"citationItems":[{"id":true}]}',
                    'ADDIN CSL_CITATION {"citationItems":[{"id":1,"itemData":"bad"}]}',
                    code(ZOTERO)+r"\* UNKNOWN",
                    'ADDIN CSL_CITATION '+("["*1000)+("]"*1000)):
            with self.subTest(raw=raw[:60]),self.assertRaises(m.body.ReviewError):
                m.scan(docx(body=para(complex_field(raw,"[1]"))))
        for content in (marker("end"),marker("begin")+instr(code(ZOTERO)),marker("begin")+marker("begin"),
                        marker("begin")+instr(code(ZOTERO))+marker("end"),instr(code(ZOTERO))):
            with self.assertRaises(m.body.ReviewError):
                m.scan(docx(body=para(content)))

    def test_content_controls_and_unknown_fields_explicitly_unassessed(self):
        rich='<w:sdt><w:sdtPr><w:tag w:val="Mendeley"/></w:sdtPr><w:sdtContent>'+run("[1]")+'</w:sdtContent></w:sdt>'
        r=m.scan(docx(body=para(rich)+para(simple_field(" PAGE ","7")+run(" text"))))
        self.assertEqual(r["citations"],[])
        self.assertEqual(r["paragraphs"][0]["text"],"7 text")
        self.assertIn("CONTENT_CONTROL_PRESENT_NOT_INTERPRETED",r["diagnostics"])
        self.assertIn("OTHER_WORD_FIELDS_NOT_INTERPRETED",r["diagnostics"])

    def test_archive_security_limits_and_cli_exclusive(self):
        with self.assertRaises(m.body.ReviewError):
            m.scan(docx(extra=(("../escape.xml","x"),)))
        oversized=copy.deepcopy(ZOTERO);oversized["citationItems"]=[{"id":i} for i in range(17)]
        with self.assertRaises(m.body.ReviewError):
            m.scan(docx(body=para(simple_field(code(oversized),"[1]"))))
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"source.docx";dest=Path(tmp)/"inventory.json"
            raw=sample();src.write_bytes(raw)
            args=[sys.executable,str(SCRIPT),str(src),str(dest)]
            p=subprocess.run(args,capture_output=True,check=False)
            self.assertEqual(p.returncode,0,p.stdout)
            self.assertEqual(json.loads(dest.read_bytes()),m.scan(raw))
            self.assertNotEqual(subprocess.run(args,capture_output=True,check=False).returncode,0)
            self.assertEqual(src.read_bytes(),raw)

if __name__=="__main__":
    unittest.main()
