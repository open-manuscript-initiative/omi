import copy
import importlib.util
import json
import struct
import unittest
import zlib
from pathlib import Path
import exchange_native_integrated_office_cell_figures_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("office_geometry",ROOT/"scripts/run-exchange-integrated-office-figure-geometry.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def chunk(tag,raw):
    return struct.pack(">I",len(raw))+tag+raw+struct.pack(">I",zlib.crc32(tag+raw))

def png(density=10000,unit=1,metric=True):
    header=chunk(b"IHDR",struct.pack(">IIBBBBB",4,4,8,2,0,0,0))
    phys=chunk(b"pHYs",struct.pack(">IIB",density,density,unit)) if metric else b""
    return b"\x89PNG\r\n\x1a\n"+header+phys+chunk(b"IDAT",zlib.compress((b"\0"+b"\xff"*12)*4))+chunk(b"IEND",b"")

PAYLOADS={p:png() for p in previous.PAYLOADS}

def geometry(ident,alignment,left=0,top=0,right=0,bottom=0):
    return dict(figureId=ident,alignment=alignment,crop=dict(left=left,top=top,right=right,bottom=bottom))

def model(all_notes=False):
    x=previous.model(all_notes)
    x.update(profile=m.MODEL,figureGeometry=[
        geometry("fig1","center",25000,0,25000,0),
        geometry("fig2","right"),
        geometry("fig3","left",0,25000,0,25000),
        geometry("fig4","center",25000,25000,0,0)])
    return x

class OfficeGeometryTest(unittest.TestCase):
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

    def test_native_declarations_and_exact_arithmetic(self):
        x=model()
        rows=m.evidence(x,PAYLOADS)
        self.assertEqual(rows[0]["sourceSizeUm"],[dict(numerator=400,denominator=1)]*2)
        self.assertEqual(rows[0]["clipUm"],dict(left=100,top=0,right=100,bottom=0))
        self.assertEqual(rows[0]["effectivePpi"],dict(x=dict(numerator=2,denominator=1),y=dict(numerator=8,denominator=1)))
        for fmt in m.base.FORMATS:
            source=m.encode(x,fmt,PAYLOADS)
            parts,projected,decl=m.project(source,fmt)
            self.assertEqual(m.images.observe(projected,fmt),(m.primary(x),PAYLOADS))
            self.assertEqual(decl,{g["figureId"]:g for g in x["figureGeometry"]})
            root=m.base.parse(parts[m.base.path(fmt)])
            p=dict(m.nodes(root,fmt))["fig1"]
            if fmt=="docx":
                self.assertEqual(m.fill_node(p).find(m.A+"srcRect").attrib,dict(l="25000",t="0",r="25000",b="0"))
            else:
                auto=root.find(m.O+"automatic-styles")
                style=next(n for n in auto if n.get(m.S+"name")==m.GRAPHIC+"fig1")
                self.assertEqual(style.find(m.S+"graphic-properties").get(m.FO+"clip"),"rect(0.000mm 0.100mm 0.000mm 0.100mm)")

    def test_missing_density_and_unrepresentable_crop(self):
        x=model()
        for raw in (png(metric=False),png(unit=0),png(density=12345)):
            bad=dict(PAYLOADS,**{"media/photo.png":raw})
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"docx",bad)
        y=copy.deepcopy(x)
        y["figureGeometry"][0]["crop"]["left"]=1
        with self.assertRaisesRegex(m.body.ReviewError,"CROP_NOT_EXACTLY_REPRESENTABLE"):
            m.encode(y,"odt",PAYLOADS)
        y["figureGeometry"]=[geometry("fig1","left")]
        plain={p:png(metric=False) for p in PAYLOADS}
        self.assertEqual(m.observe(m.encode(y,"odt",plain),"odt"),(y,plain))

    def test_invalid_geometry_and_header(self):
        for edit in (lambda g:g.update(figureId="missing"),lambda g:g.update(alignment="justify"),
                     lambda g:g["crop"].update(left=True),lambda g:g["crop"].update(left=90000),
                     lambda g:g["crop"].update(top=-1)):
            x=model();edit(x["figureGeometry"][0])
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"docx",PAYLOADS)
        bad=bytearray(PAYLOADS["media/photo.png"])
        bad[29]^=1
        with self.assertRaises(m.body.ReviewError):
            m.encode(model(),"odt",dict(PAYLOADS,**{"media/photo.png":bytes(bad)}))

    def test_native_tampering(self):
        for fmt in m.base.FORMATS:
            parts=m.visual.read_parts(m.encode(model(),fmt,PAYLOADS),fmt)
            root=m.base.parse(parts[m.base.path(fmt)])
            p=dict(m.nodes(root,fmt))["fig1"]
            if fmt=="docx":
                m.fill_node(p).find(m.A+"srcRect").set("l","25001")
            else:
                auto=root.find(m.O+"automatic-styles")
                n=next(n for n in auto if n.get(m.S+"name")==m.GRAPHIC+"fig1")
                n.find(m.S+"graphic-properties").set(m.FO+"clip","rect(0.000mm 0.100mm 0.000mm 0.101mm)")
                # 101 micrometres is exactly representable, so instead
                # introduce an unsupported style attribute.
                n.set("unexpected","value")
            parts[m.base.path(fmt)]=m.base.base.xml(root)
            with self.assertRaises(m.body.ReviewError):
                m.decode(m.base.office.archive(parts.items()),fmt)

    def test_previous_profile_and_optional_geometry(self):
        x=model()
        y=copy.deepcopy(x);y["figureGeometry"][0]["alignment"]="right"
        self.assertEqual(m.compare((x,PAYLOADS),(y,PAYLOADS))["outcome"],"fail")
        for fmt in m.base.FORMATS:
            with self.assertRaises(m.images.body.ReviewError):
                m.images.decode(m.encode(x,fmt,PAYLOADS),fmt)
            y=copy.deepcopy(x);y["figureGeometry"]=[]
            self.assertEqual(m.observe(m.encode(y,fmt,PAYLOADS),fmt),(y,PAYLOADS))

if __name__=="__main__":
    unittest.main()
