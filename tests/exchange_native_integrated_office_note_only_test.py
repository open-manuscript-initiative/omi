import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_office_note_citations_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("note_only",ROOT/"scripts/run-exchange-integrated-office-note-only.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def model(all_notes=False):
    x=copy.deepcopy(previous.MODEL)
    x["profile"]=m.MODEL
    extra=copy.deepcopy(x["bibliography"][0])
    extra["id"]="NoteOnly"
    extra["fields"]["title"]="Only in a footnote"
    x["bibliography"].append(extra)
    x["noteCitations"][0]["targets"].append("NoteOnly")
    if all_notes:
        x["citations"]=[]
        x["callOrder"]=[dict(kind="note",index=i) for i in range(1,len(x["notes"])+1)]
        lookup={r["id"]:r for r in x["bibliography"]}
        x["bibliography"]=[lookup[t] for t in m.first(x["noteCitations"])]
    return x

class NoteOnlyOfficeTest(unittest.TestCase):
    def test_mixed_and_note_only_both_routes(self):
        for all_notes in (False,True):
            x=model(all_notes)
            for sf,tf in (("docx","odt"),("odt","docx")):
                with self.subTest(all_notes=all_notes,sf=sf):
                    source=m.encode(x,sf)
                    self.assertEqual(m.decode(source,sf),x)
                    self.assertEqual(m.observe(source,sf),x)
                    report,files=m.run(source,sf,tf)
                    self.assertEqual(report["fixtureOutcome"],"pass")
                    self.assertEqual(report["coverage"],"incomplete")
                    self.assertEqual(json.loads(files["intermediate.json"]),x)
                    self.assertEqual(m.observe(files["target."+tf],tf),x)
                    self.assertEqual(m.observe(files["returned."+sf],sf),x)
                    self.assertEqual(report["bodyCitationCount"],len(x["citations"]))
                    self.assertEqual(report["noteOnlyRecordIds"],[r["id"] for r in x["bibliography"] if r["id"] not in m.first(x["citations"])])

    def test_no_synthetic_native_occurrences(self):
        for fmt in m.base.FORMATS:
            x=model(True)
            data=m.encode(x,fmt)
            parts=m.old.read(data,fmt)
            _,_,_,_,calls=m.scan_body(parts,fmt)
            self.assertEqual(calls,[])
            self.assertEqual(m.record_ids(parts,fmt),[r["id"] for r in x["bibliography"]])
            for raw in parts.values():
                self.assertNotIn(m.LABEL.encode(),raw)
            if fmt=="odt":
                self.assertEqual(m.groups(parts,fmt),[])
                self.assertIn("NoteOnly",m.note_marks(parts))
            else:
                root=m.base.parse(parts[m.bib.base.SOURCE])
                self.assertIn("NoteOnly",[n.findtext(m.bib.base.B+"Tag") for n in root])

    def test_internal_projection_is_explicit_and_exact(self):
        for fmt in m.base.FORMATS:
            x=model()
            data=m.encode(x,fmt)
            _,projected,note_calls,calls,order=m.project(data,fmt)
            augmented=m.base.decode(projected,fmt)
            self.assertEqual(augmented["citations"][-1]["label"],m.LABEL)
            self.assertEqual(augmented["citations"][-1]["targets"],["NoteOnly"])
            self.assertEqual(m.restore(augmented,note_calls,calls,order),x)

    def test_invalid_scope_order_and_uncited(self):
        for edit in (
            lambda x:x["bibliography"].reverse(),
            lambda x:x["noteCitations"][0]["targets"].remove("NoteOnly"),
            lambda x:x["noteCitations"][0]["targets"].append("Missing"),
            lambda x:x["callOrder"].pop()):
            x=model();edit(x)
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"docx")

    def test_conflicting_note_native_records(self):
        x=model()
        x["noteCitations"][1]["targets"]=["NoteOnly"]
        data=m.encode(x,"odt")
        parts=m.old.read(data,"odt")
        root=m.base.parse(parts["content.xml"])
        nodes=[n for note in root.iter(m.T+"note-body") for n in note.iter(m.T+"bibliography-mark") if n.get(m.T+"identifier")=="NoteOnly"]
        self.assertEqual(len(nodes),2)
        nodes[1].set(m.T+"title","Conflicting title")
        parts["content.xml"]=m.bib.base.xml(root)
        with self.assertRaisesRegex(m.body.ReviewError,"CONFLICTING_NOTE_BIBLIOGRAPHY_RECORD"):
            m.decode(m.base.office.archive(parts.items()),"odt")

    def test_word_missing_record_and_odt_empty_context_tampering(self):
        parts=m.old.read(m.encode(model(),"docx"),"docx")
        root=m.base.parse(parts[m.bib.base.SOURCE])
        root.remove(root[-1])
        parts[m.bib.base.SOURCE]=m.bib.base.xml(root)
        with self.assertRaises(m.body.ReviewError):
            m.decode(m.base.office.archive(parts.items()),"docx")
        parts=m.old.read(m.encode(model(True),"odt"),"odt")
        root=m.base.parse(parts[m.bib.SIDE])
        root.set("extra","unknown")
        parts[m.bib.SIDE]=m.bib.base.xml(root)
        with self.assertRaises(m.body.ReviewError):
            m.decode(m.base.office.archive(parts.items()),"odt")

if __name__=="__main__":
    unittest.main()
