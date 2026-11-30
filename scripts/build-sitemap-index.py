"""Build one stable sitemap index from Docusaurus's freshly generated locale maps."""
import argparse
import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
TAG = "{" + NS + "}"
ET.register_namespace("", NS)
MAX_URLS = 50000
MAX_BYTES = 50 * 1024 * 1024
CANDIDATE = "sitemap-pages.xml"


class SitemapError(ValueError):
    pass


class PageHead(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.canonicals = []
        self.excluded = False
        self.in_head = False
        self.finished = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "head":
            self.in_head = True
        if tag == "body":
            self.finished = True
        if not self.in_head or self.finished:
            return
        if tag == "link" and "canonical" in (a.get("rel") or "").lower().split():
            self.canonicals.append(a.get("href"))
        if tag == "meta":
            name = (a.get("name") or "").lower()
            content = (a.get("content") or "").lower().replace(",", " ").split()
            if name in ("robots", "googlebot") and set(content) & {"noindex", "none"}:
                self.excluded = True
            if (a.get("http-equiv") or "").lower() == "refresh":
                self.excluded = True

    def handle_endtag(self, tag):
        if tag == "head":
            self.finished = True
            self.in_head = False


def parse_xml(path, expected):
    if not path.is_file():
        raise SitemapError(f"Missing sitemap: {path}")
    raw = path.read_bytes()
    if len(raw) > MAX_BYTES or b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
        raise SitemapError(f"Unsafe or oversized sitemap: {path}")
    root = ET.fromstring(raw)
    if root.tag != TAG + expected or not 1 <= len(root) <= MAX_URLS:
        raise SitemapError(f"Unexpected or empty sitemap: {path}")
    return root


def route_path(loc, origin):
    u = urlsplit(loc)
    o = urlsplit(origin)
    if (u.scheme, u.netloc) != (o.scheme, o.netloc) or u.query or u.fragment or not u.path.startswith("/"):
        raise SitemapError(f"Noncanonical sitemap URL: {loc}")
    decoded = unquote(u.path, errors="strict")
    if any(p in (".", "..") for p in decoded.split("/")) or "\\" in decoded or "\x00" in decoded or "//" in decoded:
        raise SitemapError(f"Unsafe sitemap path: {loc}")
    return decoded


def locale_path(locale, default):
    return "" if locale == default else locale + "/"


def child_map(locale, default):
    return "sitemap-en.xml" if locale == default else locale + "/sitemap.xml"


def blocked(path, locale, default):
    prefix = "/" + locale_path(locale, default)
    rel = path[len(prefix):].strip("/")
    return rel in ("404", "404.html", "search", "search.html") or rel.startswith("search/")


def check_locale(path, locale, default, locales):
    prefix = "/" + locale_path(locale, default)
    if not path.startswith(prefix):
        raise SitemapError(f"URL belongs to another locale: {path}")
    if locale == default and path.split("/")[1] in set(locales) - {default}:
        raise SitemapError(f"Localized URL in default sitemap: {path}")


def page_file(root, route):
    rel = route.lstrip("/")
    if not rel or route.endswith("/"):
        return root / rel / "index.html"
    if rel.endswith(".html"):
        return root / rel
    return root / rel / "index.html"


def valid_lastmod(value):
    # Docusaurus's date mode supplies YYYY-MM-DD from route metadata.
    # Never manufacture today's date for missing or unverifiable values.
    try:
        date = datetime.date.fromisoformat(value)
        return date.isoformat() == value and date <= datetime.datetime.now(datetime.timezone.utc).date()
    except (ValueError, TypeError):
        return False


def write_xml(path, root):
    ET.indent(root, space="  ")
    payload = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    if len(payload) > MAX_BYTES:
        raise SitemapError(f"Sitemap exceeds protocol byte limit: {path}")
    path.write_bytes(payload + b"\n")


def eligible(root, loc, origin):
    path = route_path(loc, origin)
    file = page_file(root, path)
    if not file.is_file():
        raise SitemapError(f"Sitemap URL has no rendered HTML: {loc}")
    head = PageHead()
    head.feed(file.read_text(encoding="utf-8"))
    head.close()
    # Only explicitly self-canonical, indexable pages enter the public map.
    return not head.excluded and head.canonicals == [loc]


def generate(root, origin, default, locales):
    if default != "en" or default not in locales or len(set(locales)) != len(locales):
        raise SitemapError("Unexpected locale configuration")
    if any(not l.isascii() or not l.isalpha() or l.lower() != l for l in locales):
        raise SitemapError("Unsupported locale path")
    origin = origin.rstrip("/")
    index = ET.Element(TAG + "sitemapindex")
    outputs = {}
    all_seen = set()
    counts = {}
    for locale in locales:
        raw = root / locale_path(locale, default) / CANDIDATE
        source = parse_xml(raw, "urlset")
        result = ET.Element(TAG + "urlset")
        rows = {}
        for item in source:
            if item.tag != TAG + "url" or len(item.findall(TAG + "loc")) != 1:
                raise SitemapError(f"Invalid sitemap entry in {raw}")
            loc = item.findtext(TAG + "loc")
            if not loc:
                raise SitemapError(f"Empty sitemap URL in {raw}")
            path = route_path(loc, origin)
            check_locale(path, locale, default, locales)
            if blocked(path, locale, default):
                continue
            if not eligible(root, loc, origin):
                continue
            if loc in all_seen:
                raise SitemapError(f"Duplicate sitemap URL: {loc}")
            all_seen.add(loc)
            lastmod = item.findtext(TAG + "lastmod")
            rows[loc] = lastmod if valid_lastmod(lastmod) else None
        if not rows:
            raise SitemapError(f"No indexable pages for locale {locale}")
        for loc, lastmod in sorted(rows.items()):
            item = ET.SubElement(result, TAG + "url")
            ET.SubElement(item, TAG + "loc").text = loc
            if lastmod:
                ET.SubElement(item, TAG + "lastmod").text = lastmod
        name = child_map(locale, default)
        outputs[name] = result
        counts[locale] = len(rows)
        entry = ET.SubElement(index, TAG + "sitemap")
        ET.SubElement(entry, TAG + "loc").text = origin + "/" + name
    # Validate all candidates before replacing the public output.
    for name, tree in outputs.items():
        write_xml(root / name, tree)
    write_xml(root / "sitemap.xml", index)
    for locale in locales:
        (root / locale_path(locale, default) / CANDIDATE).unlink()
    verify(root, origin, default, locales)
    print(f"Sitemap index: {len(counts)} locales, {sum(counts.values())} canonical URLs.")
    return counts


def verify(root, origin, default, locales):
    origin = origin.rstrip("/")
    index = parse_xml(root / "sitemap.xml", "sitemapindex")
    expected = [origin + "/" + child_map(l, default) for l in locales]
    actual = [n.findtext(TAG + "loc") for n in index if n.tag == TAG + "sitemap"]
    if actual != expected or len(index) != len(expected):
        raise SitemapError("Sitemap index does not match configured locales")
    all_seen = set()
    for locale in locales:
        name = child_map(locale, default)
        tree = parse_xml(root / name, "urlset")
        for item in tree:
            loc = item.findtext(TAG + "loc")
            if item.tag != TAG + "url" or not loc or loc in all_seen:
                raise SitemapError(f"Invalid or duplicate sitemap URL in {name}")
            path = route_path(loc, origin)
            check_locale(path, locale, default, locales)
            if blocked(path, locale, default) or not eligible(root, loc, origin):
                raise SitemapError(f"Nonindexable sitemap URL: {loc}")
            lastmod = item.findtext(TAG + "lastmod")
            if lastmod is not None and not valid_lastmod(lastmod):
                raise SitemapError(f"Invalid lastmod for {loc}")
            all_seen.add(loc)
    robots = (root / "robots.txt").read_text(encoding="utf-8")
    if "Sitemap: " + origin + "/sitemap.xml" not in robots.splitlines():
        raise SitemapError("robots.txt does not advertise the public sitemap index")
    return len(all_seen)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--verify", action="store_true")
    p.add_argument("root", type=Path)
    p.add_argument("origin")
    p.add_argument("default")
    p.add_argument("locales", nargs="+")
    a = p.parse_args()
    try:
        if a.verify:
            print(f"Verified {verify(a.root,a.origin,a.default,a.locales)} canonical sitemap URLs.")
        else:
            generate(a.root,a.origin,a.default,a.locales)
    except (SitemapError, OSError, ValueError, ET.ParseError) as exc:
        p.exit(1, f"Sitemap validation failed: {exc}\n")


if __name__ == "__main__":
    main()
