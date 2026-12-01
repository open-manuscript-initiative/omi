import copy
import importlib.util
import json
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
import exchange_native_office_grouped_citation_roundtrip_test as group

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("integrated_office",ROOT/"scripts/run-exchange-integrated-office-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

MODEL=copy.deepcopy(group.EXPECTED)
P=MODEL["paragraphs"][0]["id"]
Q=MODEL["paragraphs"][1]["id"]
MODEL.update(profile=m.MODEL,notes=[
    dict(kind="footnote",id="1",owner=P,offset=2,paragraphs=[
        [dict(text="Forrás",marks=["bold","italic"]),dict(text=" & adat",marks=[])],
        [],[dict(text="2",marks=["superscript"])]]),
    dict(kind="endnote",id="1",owner=Q,offset=0,paragraphs=[[dict(text="Endnote",marks=[])]])],
    callOrder=[dict(kind="citation",index=1),dict(kind="note",index=1),
               dict(kind="citation",index=2),dict(kind="note",index=2),dict(kind="citation",index=3)])

def mutate(data,fmt,edit):
    parts=m.read(data,fmt)
    root=m.parse(parts[m.path(fmt)])
    edit(root)
    parts[m.path(fmt)]=m.base.xml(root)
    return m.office.archive(parts.items())

class IntegratedOfficeTest(unittest.TestCase):
    def test_both_routes(self):
        for sf,tf in (("docx","odt"),("odt","docx")):
            source=m.encode(MODEL,sf)
            self.assertEqual(m.decode(source,sf),MODEL)
            self.assertEqual(m.observe(source,sf),MODEL)
            report,files=m.run(source,sf,tf)
            self.assertEqual(report["fixtureOutcome"],"pass")
            self.assertEqual(report["coverage"],"incomplete")
            self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
            self.assertEqual(m.observe(files["target."+tf],tf),MODEL)
            self.assertEqual(m.observe(files["returned."+sf],sf),MODEL)
            self.assertEqual(report["artifacts"]["source"],m.ref.digest(source))

    def test_independent_native_group_components_preserved(self):
        # Use the independently authored prior native package fixtures.
        for fmt,source in (("docx",group.docx()),("odt",group.odt())):
            combined=m.encode(MODEL,fmt)
            _,_,projected=m.split(m.read(combined,fmt),fmt)
            self.assertEqual(m.bib.decode(source,fmt),m.bib.decode(projected,fmt))
            a=m.bib.read(source,fmt)
            b=m.bib.read(projected,fmt)
            self.assertEqual(set(a),set(b))
            for path in a:
                if path=="mimetype":
                    self.assertEqual(a[path],b[path])
                else:
                    self.assertTrue(m.base.same(m.parse(a[path]),m.parse(b[path])),path)

    def test_order_changes_at_same_offset(self):
        other=copy.deepcopy(MODEL)
        other["callOrder"][0:2]=reversed(other["callOrder"][0:2])
        for fmt in m.FORMATS:
            a=m.observe(m.encode(MODEL,fmt),fmt)
            b=m.observe(m.encode(other,fmt),fmt)
            self.assertEqual(m.components(a),m.components(b))
            self.assertNotEqual(a["callOrder"],b["callOrder"])
            self.assertEqual(m.compare(a,b)["outcome"],"fail")

    def test_odt_group_must_be_contiguous(self):
        def edit(root):
            p=m.paragraphs(root,"odt")[0]
            n=next(n for n in p if m.is_note(n,"odt"))
            p.remove(n)
            p.insert(1,n)
        source=mutate(m.encode(MODEL,"odt"),"odt",edit)
        with self.assertRaisesRegex(m.body.ReviewError,"NONCONTIGUOUS"):
            m.decode(source,"odt")

    def test_invalid_order_and_unsupported_fields(self):
        for edit in (lambda x:x["callOrder"].pop(),
                     lambda x:x["callOrder"][0].update(index=True),
                     lambda x:x["citations"][0].update(targets=["Missing"]),
                     lambda x:x["bibliography"][0]["fields"].update(doi="10.1234/unsupported")):
            changed=copy.deepcopy(MODEL);edit(changed)
            with self.assertRaises(m.body.ReviewError):
                m.encode(changed,"docx")

    def test_unsupported_body_and_orphan_parts(self):
        for fmt in m.FORMATS:
            data=m.encode(MODEL,fmt)
            def edit(root):
                p=m.paragraphs(root,fmt)[0]
                ET.SubElement(p,"unknown")
            with self.assertRaises(m.body.ReviewError):
                m.decode(mutate(data,fmt,edit),fmt)
            parts=m.read(data,fmt)
            parts["extra.xml"]=b"<extra/>"
            with self.assertRaises(m.body.ReviewError):
                m.decode(m.office.archive(parts.items()),fmt)

if __name__=="__main__":
    unittest.main()
