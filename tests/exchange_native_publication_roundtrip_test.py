import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from exchange_native_body_test import archive

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_runner",ROOT/"scripts/run-exchange-publication-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Independently authored, deliberately small package fixtures.
ROWS=[("u000001","Árvíztűrő &amp; &lt;szöveg&gt;"),("u000002","Grüße – مرحبا")]
TITLE="OMI exchange fixture"
CONTAINER='<container xmlns="'+m.C[1:-1]+'" version="1.0"><rootfiles><rootfile full-path="EPUB/book.opf" media-type="application/oebps-package+xml"/></rootfiles></container>'
OPF='<package xmlns="'+m.P[1:-1]+'" xmlns:dc="'+m.D[1:-1]+'" version="3.0" unique-identifier="uid"><metadata><dc:identifier id="uid">urn:omi:fixture:publication-text</dc:identifier><dc:title>'+TITLE+'</dc:title><dc:language>en</dc:language><meta property="dcterms:modified">2020-01-01T00:00:00Z</meta></metadata><manifest><item id="text" href="text.xhtml" media-type="application/xhtml+xml"/><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/></manifest><spine><itemref idref="text"/></spine></package>'
def xhtml(content):
    return '<html xmlns="'+m.H[1:-1]+'" xmlns:epub="'+m.E[1:-1]+'" xml:lang="en" lang="en"><head><title>'+TITLE+'</title></head><body>'+content+'</body></html>'
TEXT=xhtml(''.join('<p id="'+i+'">'+t+'</p>' for i,t in ROWS))
NAV=xhtml('<nav epub:type="toc"><h1>'+TITLE+'</h1><ol><li><a href="text.xhtml">'+TITLE+'</a></li></ol></nav>')
EPUB_PARTS=[("mimetype",b"application/epub+zip"),("META-INF/container.xml",CONTAINER),("EPUB/book.opf",OPF),("EPUB/text.xhtml",TEXT),("EPUB/nav.xhtml",NAV)]
NS=m.I[1:-1]
DESIGN='<Document xmlns:idPkg="'+NS+'" DOMVersion="20.0" StoryList="'+ ' '.join(i for i,t in ROWS)+'"><idPkg:Spread src="Spreads/Spread_fixture.xml"/>'+''.join('<idPkg:Story src="Stories/Story_'+i+'.xml"/>' for i,t in ROWS)+'</Document>'
SPREAD='<idPkg:Spread xmlns:idPkg="'+NS+'" DOMVersion="20.0"><Spread Self="fixture-spread" PageCount="1"><Page Self="fixture-page" Name="1" GeometricBounds="0 0 842 595"/>'+''.join('<TextFrame Self="fixture-frame-'+str(n+1)+'" ParentStory="'+i+'" PreviousTextFrame="n" NextTextFrame="n"/>' for n,(i,t) in enumerate(ROWS))+'</Spread></idPkg:Spread>'
IDML_PARTS=[("mimetype",m.idml.MIME),("designmap.xml",DESIGN),("Spreads/Spread_fixture.xml",SPREAD)]+[
 ("Stories/Story_"+i+".xml",'<idPkg:Story xmlns:idPkg="'+NS+'" DOMVersion="20.0"><Story Self="'+i+'"><ParagraphStyleRange><CharacterStyleRange><Content>'+t+'</Content></CharacterStyleRange></ParagraphStyleRange></Story></idPkg:Story>') for i,t in ROWS]
EPUB=archive(EPUB_PARTS)
IDML=archive(IDML_PARTS)
def change(entries,path,old,new):
    return archive([(name,value.replace(old,new) if name==path else value) for name,value in entries])

