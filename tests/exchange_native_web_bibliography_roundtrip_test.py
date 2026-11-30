import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("bibliography",ROOT/"scripts/run-exchange-web-bibliography-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Independently authored native documents and semantic oracle.
JATS=('<article xml:lang="en" dtd-version="1.4"><front><article-meta><title-group><article-title>OMI exchange fixture</article-title></title-group></article-meta></front>'
      '<body><p id="p1" xml:lang="hu">Á😀<xref ref-type="bibr" rid="r2">[2]</xref><xref ref-type="bibr" rid="r1">[1]</xref> forrás<xref ref-type="bibr" rid="r2">(2020)</xref>.</p>'
      '<p id="p2" xml:lang="de"><xref ref-type="bibr" rid="r1">[1]</xref>Grüße.</p></body>'
      '<back><ref-list><ref id="r1" xml:lang="de"><mixed-citation>Müller. Geschichte &amp; Kultur (2019).</mixed-citation></ref>'
      '<ref id="r2" xml:lang="hu"><mixed-citation>Árvíz. Egyháztörténet (2020).</mixed-citation></ref>'
      '<ref id="r3" xml:lang="ar"><mixed-citation>مرحبا – 2021</mixed-citation></ref></ref-list></back></article>').encode()
HTML=('<!doctype html><html lang="en"><head><title>OMI exchange fixture</title></head>'
      '<body><p id="p1" lang="hu">Á😀<a role="doc-biblioref" href="#r2">[2]</a><a role="doc-biblioref" href="#r1">[1]</a> forrás<a role="doc-biblioref" href="#r2">(2020)</a>.</p>'
      '<p id="p2" lang="de"><a role="doc-biblioref" href="#r1">[1]</a>Grüße.</p>'
      '<section role="doc-bibliography"><ol><li id="r1" lang="de" role="doc-biblioentry">Müller. Geschichte &amp; Kultur (2019).</li>'
      '<li id="r2" lang="hu" role="doc-biblioentry">Árvíz. Egyháztörténet (2020).</li>'
      '<li id="r3" lang="ar" role="doc-biblioentry">مرحبا – 2021</li></ol></section></body></html>').encode()
EXPECTED=dict(paragraphs=[dict(id="p1",language="hu",text="Á😀 forrás."),dict(id="p2",language="de",text="Grüße.")],
              bibliography=[dict(id="r1",language="de",text="Müller. Geschichte & Kultur (2019)."),
                            dict(id="r2",language="hu",text="Árvíz. Egyháztörténet (2020)."),
                            dict(id="r3",language="ar",text="مرحبا – 2021")],
              citations=[dict(owner="p1",offset=2,target="r2",label="[2]"),
                         dict(owner="p1",offset=2,target="r1",label="[1]"),
                         dict(owner="p1",offset=9,target="r2",label="(2020)"),
                         dict(owner="p2",offset=0,target="r1",label="[1]")])

class WebBibliographyTest(unittest.TestCase):
    def test_both_real_routes(self):
        for sf,tf,source in (("jats","html",JATS),("html","jats",HTML)):
            with self.subTest(sf=sf):
                report,files=m.run(source,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["bibliographyCount"],3)
                self.assertEqual(report["citationCount"],4)
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["outcome"],"pass")
                    self.assertEqual(len(report[key]["checks"]),9)
                target,returned=files["target."+m.EXT[tf]],files["returned."+m.EXT[sf]]
                for data,fmt in ((source,sf),(target,tf),(returned,sf)):
                    self.assertEqual(m.observe(data,fmt),EXPECTED)
                self.assertEqual(json.loads(files["intermediate.json"]),EXPECTED)
                self.assertEqual(report["artifacts"],dict(source=m.ref.digest(source),intermediate=m.ref.digest(files["intermediate.json"]),target=m.ref.digest(target),returned=m.ref.digest(returned)))
                self.assertEqual((report,files),m.run(source,sf,tf))

    def test_uncited_entries_and_repeated_occurrences(self):
        model=m.decode(JATS,"jats")
        model["citations"]=[]
        report,files=m.run(m.encode(model,"jats"),"jats","html")
        self.assertEqual(report["fixtureOutcome"],"pass")
        self.assertEqual(report["citationCount"],0)
        self.assertEqual(m.observe(files["target.html"],"html"),model)
        self.assertEqual([c["target"] for c in m.observe(HTML,"html")["citations"]],["r2","r1","r2","r1"])

    def test_label_change_and_anchor_shift(self):
        for mutated,check in ((HTML.replace(b"(2020)</a>",b"(2021)</a>"),"citation-labels"),
                              (HTML.replace(b'forr\xc3\xa1s<a role="doc-biblioref" href="#r2">(2020)</a>',b'forr<a role="doc-biblioref" href="#r2">(2020)</a>\xc3\xa1s'),"citation-anchor-order")):
            with self.subTest(check=check):
                checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(mutated,"html"))["checks"]}
                self.assertEqual(checks["paragraph-text"],"pass")
                self.assertEqual(checks["bibliography-text"],"pass")
                self.assertEqual(checks[check],"fail")

    def test_equal_offset_order_and_entry_order(self):
        first=b'<a role="doc-biblioref" href="#r2">[2]</a>'
        second=b'<a role="doc-biblioref" href="#r1">[1]</a>'
        changed=HTML.replace(first+second,second+first)
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(changed,"html"))["checks"]}
        self.assertEqual(checks["citation-target-order"],"fail")
        model=json.loads(json.dumps(EXPECTED))
        model["bibliography"].reverse()
        checks={c["id"]:c["outcome"] for c in m.compare(EXPECTED,m.observe(m.encode(model,"jats"),"jats"))["checks"]}
        self.assertEqual(checks["bibliography-order"],"fail")
        self.assertEqual(checks["citation-target-order"],"pass")

    def test_unresolved_duplicate_and_wrong_role(self):
        for old,new in ((b'href="#r2"',b'href="#absent"'),(b'id="r3"',b'id="r2"'),
                        (b'href="#r2"',b'href="#p1"'),(b'role="doc-biblioref"',b'role="doc-noteref"'),
                        (b'id="r3"',b'id="p1"')):
            with self.subTest(new=new),self.assertRaises(m.body.ReviewError):
                m.run(HTML.replace(old,new),"html","jats")

    def test_unsupported_markup_and_groups(self):
        for old,new in ((b'rid="r2"',b'rid="r2 r1"'),(b'<mixed-citation>',b'<mixed-citation><bold>'),
                        (b'<mixed-citation>',b'<element-citation>'),(b'[2]</xref>',b'<bold>[2]</bold></xref>')):
            with self.subTest(new=new),self.assertRaises(m.body.ReviewError):
                m.run(JATS.replace(old,new),"jats","html")
        with self.assertRaises(m.body.ReviewError):
            m.run(HTML.replace(b'href="#r2"',b'href="https://example.org/ref"'),"html","jats")

    def test_invalid_model_limits_and_legacy_profile(self):
        for field,value in (("offset",True),("offset",1000),("target","missing"),("label",""),("label","x"*257)):
            model=json.loads(json.dumps(EXPECTED))
            model["citations"][0][field]=value
            with self.subTest(field=field),self.assertRaises(m.body.ReviewError):
                m.encode(model,"html")
        model=json.loads(json.dumps(EXPECTED))
        model["citations"]=[model["citations"][0]]*257
        with self.assertRaises(m.body.ReviewError):
            m.encode(model,"jats")
        with self.assertRaises(m.ref.body.ReviewError):
            m.ref.decode_native(JATS,"jats")

    def test_cli_writes_bound_files_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.xml";source.write_bytes(JATS)
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-web-bibliography-roundtrip.py"),"jats","html",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.ref.digest((out/"target.html").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),JATS)

if __name__=="__main__":
    unittest.main()
