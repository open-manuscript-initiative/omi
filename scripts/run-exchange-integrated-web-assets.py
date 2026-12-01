"""Bounded, offline JATS/HTML reference bundles with exact raster asset bytes."""
import importlib.util
import io
import json
import sys
import zipfile
from pathlib import Path

spec=importlib.util.spec_from_file_location("visual",Path(__file__).with_name("run-exchange-integrated-web-visual-blocks.py"))
visual=importlib.util.module_from_spec(spec)
spec.loader.exec_module(visual)
base,body,ref=visual.base,visual.body,visual.ref
reader=visual.grid.native.body
PROFILE="urn:omi:profile:reference-integrated-web-asset-roundtrip:0.1.0"
BUNDLE="urn:omi:profile:reference-web-asset-bundle:0.1.0"
MODEL="urn:omi:profile:reference-integrated-web-asset-document:0.1.0"
MANIFEST="manifest.json"
MAX_ASSETS=64
MAX_ASSET_BYTES=2*1024*1024
MAX_BUNDLE_BYTES=reader.MAX_BYTES
ERRORS=visual.ERRORS+(reader.ReviewError,)

def fail(code):
    raise body.ReviewError(code)

def dump(value):
    return visual.prior.integrated.dump(value)

def load(raw):
    return visual.prior.integrated.read(raw)

def document_path(fmt):
    if fmt not in base.FORMATS:
        fail("UNSUPPORTED_FORMAT")
    return "document."+base.EXT[fmt]

def figure_inventory(model,codec):
    return codec.asset_figures(model) if hasattr(codec,"asset_figures") else model["figures"]

def asset_paths(model,*,codec=visual):
    paths=sorted({f["asset"] for f in figure_inventory(model,codec)})
    if len(paths)>MAX_ASSETS or len({p.casefold() for p in paths})!=len(paths):
        fail("INVALID_ASSET_INVENTORY")
    return paths

def media_type(path,raw):
    # Signature classification, not raster decoding, safety certification
    # or complete validation of the encoded image format.
    suffix=path.rsplit(".",1)[-1]
    if suffix=="png" and raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if suffix in ("jpg","jpeg") and raw.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if suffix=="webp" and len(raw)>=12 and raw[:4]==b"RIFF" and raw[8:12]==b"WEBP":
        return "image/webp"
    fail("ASSET_SIGNATURE_MISMATCH")

def inventory(model,assets,*,codec=visual):
    paths=asset_paths(model,codec=codec)
    if not isinstance(assets,dict) or set(paths)!=set(assets):
        fail("MISSING_OR_UNREFERENCED_ASSET")
    rows=[]
    total=0
    for p in paths:
        raw=assets[p]
        if not isinstance(raw,bytes) or not 1<=len(raw)<=MAX_ASSET_BYTES:
            fail("ASSET_RESOURCE_LIMIT")
        total+=len(raw)
        if total>MAX_BUNDLE_BYTES:
            fail("ASSET_RESOURCE_LIMIT")
        rows.append(dict(path=p,mediaType=media_type(p,raw),byteLength=len(raw),digest=ref.digest(raw),
                         figureIds=[f["id"] for f in figure_inventory(model,codec) if f["asset"]==p]))
    if hasattr(codec,"verify_asset_metadata"):
        codec.verify_asset_metadata(model,assets)
    return rows

def manifest(document,fmt,model,assets,*,codec=visual):
    return dict(profile=BUNDLE,format=fmt,
                document=dict(path=document_path(fmt),byteLength=len(document),digest=ref.digest(document)),
                assets=inventory(model,assets,codec=codec))

def archive(entries):
    if len(entries)>reader.MAX_ENTRIES or sum(len(v) for v in entries.values())>MAX_BUNDLE_BYTES:
        fail("BUNDLE_RESOURCE_LIMIT")
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_STORED) as z:
        for name,raw in entries.items():
            info=zipfile.ZipInfo(name,(2020,1,1,0,0,0))
            z.writestr(info,raw)
    raw=out.getvalue()
    if len(raw)>MAX_BUNDLE_BYTES:
        fail("BUNDLE_RESOURCE_LIMIT")
    return raw

def pack(document,fmt,assets,*,codec=visual):
    model=codec.decode(document,fmt)
    context=manifest(document,fmt,model,assets,codec=codec)
    entries={MANIFEST:dump(context),document_path(fmt):document}
    entries.update((p,assets[p]) for p in asset_paths(model,codec=codec))
    return archive(entries)

