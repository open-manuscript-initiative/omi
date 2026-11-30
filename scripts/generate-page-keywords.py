"""Deterministic, local metadata enrichment of rendered Docusaurus pages."""
import html
import json
import re
import sys
import unicodedata
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

MAX_HTML = 16 * 1024 * 1024
MAX_TEXT = 200000
MAX_KEYWORDS = 10
MARKER = "data-omi-generated"
VOID = set("area base br col embed hr img input link meta param source track wbr".split())
IGNORE = set("nav aside footer script style pre code svg math template noscript button select textarea".split())
STOP = {
    "en":"a an the and or of to for with by in on at from as is are was were be been being this that these those it its can may must should not no all any each other only also more than into through about which what how when where who use used using page document section version",
    "hu":"a az egy és vagy de hogy ha mint is sem nem van volt lesz lehet kell során szerint között alatt után előtt által illetve minden mely amely amelyek ezt azt ezek azok saját további esetén számára hogyan mit mi hol",
    "de":"der die das den dem des ein eine einer eines einem einen und oder für von zu mit auf im in am an aus ist sind war werden wird kann muss soll nicht auch als bei sich diese dieser dieses dass welche über durch nach vor",
    "bg":"и в на за от до с по е са не се че като при това този тези които която към или",
    "cs":"a i v ve na do od z ze s se k ke je jsou pro nebo že to tento tato které který podle při bez",
    "da":"og i på af til med for en et den det de der som er var kan skal ikke om fra ved",
    "el":"και το η ο τα τις των την τον σε για με από που είναι να δεν ή ως κατά αυτό",
    "es":"el la los las un una unos unas de del a en con por para y o es son se que no al como este esta estos estas",
    "et":"ja ning või on oli ei see need seda jaoks koos kohta kui ka mis et oma",
    "fi":"ja tai on ovat ei että se ne tämä nämä kun myös sekä kuin joka jotka voidaan",
    "fr":"le la les un une des du de à au aux en et ou pour par avec sur est sont ce cet cette ces qui que dans ne pas",
    "ga":"an na agus nó de do le ar i sa san is tá bhí atá nach seo sin mar",
    "hr":"i ili u na za od do s sa je su se da ne što koji koja koje kao ovaj ova ovo",
    "it":"il lo la i gli le un una uno di del della dei delle a al in con per su e o è sono che non come questo questa",
    "lt":"ir ar į iš su nuo iki už prie yra buvo tai šis ši šie kad kaip kuris kuri",
    "lv":"un vai ar no uz par pie ir bija kas ka šis šī šie tas tā tie",
    "mt":"u jew ta fi fil fuq minn ma għal il l dan din dawn li huwa hija huma",
    "nl":"de het een en of van voor met op in aan bij is zijn was worden niet dat die dit deze als door",
    "pl":"i lub oraz w we na do od z ze za o dla jest są nie się że to ten ta które który przez",
    "pt":"o a os as um uma uns umas de do da dos das em no na nos nas e ou para por com que é são não este esta",
    "ro":"și sau în la de din cu pe pentru este sunt un o unui unei care că nu acest această aceste",
    "sk":"a i v vo na do od z zo s so k ku je sú pre alebo že to tento táto ktoré ktorý",
    "sl":"in ali v na za od do z s je so se da ne ki kot ta te to",
    "sv":"och eller i på av till med för en ett den det de som är var kan ska inte från om",
}
SITE_TERMS = set("open manuscript initiative omi docusaurus copyright contents documentation docs navigation github".split())
WORD = re.compile(r"[^\W\d_][^\W_]*(?:[-‑][^\W_]+)*", re.UNICODE)
SPACE = re.compile(r"\s+")


def clean(value):
    return SPACE.sub(" ", unicodedata.normalize("NFC", value)).strip()


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.source = source
        self.offsets = [0] + [m.end() for m in re.finditer("\n", source)]
        self.stack = []
        self.lang = "en"
        self.title = []
        self.headings = []
        self.paragraphs = []
        self.body = []
        self.body_size = 0
        self.meta = set()
        self.generated = []
        self.head_end = None
        self.excluded = False
        self.canonical = []
        self.feed(source)
        self.close()

    def source_position(self):
        line, col = self.getpos()
        return self.offsets[line - 1] + col

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = (a.get("lang") or "en").lower().split("-")[0]
        tags = [x[0] for x in self.stack]
        if "head" in tags:
            if tag == "meta":
                name = (a.get("name") or "").lower()
                if name in ("keywords", "description"):
                    if a.get(MARKER) == "1":
                        self.generated.append((self.source_position(), self.source_position() + len(self.get_starttag_text())))
                    else:
                        self.meta.add(name)
                if name in ("robots", "googlebot") and set(re.split(r"[\s,]+", (a.get("content") or "").lower())) & {"noindex", "none"}:
                    self.excluded = True
                if (a.get("http-equiv") or "").lower() == "refresh":
                    self.excluded = True
            if tag == "link" and "canonical" in (a.get("rel") or "").lower().split():
                self.canonical.append(a.get("href"))
        classes = set((a.get("class") or "").split())
        excluded = (tag in IGNORE or a.get("aria-hidden") == "true" or "hidden" in a or
                    bool(classes & {"table-of-contents", "breadcrumbs", "pagination-nav", "theme-doc-sidebar-container", "navbar", "footer"}))
        if tag not in VOID:
            self.stack.append((tag, excluded, [] if tag in ("p","h1","h2","h3") else None))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == "head" and self.head_end is None:
            self.head_end = self.source_position()
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0] == tag:
                _, excluded, chunks = self.stack[i]
                del self.stack[i:]
                if chunks and not excluded:
                    text = clean("".join(chunks))
                    if text:
                        (self.paragraphs if tag == "p" else self.headings).append(text)
                break

    def handle_data(self, data):
        tags = [x[0] for x in self.stack]
        if "title" in tags and "head" in tags:
            self.title.append(data)
        if not ("main" in tags or "article" in tags) or any(x[1] for x in self.stack):
            return
        if self.body_size + len(data) > MAX_TEXT:
            return
        self.body.append(data)
        self.body_size += len(data)
        for _, _, chunks in self.stack:
            if chunks is not None:
                chunks.append(data)


