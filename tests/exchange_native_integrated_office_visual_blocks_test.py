import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_office_note_only_test as previous
from exchange_native_integrated_web_assets_test import PNG

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("office_visual",ROOT/"scripts/run-exchange-integrated-office-visual-blocks.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def model(all_notes=False):
    x=previous.model(all_notes)
    order=[p["id"] for p in x["paragraphs"]]
    x.update(profile=m.MODEL,tables=[dict(id="tbl1",rowCount=3,columnCount=2,cells=[
        dict(row=0,column=0,rowSpan=1,columnSpan=2,text="Év"),
        dict(row=1,column=0,rowSpan=2,columnSpan=1,text="A"),
        dict(row=1,column=1,rowSpan=1,columnSpan=1,text="B"),
        dict(row=2,column=1,rowSpan=1,columnSpan=1,text="C")])],
        figures=[dict(id="fig1",asset="media/photo.png",alt="Kép",widthUm=25400,heightUm=12700),
                 dict(id="fig2",asset="media/photo.png",alt="Shared",widthUm=50000,heightUm=30000)],
        blockOrder=[order[0],"tbl1","fig1",*order[1:],"fig2"])
    return x

PAYLOADS={"media/photo.png":PNG}

class OfficeVisualTest(unittest.TestCase):
    def test_both_routes_and_note_only_records(self):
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
                    self.assertEqual(report["assetInventory"][0]["figureIds"],["fig1","fig2"])
                    self.assertEqual(m.observe(files["target."+tf],tf),(x,PAYLOADS))
                    self.assertEqual(m.observe(files["returned."+sf],sf),(x,PAYLOADS))

    def test_native_geometry_and_projected_notes(self):
        x=model()
        for fmt in m.base.FORMATS:
            source=m.encode(x,fmt,PAYLOADS)
            _,projected,visual,payloads,evidence=m.project(source,fmt)
            self.assertEqual(m.prior.observe(projected,fmt),previous.model())
            self.assertEqual(visual["tables"],x["tables"])
            self.assertEqual(payloads,PAYLOADS)
            self.assertEqual(len(evidence["media"]),2)
            self.assertEqual(evidence["media"][0]["digest"],m.ref.digest(PNG))
            self.assertEqual((m.grid.word_grid if fmt=="docx" else m.grid.odt_grid)(evidence["tables"][0]),{k:v for k,v in x["tables"][0].items() if k!="id"})

    def test_invalid_grid_identity_and_image(self):
        for edit in (lambda x:x["tables"][0]["cells"][1].update(rowSpan=3),
                     lambda x:x["tables"][0]["cells"][2].update(column=0),
                     lambda x:x["tables"][0]["cells"].pop(),
                     lambda x:x["figures"][0].update(widthUm=True),
                     lambda x:x["figures"][0].update(asset="media/../bad.png"),
                     lambda x:x["figures"][1].update(id="fig1"),
                     lambda x:x["blockOrder"].reverse()):
            x=model();edit(x)
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"docx",PAYLOADS)

    def test_missing_extra_and_changed_asset(self):
        x=model()
        for payloads in ({},dict(PAYLOADS,**{"media/other.png":PNG}),{"media/photo.png":b"bad"}):
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"odt",payloads)
        for fmt in m.base.FORMATS:
            parts=m.read_parts(m.encode(x,fmt,PAYLOADS),fmt)
            parts.pop(m.part_path("media/photo.png",fmt))
            with self.assertRaises(m.body.ReviewError):
                m.decode(m.base.office.archive(parts.items()),fmt)
        changed={"media/photo.png":PNG+b"x"}
        self.assertEqual(m.compare((x,PAYLOADS),(x,changed))["outcome"],"fail")

    def test_unsupported_native_structure(self):
        for fmt in m.base.FORMATS:
            source=m.encode(model(),fmt,PAYLOADS)
            parts=m.read_parts(source,fmt)
            root=m.base.parse(parts[m.base.path(fmt)])
            table=m.container(root,fmt).find(m.W+"tbl" if fmt=="docx" else m.TB+"table")
            table.set("unexpected","value")
            parts[m.base.path(fmt)]=m.base.base.xml(root)
            with self.assertRaises(m.body.ReviewError):
                m.decode(m.base.office.archive(parts.items()),fmt)

    def test_plain_profile_and_block_order(self):
        x=model()
        y=copy.deepcopy(x)
        y["blockOrder"][1:3]=reversed(y["blockOrder"][1:3])
        self.assertEqual(m.compare((x,PAYLOADS),(y,PAYLOADS))["outcome"],"fail")
        for fmt in m.base.FORMATS:
            self.assertEqual(m.observe(m.encode(y,fmt,PAYLOADS),fmt),(y,PAYLOADS))
            with self.assertRaises(m.prior.body.ReviewError):
                m.prior.decode(m.encode(x,fmt,PAYLOADS),fmt)

if __name__=="__main__":
    unittest.main()
