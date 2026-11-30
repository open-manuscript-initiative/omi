import copy
import hashlib
import importlib.util
import json
import unittest
from pathlib import Path
from xml.sax.saxutils import quoteattr
from exchange_native_body_test import archive
import exchange_native_publication_structured_bibliography_roundtrip_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("publication_groups",ROOT/"scripts/run-exchange-publication-grouped-citation-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

EXPECTED=copy.deepcopy(previous.EXPECTED)
EXPECTED["citations"]=[
    dict(owner="u000001",offset=2,targets=["u000004","u000003","u000005"],label="[2,1,3]"),
    dict(owner="u000001",offset=2,targets=["u000003","u000004"],label="[1,2]"),
    dict(owner="u000002",offset=0,targets=["u000004"],label="(2025)")]
OLD=["[2]","[1]","(2025)"]

def payload(c,i):
    return json.dumps(dict(profile="urn:omi:profile:reference-publication-grouped-citation-roundtrip:0.1.0",
        ordinal=i,owner=c["owner"],offset=c["offset"],targets=c["targets"],
        labelDigest="sha256:"+hashlib.sha256(c["label"].encode()).hexdigest()),
        sort_keys=True,ensure_ascii=True,separators=(",",":"))

# Independent native XML fragments on the hand-authored publication envelopes.
def fixtures():
    epub=list(previous.EPUB)
    idml=list(previous.IDML)
    for i,(c,old) in enumerate(zip(EXPECTED["citations"],OLD),1):
        raw=quoteattr(payload(c,i))
        anchor='href="#'+c["targets"][0]+'">'+old+'</a>'
        replacement='href="#'+c["targets"][0]+'" data-omi-citation-group='+raw+'>'+c["label"]+'</a>'
        epub=[(k,v.replace(anchor,replacement,1) if k=="EPUB/text.xhtml" else v) for k,v in epub]
        source='<HyperlinkTextSource Self="omi-cite-source-'+str(i)+'"><Content>'+old+'</Content>'
        label='<Properties><Label><KeyValuePair Key="omi.citation.group.v1" Value='+raw+'/></Label></Properties>'
        replacement='<HyperlinkTextSource Self="omi-cite-source-'+str(i)+'">'+label+'<Content>'+c["label"]+'</Content>'
        idml=[(k,v.replace(source,replacement,1) if k=="Stories/Story_"+c["owner"]+".xml" else v) for k,v in idml]
    return epub,idml

EPUB,IDML=fixtures()
def change(entries,path,old,new):
    return archive([(k,v.replace(old,new,1) if k==path else v) for k,v in entries])

class PublicationGroupedCitationTest(unittest.TestCase):
    def test_both_independent_routes(self):
        for sf,tf,entries in (("epub","idml",EPUB),("idml","epub",IDML)):
            with self.subTest(sf=sf):
                data=archive(entries)
                report,files=m.run(data,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["citationCount"],3)
                self.assertEqual(report["targetCount"],6)
                self.assertEqual(json.loads(files["intermediate.json"]),EXPECTED)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(len(report[key]["checks"]),18)
                    self.assertEqual(report[key]["fixtureOutcome"],"pass")
                    self.assertEqual(sum(c["outcome"]=="indeterminate" for c in report[key]["checks"]),4)
                for raw,fmt in ((data,sf),(files["target."+tf],tf),(files["returned."+sf],sf)):
                    self.assertEqual(m.observe(raw,fmt),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.pub.ref.digest(data),intermediate=m.pub.ref.digest(files["intermediate.json"]),target=m.pub.ref.digest(files["target."+tf]),returned=m.pub.ref.digest(files["returned."+sf])))
                self.assertIn("SECONDARY_TARGETS_METADATA_ONLY",report["diagnostics"])

    def test_secondary_order_and_group_boundary_with_same_primary(self):
        model=copy.deepcopy(EXPECTED)
        model["citations"][0]["targets"][1:]=reversed(model["citations"][0]["targets"][1:])
        self.assertEqual(m.primary(model),m.primary(EXPECTED))
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(m.encode(model,"idml"),"idml"))["checks"]}
        self.assertEqual(checks["citation-target-order"],"pass")
        self.assertEqual(checks["citation-labels"],"pass")
        self.assertEqual(checks["citation-group-target-order"],"fail")
        model=copy.deepcopy(EXPECTED)
        model["citations"][0]["targets"].pop()
        model["citations"][1]["targets"].append("u000005")
        self.assertEqual(m.primary(model),m.primary(EXPECTED))
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(m.encode(model,"epub"),"epub"))["checks"]}
        self.assertEqual(checks["citation-group-boundaries"],"fail")

    def test_anchor_binding_and_metadata_loss(self):
        for entries,fmt,path,old,new in (
            (EPUB,"epub","EPUB/text.xhtml","data-omi-citation-group=","data-unknown="),
            (EPUB,"epub","EPUB/text.xhtml",'href="#u000004"','href="#u000003"'),
            (EPUB,"epub","EPUB/text.xhtml",">[2,1,3]</a>",">changed</a>"),
            (IDML,"idml","Stories/Story_u000001.xml","omi.citation.group.v1","unrelated"),
            (IDML,"idml","Stories/Story_u000001.xml",">[2,1,3]</Content>",">changed</Content>"),
            (IDML,"idml","designmap.xml",">omi-biblio-u000004<",">omi-biblio-u000003<"),
        ):
            with self.subTest(fmt=fmt,old=old),self.assertRaises(m.body.ReviewError):
                m.decode(change(entries,path,old,new),fmt)
        p=payload(EXPECTED["citations"][0],1)
        for q in (p.replace('"ordinal":1','"ordinal":2'),p.replace('"offset":2','"offset":3'),p.replace('"owner":"u000001"','"owner":"u000002"')):
            with self.assertRaises(m.body.ReviewError):
                m.decode(change(EPUB,"EPUB/text.xhtml",quoteattr(p),quoteattr(q)),"epub")

    def test_malformed_and_unresolved_group_metadata(self):
        p=payload(EXPECTED["citations"][0],1)
        for q in (p.replace('"u000005"','"u999999"'),p.replace('"u000005"','"u000004"'),
                  p.replace('"ordinal":1','"ordinal":true'),p.replace('{"labelDigest":','{"ordinal":1,"labelDigest":',1),
                  p.replace('"offset":2','"extra":1,"offset":2'),p+" ","x"*4097):
            with self.subTest(bad=q[:60]),self.assertRaises(m.body.ReviewError):
                m.decode(change(EPUB,"EPUB/text.xhtml",quoteattr(p),quoteattr(q)),"epub")

    def test_uncited_and_empty_inventory(self):
        model=copy.deepcopy(EXPECTED)
        model["citations"]=[]
        report,files=m.run(m.encode(model,"epub"),"epub","idml")
        self.assertEqual(report["fixtureOutcome"],"pass")
        self.assertEqual(m.observe(files["target.idml"],"idml"),model)
        model=copy.deepcopy(EXPECTED)
        model["citations"][0]["targets"].pop()
        report,files=m.run(m.encode(model,"idml"),"idml","epub")
        self.assertEqual(report["bibliographyCount"],3)
        self.assertEqual(m.observe(files["target.epub"],"epub"),model)

    def test_limits_extra_label_and_legacy_profile(self):
        for ids in ([],["u000004"]*17,["u000004","u000004"],["u999999"],[True]):
            model=copy.deepcopy(EXPECTED)
            model["citations"][0]["targets"]=ids
            with self.assertRaises(m.body.ReviewError):
                m.encode(model,"idml")
        model=copy.deepcopy(EXPECTED)
        model["citations"]=[model["citations"][0]]*86
        with self.assertRaises(m.body.ReviewError):
            m.encode(model,"epub")
        with self.assertRaises(m.body.ReviewError):
            m.decode(change(IDML,"Stories/Story_u000001.xml","</Label>",'<KeyValuePair Key="extra" Value="1"/></Label>'),"idml")
        with self.assertRaises(m.body.ReviewError):
            m.decode(archive(previous.EPUB),"epub")
        with self.assertRaises(m.body.ReviewError):
            m.structured.decode(archive(IDML),"idml")

if __name__=="__main__":
    unittest.main()
