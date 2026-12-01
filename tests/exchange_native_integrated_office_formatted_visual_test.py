import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_office_visual_blocks_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("office_rich_visual",ROOT/"scripts/run-exchange-integrated-office-formatted-visual.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def run(value,*marks):
    return dict(text=value,marks=list(marks))

def model(all_notes=False):
    x=previous.model(all_notes)
    x.update(profile=m.MODEL,cellMarks=[
        dict(tableId="tbl1",row=0,column=0,runs=[run("Év","bold","italic")]),
        dict(tableId="tbl1",row=1,column=0,runs=[run("A","superscript")]),
        dict(tableId="tbl1",row=2,column=1,runs=[run("C","subscript")])],
        captions=[dict(target="tbl1",runs=[run("Táblázat","bold"),run(" – "),run("forrás","underline")]),
                  dict(target="fig1",runs=[run("Kép","italic")]),
                  dict(target="fig2",runs=[run("Shared")])])
    return x

PAYLOADS=previous.PAYLOADS

class OfficeFormattedVisualTest(unittest.TestCase):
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

    def test_native_caption_declarations_and_projection(self):
        x=model()
        for fmt in m.base.FORMATS:
            source=m.encode(x,fmt,PAYLOADS)
            parts,projected,rows,captions=m.project(source,fmt)
            self.assertEqual(m.visual.observe(projected,fmt),(previous.model(),PAYLOADS))
            self.assertEqual(rows,x["cellMarks"])
            self.assertEqual(captions,x["captions"])
            root=m.base.parse(parts[m.base.path(fmt)])
            if fmt=="docx":
                self.assertIn(m.STYLES,parts)
                self.assertEqual(len(root.findall(".//"+m.W+"pStyle")),3)
            else:
                auto=root.find(m.O+"automatic-styles")
                names=[n.get(m.S+"name") for n in auto]
                self.assertIn(m.CAPTION_STYLE,names)
                self.assertTrue(any(n.startswith("OMINote_") for n in names))
                self.assertTrue(any(n.startswith(m.STYLE_PREFIX) for n in names))

    def test_invalid_slots_runs_and_caption_order(self):
        for edit in (lambda x:x["cellMarks"][0].update(column=1),
                     lambda x:x["cellMarks"][0].update(row=True),
                     lambda x:x["cellMarks"][0]["runs"][0].update(text="wrong"),
                     lambda x:x["cellMarks"][0]["runs"][0].update(marks=[]),
                     lambda x:x["cellMarks"][0]["runs"][0].update(marks=["superscript","subscript"]),
                     lambda x:x["captions"].reverse(),
                     lambda x:x["captions"][1].update(target="missing"),
                     lambda x:x["captions"][1].update(runs=[])):
            x=model();edit(x)
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"docx",PAYLOADS)

    def test_native_tampering(self):
        for fmt in m.base.FORMATS:
            x=model()
            for edit in ("move","attribute","style"):
                parts=m.visual.read_parts(m.encode(x,fmt,PAYLOADS),fmt)
                root=m.base.parse(parts[m.base.path(fmt)])
                main=m.visual.container(root,fmt)
                n=next(n for n in main if n.get(m.X+"id")=="caption-fig1")
                if edit=="move":
                    main.remove(n);main.append(n)
                elif edit=="attribute":
                    n.set("unexpected","value")
                elif fmt=="docx":
                    parts.pop(m.STYLES)
                else:
                    auto=root.find(m.O+"automatic-styles")
                    style=next(s for s in auto if s.get(m.S+"name")==m.CAPTION_STYLE)
                    auto.remove(style)
                parts[m.base.path(fmt)]=m.base.base.xml(root)
                with self.assertRaises(m.body.ReviewError):
                    m.decode(m.base.office.archive(parts.items()),fmt)

    def test_formatted_only_change_and_unicode(self):
        x=model()
        y=copy.deepcopy(x)
        y["cellMarks"][0]["runs"][0]["marks"]=["underline"]
        self.assertEqual(m.primary(x),m.primary(y))
        self.assertEqual(m.compare((x,PAYLOADS),(y,PAYLOADS))["outcome"],"fail")
        y["captions"][1]["runs"]=[run("Á😀","italic"),run("Z")]
        for fmt in m.base.FORMATS:
            self.assertEqual(m.observe(m.encode(y,fmt,PAYLOADS),fmt),(y,PAYLOADS))

    def test_old_profile_and_optional_captions(self):
        x=model()
        for fmt in m.base.FORMATS:
            old=m.visual.encode(previous.model(),fmt,PAYLOADS)
            self.assertEqual(m.visual.decode(old,fmt),(previous.model(),PAYLOADS))
            with self.assertRaises(m.visual.body.ReviewError):
                m.visual.decode(m.encode(x,fmt,PAYLOADS),fmt)
            y=copy.deepcopy(x)
            y["cellMarks"]=[];y["captions"]=[]
            self.assertEqual(m.observe(m.encode(y,fmt,PAYLOADS),fmt),(y,PAYLOADS))

if __name__=="__main__":
    unittest.main()
