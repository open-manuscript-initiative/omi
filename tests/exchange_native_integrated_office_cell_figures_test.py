import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_office_visual_references_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("office_cell_figures",ROOT/"scripts/run-exchange-integrated-office-cell-figures.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def figure(ident,table,row,column,after,asset):
    return dict(tableId=table,row=row,column=column,after=after,
                figure=dict(id=ident,asset=asset,alt="Kép "+ident,widthUm=12000,heightUm=8000))

def model(all_notes=False):
    x=previous.model(all_notes)
    x.update(profile=m.MODEL,cellFigures=[
        figure("fig3","tbl1",1,1,2,"media/photo.png"),
        figure("fig4","tblInner",0,0,1,"media/inside.png")])
    return x

PAYLOADS=dict(previous.PAYLOADS,**{"media/inside.png":previous.PAYLOADS["media/photo.png"]})

class OfficeCellFigureTest(unittest.TestCase):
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
                    self.assertEqual(report["cellFigureCount"],2)
                    self.assertEqual(report["assetInventory"][1]["figureIds"],["fig1","fig2","fig3"])
                    self.assertEqual(json.loads(files["intermediate.json"])["document"],x)
                    self.assertEqual(m.observe(files["target."+tf],tf),(x,PAYLOADS))
                    self.assertEqual(m.observe(files["returned."+sf],sf),(x,PAYLOADS))

    def test_native_placement_and_projection(self):
        x=model()
        for fmt in m.base.FORMATS:
            source=m.encode(x,fmt,PAYLOADS)
            parts,projected,rows=m.project(source,fmt)
            self.assertEqual(m.references.observe(projected,fmt),(m.primary(x),PAYLOADS))
            self.assertEqual([r["figureId"] for r in rows],["fig3","fig4"])
            root=m.base.parse(parts[m.base.path(fmt)])
            self.assertEqual([m.rich.visual_owner(n,fmt) for n in m.visual.container(root,fmt) if m.rich.visual_owner(n,fmt) in ("fig3","fig4")],[])
            lookup=dict(m.cells(root,fmt))
            for r in x["cellFigures"]:
                children=m.content(lookup[m.slot(r)],fmt)
                self.assertEqual(m.rich.visual_owner(children[r["after"]],fmt),r["figure"]["id"])
            self.assertEqual(len(m.visual.native.observe(source,fmt)["media"]),4)
            self.assertEqual(m.decode(source,fmt)[0]["visualCalls"],previous.model()["visualCalls"])

    def test_equal_boundary_order_and_last_paragraph(self):
        x=model()
        x["cellFigures"].insert(1,figure("fig5","tbl1",1,1,2,"media/photo.png"))
        x["cellFigures"].append(figure("fig6","tbl1",1,1,3,"media/photo.png"))
        for fmt in m.base.FORMATS:
            self.assertEqual(m.observe(m.encode(x,fmt,PAYLOADS),fmt),(x,PAYLOADS))
        y=copy.deepcopy(x)
        y["cellFigures"][0],y["cellFigures"][1]=y["cellFigures"][1],y["cellFigures"][0]
        self.assertEqual(m.compare((x,PAYLOADS),(y,PAYLOADS))["outcome"],"fail")
        x["cellFigures"].reverse()
        with self.assertRaises(m.body.ReviewError):
            m.encode(x,"docx",PAYLOADS)

    def test_invalid_slots_and_ids(self):
        for edit in (lambda r:r.update(after=True),
                     lambda r:r.update(after=4),
                     lambda r:r.update(column=0),
                     lambda r:r["figure"].update(id="fig1"),
                     lambda r:r["figure"].update(asset="media/../bad.png"),
                     lambda r:r["figure"].update(widthUm=0)):
            x=model();edit(x["cellFigures"][0])
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"odt",PAYLOADS)

    def test_asset_integrity_and_unsupported_native_shape(self):
        x=model()
        with self.assertRaises(m.body.ReviewError):
            m.encode(x,"docx",previous.PAYLOADS)
        for fmt in m.base.FORMATS:
            data=m.encode(x,fmt,PAYLOADS)
            parts=m.visual.read_parts(data,fmt)
            parts.pop(m.visual.part_path("media/inside.png",fmt))
            with self.assertRaises(m.body.ReviewError):
                m.decode(m.base.office.archive(parts.items()),fmt)
            parts=m.visual.read_parts(data,fmt)
            root=m.base.parse(parts[m.base.path(fmt)])
            tc=dict(m.cells(root,fmt))[("tbl1",1,1)]
            n=next(n for n in tc if m.rich.visual_owner(n,fmt)=="fig3")
            n.set("unexpected","value")
            parts[m.base.path(fmt)]=m.base.base.xml(root)
            with self.assertRaises(m.body.ReviewError):
                m.decode(m.base.office.archive(parts.items()),fmt)
        changed=dict(PAYLOADS,**{"media/inside.png":PAYLOADS["media/inside.png"]+b"x"})
        self.assertEqual(m.compare((x,PAYLOADS),(x,changed))["outcome"],"fail")

    def test_prior_profile_isolation_and_empty_inventory(self):
        for fmt in m.base.FORMATS:
            x=model()
            with self.assertRaises(m.references.body.ReviewError):
                m.references.decode(m.encode(x,fmt,PAYLOADS),fmt)
            y=previous.model()
            y.update(profile=m.MODEL,cellFigures=[])
            self.assertEqual(m.observe(m.encode(y,fmt,previous.PAYLOADS),fmt),(y,previous.PAYLOADS))

if __name__=="__main__":
    unittest.main()