def unpack(raw,fmt,*,codec=visual):
    path=document_path(fmt)
    if not isinstance(raw,bytes) or len(raw)>MAX_BUNDLE_BYTES:
        fail("BUNDLE_RESOURCE_LIMIT")
    try:
        # The existing ZIP reader validates every member's path, size,
        # case-folded uniqueness, encryption, symlinks and compression.
        fixed=reader.package(raw,[MANIFEST,path])
        declared=load(fixed[MANIFEST])
        if (not isinstance(declared,dict) or set(declared)!={"profile","format","document","assets"} or
            declared["profile"]!=BUNDLE or declared["format"]!=fmt):
            fail("INVALID_BUNDLE_MANIFEST")
        document=fixed[path]
        if dump(declared["document"])!=dump(dict(path=path,byteLength=len(document),digest=ref.digest(document))):
            fail("DOCUMENT_DIGEST_OR_LENGTH_MISMATCH")
        model=codec.decode(document,fmt)
        paths=asset_paths(model,codec=codec)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            if set(z.namelist())!={MANIFEST,path,*paths}:
                fail("MISSING_OR_UNREFERENCED_ASSET")
        assets=reader.package(raw,paths)
        expected=manifest(document,fmt,model,assets,codec=codec)
        # Compare canonical JSON, including integer types and ordered bindings.
        # Reject any stale, extra or noncanonical manifest declaration.
        if dump(expected)!=fixed[MANIFEST]:
            fail("ASSET_MANIFEST_MISMATCH")
        return document,model,assets,expected
    except ERRORS as exc:
        fail(str(exc))
    except (zipfile.BadZipFile,RuntimeError,NotImplementedError,OSError,EOFError):
        fail("INVALID_ARCHIVE")

def intermediate(model,assets,*,codec=visual):
    return dict(profile=MODEL,document=model,assets=inventory(model,assets,codec=codec))

def restore(raw,assets,*,codec=visual):
    m=load(raw)
    if not isinstance(m,dict) or set(m)!={"profile","document","assets"} or m["profile"]!=MODEL:
        fail("INVALID_ASSET_MODEL")
    model=codec.validate(m["document"])
    if dump(intermediate(model,assets,codec=codec))!=raw:
        fail("INTERMEDIATE_ASSET_MISMATCH")
    return model

def observe(raw,fmt,*,codec=visual):
    document,model,assets,context=unpack(raw,fmt,codec=codec)
    if codec.observe(document,fmt)!=model:
        fail("DOCUMENT_OBSERVATION_MISMATCH")
    return model,assets,context

def compare(a,b,*,codec=visual):
    am,ab,_=a
    bm,bb,_=b
    checks=codec.compare(am,bm)["checks"]
    for key,equal in (
        ("asset-inventory",inventory(am,ab,codec=codec)==inventory(bm,bb,codec=codec)),
        ("asset-bytes",ab==bb)):
        checks.append(dict(id=key,outcome="pass" if equal else "fail"))
    return dict(outcome="pass" if all(c["outcome"]=="pass" for c in checks) else "fail",checks=checks)

def run(source,sf,tf,*,codec=visual):
    if sf not in base.FORMATS or tf not in base.FORMATS or sf==tf:
        fail("UNSUPPORTED_ROUTE")
    _,model,assets,_=unpack(source,sf,codec=codec)
    raw=dump(intermediate(model,assets,codec=codec))
    target=pack(codec.encode(restore(raw,assets,codec=codec),tf),tf,assets,codec=codec)
    # The return leg reads the converted bundle afresh. It must not
    # recover missing assets from the original source or a shared cache.
    _,target_model,target_assets,_=unpack(target,tf,codec=codec)
    returned=pack(codec.encode(target_model,sf),sf,target_assets,codec=codec)
    a,b,c=observe(source,sf,codec=codec),observe(target,tf,codec=codec),observe(returned,sf,codec=codec)
    forward,backward,roundtrip=compare(a,b,codec=codec),compare(b,c,codec=codec),compare(a,c,codec=codec)
    files={"intermediate.json":raw,"target.zip":target,"returned.zip":returned}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(x["outcome"]=="pass" for x in (forward,backward,roundtrip)) else "fail",
                sourceFormat=sf,targetFormat=tf,assetCount=len(assets),assetBytes=sum(map(len,assets.values())),
                forward=forward,backward=backward,roundTrip=roundtrip,
                assetInventory=inventory(model,assets,codec=codec),
                artifacts=dict(source=ref.digest(source),intermediate=ref.digest(raw),
                               target=ref.digest(target),returned=ref.digest(returned)),
                diagnostics=["RESTRICTED_REFERENCE_ZIP_NOT_NATIVE_STANDARD_PACKAGE",
                             "ASSET_BYTES_EXACT_SIGNATURE_CHECK_ONLY","NO_IMAGE_DECODING_OR_RENDERING",
                             "NO_NETWORK_FETCH_OR_FILESYSTEM_EXTRACTION","DIGESTS_NOT_AUTHENTICATION",
                             "PLAIN_CELL_AND_CAPTION_TEXT_ONLY","NO_NATIVE_STANDARD_VALIDATION",
                             "NOT_CANONICAL_OMI","STUDIO_ADAPTER_NOT_TESTED"])
    return report,files

def main():
    if len(sys.argv)!=5:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        _,sf,tf,src,dest=sys.argv
        with Path(src).open("rb") as f:
            raw=f.read(MAX_BUNDLE_BYTES+1)
        report,files=run(raw,sf,tf)
        out=Path(dest)
        out.mkdir()
        for name,value in files.items():
            with (out/name).open("xb") as f:
                f.write(value)
        with (out/"report.json").open("xb") as f:
            f.write(dump(report))
        print(json.dumps(report,ensure_ascii=True))
        return 0 if report["fixtureOutcome"]=="pass" else 1
    except ERRORS as exc:
        print(json.dumps({"code":str(exc)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
