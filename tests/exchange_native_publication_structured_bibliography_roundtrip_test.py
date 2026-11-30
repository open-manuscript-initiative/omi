import copy
import hashlib
import importlib.util
import json
import unittest
from pathlib import Path
from xml.sax.saxutils import quoteattr
from exchange_native_body_test import archive
import exchange_native_publication_bibliography_roundtrip_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("structured_publication",ROOT/"scripts/run-exchange-publication-structured-bibliography-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

EXPECTED=copy.deepcopy(previous.EXPECTED)
META=[
    dict(language="hu",type="chapter",contributors=[
        dict(role="author",kind="person",family="Kovács",given="Judit"),
        dict(role="author",kind="organization",literal="Levéltár"),
        dict(role="editor",kind="person",family="Nagy",given="Éva"),
        dict(role="translator",kind="person",family="Müller",given="Max")],
        fields=dict(title="Források",containerTitle="Tanulmányok",year="2025",publisher="Példa",publisherPlace="Budapest",firstPage="007",lastPage="019",isbn="978-1-4028-9462-6")),
    dict(language="en",type="journal",contributors=[dict(role="author",kind="organization",literal="Archive")],
        fields=dict(title="Archive & culture",journal="Historica",year="2024",volume="03",issue="2",doi="10.0000/EXAMPLE",issn="1234-5678")),
    dict(language="de",type="collection",contributors=[dict(role="editor",kind="person",family="Schmidt",given="Anna")],
        fields=dict(title="Uncited",year="2023",publisher="Example"))
]
for e,meta in zip(EXPECTED["bibliography"],META):
    e.update(meta)

def payload(e):
    return json.dumps(dict(profile="urn:omi:profile:reference-publication-structured-bibliography-roundtrip:0.1.0",id=e["id"],
        textDigest="sha256:"+hashlib.sha256(e["text"].encode()).hexdigest(),
        **{k:e[k] for k in ("language","type","contributors","fields")}),sort_keys=True,ensure_ascii=True,separators=(",",":"))

# Independently specified XML fragments on the hand-authored package envelope.
def fixtures(model=EXPECTED):
    epub=previous.EPUB_TEXT
    idml=list(previous.IDML_PARTS)
    for e in model["bibliography"]:
        ident=e["id"]
        raw=quoteattr(payload(e))
        epub=epub.replace('<li id="'+ident+'"','<li id="'+ident+'" data-omi-bibliography='+raw,1)
        label='<Properties><Label><KeyValuePair Key="omi.bibliography.record.v1" Value='+raw+'/></Label></Properties>'
        idml=[(k,v.replace('</HyperlinkTextDestination>',label+'</HyperlinkTextDestination>') if k=="Stories/Story_"+ident+".xml" else v) for k,v in idml]
    return [(k,epub if k=="EPUB/text.xhtml" else v) for k,v in previous.EPUB_PARTS],idml

EPUB,IDML=fixtures()

class StructuredPublicationBibliographyTest(unittest.TestCase):
    def test_independent_native_routes(self):
        for sf,tf,entries in (("epub","idml",EPUB),("idml","epub",IDML)):
            with self.subTest(sf=sf):
                data=archive(entries)
                report,files=m.run(data,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(json.loads(files["intermediate.json"]),EXPECTED)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(len(report[key]["checks"]),15)
                    self.assertEqual(report[key]["fixtureOutcome"],"pass")
                    self.assertEqual(sum(c["outcome"]=="indeterminate" for c in report[key]["checks"]),4)
                for raw,fmt in ((data,sf),(files["target."+tf],tf),(files["returned."+sf],sf)):
                    self.assertEqual(m.observe(raw,fmt),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.pub.ref.digest(data),intermediate=m.pub.ref.digest(files["intermediate.json"]),target=m.pub.ref.digest(files["target."+tf]),returned=m.pub.ref.digest(files["returned."+sf])))

    def test_semantic_change_with_unchanged_visible_text(self):
        model=copy.deepcopy(EXPECTED)
        model["bibliography"][0]["contributors"][3]["role"]="editor"
        model["bibliography"][1]["fields"]["doi"]="10.0000/CHANGED"
        epub,idml=fixtures(model)
        for entries,fmt in ((epub,"epub"),(idml,"idml")):
            checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(archive(entries),fmt))["checks"]}
            self.assertEqual(checks["bibliography-text"],"pass")
            self.assertEqual(checks["metadata-contributor-order-and-roles"],"fail")
            self.assertEqual(checks["metadata-structured-fields"],"fail")

    def test_missing_stale_or_misbound_record(self):
        for entries,fmt,path,old,new in (
            (EPUB,"epub","EPUB/text.xhtml","data-omi-bibliography=","data-unknown="),
            (EPUB,"epub","EPUB/text.xhtml","Kovács. Források.","Changed."),
            (IDML,"idml","Stories/Story_u000003.xml","omi.bibliography.record.v1","unrelated"),
            (IDML,"idml","Stories/Story_u000003.xml","Kovács. Források.","Changed."),
        ):
            with self.subTest(fmt=fmt),self.assertRaises(m.body.ReviewError):
                m.decode(previous.previous.change(entries,path,old,new),fmt)
        p=payload(EXPECTED["bibliography"][0])
        altered=quoteattr(p.replace('"id":"u000003"','"id":"u000004"'))
        with self.assertRaises(m.body.ReviewError):
            m.decode(previous.previous.change(EPUB,"EPUB/text.xhtml",quoteattr(p),altered),"epub")

    def test_duplicate_unknown_and_invalid_metadata(self):
        raw=payload(EXPECTED["bibliography"][0])
        for bad in (raw.replace('{"contributors":','{"id":"u000003","contributors":',1),
                    raw.replace('"type":"chapter"','"extra":1,"type":"chapter"'),
                    raw.replace('"type":"chapter"','"type":"unknown"'),
                    raw.replace('"year":"2025"','"year":"0000"'),
                    raw+" ", "x"*65537):
            with self.subTest(bad=bad[:80]),self.assertRaises(m.body.ReviewError):
                m.decode(previous.previous.change(EPUB,"EPUB/text.xhtml",quoteattr(raw),quoteattr(bad)),"epub")

    def test_uncited_record_and_legacy_profile(self):
        model=copy.deepcopy(EXPECTED)
        model["citations"]=[]
        report,files=m.run(m.encode(model,"idml"),"idml","epub")
        self.assertEqual(report["fixtureOutcome"],"pass")
        self.assertEqual(m.observe(files["target.epub"],"epub"),model)
        with self.assertRaises(m.body.ReviewError):
            m.decode(archive(previous.EPUB_PARTS),"epub")
        with self.assertRaises(m.body.ReviewError):
            m.base.decode(archive(IDML),"idml")

    def test_extra_label_and_package_parts_rejected(self):
        with self.assertRaises(m.body.ReviewError):
            m.decode(previous.previous.change(IDML,"Stories/Story_u000003.xml","</Label>",'<KeyValuePair Key="extra" Value="1"/></Label>'),"idml")
        with self.assertRaises(m.body.ReviewError):
            m.decode(archive(EPUB+[("extra.xml","<extra/>")]),"epub")

if __name__=="__main__":
    unittest.main()
