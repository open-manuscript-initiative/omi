import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"scripts/run-exchange-bibliography-identifiers.py"
spec=importlib.util.spec_from_file_location("identifiers",SCRIPT)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

RECORDS=[
 dict(id="r1",type="journal",contributors=[dict(role="author",kind="person",family="Nagy",given="Éva"),
      dict(role="author",kind="organization",literal="Archive")],
      fields=dict(title="Forrás",journal="Historica",year="2025",doi="10.1234/Example",issn="0317-8471")),
 dict(id="r2",type="book",contributors=[dict(role="author",kind="person",family="Smith",given="John")],
      fields=dict(title="Book",publisher="Example",year="2024",isbn="0-306-40615-2"))]
RAW=m.bib.dump(RECORDS)

def ident(rid,scope,scheme,value,**extra):
    return dict(recordId=rid,scope=scope,scheme=scheme,value=value,**extra)
def context(raw=RAW):
    return dict(profile=m.INPUT,recordsDigest=m.ref.digest(raw),identifiers=[
        ident("r1","publication","doi","https://doi.org/10.1234/EXAMPLE"),
        ident("r1","container","issn","03178471"),
        ident("r1","person","orcid","https://orcid.org/0000-0002-1694-233X",contributorOrdinal=1),
        ident("r1","organization","ror","https://ror.org/02mhbdp94",contributorOrdinal=2),
        ident("r1","affiliation","ror","02mhbdp94",contributorOrdinal=1,affiliationName="Archive"),
        ident("r2","edition","isbn","9780306406157"),
        ident("r2","publication","ark","ark:/12345/abc/part.v1"),
        ident("r2","person","isni","0000 0001 2103 2683",contributorOrdinal=1)],
        relations=[dict(recordId="r1",relation="IsPartOf",target=dict(scope="container",scheme="issn",value="0317-8471")),
                   dict(recordId="r1",relation="Cites",target=dict(scope="publication",scheme="ark",value="ark:12345/abc/part.v1"))])
def run(ctx=None,raw=RAW):
    return m.check(raw,m.bib.dump(context(raw) if ctx is None else ctx))

class IdentifierEvidenceTest(unittest.TestCase):
    def test_scoped_bindings_and_preserved_source(self):
        ctx=context()
        report,files=run(ctx)
        evidence=json.loads(files["identifiers.json"])
        self.assertEqual(report["identifierCount"],8)
        self.assertEqual(report["relationCount"],2)
        self.assertEqual([x["canonicalValue"] for x in evidence["identifiers"]],
            ["10.1234/example","0317-8471","0000-0002-1694-233X","02mhbdp94","02mhbdp94",
             "9780306406157","ark:12345/abc/part.v1","0000000121032683"])
        self.assertEqual(files["records.json"],RAW)
        self.assertEqual(files["identifier-context.json"],m.bib.dump(ctx))
        self.assertTrue(all(x["resolution"]=="not-checked" for x in evidence["identifiers"]))
        self.assertEqual(report["artifacts"],{k:m.ref.digest(v) for k,v in files.items()})
        self.assertEqual(report["outcome"],"indeterminate")

    def test_checksums_and_syntax(self):
        self.assertEqual(m.normalize("isbn","0-306-40615-2")["canonicalValue"],"9780306406157")
        self.assertEqual(m.normalize("issn","2434-561X")["canonicalValue"],"2434-561X")
        for scheme,value in [("isbn","9780306406158"),("isbn","0306406153"),
                ("issn","0317-8472"),("orcid","0000-0002-1694-2330"),("isni","0000 0001 2103 2684"),
                ("ror","02mhbdp95"),("ror","0lmhbdp94"),("doi","https://evil.example/10.1234/x"),
                ("doi","10.1234/a?b"),("doi","10.1234/a%20b"),("ark","ark:12345/a?"),("ark","ark:1234/x")]:
            with self.subTest(scheme=scheme,value=value),self.assertRaises(m.body.ReviewError):
                m.normalize(scheme,value)

    def test_scope_and_explicit_scalar_binding(self):
        for index,changes in [(2,{"contributorOrdinal":2}),(3,{"scope":"person"}),(4,{"contributorOrdinal":True}),
                              (0,{"scope":"person","contributorOrdinal":1}),(5,{"scope":"container"})]:
            ctx=context();ctx["identifiers"][index].update(changes)
            with self.assertRaises(m.body.ReviewError):
                run(ctx)
        ctx=context();ctx["identifiers"].pop(0)
        with self.assertRaisesRegex(m.body.ReviewError,"LEGACY_IDENTIFIER_BINDING_MISSING"):
            run(ctx)
        ctx=context();ctx["recordsDigest"]="sha256:wrong"
        with self.assertRaisesRegex(m.body.ReviewError,"IDENTIFIER_CONTEXT_BINDING_MISMATCH"):
            run(ctx)

    def test_normalized_duplicate_and_no_automatic_merge(self):
        ctx=context();ctx["identifiers"].append(ident("r2","edition","isbn","0-306-40615-2"))
        with self.assertRaisesRegex(m.body.ReviewError,"DUPLICATE_SCOPED_IDENTIFIER"):
            run(ctx)
        ctx=context();ctx["identifiers"].append(ident("r2","publication","doi","10.1234/example"))
        report,files=run(ctx)
        self.assertEqual(json.loads(files["identifiers.json"])["sharedPublicationIdentifiers"],
                         [dict(scheme="doi",canonicalValue="10.1234/example",recordIds=["r1","r2"])])
        self.assertEqual(json.loads(files["records.json"]),RECORDS)
        self.assertIn("SHARED_PUBLICATION_IDENTIFIER_REVIEW_REQUIRED",report["diagnostics"])

    def test_relations_and_invalid_context(self):
        ctx=context();ctx["relations"].append(copy.deepcopy(ctx["relations"][0]))
        with self.assertRaisesRegex(m.body.ReviewError,"DUPLICATE_RELATED_IDENTIFIER"):
            run(ctx)
        ctx=context();ctx["relations"][1]["target"]=dict(scope="publication",scheme="doi",value="10.1234/example")
        with self.assertRaisesRegex(m.body.ReviewError,"SELF_RELATED_IDENTIFIER"):
            run(ctx)
        ctx=context();ctx["relations"][1]["relation"]="Invented"
        with self.assertRaises(m.body.ReviewError):
            run(ctx)
        raw=m.bib.dump(context()).replace(b'"profile":',b'"profile":"duplicate","profile":')
        with self.assertRaises(m.body.ReviewError):
            m.check(RAW,raw)

    def test_cli_exclusive_and_input_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"records.json";ctx=Path(tmp)/"context.json";out=Path(tmp)/"out"
            src.write_bytes(RAW);ctx.write_bytes(m.bib.dump(context()))
            args=[sys.executable,str(SCRIPT),str(src),str(ctx),str(out)]
            p=subprocess.run(args,capture_output=True,check=False)
            self.assertEqual(p.returncode,0,p.stdout)
            self.assertEqual(src.read_bytes(),RAW)
            self.assertEqual(ctx.read_bytes(),m.bib.dump(context()))
            self.assertNotEqual(subprocess.run(args,capture_output=True,check=False).returncode,0)

if __name__=="__main__":
    unittest.main()
