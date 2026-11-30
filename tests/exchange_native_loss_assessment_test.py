import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from exchange_native_body_test import docx, odt, jats
from exchange_native_html_test import html
from exchange_native_references_test import word_notes
from exchange_native_tables_media_test import word_media

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("assessment",ROOT/"scripts/assess-exchange-native-loss.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def pairing(blocks=1,items=0):
    return {group:[dict(source=prefix+str(i+1),returned=prefix+str(i+1)) for i in range(n)]
            for group,prefix,n in (("blocks","observation-",blocks),("items","item-",items))}

def find(a,feature):
    return [e for e in a["events"] if e["feature"]==feature]

class ObservedLossTest(unittest.TestCase):
    def test_equal_observed_text_not_whole_document_pass(self):
        a=m.assess(docx(),"docx",odt(),"odt",pairing())
        self.assertEqual(a["outcome"],"indeterminate")
        self.assertEqual(a["coverage"],"incomplete")
        self.assertEqual(find(a,"blocks.text")[0]["disposition"],"preserved")
        self.assertEqual(find(a,"blocks.language")[0]["disposition"],"unknown")
        self.assertEqual(find(a,"blocks.parent")[0]["disposition"],"unverifiable")
        self.assertNotIn("omitted",a["observedCounts"])

    def test_differences_do_not_echo_content(self):
        a=m.assess(odt("PRIVATE_SOURCE"),"odt",html('<p id="p">PRIVATE_RETURNED</p>',attrs='lang="de"'),"html",pairing())
        self.assertEqual(find(a,"blocks.text")[0]["disposition"],"degraded")
        self.assertEqual(find(a,"blocks.language")[0]["disposition"],"degraded")
        self.assertNotIn("PRIVATE_",json.dumps(a))

    def test_normalization_explicit(self):
        x=jats("Árvíz")
        y=html("<p>A\u0301rvi\u0301z</p>")
        self.assertEqual(find(m.assess(x,"jats",y,"html",pairing()),"blocks.text")[0]["disposition"],"degraded")
        self.assertEqual(find(m.assess(x,"jats",y,"html",pairing(),"unicode-nfc"),"blocks.text")[0]["disposition"],"normalized")

    def test_unpaired_both_sides_not_loss(self):
        a=m.assess(html("<p>A</p><p>B</p>"),"html",html("<p>A</p><p>C</p>"),"html",pairing())
        self.assertEqual([e["code"] for e in find(a,"blocks")],["SOURCE_OBSERVATION_UNPAIRED","RETURNED_OBSERVATION_UNPAIRED"])
        self.assertTrue(all(e["disposition"]=="unverifiable" for e in find(a,"blocks")))
        self.assertNotIn("omitted",a["observedCounts"])

    def test_kind_mismatch_values_not_compared(self):
        a=m.assess(html("<h1>A</h1>"),"html",html("<p>A</p>"),"html",pairing())
        self.assertEqual(find(a,"blocks.kind")[0]["disposition"],"degraded")
        self.assertEqual(find(a,"blocks.text")[0]["disposition"],"unverifiable")

    def test_explicit_parent_match_and_difference(self):
        left=html('<blockquote><p>A</p><blockquote><p>B</p></blockquote></blockquote>')
        right=html('<blockquote><p>A</p><blockquote></blockquote><p>B</p></blockquote>')
        a=m.assess(left,"html",left,"html",pairing(4))
        self.assertEqual(find(a,"blocks.parent")[-1]["disposition"],"preserved")
        b=m.assess(left,"html",right,"html",pairing(4))
        self.assertEqual(find(b,"blocks.parent")[-1]["disposition"],"degraded")

    def test_notes_and_link_multiplicity(self):
        left=html('<p id="p"><a role="doc-noteref" href="#n">1</a><a role="doc-noteref" href="#n">1</a></p><aside id="n" role="doc-footnote">Note</aside>')
        right=html('<p id="p"><a role="doc-noteref" href="#n">1</a></p><aside id="n" role="doc-footnote">Changed</aside>')
        a=m.assess(left,"html",right,"html",pairing(1,1))
        self.assertEqual(find(a,"items.value")[0]["disposition"],"degraded")
        links=find(a,"links.note")
        self.assertEqual([e["disposition"] for e in links],["preserved","unverifiable"])
        self.assertEqual([e["occurrence"] for e in links],[1,2])
        self.assertEqual(links[0]["sourceEndpoint"],"item-1")

    def test_asset_byte_difference(self):
        a=m.assess(word_media(),"docx",word_media(blob=b"other"),"docx",pairing(0,1))
        self.assertEqual(find(a,"items.value")[0]["disposition"],"degraded")

    def test_invalid_correspondence(self):
        for pairs in ({}, {"blocks":pairing()["blocks"]*2,"items":[]},
                      {"blocks":[dict(source="missing",returned="observation-1")],"items":[]},
                      {"blocks":[],"items":[dict(source="observation-1",returned="item-1")]}):
            with self.subTest(pairs=pairs),self.assertRaisesRegex(m.body.ReviewError,"INVALID_CORRESPONDENCE"):
                m.assess(docx(),"docx",odt(),"odt",pairs)

    def test_deterministic_counts_and_digests(self):
        args=(word_notes(),"docx",word_notes(),"docx",pairing(1,2))
        a=m.assess(*args)
        self.assertEqual(a,m.assess(*args))
        self.assertEqual(a["source"]["digest"],a["returned"]["digest"])
        self.assertEqual(a["correspondenceDigest"],m.digest(args[-1]))
        self.assertEqual(sum(a["observedCounts"].values()),len(a["events"]))
        self.assertNotIn("omitted",a["observedCounts"])
        self.assertNotIn("policy-excluded",a["observedCounts"])

    def test_report_schema_accepts_only_incomplete_assessments(self):
        report=m.assess(word_notes(),"docx",word_notes(),"docx",pairing(1,2))
        script="""
import Ajv2020 from 'ajv/dist/2020.js';
import {readFileSync} from 'node:fs';
const validate=new Ajv2020({strict:true}).compile(JSON.parse(readFileSync('static/schemas/omi-native-observed-loss-assessment-0.1.schema.json','utf8')));
const report=JSON.parse(readFileSync(0,'utf8'));
if (!validate(report)) throw Error(JSON.stringify(validate.errors));
if (validate({...report,coverage:'complete'})) throw Error('complete accepted');
if (validate({...report,outcome:'pass'})) throw Error('pass accepted');
if (validate({...report,events:[{...report.events[0],disposition:'omitted'}]})) throw Error('omitted accepted');
"""
        subprocess.run(["node","--input-type=module","-e",script],input=json.dumps(report).encode(),cwd=ROOT,check=True)

    def test_cli_and_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"a.html").write_bytes(html("<p>A</p>"))
            (root/"map.json").write_text(json.dumps(pairing()))
            args=["python3","-B",str(ROOT/"scripts/assess-exchange-native-loss.py"),"html",str(root/"a.html"),"html",str(root/"a.html"),str(root/"map.json")]
            a=subprocess.run(args,capture_output=True,check=True)
            self.assertEqual(json.loads(a.stdout)["coverage"],"incomplete")
            (root/"map.json").write_text('{"blocks":[],"blocks":[],"items":[]}')
            b=subprocess.run(args,capture_output=True)
            self.assertEqual(b.returncode,1)
            self.assertEqual(json.loads(b.stdout),{"code":"INVALID_CORRESPONDENCE"})

if __name__=="__main__":
    unittest.main()
