import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"scripts/run-exchange-bibliography-languages.py"
spec=importlib.util.spec_from_file_location("languages",SCRIPT)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

RECORDS=[
 dict(id="r1",type="book",contributors=[
     dict(role="author",kind="person",family="Иванов",given="Иван"),
     dict(role="author",kind="organization",literal="Архив")],
     fields=dict(title="История",subtitle="Источники",publisher="Издательство",year="2025",languageLabel="russian",localizationId="german")),
 dict(id="r2",type="book",contributors=[
     dict(role="author",kind="person",family="Ivanov",given="Ivan"),
     dict(role="translator",kind="person",family="Nagy",given="Éva")],
     fields=dict(title="Történelem",publisher="Példa",year="2026",languageLabel="magyar"))]
RAW=m.bib.dump(RECORDS)

def field(key):
    return dict(field=key)
def contributor(index):
    return dict(contributorOrdinal=index)
def primary(owner,lang):
    return dict(owner=owner,language=lang)
def variant(ident,owner,role,lang,value,**extra):
    return dict(id=ident,owner=owner,role=role,language=lang,value=value,**extra)
def context(raw=RAW):
    return dict(profile=m.INPUT,recordsDigest=m.ref.digest(raw),records=[
        dict(recordId="r1",workLanguage="RU-cYRL",primary=[
            primary(field("title"),"ru-Cyrl"),primary(field("subtitle"),"ru-Cyrl"),
            primary(contributor(1),"ru-Cyrl"),primary(contributor(2),"ru-Cyrl")],
            variants=[
                variant("v1",field("title"),"parallel","en","History"),
                variant("v2",field("title"),"translation","hu","Történelem"),
                variant("v3",field("title"),"transliteration","ru-Latn","Istorija",scheme="ISO 9"),
                variant("v4",contributor(1),"transliteration","ru-Latn",dict(family="Ivanov",given="Ivan"),scheme="ISO 9"),
                variant("v5",contributor(2),"translation","hu",dict(literal="Levéltár")),
                variant("v6",field("subtitle"),"translation","en","Sources")]),
        dict(recordId="r2",workLanguage="hu-HU",primary=[
            primary(field("title"),"hu"),primary(contributor(1),"ru-Latn"),primary(contributor(2),"hu")],variants=[])],
        selections=[dict(recordId="r1",variantId="v2"),dict(recordId="r1",variantId="v4")],
        translationLinks=[dict(recordId="r2",originalRecordId="r1")])
def run(ctx=None,raw=RAW):
    return m.check(raw,m.bib.dump(context(raw) if ctx is None else ctx))