class PublicationRoundTripTest(unittest.TestCase):
    def test_both_real_routes(self):
        for sf,tf,source in [("epub","idml",EPUB),("idml","epub",IDML)]:
            with self.subTest(route=(sf,tf)):
                report,files=m.run(source,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["recordCount"],2)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["fixtureOutcome"],"pass")
                    self.assertEqual(report[key]["outcome"],"indeterminate")
                    self.assertEqual([x["outcome"] for x in report[key]["checks"]],["pass","pass","indeterminate","indeterminate"])
                target,returned=files["target."+tf],files["returned."+sf]
                self.assertNotEqual(source,target)
                self.assertEqual(m.observe(source,sf),m.observe(target,tf))
                self.assertEqual(m.observe(source,sf),m.observe(returned,sf))
                self.assertEqual(report["artifacts"],dict(source=m.ref.digest(source),intermediate=m.ref.digest(files["intermediate.json"]),target=m.ref.digest(target),returned=m.ref.digest(returned)))

    def test_determinism_and_native_package_members(self):
        report,files=m.run(EPUB,"epub","idml")
        self.assertEqual((report,files),m.run(EPUB,"epub","idml"))
        rows=json.loads(files["intermediate.json"])["records"]
        self.assertEqual(rows,[dict(id="u000001",text="Árvíztűrő & <szöveg>"),dict(id="u000002",text="Grüße – مرحبا")])
        with m.zipfile.ZipFile(m.io.BytesIO(files["returned.epub"])) as z:
            self.assertEqual(z.namelist(),list(m.EPUB_PARTS))
            self.assertEqual(z.infolist()[0].compress_type,m.zipfile.ZIP_STORED)

    def test_independent_mutations(self):
        source=m.observe(EPUB,"epub")
        changed=change(EPUB_PARTS,"EPUB/text.xhtml","Árvíztűrő","Changed")
        self.assertEqual(m.compare(source,m.observe(changed,"epub"))["fixtureOutcome"],"fail")
        changed=change(IDML_PARTS,"Stories/Story_u000001.xml","Árvíztűrő","Changed")
        self.assertEqual(m.compare(source,m.observe(changed,"idml"))["fixtureOutcome"],"fail")
        self.assertEqual(m.compare(source,list(reversed(source)))["fixtureOutcome"],"fail")

    def test_extra_parts_rejected(self):
        for sf,tf,entries in [("epub","idml",EPUB_PARTS),("idml","epub",IDML_PARTS)]:
            with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_PACKAGE_PART"):
                m.run(archive(entries+[("extra.xml","<extra/>")]),sf,tf)

    def test_metadata_navigation_and_layout_changes_rejected(self):
        cases=[("epub","idml",EPUB_PARTS,"EPUB/book.opf","OMI exchange fixture","New title"),
               ("epub","idml",EPUB_PARTS,"EPUB/nav.xhtml",'href="text.xhtml"','href="https://example.invalid/"'),
               ("idml","epub",IDML_PARTS,"Spreads/Spread_fixture.xml",'0 0 842 595','0 0 100 100'),
               ("idml","epub",IDML_PARTS,"designmap.xml",'StoryList="u000001 u000002"','StoryList="u000002 u000001"')]
        for sf,tf,entries,path,old,new in cases:
            with self.subTest(path=path),self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_FIXTURE_STRUCTURE"):
                m.run(change(entries,path,old,new),sf,tf)

    def test_complex_content_rejected(self):
        for sf,tf,entries,path,old,new in [
            ("epub","idml",EPUB_PARTS,"EPUB/text.xhtml","Árvíztűrő","<em>Árvíztűrő</em>"),
            ("idml","epub",IDML_PARTS,"Stories/Story_u000001.xml","</Content>","</Content><Footnote/>")]:
            with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_FIXTURE_STRUCTURE"):
                m.run(change(entries,path,old,new),sf,tf)

    def test_invalid_identity_and_limits(self):
        with self.assertRaisesRegex(m.body.ReviewError,"INVALID_OR_DUPLICATE_STORY_ID"):
            m.run(change(EPUB_PARTS,"EPUB/text.xhtml","u000002","u000001"),"epub","idml")
        with self.assertRaisesRegex(m.body.ReviewError,"RESOURCE_LIMIT"):
            m.encode_native([dict(id=f"u{i:06x}",text="Text") for i in range(33)],"idml")
        with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_ROUTE"):
            m.run(EPUB,"epub","docx")

    def test_archive_safety(self):
        with self.assertRaisesRegex(m.body.ReviewError,"UNSAFE_ARCHIVE"):
            m.run(archive(EPUB_PARTS+[("../escape","x")]),"epub","idml")
        with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_MIMETYPE_ENTRY"):
            m.run(archive(list(reversed(EPUB_PARTS))),"epub","idml")
        with self.assertRaisesRegex(m.body.ReviewError,"UNSUPPORTED_FIXTURE_MARKUP"):
            m.run(change(EPUB_PARTS,"EPUB/text.xhtml","<body>","<body><!--ignored-->"),"epub","idml")

    def test_cli_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.epub";source.write_bytes(EPUB)
            dest=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-publication-roundtrip.py"),"epub","idml",str(source),str(dest)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((dest/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.ref.digest((dest/"target.idml").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),EPUB)

if __name__=="__main__":
    unittest.main()
