import importlib.util
import io
import json
import pathlib
import re
import struct
import unittest
import zipfile

ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("archive_review",ROOT/"scripts/container-archive-review.py")
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
def enc(v): return json.dumps(v,ensure_ascii=False,separators=(",",":")).encode()
def fixture():
    a=b"synthetic media"
    d={"schema":"https://openmanuscript.org/schemas/omi-manuscript-0.3.schema.json","omi":{"format":"manuscript","version":"0.3.0"},"id":"m","assets":[{"id":"asset","mediaType":"image/png","size":len(a),"checksum":{"algorithm":"sha256","value":mod.sha(a)}}]}
    f={"META-INF/mimetype":mod.MIME,"manuscript/document.json":enc(d),"media/a.png":a,"extensions/opaque.bin":b"opaque"}
    m={"profile":mod.PROFILE,"containerVersion":"0.1.0","manuscriptFormatVersion":"0.3.0","manuscriptId":"m","entries":[]}
    for (p,b),(role,mt) in zip(f.items(),[("mimetype","text/plain"),("manuscript","application/json"),("asset","image/png"),("opaque","application/octet-stream")]):
        e={"path":p,"role":role,"mediaType":mt,"size":len(b),"sha256":mod.sha(b)}
        if role=="asset":e["assetId"]="asset"
        m["entries"].append(e)
    return f,m
def pack(f,m,extra=(),compression=zipfile.ZIP_STORED,mode=0o100600):
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w") as z:
        for p,v in [*f.items(),(mod.MANIFEST,enc(m) if isinstance(m,dict) else m),*extra]:
            i=zipfile.ZipInfo(p);i.external_attr=mode<<16;i.compress_type=compression
            z.writestr(i,v)
    return b.getvalue()
def archive(change=lambda f,m:None,**kw):
    f,m=fixture();change(f,m);return pack(f,m,**kw)
def edit_doc(f,m,fn):
    d=json.loads(f["manuscript/document.json"]);fn(d)
    b=enc(d);f["manuscript/document.json"]=b
    next(e for e in m["entries"] if e["role"]=="manuscript").update(size=len(b),sha256=mod.sha(b))
class ArchiveReview(unittest.TestCase):
    def check(self,b,code,outcome="invalid"):
        r=mod.review(b);self.assertEqual(r["code"],code,r);self.assertEqual(r["outcome"],outcome,r);return r
    def test_valid(self):
        b=archive();r=self.check(b,"ARCHIVE_BYTE_REVIEW_PASSED","valid-within-scope");self.assertEqual(r["memberCount"],5);self.assertEqual(r,mod.review(b))
    def test_legacy(self):
        def change(f,m):
            m["manuscriptFormatVersion"]="0.2.0"
            def edit(d):
                d["omi"]["version"]="0.2.0";d["schema"]=d["schema"].replace("0.3.schema","0.2.schema")
            edit_doc(f,m,edit)
        self.check(archive(change),"ARCHIVE_BYTE_REVIEW_PASSED","valid-within-scope")
    def test_unknown_profile(self): self.check(archive(lambda f,m:m.update(profile="unknown")),"PROFILE_UNSUPPORTED","quarantine")
    def test_unlisted(self): self.check(archive(extra=[("extensions/other",b"x")]),"MANIFEST_COVERAGE_MISMATCH")
    def test_missing(self): self.check(archive(lambda f,m:f.pop("extensions/opaque.bin")),"MANIFEST_PATH_MISMATCH")
    def test_digest(self): self.check(archive(lambda f,m:f.update({"media/a.png":b"modified"})),"PAYLOAD_INTEGRITY_MISMATCH")
    def test_duplicate_manifest(self): self.check(archive(lambda f,m:m["entries"].append(m["entries"][0])),"MANIFEST_PATH_MISMATCH")
    def test_paths(self):
        for p in ["../escape","/absolute","C:/file","media/CON.txt","media/a/../b","media/a\\b","media/x.","media//x"]:
            with self.subTest(p=p): self.check(archive(extra=[(p,b"x")]),"PATH_UNSAFE")
    def test_case(self): self.check(archive(extra=[("MEDIA/A.PNG",b"x")]),"PATH_COLLISION")
    def test_prefix(self): self.check(archive(extra=[("media/a.png/child",b"x")]),"PATH_FILE_DIRECTORY_CONFLICT")
    def test_unicode(self): self.check(archive(extra=[("media/árvíz",b"x")]),"PATH_UNSUPPORTED")
    def test_types(self):
        for mode in [0o120777,0o100700,0o040600]: self.check(archive(mode=mode),"ZIP_MEMBER_TYPE_UNSAFE")
    def test_compression(self): self.check(archive(compression=zipfile.ZIP_DEFLATED),"ZIP_ENTRY_UNSUPPORTED")
    def test_local_header(self):
        b=bytearray(archive());b[14]^=1;self.check(bytes(b),"ZIP_LOCAL_CENTRAL_MISMATCH")
    def test_crc(self):
        b=bytearray(archive());n=struct.unpack_from("<H",b,26)[0];b[30+n]^=1;self.check(bytes(b),"ZIP_CRC_MISMATCH")
    def test_extra_bytes(self): self.check(archive()+b"x","ZIP_DIRECTORY_UNSUPPORTED")
    def test_byte_limit(self): self.check(b"x"*(mod.MAX_BYTES+1),"RESOURCE_LIMIT","indeterminate")
    def test_member_limit(self): self.check(archive(extra=[("extensions/large",b"x"*(mod.MAX_MEMBER+1))]),"RESOURCE_LIMIT","indeterminate")
    def test_duplicate_json(self):
        f,m=fixture();b=enc(m).replace(b'"profile":',b'"profile":"x","profile":',1);self.check(pack(f,b),"JSON_DUPLICATE_MEMBER")
    def test_document(self): self.check(archive(lambda f,m:edit_doc(f,m,lambda d:d.update(id="other"))),"DOCUMENT_BINDING_MISMATCH")
    def test_asset(self):
        self.check(archive(lambda f,m:edit_doc(f,m,lambda d:d.update(assets=[]))),"ASSET_BINDING_MISMATCH")
        self.check(archive(lambda f,m:edit_doc(f,m,lambda d:d["assets"][0].update(mediaType="text/plain"))),"ASSET_BINDING_MISMATCH")
    def test_external(self): self.check(archive(lambda f,m:edit_doc(f,m,lambda d:d["assets"][0].update(uri="https://example.invalid/a"))),"ASSET_BINDING_INVALID")
    def test_checksum(self): self.check(archive(lambda f,m:edit_doc(f,m,lambda d:d["assets"][0]["checksum"].update(value="0"*64))),"ASSET_BINDING_MISMATCH")
    def test_private(self): self.assertNotIn("PRIVATE",json.dumps(mod.review(archive(extra=[("extensions/PRIVATE",b"PRIVATE-secret")]))))
    def test_requirements(self):
        t=(ROOT/"docs/specifications/container-architecture.md").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"\*\*REQ-CTR-(\d{3}):\*\*",t),[f"{i:03d}" for i in range(1,21)])
        self.assertIn("| Version | "+chr(96)+"0.2.0"+chr(96)+" |",t)
