import copy
import importlib.util
import json
import unittest
from pathlib import Path
from exchange_native_body_test import archive
import exchange_native_publication_roundtrip_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_biblio",ROOT/"scripts/run-exchange-publication-bibliography-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Independently specified XML and relationship objects, using the existing
# hand-authored package envelope, not the converter.
EPUB_TEXT=previous.xhtml('<p id="u000001">Á😀<a epub:type="biblioref" role="doc-biblioref" href="#u000004">[2]</a><a epub:type="biblioref" role="doc-biblioref" href="#u000003">[1]</a> forrás.</p><p id="u000002"><a epub:type="biblioref" role="doc-biblioref" href="#u000004">(2025)</a>Grüße.</p><section epub:type="bibliography" role="doc-bibliography"><h2>Bibliography</h2><ol><li id="u000003" epub:type="biblioentry" role="doc-biblioentry">Kovács. Források.</li><li id="u000004" epub:type="biblioentry" role="doc-biblioentry">Archive &amp; culture.</li><li id="u000005" epub:type="biblioentry" role="doc-biblioentry">Uncited.</li></ol></section>')
EPUB_PARTS=[(k,EPUB_TEXT if k=="EPUB/text.xhtml" else v) for k,v in previous.EPUB_PARTS]
IDS=["u000001","u000002","u000003","u000004","u000005"]
DESIGN='<Document xmlns:idPkg="'+previous.NS+'" DOMVersion="20.0" StoryList="'+' '.join(IDS)+'"><idPkg:Spread src="Spreads/Spread_fixture.xml"/>'+''.join('<idPkg:Story src="Stories/Story_'+i+'.xml"/>' for i in IDS)+''.join('<Hyperlink Self="omi-cite-link-'+str(i)+'" Source="omi-cite-source-'+str(i)+'"><Properties><Destination type="object">omi-biblio-'+target+'</Destination></Properties></Hyperlink>' for i,target in enumerate(("u000004","u000003","u000004"),1))+'</Document>'
SPREAD='<idPkg:Spread xmlns:idPkg="'+previous.NS+'" DOMVersion="20.0"><Spread Self="fixture-spread" PageCount="1"><Page Self="fixture-page" Name="1" GeometricBounds="0 0 842 595"/>'+''.join('<TextFrame Self="fixture-frame-'+str(i)+'" ParentStory="'+ident+'" PreviousTextFrame="n" NextTextFrame="n"/>' for i,ident in enumerate(IDS,1))+'</Spread></idPkg:Spread>'
def story(ident,content):
    return '<idPkg:Story xmlns:idPkg="'+previous.NS+'" DOMVersion="20.0"><Story Self="'+ident+'"><ParagraphStyleRange><CharacterStyleRange>'+content+'</CharacterStyleRange></ParagraphStyleRange></Story></idPkg:Story>'
def source(i,label):
    return '<HyperlinkTextSource Self="omi-cite-source-'+str(i)+'"><Content>'+label+'</Content></HyperlinkTextSource>'
STORIES=[
    story(IDS[0],'<Content>Á😀</Content>'+source(1,"[2]")+source(2,"[1]")+'<Content> forrás.</Content>'),
    story(IDS[1],source(3,"(2025)")+'<Content>Grüße.</Content>'),
    *[story(ident,'<HyperlinkTextDestination Self="omi-biblio-'+ident+'" Name="omi-biblio-'+ident+'"></HyperlinkTextDestination><Content>'+text+'</Content>') for ident,text in zip(IDS[2:],("Kovács. Források.","Archive &amp; culture.","Uncited."))]
]
IDML_PARTS=[("mimetype",m.pub.idml.MIME),("designmap.xml",DESIGN),("Spreads/Spread_fixture.xml",SPREAD)]+[("Stories/Story_"+i+".xml",s) for i,s in zip(IDS,STORIES)]
EXPECTED=dict(records=[dict(id=IDS[0],text="Á😀 forrás."),dict(id=IDS[1],text="Grüße.")],
    bibliography=[dict(id=IDS[2],text="Kovács. Források."),dict(id=IDS[3],text="Archive & culture."),dict(id=IDS[4],text="Uncited.")],
    citations=[dict(owner=IDS[0],offset=2,target=IDS[3],label="[2]"),dict(owner=IDS[0],offset=2,target=IDS[2],label="[1]"),
               dict(owner=IDS[1],offset=0,target=IDS[3],label="(2025)")])