class MultilingualBibliographyTest(unittest.TestCase):
    def test_explicit_multilingual_evidence_and_display(self):
        ctx=context()
        report,files=run(ctx)
        evidence=json.loads(files["multilingual.json"])
        display=json.loads(files["display-selection.json"])
        self.assertEqual(report["variantCount"],6)
        self.assertEqual(report["selectionCount"],2)
        self.assertEqual(evidence["records"][0]["workLanguage"],"ru-Cyrl")
        self.assertEqual(evidence["records"][0]["sourceWorkLanguage"],"RU-cYRL")
        self.assertEqual(evidence["records"][0]["variants"][2]["scheme"],"ISO 9")
        self.assertEqual(display["records"][0]["selected"],[
            dict(owner=field("title"),value="Történelem",language="hu",variantId="v2",role="translation"),
            dict(owner=field("subtitle"),value="Источники",language="ru-Cyrl",variantId=None,role="primary"),
            dict(owner=contributor(1),value=dict(family="Ivanov",given="Ivan"),language="ru-Latn",variantId="v4",role="transliteration"),
            dict(owner=contributor(2),value=dict(literal="Архив"),language="ru-Cyrl",variantId=None,role="primary")])
        self.assertEqual(display["records"][0]["workLanguage"],"ru-Cyrl")
        self.assertEqual(evidence["translationLinks"],[dict(recordId="r2",originalRecordId="r1",
            originalTitle="История",originalWorkLanguage="ru-Cyrl",originalTitleLanguage="ru-Cyrl")])
        self.assertEqual(files["records.json"],RAW)
        self.assertEqual(files["language-context.json"],m.bib.dump(ctx))
        self.assertEqual(report["artifacts"],{k:m.ref.digest(v) for k,v in files.items()})

    def test_no_automatic_selection_or_language_inference(self):
        ctx=context();ctx["selections"]=[]
        _,files=run(ctx)
        view=json.loads(files["display-selection.json"])
        self.assertEqual(view["records"][0]["selected"][0]["value"],"История")
        self.assertTrue(all(v["variantId"] is None for r in view["records"] for v in r["selected"]))
        self.assertEqual(json.loads(files["records.json"])[0]["fields"]["localizationId"],"german")
        ctx["records"][0]["primary"].pop()
        with self.assertRaisesRegex(m.body.ReviewError,"INCOMPLETE_PRIMARY_LANGUAGE_INVENTORY"):
            run(ctx)

    def test_invalid_languages_variants_and_owners(self):
        for tag in ("und","ru_RU","ru-Cyrl-RU-extra","",True):
            ctx=context();ctx["records"][0]["workLanguage"]=tag
            with self.assertRaises(m.body.ReviewError):
                run(ctx)
        for changes in ({"language":"ru-Cyrl"},{"language":"en-Latn"},{"language":"ru"},
                        {"scheme":""},{"owner":contributor(True)},{"value":"<b>title</b>"}):
            ctx=context();ctx["records"][0]["variants"][2].update(changes)
            with self.assertRaises(m.body.ReviewError):
                run(ctx)
        ctx=context();ctx["records"][0]["variants"][3]["value"]=dict(literal="Wrong kind")
        with self.assertRaisesRegex(m.body.ReviewError,"NAME_VARIANT_KIND_MISMATCH"):
            run(ctx)
        ctx=context();ctx["records"][0]["variants"][0]["owner"]=field("publisher")
        with self.assertRaisesRegex(m.body.ReviewError,"INVALID_LANGUAGE_OWNER"):
            run(ctx)

    def test_duplicate_identity_and_selection_binding(self):
        ctx=context();ctx["records"][0]["variants"].append(copy.deepcopy(ctx["records"][0]["variants"][0]))
        with self.assertRaisesRegex(m.body.ReviewError,"DUPLICATE_VARIANT_ID"):
            run(ctx)
        ctx["records"][0]["variants"][-1]["id"]="new"
        with self.assertRaisesRegex(m.body.ReviewError,"DUPLICATE_LANGUAGE_VARIANT"):
            run(ctx)
        ctx=context();ctx["selections"].append(dict(recordId="r1",variantId="v3"))
        with self.assertRaisesRegex(m.body.ReviewError,"DUPLICATE_LANGUAGE_SELECTION"):
            run(ctx)
        ctx=context();ctx["selections"][0]["recordId"]="r2"
        with self.assertRaisesRegex(m.body.ReviewError,"UNRESOLVED_LANGUAGE_SELECTION"):
            run(ctx)
        ctx=context();ctx["recordsDigest"]="sha256:wrong"
        with self.assertRaisesRegex(m.body.ReviewError,"LANGUAGE_CONTEXT_BINDING_MISMATCH"):
            run(ctx)

    def test_translation_links_are_separate_and_acyclic(self):
        ctx=context();ctx["translationLinks"].append(dict(recordId="r1",originalRecordId="r2"))
        with self.assertRaisesRegex(m.body.ReviewError,"CYCLIC_TRANSLATION_LINK"):
            run(ctx)
        ctx=context();ctx["translationLinks"][0]["originalRecordId"]="r2"
        with self.assertRaisesRegex(m.body.ReviewError,"INVALID_TRANSLATION_LINK"):
            run(ctx)
        ctx=context();ctx["records"][1]["workLanguage"]="ru"
        with self.assertRaisesRegex(m.body.ReviewError,"TRANSLATION_LINK_LANGUAGE_MISMATCH"):
            run(ctx)
        ctx=context();ctx["translationLinks"]=[]
        _,files=run(ctx)
        self.assertEqual(json.loads(files["multilingual.json"])["translationLinks"],[])
        self.assertEqual(json.loads(files["records.json"]),RECORDS)

    def test_cli_exclusive_and_duplicate_json(self):
        raw=m.bib.dump(context()).replace(b'"profile":',b'"profile":"duplicate","profile":')
        with self.assertRaises(m.body.ReviewError):
            m.check(RAW,raw)
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"records.json";ctx=Path(tmp)/"context.json";out=Path(tmp)/"out"
            src.write_bytes(RAW);ctx.write_bytes(m.bib.dump(context()))
            args=[sys.executable,str(SCRIPT),str(src),str(ctx),str(out)]
            p=subprocess.run(args,capture_output=True,check=False)
            self.assertEqual(p.returncode,0,p.stdout)
            self.assertEqual(src.read_bytes(),RAW)
            self.assertEqual(ctx.read_bytes(),m.bib.dump(context()))
            self.assertNotEqual(subprocess.run(args,capture_output=True,check=False).returncode,0)

if __name__=="__main__":
    unittest.main()
