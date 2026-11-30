import importlib.util
import unittest
from pathlib import Path
from exchange_native_body_test import docx, odt, jats, m

spec = importlib.util.spec_from_file_location("observe_refs", Path(__file__).resolve().parents[1]/"scripts/observe-exchange-references.py")
refs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(refs)

def word_notes(text="Lábjegyzet", end="Végjegyzet", target="footnotes.xml"):
    rels='<Relationships xmlns="'+refs.REL[1:-1]+'"><Relationship Id="r1" Type="'+refs.REL_TYPE+'footnotes" Target="'+target+'"/><Relationship Id="r2" Type="'+refs.REL_TYPE+'endnotes" Target="endnotes.xml"/></Relationships>'
    def part(kind,value):
        return '<w:'+kind+'s xmlns:w="'+m.W[1:-1]+'"><w:'+kind+' w:id="-1" w:type="separator"/><w:'+kind+' w:id="1"><w:p><w:r><w:t>'+value+'</w:t></w:r></w:p></w:'+kind+'></w:'+kind+'s>'
    return docx(body='<w:p w14:paraId="ABCDEF12"><w:r><w:t>Text</w:t><w:footnoteReference w:id="1"/><w:endnoteReference w:id="1"/></w:r></w:p>',extra=[("word/_rels/document.xml.rels",rels),("word/footnotes.xml",part("footnote",text)),("word/endnotes.xml",part("endnote",end))])

def jats_refs(rid="n1",note="Note"):
    return ('<article xml:lang="en"><body><p id="p">Text<xref ref-type="fn" rid="'+rid+'">1</xref><xref ref-type="bibr" rid="r1 r2">2–3</xref></p></body><back><fn-group><fn id="n1"><p>'+note+'</p></fn></fn-group><ref-list><ref id="r1"><mixed-citation>First</mixed-citation></ref><ref id="r2"><mixed-citation>Second</mixed-citation></ref></ref-list></back></article>').encode()

class ReferenceObservationTest(unittest.TestCase):
    def test_docx_footnote_and_endnote_identity_and_call(self):
        report=refs.observe(word_notes(),"docx")
        self.assertEqual([(r["id"],r["text"]) for r in report["records"]],[("footnote:1","Lábjegyzet"),("endnote:1","Végjegyzet")])
        self.assertEqual([c["targetId"] for c in report["calls"]],["footnote:1","endnote:1"])
        self.assertNotIn("UNRESOLVED_REFERENCE",report["diagnostics"])

    def test_odt_note_in_span_uses_body_paragraph(self):
        data=odt(body='<text:p xml:id="p" xml:lang="hu"><text:span>Text<text:note text:id="n1" text:note-class="footnote"><text:note-citation>1</text:note-citation><text:note-body><text:p>Jegyzet</text:p></text:note-body></text:note></text:span></text:p>')
        report=refs.observe(data,"odt")
        self.assertEqual(report["records"],[dict(id="footnote:n1",kind="footnote",text="Jegyzet",language="hu")])
        self.assertEqual(report["calls"],[dict(sourceId="p",targetId="footnote:n1",kind="footnote")])

    def test_jats_bibliography_multiple_targets_and_note(self):
        report=refs.observe(jats_refs(),"jats")
        self.assertEqual([r["id"] for r in report["records"]],["note:n1","bibliography:r1","bibliography:r2"])
        self.assertEqual([c["targetId"] for c in report["calls"]],["note:n1","bibliography:r1","bibliography:r2"])
        self.assertNotIn("UNRESOLVED_REFERENCE",report["diagnostics"])

    def test_unresolved_target_reported(self):
        self.assertIn("UNRESOLVED_REFERENCE",refs.observe(jats_refs("absent"),"jats")["diagnostics"])

    def test_unsafe_relationship_not_followed(self):
        report=refs.observe(word_notes(target="https://example.invalid/notes.xml"),"docx")
        self.assertIn("UNSUPPORTED_NOTE_RELATIONSHIP",report["diagnostics"])
        self.assertIn("UNRESOLVED_REFERENCE",report["diagnostics"])
        self.assertNotIn("footnote:1",[r["id"] for r in report["records"]])

    def test_observed_change_and_partial_equal_never_pass(self):
        a=refs.observe(jats_refs(),"jats")
        b=refs.observe(jats_refs(note="Changed"),"jats")
        self.assertEqual(refs.compare_observations(a,b)["observedDifferences"],["records"])
        self.assertEqual(refs.compare_observations(a,a)["outcome"],"indeterminate")
        self.assertEqual(refs.compare_observations(a,refs.observe(word_notes(),"docx"))["diagnostics"],["INCOMPATIBLE_OBSERVATION_SCOPE"])

    def test_duplicate_note_rejected(self):
        data=b'<article><body><p id="p">Text</p></body><back><fn-group><fn id="n"><p>1</p></fn><fn id="n"><p>2</p></fn></fn-group></back></article>'
        with self.assertRaisesRegex(refs.body.ReviewError,"DUPLICATE_IDENTITY"):
            refs.observe(data,"jats")

    def test_reference_observation_always_partial(self):
        for fmt,data in [("docx",docx()),("odt",odt()),("jats",jats())]:
            result=refs.observe(data,fmt)
            self.assertEqual(result["coverage"],"partial")
            self.assertIn("INLINE_OFFSET_NOT_ASSESSED",result["diagnostics"])
            self.assertEqual(result["sourceDigest"],m.extract(data,fmt)["sourceDigest"])

if __name__ == "__main__":
    unittest.main()
