import importlib.util
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("keywords", Path(__file__).resolve().parents[1]/"scripts/generate-page-keywords.py")
k = importlib.util.module_from_spec(spec)
spec.loader.exec_module(k)
ORIGIN = "https://openmanuscript.org"

def page(body, route="/hu/docs/test/", lang="hu", title="Szemantikai adatcsere", extra=""):
    return '<!doctype html><html lang="'+lang+'"><head><title>'+title+' | Open Manuscript Initiative</title><link rel="canonical" href="'+ORIGIN+route+'">'+extra+'</head><body>'+body+'</body></html>'

def enrich(source,route="/hu/docs/test/"):
    return k.enrich(source,ORIGIN+route)

class KeywordsTest(unittest.TestCase):
    def test_localized_title_and_content_not_navigation(self):
        source=page('<nav>navigation irrelevant bananas bananas</nav><main><h1>Szemantikai adatcsere</h1><p>Az adatcsere ellenőrzi a kéziratok szerkezetét és a hivatkozásokat.</p><pre>secretToken secretToken</pre></main><footer>bananas</footer>')
        result,fields=enrich(source)
        self.assertEqual(set(fields),{"keywords","description"})
        self.assertIn("szemantikai adatcsere",result)
        added=result.split('data-omi-generated')[0].split('<meta name="keywords" content="')[-1]
        self.assertNotIn("bananas",added)
        self.assertNotIn("secretToken",added)

    def test_manual_metadata_preserved(self):
        source=page('<main><p>Long enough to contain a useful technical description for this content.</p></main>',extra='<meta name="keywords" content="editorial choices"><meta name="description" content="Manual description">')
        self.assertEqual(enrich(source),(source,[]))

    def test_existing_description_not_replaced_and_idempotent(self):
        source=page('<main><h1>Dokumentummodell</h1><p>A dokumentummodell a tudományos kéziratok szerkezeti információit őrzi meg.</p></main>',extra='<meta name="description" content="Manual description">')
        first,fields=enrich(source)
        self.assertEqual(fields,["keywords"])
        second,_=enrich(first)
        self.assertEqual(first,second)
        self.assertEqual(first.count('name="keywords"'),1)

    def test_noindex_redirect_and_noncanonical_unchanged(self):
        for extra in ['<meta name="robots" content="noindex, follow">','<meta name="googlebot" content="none">','<meta http-equiv="refresh" content="0;url=/">']:
            source=page('<main><h1>Test</h1></main>',extra=extra)
            self.assertEqual(enrich(source),(source,[]))
        source=page('<main><h1>Test</h1></main>',route="/other/")
        self.assertEqual(enrich(source),(source,[]))

    def test_attribute_escaping_and_description(self):
        source=page('<main><h1>XML &amp; JATS</h1><p>Ez egy &quot;idézett&quot; mondat, amely a XML &amp; JATS dokumentumok kezeléséről szól.</p></main>')
        result,_=enrich(source)
        self.assertIn('&quot;idézett&quot;',result)
        self.assertIn('&amp; JATS',result)
        self.assertEqual(result.count('name="description"'),1)

    def test_stop_words_and_limit(self):
        source=page('<main><h1>Modell</h1><p>és hogy illetve számára '+ ' '.join("téma"+str(n) for n in range(50))+'</p></main>')
        words=k.keyword_list(k.Page(source))
        self.assertLessEqual(len(words),10)
        self.assertNotIn("illetve",words)
        self.assertNotIn("számára",words)

    def test_separate_locale_route_processing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for locale,title in [("hu","Magyar dokumentummodell"),("de","Deutsches Dokumentmodell")]:
                target=root/locale/"docs/test/index.html"
                target.parent.mkdir(parents=True)
                target.write_text(page("<main><h1>"+title+"</h1></main>",route="/"+locale+"/docs/test/",lang=locale,title=title),encoding="utf-8")
            counts=k.process(root/"hu",ORIGIN,"/hu/",["/hu/docs/test/","/de/docs/test/","/hu/404.html"])
            self.assertEqual(counts,{"rendered":1,"keywords":1})
            self.assertIn('name="keywords"',(root/"hu/docs/test/index.html").read_text())
            self.assertNotIn('name="keywords"',(root/"de/docs/test/index.html").read_text())

    def test_empty_route_inventory_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError,"No rendered routes"):
                k.process(Path(tmp),ORIGIN,"/hu/",[])

    def test_unsafe_route_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError,"Unsafe"):
                k.process(Path(tmp),ORIGIN,"/hu/",["/hu/%2e%2e/private/"])

    def test_no_main_does_not_use_footer_or_title_only(self):
        source=page('<footer>irrelevant footer</footer>')
        self.assertEqual(enrich(source),(source,[]))

if __name__=="__main__":
    unittest.main()
