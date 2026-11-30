import importlib.util
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
import exchange_native_publication_paragraph_note_roundtrip_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("mixed_pub",ROOT/"scripts/run-exchange-publication-mixed-note-roundtrip.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

f=previous.f
# Independently combine the earlier hand-authored native examples, not the
# new converter outputs. Both stories contain two calls at identical offsets,
# but in opposite class order.
def anchor(ident,label):
    return '<a epub:type="noteref" href="#'+ident+'">'+str(label)+'</a>'
def endcall(ident):
    return '<Endnote Self="'+ident+'" EndnoteTextRange="r-'+ident+'"/>'
def mixed_entries(fmt):
    foot=dict(previous.FIXTURES["footnote",fmt])
    result=[]
    for path,value in previous.FIXTURES["endnote",fmt]:
        if fmt=="epub" and path=="EPUB/text.xhtml":
            asides="".join(re.findall(r"<aside\b.*?</aside>",foot[path]))
            value=value.replace("<section ",asides+"<section ",1)
            value=value.replace(anchor("u000001-e1",1),anchor("u000001-f1",1)+anchor("u000001-e1",2))
            value=value.replace(anchor("u000002-e1",2),anchor("u000002-e1",3)+anchor("u000002-f1",4))
        elif fmt=="idml" and path in ("Stories/Story_u000001.xml","Stories/Story_u000002.xml"):
            n=re.search(r"<Footnote>.*?</Footnote>",foot[path]).group()
            ident="u000001-e1" if "u000001" in path else "u000002-e1"
            event=endcall(ident)
            value=value.replace(event,n+event if "u000001" in path else event+n)
        result.append((path,value))
    return result
FIXTURES={fmt:mixed_entries(fmt) for fmt in ("epub","idml")}

def expected():
    foot=previous.expected("footnote")
    end=previous.expected("endnote")
    return dict(records=foot["records"],notes=[foot["notes"][0],end["notes"][0],end["notes"][1],foot["notes"][1]])

class MixedPublicationNoteTest(unittest.TestCase):
    def test_both_real_routes(self):
        for sf,tf in (("epub","idml"),("idml","epub")):
            with self.subTest(sf=sf):
                source=f.archive(FIXTURES[sf])
                report,files=m.run(source,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["outcome"],"indeterminate")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(report["noteCounts"],{"footnote":2,"endnote":2})
                for key in ("forward","backward","roundTrip"):
                    self.assertEqual(report[key]["fixtureOutcome"],"pass")
                    self.assertEqual([x["outcome"] for x in report[key]["checks"]],["pass"]*8+["indeterminate"]*4)
                for data,fmt in ((source,sf),(files["target."+tf],tf),(files["returned."+sf],sf)):
                    self.assertEqual(m.observe(data,fmt),expected())
                self.assertEqual(report["artifacts"],dict(source=m.pub.ref.digest(source),intermediate=m.pub.ref.digest(files["intermediate.json"]),target=m.pub.ref.digest(files["target."+tf]),returned=m.pub.ref.digest(files["returned."+sf])))
                self.assertEqual((report,files),m.run(source,sf,tf))

    def test_same_offset_interleaving_is_not_collapsed(self):
        model=expected()
        model["notes"][0],model["notes"][1]=model["notes"][1],model["notes"][0]
        changed=f.archive(m.members(model,"idml"))
        observed=m.observe(changed,"idml")
        self.assertEqual(observed,model)
        checks={c["id"]:c["outcome"] for c in m.compare(expected(),observed)["checks"]}
        self.assertEqual(checks["mixed-note-call-order"],"fail")
        self.assertEqual(checks["text"],"pass")

    def test_cross_class_references_orphans_and_duplicate_calls(self):
        for old,new in ((anchor("u000001-f1",1),anchor("u000001-e1",1)),
                        (anchor("u000001-f1",1),""),
                        (anchor("u000001-e1",2),anchor("absent",2))):
            with self.subTest(new=new),self.assertRaises(m.body.ReviewError):
                m.run(f.change(FIXTURES["epub"],"EPUB/text.xhtml",old,new),"epub","idml")
        with self.assertRaises(m.body.ReviewError):
            m.run(f.change(FIXTURES["idml"],"Stories/Story_u000001.xml",'EndnoteTextRange="r-u000001-e1"','EndnoteTextRange="r-u000001-f1"'),"idml","epub")

    def test_invalid_global_order_and_class_requirement(self):
        model=expected()
        model["notes"].reverse()
        with self.assertRaisesRegex(m.body.ReviewError,"NOTE_ORDER_INVALID"):
            m.members(model,"epub")
        with self.assertRaisesRegex(m.body.ReviewError,"BOTH_NOTE_CLASSES_REQUIRED"):
            m.members(previous.expected("footnote"),"epub")

    def test_shared_resource_limit(self):
        model=expected()
        # Each class fits its own bounds; the combined profile does not.
        model["notes"]=[]
        for i in range(65):
            n=json.loads(json.dumps(previous.expected("footnote")["notes"][0]))
            n["id"]="u000001-f"+str(i+1)
            model["notes"].append(n)
        for i in range(64):
            n=json.loads(json.dumps(previous.expected("endnote")["notes"][0]))
            n["id"]="u000001-e"+str(i+1)
            model["notes"].append(n)
        with self.assertRaisesRegex(m.body.ReviewError,"NOTE_LIMIT"):
            m.members(model,"epub")

    def test_style_mutation_and_single_class_profiles_remain_strict(self):
        changed=f.change(FIXTURES["epub"],"EPUB/text.xhtml","margin-top:2.05pt","margin-top:2.1pt")
        checks={c["id"]:c["outcome"] for c in m.compare(expected(),m.observe(changed,"epub"))["checks"]}
        self.assertEqual(checks["note-paragraph-declarations"],"fail")
        self.assertEqual(checks["mixed-note-call-order"],"pass")
        for kind in m.KINDS:
            with self.assertRaises(m.para.body.ReviewError):
                m.para.run(f.archive(FIXTURES["epub"]),"epub","idml",kind)

    def test_cli_writes_bound_files_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"source.epub";source.write_bytes(f.archive(FIXTURES["epub"]))
            out=root/"output"
            cmd=["python3","-B",str(ROOT/"scripts/run-exchange-publication-mixed-note-roundtrip.py"),"epub","idml",str(source),str(out)]
            p=subprocess.run(cmd,capture_output=True,check=True)
            result=json.loads(p.stdout)
            self.assertEqual(result,json.loads((out/"report.json").read_text()))
            self.assertEqual(result["artifacts"]["target"],m.pub.ref.digest((out/"target.idml").read_bytes()))
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,1)
            self.assertEqual(source.read_bytes(),f.archive(FIXTURES["epub"]))

if __name__=="__main__":
    unittest.main()
