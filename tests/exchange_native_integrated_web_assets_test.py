import base64
import copy
import importlib.util
import io
import json
import stat
import unittest
import warnings
import zipfile
from pathlib import Path
import exchange_native_integrated_web_visual_blocks_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("asset_bundle",ROOT/"scripts/run-exchange-integrated-web-assets.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Small fixed PNG fixture. The profile checks bytes/signatures, not decoding.
PNG=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aR1sAAAAASUVORK5CYII=")
ASSETS={"media/photo.png":PNG}

def raw_entries(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        return {name:z.read(name) for name in z.namelist()}

class AssetBundleTest(unittest.TestCase):
    def test_native_roundtrip_and_exact_payload(self):
        for source,sf,tf in ((previous.JATS,"jats","html"),(previous.HTML,"html","jats")):
            with self.subTest(sf=sf):
                bundle=m.pack(source,sf,ASSETS)
                report,files=m.run(bundle,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["assetCount"],1)
                self.assertEqual(report["assetBytes"],len(PNG))
                self.assertEqual(report["assetInventory"][0]["digest"],m.ref.digest(PNG))
                self.assertEqual(report["assetInventory"][0]["mediaType"],"image/png")
                self.assertEqual(report["artifacts"]["source"],m.ref.digest(bundle))
                for raw,fmt in ((bundle,sf),(files["target.zip"],tf),(files["returned.zip"],sf)):
                    doc,model,assets,manifest=m.unpack(raw,fmt)
                    self.assertEqual(model,previous.MODEL)
                    self.assertEqual(assets,ASSETS)
                    self.assertEqual(raw_entries(raw)["media/photo.png"],PNG)
                    self.assertEqual(manifest["document"]["digest"],m.ref.digest(doc))
                self.assertEqual(m.restore(files["intermediate.json"],ASSETS),previous.MODEL)
                self.assertEqual(len(report["forward"]["checks"]),13)
                self.assertEqual(m.run(bundle,sf,tf),(report,files))

    def test_shared_image_and_multiple_images(self):
        model=copy.deepcopy(previous.MODEL)
        model["figures"].extend([
            dict(id="figure2",caption="Same image",alt="Second use",asset="media/photo.png"),
            dict(id="figure3",caption="Other image",alt="Other image",asset="media/photo2.png")])
        model["blockOrder"].extend(["figure2","figure3"])
        assets=dict(ASSETS,**{"media/photo2.png":PNG})
        source=m.pack(m.visual.encode(model,"jats"),"jats",assets)
        report,files=m.run(source,"jats","html")
        self.assertEqual(report["assetCount"],2)
        self.assertEqual(report["assetInventory"][0]["figureIds"],["figure1","figure2"])
        self.assertEqual(m.unpack(files["target.zip"],"html")[2],assets)
        self.assertEqual(m.unpack(files["target.zip"],"html")[1],model)

    def test_missing_extra_and_mismatched_asset(self):
        for assets in ({},dict(ASSETS,**{"media/extra.png":PNG}),{"media/photo.png":b"not an image"}):
            with self.assertRaises(m.body.ReviewError):
                m.pack(previous.JATS,"jats",assets)
        entries=raw_entries(m.pack(previous.JATS,"jats",ASSETS))
        for change in (lambda e:e.pop("media/photo.png"),
                       lambda e:e.update({"media/extra.png":PNG}),
                       lambda e:e.update({"media/photo.png":PNG+b"changed"})):
            changed=dict(entries);change(changed)
            with self.assertRaises(m.body.ReviewError):
                m.unpack(m.archive(changed),"jats")

    def test_manifest_document_and_binding_mutations(self):
        entries=raw_entries(m.pack(previous.JATS,"jats",ASSETS))
        for edit in (lambda x:x["assets"][0].update(figureIds=["unknown"]),
                     lambda x:x["assets"][0].update(byteLength=True),
                     lambda x:x["assets"][0].update(mediaType="image/jpeg"),
                     lambda x:x["document"].update(digest="sha256:"+"0"*64),
                     lambda x:x.update(format="html")):
            changed=dict(entries)
            context=json.loads(entries[m.MANIFEST]);edit(context)
            changed[m.MANIFEST]=m.dump(context)
            with self.assertRaises(m.body.ReviewError):
                m.unpack(m.archive(changed),"jats")
        changed=dict(entries)
        changed[m.document_path("jats")]=previous.JATS.replace(b"Adatok",b"Changed")
        with self.assertRaises(m.body.ReviewError):
            m.unpack(m.archive(changed),"jats")

    def test_archive_safety_and_casefold(self):
        entries=raw_entries(m.pack(previous.JATS,"jats",ASSETS))
        for extra in ("../escape.png","media/PHOTO.PNG","/absolute.png","media/photo.png"):
            out=io.BytesIO()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore",UserWarning)
                with zipfile.ZipFile(out,"w") as z:
                    for k,v in entries.items():
                        z.writestr(k,v)
                    z.writestr(extra,PNG)
            with self.assertRaises(m.body.ReviewError):
                m.unpack(out.getvalue(),"jats")
        out=io.BytesIO()
        with zipfile.ZipFile(out,"w") as z:
            for k,v in entries.items():
                info=zipfile.ZipInfo(k)
                if k=="media/photo.png":
                    info.create_system=3
                    info.external_attr=(stat.S_IFLNK|0o777)<<16
                z.writestr(info,v)
        with self.assertRaises(m.body.ReviewError):
            m.unpack(out.getvalue(),"jats")

    def test_bounds_no_assets_and_intermediate_binding(self):
        with self.assertRaises(m.body.ReviewError):
            m.pack(previous.JATS,"jats",{"media/photo.png":PNG+b"x"*m.MAX_ASSET_BYTES})
        model=copy.deepcopy(previous.MODEL)
        model["figures"]=[]
        model["blockOrder"].remove("figure1")
        data=m.pack(m.visual.encode(model,"html"),"html",{})
        report,files=m.run(data,"html","jats")
        self.assertEqual(report["assetCount"],0)
        self.assertEqual(m.unpack(files["target.zip"],"jats")[1],model)
        source=m.pack(previous.JATS,"jats",ASSETS)
        _,files=m.run(source,"jats","html")
        with self.assertRaises(m.body.ReviewError):
            m.restore(files["intermediate.json"],{"media/photo.png":PNG+b"x"})

if __name__=="__main__":
    unittest.main()
