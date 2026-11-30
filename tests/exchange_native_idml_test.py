import hashlib
import importlib.util
import unittest
from pathlib import Path
from exchange_native_body_test import archive

spec=importlib.util.spec_from_file_location("idml_observer",Path(__file__).resolve().parents[1]/"scripts/observe-exchange-idml.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

NS=m.P[1:-1]
DECL='<idPkg:Styles src="Resources/Styles.xml"/><idPkg:Spread src="Spreads/Spread_s.xml"/><idPkg:Spread src="Spreads/Spread_t.xml"/><idPkg:Story src="Stories/Story_a.xml"/>'
SPREAD='<Spread Self="s" PageCount="1"><Page Self="p1" Name="1" GeometricBounds="0 0 842 595"/><Group Self="g"><TextFrame Self="f1" ParentStory="a" PreviousTextFrame="n" NextTextFrame="f2" ItemTransform="1 0 0 1 10 20" AppliedObjectStyle="ObjectStyle/body"/></Group><Rectangle Self="r"><Image Self="img"><Link LinkResourceURI="file:///private/SECRET.png"/></Image></Rectangle></Spread>'
SECOND='<Spread Self="t"><Page Self="p2" Name="2"/><TextFrame Self="f2" ParentStory="a" PreviousTextFrame="f1" NextTextFrame="n"/></Spread>'
STORY='<Story Self="a"><ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/body"><CharacterStyleRange AppliedCharacterStyle="CharacterStyle/em"><Content>Árvíztűrő</Content><Br/><Content>Tükörfúrógép</Content></CharacterStyleRange></ParagraphStyleRange></Story>'
STYLES='<RootParagraphStyleGroup><ParagraphStyle Self="ParagraphStyle/base" Name="Base"/><ParagraphStyle Self="ParagraphStyle/body" Name="Body" PointSize="11"><Properties><BasedOn type="object">ParagraphStyle/base</BasedOn></Properties></ParagraphStyle></RootParagraphStyleGroup><RootCharacterStyleGroup><CharacterStyle Self="CharacterStyle/em" Name="Emphasis" FontStyle="Italic"/></RootCharacterStyleGroup><RootObjectStyleGroup><ObjectStyle Self="ObjectStyle/body" Name="Body frame"/></RootObjectStyleGroup>'

def wrap(kind,content):
    return '<idPkg:'+kind+' xmlns:idPkg="'+NS+'" DOMVersion="20.0">'+content+'</idPkg:'+kind+'>'

def idml(declarations=DECL,spread=SPREAD,second=SECOND,story=STORY,styles=STYLES,extra=(),missing=(),mimetype=m.MIME,story_list="a"):
    design='<Document xmlns:idPkg="'+NS+'" DOMVersion="20.0" StoryList="'+story_list+'">'+declarations+'</Document>'
    entries=[("mimetype",mimetype),("designmap.xml",design),("Resources/Styles.xml",wrap("Styles",styles)),("Spreads/Spread_s.xml",wrap("Spread",spread)),("Spreads/Spread_t.xml",wrap("Spread",second)),("Stories/Story_a.xml",wrap("Story",story)),*extra]
    return archive([(p,d) for p,d in entries if p not in missing])

class IdmlObservationTest(unittest.TestCase):
    def test_package_spread_and_page_order(self):
        data=idml()
        a=m.observe(data)
        self.assertEqual(a["sourceDigest"],"sha256:"+hashlib.sha256(data).hexdigest())
        self.assertEqual(a["domVersion"],"20.0")
        self.assertEqual([s["id"] for s in a["spreads"]],["s","t"])
        self.assertEqual([(p["name"],p["spreadId"]) for p in a["pages"]],[("1","s"),("2","t")])
        self.assertEqual(a["pages"][0]["declarations"]["GeometricBounds"],"0 0 842 595")
        self.assertEqual(len(a["members"]),4)

    def test_frame_thread_and_group_parent(self):
        a=m.observe(idml())
        f={x["id"]:x for x in a["frames"]}
        self.assertEqual(f["f1"]["parentItemId"],"g")
        self.assertEqual(f["f1"]["next"],"f2")
        self.assertEqual(f["f2"]["previous"],"f1")
        self.assertIsNone(f["f1"]["previous"])
        self.assertEqual(f["f1"]["storyId"],"a")
        self.assertNotIn("INCONSISTENT_TEXT_FRAME_THREAD",a["diagnostics"])

    def test_story_ranges_and_style_provenance(self):
        a=m.observe(idml())
        p=a["stories"][0]["paragraphs"][0]
        self.assertEqual(p["style"],"ParagraphStyle/body")
        self.assertEqual(p["ranges"][0]["style"],"CharacterStyle/em")
        self.assertEqual(p["ranges"][0]["text"],"Árvíztűrő\nTükörfúrógép")
        styles={s["id"]:s for s in a["styles"]}
        self.assertEqual(styles["ParagraphStyle/body"]["basedOn"],"ParagraphStyle/base")
        self.assertEqual(styles["ParagraphStyle/body"]["declarations"]["PointSize"],"11")
        self.assertNotIn("UNRESOLVED_OR_WRONG_STYLE_KIND",a["diagnostics"])

    def test_image_link_redaction(self):
        a=m.observe(idml())
        self.assertEqual(a["media"][0]["parentItemId"],"r")
        self.assertEqual(a["media"][0]["linkCount"],1)
        self.assertNotIn("SECRET",str(a))
        self.assertNotIn("file://",str(a))

    def test_missing_references_diagnosed(self):
        a=m.observe(idml(spread=SPREAD.replace('ParentStory="a"','ParentStory="absent"').replace('NextTextFrame="f2"','NextTextFrame="missing"'),story=STORY.replace("CharacterStyle/em","ParagraphStyle/base"),story_list="other"))
        for code in ("UNRESOLVED_FRAME_STORY","UNRESOLVED_TEXT_FRAME_LINK","UNRESOLVED_OR_WRONG_STYLE_KIND","STORY_LIST_MISMATCH"):
            self.assertIn(code,a["diagnostics"])

    def test_inconsistent_and_cyclic_threads(self):
        a=m.observe(idml(second=SECOND.replace('PreviousTextFrame="f1"','PreviousTextFrame="n"').replace('NextTextFrame="n"','NextTextFrame="f1"')))
        self.assertIn("INCONSISTENT_TEXT_FRAME_THREAD",a["diagnostics"])
        self.assertIn("TEXT_FRAME_THREAD_CYCLE",a["diagnostics"])

    def test_style_cycle(self):
        a=m.observe(idml(styles=STYLES.replace('Name="Base"/>','Name="Base" BasedOn="ParagraphStyle/body"/>')))
        self.assertIn("STYLE_INHERITANCE_CYCLE",a["diagnostics"])

    def test_master_spread_reference(self):
        declarations=DECL+'<idPkg:MasterSpread src="MasterSpreads/MasterSpread_m.xml"/>'
        a=m.observe(idml(declarations=declarations,spread=SPREAD.replace('Name="1"','Name="1" AppliedMaster="m"'),extra=[("MasterSpreads/MasterSpread_m.xml",wrap("MasterSpread",'<MasterSpread Self="m"><Page Self="mp"/></MasterSpread>'))]))
        self.assertNotIn("UNRESOLVED_MASTER_SPREAD",a["diagnostics"])
        self.assertEqual(a["spreads"][-1]["kind"],"MasterSpread")
        b=m.observe(idml(spread=SPREAD.replace('Name="1"','Name="1" AppliedMaster="m"')))
        self.assertIn("UNRESOLVED_MASTER_SPREAD",b["diagnostics"])

    def test_invalid_part_and_unsafe_archive(self):
        for data,code in [(idml(mimetype=b"wrong"),"INVALID_PACKAGE_TYPE"),
                          (idml(declarations=DECL.replace("Stories/Story_a.xml","../Story_a.xml")),"UNSUPPORTED_IDML_PART_PATH"),
                          (idml(declarations=DECL+DECL),"DUPLICATE_IDML_PART"),
                          (idml(missing=("Stories/Story_a.xml",)),"MISSING_PACKAGE_PART"),
                          (idml(extra=[("../escape","x")]),"UNSAFE_ARCHIVE"),
                          (idml(spread=SPREAD.replace('Self="p1"','Self="s"')),"DUPLICATE_OR_MISSING_IDML_ID"),
                          (idml(story=STORY.replace('Self="a"','Self="a" xml:base="https://example.invalid/"')),"UNSUPPORTED_XML_BASE"),
                          (idml(story='<!DOCTYPE Story><Story Self="a"/>'),"UNSAFE_XML")]:
            with self.subTest(code=code),self.assertRaisesRegex(m.body.ReviewError,code):
                m.observe(data)

    def test_complex_content_and_comparison_remain_partial(self):
        a=m.observe(idml())
        b=m.observe(idml(story=STORY.replace("Árvíztűrő","Changed").replace("<Br/>","<Footnote/>")))
        self.assertEqual(a["coverage"],"partial")
        self.assertIn("UNSUPPORTED_STORY_EVENT",b["diagnostics"])
        self.assertEqual(m.compare(a,a)["outcome"],"indeterminate")
        self.assertEqual(m.compare(a,b)["observedDifferences"],["stories"])

    def test_record_bound(self):
        with self.assertRaisesRegex(m.body.ReviewError,"RESOURCE_LIMIT"):
            m.observe(idml(story='<Story Self="a">'+('<ParagraphStyleRange/>'*257)+'</Story>'))

if __name__=="__main__":
    unittest.main()