class PublicationBibliographyTest(unittest.TestCase):
    def test_native_routes(self):
        for sf,tf,data in (("epub","idml",archive(EPUB_PARTS)),("idml","epub",archive(IDML_PARTS))):
            with self.subTest(sf=sf):
                report,files=m.run(data,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["bibliographyCount"],3)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["fixtureOutcome"],"pass")
                    self.assertEqual(len(report[key]["checks"]),11)
                target,returned=files["target."+tf],files["returned."+sf]
                for raw,fmt in ((data,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(raw,fmt),EXPECTED)
                self.assertEqual(json.loads(files["intermediate.json"]),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.pub.ref.digest(data),intermediate=m.pub.ref.digest(files["intermediate.json"]),target=m.pub.ref.digest(target),returned=m.pub.ref.digest(returned)))

    def test_label_and_target_mutations(self):
        altered=previous.change(IDML_PARTS,"designmap.xml",">omi-biblio-u000004<",">omi-biblio-u000005<")
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(altered,"idml"))["checks"]}
        self.assertEqual(checks["citation-target-order"],"fail")
        self.assertEqual(checks["record-text"],"pass")
        altered=previous.change(EPUB_PARTS,"EPUB/text.xhtml",">[2]</a>",">[3]</a>")
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(altered,"epub"))["checks"]}
        self.assertEqual(checks["citation-labels"],"fail")

    def test_unresolved_or_orphan_relationships(self):
        for old,new in ((">omi-biblio-u000004<",">omi-biblio-u999999<"),('Source="omi-cite-source-2"','Source="omi-cite-source-1"')):
            with self.assertRaises(m.body.ReviewError):
                m.run(previous.change(IDML_PARTS,"designmap.xml",old,new),"idml","epub")
        with self.assertRaises(m.body.ReviewError):
            m.run(previous.change(EPUB_PARTS,"EPUB/text.xhtml",'href="#u000004"','href="https://example.org/ref"'),"epub","idml")

    def test_order_and_uncited_records(self):
        model=copy.deepcopy(EXPECTED)
        model["citations"]=[]
        report,files=m.run(m.encode(model,"idml"),"idml","epub")
        self.assertEqual(report["fixtureOutcome"],"pass")
        self.assertEqual(m.observe(files["target.epub"],"epub"),model)
        model=copy.deepcopy(EXPECTED)
        model["citations"][:2]=reversed(model["citations"][:2])
        self.assertEqual(m.compare(EXPECTED,m.observe(m.encode(model,"idml"),"idml"))["fixtureOutcome"],"fail")

    def test_unknown_structure_and_package_parts(self):
        with self.assertRaises(m.body.ReviewError):
            m.run(archive(IDML_PARTS+[("extra.xml","<extra/>")]),"idml","epub")
        with self.assertRaises(m.body.ReviewError):
            m.run(previous.change(EPUB_PARTS,"EPUB/text.xhtml","Kovács.","<em>Kovács.</em>"),"epub","idml")
        with self.assertRaises(m.body.ReviewError):
            m.run(previous.change(IDML_PARTS,"Stories/Story_u000003.xml",'Name="omi-biblio-u000003"','Name="other"'),"idml","epub")

    def test_resource_and_identity_limits(self):
        for target in ("u000001","u999999"):
            model=copy.deepcopy(EXPECTED);model["citations"][0]["target"]=target
            with self.assertRaises(m.body.ReviewError):
                m.encode(model,"idml")
        model=copy.deepcopy(EXPECTED);model["citations"][0]["offset"]=True
        with self.assertRaises(m.body.ReviewError):
            m.encode(model,"epub")
        model=copy.deepcopy(EXPECTED);model["bibliography"]*=12
        with self.assertRaises(m.body.ReviewError):
            m.encode(model,"idml")

if __name__=="__main__":
    unittest.main()
