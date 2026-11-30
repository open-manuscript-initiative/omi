import copy
import importlib.util
import json
import unittest
from pathlib import Path
from xml.sax.saxutils import quoteattr,escape
from exchange_native_body_test import archive,MANIFEST
import exchange_native_docx_citation_manager_normalization_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("odt_zotero",ROOT/"scripts/run-exchange-odt-zotero-normalization.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

Z=previous.Z
BOOK="ZOTERO_BREF_Abcdef123456"
def code(payload=Z):
    return "ZOTERO_ITEM CSL_CITATION "+json.dumps(payload,ensure_ascii=True,separators=(",",":"))
def marks(kind,name,label):
    return '<text:'+kind+'-start text:name='+quoteattr(name)+'/>'+label+'<text:'+kind+'-end text:name='+quoteattr(name)+'/>'
def ref(payload=Z,label="[1,2]",rnd="aBcDe12345"):
    return marks("reference-mark",code(payload)+" RND"+rnd,label)
def props(raw=None):
    value=code() if raw is None else raw
    return [(BOOK+"_"+str(i//255+1),value[i:i+255]) for i in range(0,len(value),255)]
def odt(content,properties=None):
    text='<office:document-content xmlns:office="'+m.O[1:-1]+'" xmlns:text="'+m.T[1:-1]+'"><office:body><office:text>'+content+'</office:text></office:body></office:document-content>'
    manifest=MANIFEST
    entries=[("mimetype",m.body.ODT_TYPE),("content.xml",text)]
    if properties is not None:
        meta='<office:document-meta xmlns:office="'+m.O[1:-1]+'" xmlns:meta="'+m.META[1:-1]+'"><office:meta>'+''.join('<meta:user-defined meta:name='+quoteattr(k)+' meta:value-type="string">'+escape(v)+'</meta:user-defined>' for k,v in properties)+'</office:meta></office:document-meta>'
        entries.append(("meta.xml",meta))
        manifest=manifest.replace("</manifest:manifest>",'<manifest:file-entry manifest:full-path="meta.xml" manifest:media-type="text/xml"/></manifest:manifest>')
    return archive(entries+[("META-INF/manifest.xml",manifest)])
def p(content):
    return '<text:p xml:id="p1">'+content+'</text:p>'

class ZoteroODTTest(unittest.TestCase):
    def test_reference_mark_and_bookmark_normalize_identically(self):
        for raw in (odt(p("Á😀"+ref(label="<text:span>[1,2]</text:span>")+" forrás.")),
                    odt(p("Á😀"+marks("bookmark",BOOK,"[1,2]")+" forrás."),props())):
            report,files=m.run(raw,"hu")
            self.assertTrue(report["bridgeReady"],report["blockers"])
            model=json.loads(files["model.json"])
            self.assertEqual(model["paragraphs"],[dict(id="p1",language="hu",text="Á😀 forrás.")])
            self.assertEqual(model["citations"],[dict(owner="p1",offset=2,targets=["r1","r2"],label="[1,2]")])
            bridge={k:files[k] for k in m.normalization.bridge.NAMES}
            self.assertEqual(m.normalization.bridge.reconstruct(bridge),model)
            self.assertEqual(json.loads(files["inventory.json"])["citations"][0]["payload"],Z)
    def test_multiple_ranges_and_spaces(self):
        raw=odt(p("Á<text:s text:c='2'/>"+ref()+marks("bookmark",BOOK,"[1,2]")+"😀"),props())
        report,files=m.run(raw,"hu")
        self.assertTrue(report["bridgeReady"],report["blockers"])
        model=json.loads(files["model.json"])
        self.assertEqual(model["paragraphs"][0]["text"],"Á  😀")
        self.assertEqual([c["offset"] for c in model["citations"]],[3,3])
        self.assertEqual(len(model["bibliography"]),2)
    def test_bad_ranges_and_chunks(self):
        for raw in (odt(p(ref().replace("reference-mark-end","bookmark-end"))),
                    odt(p(ref().split("<text:reference-mark-end")[0])),
                    odt(p(ref()+ref())),
                    odt(p(marks("bookmark",BOOK,"[1]"))),
                    odt(p(marks("bookmark",BOOK,"[1]")),props()[1:]),
                    odt(p(marks("bookmark",BOOK,"[1]")),props()+props()[:1]),
                    odt(p(marks("bookmark",BOOK,"[1]")),[(BOOK+"_1","x"),(BOOK+"_2","y")]),
                    odt(p(ref(rnd="wrong")))):
            with self.assertRaises(m.body.ReviewError):
                m.scan(raw)
    def test_orphan_properties_and_unknown_marks_block(self):
        for raw in (odt(p(ref()),props()),odt(p(ref()+marks("bookmark","ordinary","x")))):
            report,files=m.run(raw,"hu")
            self.assertFalse(report["bridgeReady"])
            self.assertEqual(set(files),{"inventory.json"})
    def test_note_inventory_without_inferred_order(self):
        note='<text:note text:id="n1" text:note-class="footnote"><text:note-citation>1</text:note-citation><text:note-body><text:p>'+ref()+'</text:p></text:note-body></text:note>'
        raw=odt(p("Body"+note))
        report,files=m.run(raw,"hu")
        self.assertFalse(report["bridgeReady"])
        obs=json.loads(files["inventory.json"])
        self.assertEqual(obs["citations"][0]["noteId"],"n1")
        self.assertEqual(obs["paragraphs"][0]["text"],"Body")
        self.assertIn("NOTE_ORDER_AND_PLACEMENT_UNVERIFIED",[b["code"] for b in report["blockers"]])
    def test_conflicts_and_unmapped_data_retained(self):
        altered=copy.deepcopy(Z);altered["citationItems"][0]["itemData"]["title"]="Changed"
        report,files=m.run(odt(p(ref()+ref(altered,rnd="1234567890"))),"hu")
        self.assertFalse(report["bridgeReady"])
        self.assertIn("CONFLICTING_EMBEDDED_ITEM_DATA",[b["code"] for b in report["blockers"]])
        self.assertEqual(json.loads(files["inventory.json"])["citations"][1]["payload"],altered)
        altered["citationItems"][0]["itemData"]["URL"]="https://example.org"
        report,files=m.run(odt(p(ref(altered))),"hu")
        self.assertFalse(report["bridgeReady"])
        self.assertEqual(set(files),{"inventory.json"})

if __name__=="__main__":
    unittest.main()
