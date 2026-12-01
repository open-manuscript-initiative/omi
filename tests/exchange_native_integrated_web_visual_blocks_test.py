import copy
import importlib.util
import json
import unittest
from pathlib import Path
import exchange_native_integrated_web_note_citations_test as previous

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("visual",ROOT/"scripts/run-exchange-integrated-web-visual-blocks.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def cell(text,header=False,rs=1,cs=1):
    return dict(text=text,header=header,rowSpan=rs,columnSpan=cs)

MODEL=copy.deepcopy(previous.MODEL)
MODEL.update(profile=m.MODEL,tables=[dict(id="table1",caption="Adatok",groups=[
    dict(section="thead",rows=[[cell("Év",True,cs=2)]]),
    dict(section="tbody",rows=[[cell("A",rs=2),cell("B")],[cell("C")]])])],
    figures=[dict(id="figure1",caption="Kép & forrás",alt="Leírás",asset="media/photo.png")],
    blockOrder=["p10000001","table1","figure1","p10000002"])

ROWS='<thead><tr><th colspan="2">Év</th></tr></thead><tbody><tr><td rowspan="2">A</td><td>B</td></tr><tr><td>C</td></tr></tbody>'
JATS=previous.JATS.replace(b'<p id="p10000002"',(
    '<table-wrap id="table1"><caption><p>Adatok</p></caption><table>'+ROWS+'</table></table-wrap>'
    '<fig id="figure1"><caption><p>Kép &amp; forrás</p></caption><alt-text>Leírás</alt-text>'
    '<graphic xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="media/photo.png"/></fig>'
    '<p id="p10000002"').encode())
HTML=previous.HTML.replace(b'<p id="p10000002"',(
    '<table id="table1"><caption>Adatok</caption>'+ROWS+'</table>'
    '<figure id="figure1"><img src="media/photo.png" alt="Leírás"/><figcaption>Kép &amp; forrás</figcaption></figure>'
    '<p id="p10000002"').encode())

class VisualBlocksTest(unittest.TestCase):
    def test_native_both_routes(self):
        for data,sf,tf in ((JATS,"jats","html"),(HTML,"html","jats")):
            with self.subTest(sf=sf):
                self.assertEqual(m.decode(data,sf),MODEL)
                self.assertEqual(m.observe(data,sf),MODEL)
                report,files=m.run(data,sf,tf)
                self.assertEqual(report["fixtureOutcome"],"pass")
                self.assertEqual(report["coverage"],"incomplete")
                self.assertEqual(json.loads(files["intermediate.json"]),MODEL)
                self.assertEqual(m.observe(files["target."+m.base.EXT[tf]],tf),MODEL)
                self.assertEqual(m.observe(files["returned."+m.base.EXT[sf]],sf),MODEL)
                self.assertEqual(report["artifacts"]["source"],m.ref.digest(data))
                self.assertEqual(len(report["forward"]["checks"]),11)

    def test_original_note_citation_projection(self):
        for data,fmt in ((JATS,"jats"),(HTML,"html")):
            projected,visual=m.project(data,fmt)
            self.assertEqual(m.prior.observe(projected,fmt),previous.MODEL)
            self.assertEqual(visual["blockOrder"],MODEL["blockOrder"])
            g=m.topology(visual["tables"][0])
            self.assertEqual((g["rowCount"],g["columnCount"]),(3,2))
            self.assertEqual(g["cells"][1]["rowSpan"],2)
            self.assertTrue(g["cells"][0]["header"])

    def test_order_and_captions_and_asset_reference(self):
        changed=copy.deepcopy(MODEL)
        changed["blockOrder"][1:3]=reversed(changed["blockOrder"][1:3])
        changed["figures"][0]["caption"]="Másik képaláírás"
        changed["figures"][0]["asset"]="media/another.jpg"
        for fmt in m.base.FORMATS:
            actual=m.observe(m.encode(changed,fmt),fmt)
            self.assertEqual(actual,changed)
            self.assertEqual(m.compare(MODEL,actual)["outcome"],"fail")
            self.assertEqual(m.primary(actual),previous.MODEL)

    def test_invalid_grid_and_cross_group_span(self):
        for edit in (lambda x:x["tables"][0]["groups"][0]["rows"][0][0].update(rowSpan=2),
                     lambda x:x["tables"][0]["groups"][1]["rows"][1].append(cell("extra")),
                     lambda x:x["tables"][0]["groups"][1]["rows"][0][0].update(rowSpan=True)):
            x=copy.deepcopy(MODEL);edit(x)
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"jats")

    def test_unsafe_targets_identity_and_order(self):
        for edit in (lambda x:x["figures"][0].update(asset="https://example.invalid/x.png"),
                     lambda x:x["figures"][0].update(asset="media/../secret.png"),
                     lambda x:x["figures"][0].update(id="f1"),
                     lambda x:x["blockOrder"].pop()):
            x=copy.deepcopy(MODEL);edit(x)
            with self.assertRaises(m.body.ReviewError):
                m.encode(x,"html")

    def test_reject_unsupported_native_content(self):
        for data,fmt in ((JATS.replace(b"<td>B</td>",b"<td><bold>B</bold></td>"),"jats"),
                         (HTML.replace(b"<td>B</td>",b"<td><table/></td>"),"html"),
                         (HTML.replace(b'<img src=',b'<img onerror="unexpected" src='),"html"),
                         (JATS.replace(b'rowspan="2"',b'rowspan="999"'),"jats"),
                         (HTML.replace(b'<figcaption>',b'<figcaption class="unknown">'),"html")):
            with self.subTest(fmt=fmt),self.assertRaises(m.body.ReviewError):
                m.decode(data,fmt)

if __name__=="__main__":
    unittest.main()
