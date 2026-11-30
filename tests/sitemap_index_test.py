import importlib.util
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

spec = importlib.util.spec_from_file_location("sitemap", Path(__file__).resolve().parents[1]/"scripts/build-sitemap-index.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
ORIGIN = "https://openmanuscript.org"
LOCALES = ["en", "hu", "de"]


class SitemapTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root/"robots.txt").write_text("User-agent: *\nSitemap: "+ORIGIN+"/sitemap.xml\n")
        for locale in LOCALES:
            prefix = "/" if locale == "en" else "/"+locale+"/"
            self.page(prefix)
            self.candidate(locale, [(prefix,"2026-01-01")])

    def page(self, route, head=None):
        file = s.page_file(self.root, route)
        file.parent.mkdir(parents=True, exist_ok=True)
        head = head if head is not None else '<link rel="canonical" href="'+ORIGIN+route+'">'
        file.write_text("<html><head>"+head+"</head><body>Test</body></html>",encoding="utf-8")

    def candidate(self, locale, rows):
        path = self.root/s.locale_path(locale,"en")/s.CANDIDATE
        path.parent.mkdir(parents=True,exist_ok=True)
        tree = ET.Element(s.TAG+"urlset")
        for route, date in rows:
            item = ET.SubElement(tree,s.TAG+"url")
            ET.SubElement(item,s.TAG+"loc").text = ORIGIN+route
            if date is not None:
                ET.SubElement(item,s.TAG+"lastmod").text = date
        s.write_xml(path,tree)

    def generate(self):
        return s.generate(self.root,ORIGIN,"en",LOCALES)

    def verify(self):
        return s.verify(self.root,ORIGIN,"en",LOCALES)

    def test_index_and_locale_maps(self):
        self.assertEqual(self.generate(),{"en":1,"hu":1,"de":1})
        index = s.parse_xml(self.root/"sitemap.xml","sitemapindex")
        self.assertEqual([n.findtext(s.TAG+"loc") for n in index],
                         [ORIGIN+"/sitemap-en.xml",ORIGIN+"/hu/sitemap.xml",ORIGIN+"/de/sitemap.xml"])
        self.assertEqual(self.verify(),3)
        self.assertFalse((self.root/s.CANDIDATE).exists())

    def test_excludes_noindex_redirect_noncanonical_and_utility_pages(self):
        self.page("/hu/hidden/",'<meta name="robots" content="noindex, follow"><link rel="canonical" href="'+ORIGIN+'/hu/hidden/">')
        self.page("/hu/alias/",'<link rel="canonical" href="'+ORIGIN+'/hu/">')
        self.page("/hu/redirect/",'<meta http-equiv="refresh" content="0;url=/hu/"><link rel="canonical" href="'+ORIGIN+'/hu/redirect/">')
        self.candidate("hu",[(p,None) for p in ("/hu/","/hu/hidden/","/hu/alias/","/hu/redirect/","/hu/search/","/hu/404.html")])
        self.assertEqual(self.generate()["hu"],1)

    def test_fresh_routes_and_removed_routes(self):
        self.page("/hu/docs/new/")
        self.candidate("hu",[("/hu/",None),("/hu/docs/new/","2026-01-02")])
        self.assertEqual(self.generate()["hu"],2)
        # New build: an old physical page alone must not keep a stale route indexed.
        for locale in LOCALES:
            prefix = "/" if locale == "en" else "/"+locale+"/"
            self.candidate(locale,[(prefix,None)])
        self.assertEqual(self.generate()["hu"],1)
        self.assertEqual(self.verify(),3)

    def test_lastmod_optional_and_not_fabricated(self):
        self.page("/a/")
        self.page("/b/")
        self.candidate("en",[("/","2026-01-01"),("/a/",None),("/b/","9999-01-01")])
        self.generate()
        rows = s.parse_xml(self.root/"sitemap-en.xml","urlset")
        self.assertEqual([n.findtext(s.TAG+"lastmod") for n in rows],["2026-01-01",None,None])

    def test_missing_rendered_page_fails_closed(self):
        self.candidate("hu",[("/hu/missing/",None)])
        with self.assertRaisesRegex(s.SitemapError,"no rendered HTML"):
            self.generate()

    def test_missing_locale_or_wrong_locale_fails(self):
        (self.root/"de"/s.CANDIDATE).unlink()
        with self.assertRaisesRegex(s.SitemapError,"Missing sitemap"):
            self.generate()
        self.candidate("de",[("/hu/",None)])
        with self.assertRaisesRegex(s.SitemapError,"another locale"):
            self.generate()

    def test_duplicate_and_noncanonical_url_fail(self):
        self.candidate("en",[("/",None),("/",None)])
        with self.assertRaisesRegex(s.SitemapError,"Duplicate"):
            self.generate()
        self.candidate("en",[("/?private=1",None)])
        with self.assertRaisesRegex(s.SitemapError,"Noncanonical"):
            self.generate()

    def test_index_verification_detects_missing_child_and_robots(self):
        self.generate()
        (self.root/"robots.txt").write_text("User-agent: *\n")
        with self.assertRaisesRegex(s.SitemapError,"robots.txt"):
            self.verify()
        (self.root/"de/sitemap.xml").unlink()
        with self.assertRaisesRegex(s.SitemapError,"Missing sitemap"):
            self.verify()


if __name__=="__main__":
    unittest.main()
