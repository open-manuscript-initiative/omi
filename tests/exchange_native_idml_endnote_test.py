import hashlib
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from exchange_native_body_test import archive

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("endnotes",ROOT/"scripts/observe-exchange-idml-endnotes.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Synthetic structural fixtures, based on the documented native relationship
# names and the publicly reported EndnoteRange/IsEndnoteStory example.
NS=m.P[1:-1]
DESIGN='<Document xmlns:idPkg="'+NS+'" DOMVersion="20.0" StoryList="u100 u200"><idPkg:Story src="Stories/Story_u100.xml"/><idPkg:Story src="Stories/Story_u200.xml"/><idPkg:Spread src="Spreads/Spread_u300.xml"/></Document>'
SOURCE='<idPkg:Story xmlns:idPkg="'+NS+'" DOMVersion="20.0"><Story Self="u100"><ParagraphStyleRange><CharacterStyleRange><Content>Árvíz</Content><Endnote Self="u101" EndnoteTextRange="u201"/><Content> próba</Content></CharacterStyleRange></ParagraphStyleRange></Story></idPkg:Story>'
TARGET='<idPkg:Story xmlns:idPkg="'+NS+'" DOMVersion="20.0"><Story Self="u200" IsEndnoteStory="true"><ParagraphStyleRange><CharacterStyleRange></CharacterStyleRange><EndnoteRange Self="u201" SourceEndnote="u101"><CharacterStyleRange><Content><?ACE 4?>Jegyzet &amp; forrás</Content></CharacterStyleRange><CharacterStyleRange><Content> – példa</Content></CharacterStyleRange></EndnoteRange><CharacterStyleRange><Br/></CharacterStyleRange></ParagraphStyleRange></Story></idPkg:Story>'
SPREAD='<idPkg:Spread xmlns:idPkg="'+NS+'" DOMVersion="20.0"><Spread Self="u300"><EndnoteTextFrame Self="u301" ParentStory="u200" PreviousTextFrame="n" NextTextFrame="u302"/><EndnoteTextFrame Self="u302" ParentStory="u200" PreviousTextFrame="u301" NextTextFrame="n"/></Spread></idPkg:Spread>'

def fixture(source=SOURCE,target=TARGET,spread=SPREAD,design=DESIGN,extra=()):
    return archive([("mimetype",m.idml.MIME),("designmap.xml",design),("Stories/Story_u100.xml",source),
                    ("Stories/Story_u200.xml",target),("Spreads/Spread_u300.xml",spread),*extra])

class IdmlEndnoteObservationTest(unittest.TestCase):
    def test_reciprocal_relationships_and_separate_story(self):
        data=fixture()
        r=m.observe(data)
        self.assertEqual(r["outcome"],"indeterminate")
        self.assertEqual(r["coverage"],"partial")
        self.assertEqual(r["sourceDigest"],m.idml.digest(data))
        self.assertEqual(r["stories"],[dict(id="u100",endnoteStory=False),dict(id="u200",endnoteStory=True)])
        self.assertEqual(r["sources"],[dict(id="u101",storyId="u100",targetRangeId="u201")])
        self.assertEqual(r["reciprocalLinks"],[dict(sourceId="u101",rangeId="u201",sourceStoryId="u100",targetStoryId="u200")])
        self.assertEqual(r["ranges"][0]["sourceEndnoteId"],"u101")
        self.assertEqual(r["ranges"][0]["aceMarkers"],["4"])
        text="Jegyzet & forrás – példa"
        self.assertEqual(r["ranges"][0]["textDigest"],"sha256:"+hashlib.sha256(text.encode()).hexdigest())
        self.assertEqual(r["ranges"][0]["textLength"],len(text))
        self.assertTrue(r["ranges"][0]["lexicalComplete"])
        self.assertEqual(r["frames"],[dict(id="u301",spreadId="u300",storyId="u200",previous=None,next="u302"),
                                      dict(id="u302",spreadId="u300",storyId="u200",previous="u301",next=None)])
        self.assertNotIn("Jegyzet",json.dumps(r))
        self.assertEqual(r,m.observe(data))

    def test_missing_and_nonreciprocal_references(self):
        cases=[(fixture(source=SOURCE.replace('EndnoteTextRange="u201"','EndnoteTextRange="absent"')),
                "UNRESOLVED_ENDNOTE_RANGE"),
               (fixture(target=TARGET.replace('SourceEndnote="u101"','SourceEndnote="absent"')),
                "NONRECIPROCAL_ENDNOTE_LINK"),
               (fixture(source=SOURCE.replace('<Endnote Self="u101" EndnoteTextRange="u201"/>','')),
                "ORPHAN_ENDNOTE_RANGE")]
        for data,code in cases:
            with self.subTest(code=code):
                report=m.observe(data)
                self.assertIn(code,report["diagnostics"])
                self.assertFalse(report["reciprocalLinks"])

    def test_wrong_story_roles(self):
        report=m.observe(fixture(target=TARGET.replace('IsEndnoteStory="true"','IsEndnoteStory="false"')))
        for code in ("RANGE_OUTSIDE_ENDNOTE_STORY","INVALID_ENDNOTE_STORY_ROLE","INVALID_ENDNOTE_FRAME_STORY"):
            self.assertIn(code,report["diagnostics"])
        self.assertFalse(report["reciprocalLinks"])

    def test_frame_thread_and_missing_frame(self):
        cases=[(SPREAD.replace('PreviousTextFrame="u301"','PreviousTextFrame="n"'),"INCONSISTENT_ENDNOTE_FRAME_THREAD"),
               (SPREAD.replace('PreviousTextFrame="n"','PreviousTextFrame="u302"').replace('NextTextFrame="n"','NextTextFrame="u301"'),"ENDNOTE_FRAME_THREAD_CYCLE"),
               ('<idPkg:Spread xmlns:idPkg="'+NS+'"><Spread Self="u300"/></idPkg:Spread>',"ENDNOTE_STORY_WITHOUT_OBSERVED_FRAME")]
        for spread,code in cases:
            self.assertIn(code,m.observe(fixture(spread=spread))["diagnostics"])

    def test_lexical_digest_and_unknown_events(self):
        baseline=m.observe(fixture())["ranges"][0]
        changed=m.observe(fixture(target=TARGET.replace("példa","másik")))["ranges"][0]
        self.assertNotEqual(baseline["textDigest"],changed["textDigest"])
        for target in (TARGET.replace("<?ACE 4?>","<?UNKNOWN value?>"),
                       TARGET.replace("<Content> – példa</Content>","<TextVariableInstance Self=\"u900\"/>"),
                       TARGET.replace("<?ACE 4?>","<!-- comment -->")):
            r=m.observe(fixture(target=target))
            self.assertIn("RANGE_LEXICAL_CONTENT_UNASSESSED",r["diagnostics"])
            self.assertFalse(r["ranges"][0]["lexicalComplete"])
            self.assertIsNone(r["ranges"][0]["textDigest"])
            self.assertIsNone(r["ranges"][0]["textLength"])
            self.assertEqual(len(r["reciprocalLinks"]),1)

    def test_duplicate_identity_and_unsafe_input(self):
        with self.assertRaisesRegex(m.body.ReviewError,"DUPLICATE_OR_MISSING_IDML_ID"):
            m.observe(fixture(target=TARGET.replace('Self="u201"','Self="u101"')))
        with self.assertRaisesRegex(m.body.ReviewError,"UNSAFE_ARCHIVE"):
            m.observe(fixture(extra=[("../escape","x")]))
        with self.assertRaisesRegex(m.body.ReviewError,"UNSAFE_XML"):
            m.observe(fixture(target='<!DOCTYPE Story [<!ENTITY x SYSTEM "file:///etc/passwd">]>'+TARGET))
        with self.assertRaisesRegex(m.body.ReviewError,"INVALID_OR_DUPLICATE_IDML_PART"):
            m.observe(fixture(design=DESIGN.replace('</Document>','<idPkg:Story src="Stories/Story_u100.xml"/></Document>')))

    def test_cli_partial_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"source.idml"
            data=fixture()
            p.write_bytes(data)
            result=subprocess.run(["python3","-B",str(ROOT/"scripts/observe-exchange-idml-endnotes.py"),str(p)],capture_output=True,check=True)
            self.assertEqual(json.loads(result.stdout),m.observe(data))
            self.assertEqual(p.read_bytes(),data)

if __name__=="__main__":
    unittest.main()
