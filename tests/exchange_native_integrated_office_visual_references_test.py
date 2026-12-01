import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_office_hierarchical_tables_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("office_visual_refs",ROOT/"scripts/run-exchange-integrated-office-visual-references.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def model(all_notes=False):
    x=previous.model(all_notes)
    ids=[r["id"] for r in x["bibliography"]]
    x.update(profile=m.MODEL,visualCalls=[
        dict(slot=["cell","tbl1",0,0,1],offset=1,kind="citation",targets=ids[:2],label="[A]"),
        dict(slot=["cell","tbl1",1,1,2],offset=0,kind="note",target="f2"),
        dict(slot=["cell","tblInner",0,0,1],offset=1,kind="citation",targets=[ids[-1]],label="[B]"),
        dict(slot=["caption","tbl1"],offset=3,kind="citation",targets=[ids[0]],label="[C]"),
        dict(slot=["caption","fig1"],offset=3,kind="note",target="e2")],
        visualNotes=[
            dict(kind="footnote",id="2",paragraphs=[[dict(text="Cell note",marks=["italic"])],[]]),
            dict(kind="endnote",id="2",paragraphs=[[dict(text="Caption note",marks=["bold"])]])])
    return x

PAYLOADS=previous.PAYLOADS

class OfficeVisualReferencesTest(unittest.TestCase):
    def test_both_routes(self):
        for all_notes in (False,True):
            x=model(all_notes)
            for sf,tf in (("docx","odt"),("odt","docx")):
                with self.subTest(sf=sf,all_notes=all_notes):
                    source=m.encode(x,sf,PAYLOADS)
                    self.assertEqual(m.decode(source,sf),(x,PAYLOADS))
                    self.assertEqual(m.observe(source,sf),(x,PAYLOADS))
                    report,files=m.run(source,sf,tf)
                    self.assertEqual(report["fixtureOutcome"],"pass")
                    self.assertEqual(report["coverage"],"incomplete")
                    self.assertEqual(json.loads(files["intermediate.json"])["document"],x)
                    self.assertEqual(m.observe(files["target."+tf],tf),(x,PAYLOADS))
                    self.assertEqual(m.observe(files["returned."+sf],sf),(x,PAYLOADS))

    def test_actual_native_anchors_and_projection(self):
        x=model()
        for fmt in m.base.FORMATS:
            source=m.encode(x,fmt,PAYLOADS)
            parts,projected,calls=m.project(source,fmt)
            self.assertEqual(calls,x["visualCalls"])
            self.assertEqual(m.hier.observe(projected,fmt),(m.primary(x),PAYLOADS))
            root=m.base.parse(parts[m.base.path(fmt)])
            self.assertFalse(any(m.is_note(n,fmt) and m.native_note_id(n,fmt) in ("f2","e2") for n in m.last_body(root,fmt)))
            seen=[m.native_note_id(n,fmt) for _,p,_ in m.native_slots(root,fmt) for n in p if m.is_note(n,fmt)]
            self.assertEqual(seen,["f2","e2"])
            if fmt=="odt":
                self.assertIn(m.SIDE,parts)

    def test_equal_offsets_unicode_and_empty_cell(self):
        x=model()
        x["visualCalls"].insert(1,dict(x["visualCalls"][0],label="[same]"))
        x["tables"][0]["cells"][0]["text"]="É😀v"
        x["cellMarks"][0]["runs"][0]["text"]="É😀v"
        x["visualCalls"][0]["offset"]=2
        x["visualCalls"][1]["offset"]=2
        for fmt in m.base.FORMATS:
            self.assertEqual(m.observe(m.encode(x,fmt,PAYLOADS),fmt),(x,PAYLOADS))

    def test_invalid_slots_and_targets(self):
        for edit in (lambda x:x["visualCalls"][0].update(offset=True),
                     lambda x:x["visualCalls"][0].update(offset=99),
                     lambda x:x["visualCalls"][0].update(targets=["missing"]),
                     lambda x:x["visualCalls"][0].update(slot=["cell","tbl1",0,1,1]),
                     lambda x:x["visualCalls"][1].update(slot=["cell","tbl1",1,1,3]),
                     lambda x:x["visualCalls"].reverse()):
            x=model();edit(x)
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"docx",PAYLOADS)

    def test_invalid_notes_and_native_tampering(self):
        for edit in (lambda x:x["visualNotes"].pop(),
                     lambda x:x["visualNotes"][0].update(id="1"),
                     lambda x:x["visualCalls"][-1].update(target="f2")):
            x=model();edit(x)
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"odt",PAYLOADS)
        for fmt in m.base.FORMATS:
            parts=m.visual.read_parts(m.encode(model(),fmt,PAYLOADS),fmt)
            root=m.base.parse(parts[m.base.path(fmt)])
            n=next(n for _,p,_ in m.native_slots(root,fmt) for n in p if m.is_note(n,fmt))
            n.set("unexpected","value")
            parts[m.base.path(fmt)]=m.base.base.xml(root)
            with self.assertRaises(m.body.ReviewError):
                m.decode(m.base.office.archive(parts.items()),fmt)

    def test_group_context_and_previous_profile(self):
        x=model()
        parts=m.visual.read_parts(m.encode(x,"odt",PAYLOADS),"odt")
        parts.pop(m.SIDE)
        with self.assertRaises(m.body.ReviewError):
            m.decode(m.base.office.archive(parts.items()),"odt")
        for fmt in m.base.FORMATS:
            with self.assertRaises(m.hier.body.ReviewError):
                m.hier.decode(m.encode(x,fmt,PAYLOADS),fmt)
            y=previous.model()
            y.update(profile=m.MODEL,visualCalls=[],visualNotes=[])
            self.assertEqual(m.observe(m.encode(y,fmt,PAYLOADS),fmt),(y,PAYLOADS))

if __name__=="__main__":
    unittest.main()