def keyword_list(page):
    stop = set(STOP["en"].split()) | set(STOP.get(page.lang,"").split()) | SITE_TERMS
    title = clean("".join(page.title)).split(" | ",1)[0]
    score = Counter()
    display = {}
    def candidates(value, weight):
        words = [(m.group(),m.group().casefold()) for m in WORD.finditer(value)]
        def good(key):
            return len(key)>=3 and len(key)<=60 and key not in stop
        for i,(word,key) in enumerate(words):
            if not good(key):
                continue
            display.setdefault(key,word if word.isupper() else key)
            score[key] += weight
            if i+1 < len(words) and good(words[i+1][1]):
                # A phrase must be contiguous in the actual source text.
                phrase = key+" "+words[i+1][1]
                if phrase in value.casefold() and len(phrase)<=72:
                    display.setdefault(phrase,display[key]+" "+(words[i+1][0] if words[i+1][0].isupper() else words[i+1][1]))
                    score[phrase] += weight*1.4
    candidates(title,7)
    for heading in page.headings:
        candidates(heading,4)
    candidates(" ".join(page.body),1)
    ordered = sorted(score,key=lambda k:(-score[k],-len(k.split()),k))
    result = []
    for key in ordered:
        if len(result)>=MAX_KEYWORDS:
            break
        if " " not in key and any(key in p.casefold().split() for p in result):
            continue
        result.append(display[key])
    return result


def description(page):
    for paragraph in page.paragraphs:
        if len(paragraph)<50:
            continue
        # Extract actual text; don't invent a summary or append keyword lists.
        if len(paragraph)<=160:
            return paragraph
        first = re.split(r"(?<=[.!?])\s+",paragraph,1)[0]
        if 50<=len(first)<=160:
            return first
        cut = paragraph[:157].rsplit(" ",1)[0]
        return cut+"…" if cut else paragraph[:157]+"…"
    return None


def enrich(source, canonical):
    page = Page(source)
    if page.head_end is None or page.excluded or page.canonical != [canonical] or not clean(" ".join(page.body)):
        return source, []
    values = {}
    if "keywords" not in page.meta:
        keywords = keyword_list(page)
        if keywords:
            values["keywords"] = ", ".join(keywords)
    if "description" not in page.meta:
        value = description(page)
        if value:
            values["description"] = value
    tags = "".join('<meta name="'+name+'" content="'+html.escape(value,quote=True)+'" '+MARKER+'="1">' for name,value in values.items())
    edits = [(start,end,"") for start,end in page.generated]
    edits.append((page.head_end,page.head_end,tags))
    for start,end,replacement in sorted(edits,reverse=True):
        source=source[:start]+replacement+source[end:]
    return source,list(values)


def process(root, origin, base, routes):
    root = root.resolve()
    done=set()
    counts=Counter()
    for route in routes:
        if not isinstance(route,str) or any(c in route for c in ("?","#","*")):
            continue
        if route == base.rstrip("/"):
            route = base
        if not route.startswith(base):
            continue
        rel=unquote(route[len(base):],errors="strict").strip("/")
        if any(x in (".","..") for x in rel.split("/")) or "\\" in rel or "\x00" in rel:
            raise ValueError("Unsafe rendered route")
        if rel in ("404","404.html","search","search.html") or rel.startswith("search/"):
            continue
        file=(root/rel if rel.endswith(".html") else root/rel/"index.html").resolve()
        if not file.is_relative_to(root):
            raise ValueError("Rendered page outside output directory")
        if file in done or not file.is_file():
            continue
        done.add(file)
        counts["rendered"]+=1
        if file.stat().st_size>MAX_HTML:
            counts["oversized"]+=1
            continue
        canonical=origin.rstrip("/")+route
        if not canonical.endswith("/") and not rel.endswith(".html"):
            canonical+="/"
        original=file.read_text(encoding="utf-8")
        updated,fields=enrich(original,canonical)
        if original!=updated:
            file.write_text(updated,encoding="utf-8")
        counts.update(fields)
    if not counts["rendered"]:
        raise ValueError("No rendered routes found for metadata generation")
    return dict(counts)


def main():
    params=json.load(sys.stdin)
    counts=process(Path(params["outDir"]),params["origin"],params["baseUrl"],params["routes"])
    print("OMI metadata enrichment:",json.dumps(counts,sort_keys=True))


if __name__=="__main__":
    main()
