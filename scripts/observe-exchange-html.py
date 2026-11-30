"""Offline, deliberately restricted HTML semantic observations for OMI-SPEC-340."""
import hashlib
import importlib.util
import json
import sys
from html.parser import HTMLParser
from pathlib import Path

_spec=importlib.util.spec_from_file_location("body",Path(__file__).with_name("extract-exchange-body.py"))
body=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(body)
PROFILE="urn:omi:profile:native-html-observation:0.1.0"
VOID=set("area base br col embed hr img input link meta param source track wbr".split())
SKIP=set("script style template iframe object embed noscript svg math".split())
BLOCKS={"p":"paragraph","h1":"heading","h2":"heading","h3":"heading","h4":"heading",
        "h5":"heading","h6":"heading","blockquote":"quote","li":"list-item",
        "td":"table-cell","th":"table-cell","caption":"caption","figcaption":"caption"}
CONTAINERS=set("main article section aside nav header footer div ul ol dl table thead tbody tfoot tr figure".split())
MARKS=set("b strong i em u s del ins sup sub code mark span cite abbr small".split())
ITEM_ROLES={"doc-footnote":"note","doc-endnote":"note","doc-biblioentry":"bibliography"}
LINK_ROLES={"doc-noteref":"note","doc-biblioref":"citation","doc-backlink":"backlink"}
MAX_RECORDS=256


class Node:
    def __init__(self,tag,attrs):
        self.tag=tag
        self.attrs=attrs
        self.children=[]


class RestrictedParser(HTMLParser):
    """Balanced subset only; does not implement browser HTML5 tree repair."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root=Node("#document",{})
        self.stack=[self.root]
        self.count=0

    def tick(self):
        self.count+=1
        if self.count>body.MAX_NODES:
            raise body.ReviewError("RESOURCE_LIMIT")

    def handle_starttag(self,tag,attrs):
        self.tick()
        if len(attrs)>64 or len({k for k,_ in attrs})!=len(attrs):
            raise body.ReviewError("UNSUPPORTED_HTML_ATTRIBUTES")
        if any(len(k)>256 or len(v or "")>body.MAX_TEXT for k,v in attrs):
            raise body.ReviewError("RESOURCE_LIMIT")
        node=Node(tag,dict(attrs))
        self.stack[-1].children.append(node)
        if tag not in VOID:
            if len(self.stack)>=body.MAX_DEPTH:
                raise body.ReviewError("RESOURCE_LIMIT")
            self.stack.append(node)

    def handle_startendtag(self,tag,attrs):
        if tag not in VOID:
            raise body.ReviewError("UNSUPPORTED_HTML_SELF_CLOSING")
        self.handle_starttag(tag,attrs)

    def handle_endtag(self,tag):
        if len(self.stack)==1 or self.stack[-1].tag!=tag:
            raise body.ReviewError("UNSUPPORTED_HTML_TREE_REPAIR")
        self.stack.pop()

    def handle_data(self,data):
        if data:
            self.tick()
            self.stack[-1].children.append(data)

    def handle_comment(self,data):
        self.tick()

    def handle_decl(self,decl):
        self.tick()
        if decl.strip().lower()!="doctype html":
            raise body.ReviewError("UNSUPPORTED_HTML_DECLARATION")

    def unknown_decl(self,data):
        raise body.ReviewError("UNSUPPORTED_HTML_DECLARATION")

    def handle_pi(self,data):
        raise body.ReviewError("UNSUPPORTED_HTML_DECLARATION")


def observe(data):
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        raise body.ReviewError("RESOURCE_LIMIT")
    try:
        source=data.decode("utf-8-sig")
    except UnicodeError:
        raise body.ReviewError("UNSUPPORTED_HTML_ENCODING") from None
    if "\x00" in source:
        raise body.ReviewError("INVALID_HTML_CHARACTER")
    parser=RestrictedParser()
    try:
        parser.feed(source)
        parser.close()
    except AssertionError:
        raise body.ReviewError("UNSUPPORTED_HTML_DECLARATION") from None
    if len(parser.stack)!=1 or parser.rawdata:
        raise body.ReviewError("UNSUPPORTED_HTML_TREE_REPAIR")
    def direct(n,tag):
        return [c for c in n.children if isinstance(c,Node) and c.tag==tag]
    html=direct(parser.root,"html")
    if (len(html)!=1 or len(direct(html[0],"body"))!=1 or
            any(isinstance(c,Node) and c.tag!="html" or isinstance(c,str) and c.strip() for c in parser.root.children) or
            any(isinstance(c,Node) and c.tag not in ("head","body") or isinstance(c,str) and c.strip() for c in html[0].children) or
            len(direct(html[0],"head"))>1):
        raise body.ReviewError("EXPLICIT_HTML_BODY_REQUIRED")

    blocks,items,links,media=[],[],[],[]
    diagnostics={"PARTIAL_HTML_SCOPE","HTML5_TREE_REPAIR_NOT_ASSESSED",
                 "CSS_AND_RENDERING_NOT_ASSESSED","MEDIA_BYTES_NOT_ASSESSED"}
    identifiers=set()
    total=0

    def bound(value):
        nonlocal total
        value=value or ""
        total+=len(value)
        if len(value)>body.MAX_TEXT or total>1000000:
            raise body.ReviewError("RESOURCE_LIMIT")
        return value

    def add(dest,row):
        if len(dest)>=MAX_RECORDS:
            raise body.ReviewError("RESOURCE_LIMIT")
        # Count repeated strings and serialization overhead in the report.
        bound(json.dumps(row,ensure_ascii=False))
        dest.append(row)
        return len(dest)-1

    def attr(n,k):
        return bound(n.attrs.get(k)) if n.attrs.get(k) is not None else None

    def lexical(n,stop):
        out=[]
        for c in n.children:
            if isinstance(c,str):
                out.append(c)
            elif c.tag not in SKIP and c.tag not in stop and not (stop and role(c) in ITEM_ROLES):
                if c.tag=="br":
                    out.append("\n")
                else:
                    out.append(lexical(c,stop))
        return "".join(out)

    def role(n):
        # Only exact, explicit single DPUB-ARIA roles are classified.
        return n.attrs.get("role","") or ""

    def walk(n,lang,direction,owner=None,section=None,mark_stack=(),in_item=False):
        tag=n.tag
        if tag in SKIP:
            diagnostics.add("ACTIVE_OR_UNSUPPORTED_CONTENT_NOT_ASSESSED")
            return
        if "style" in n.attrs or "class" in n.attrs:
            diagnostics.add("CSS_DECLARATIONS_NOT_ASSESSED")
        if "hidden" in n.attrs or n.attrs.get("aria-hidden")=="true":
            diagnostics.add("VISIBILITY_NOT_ASSESSED")
        lang=attr(n,"lang") if "lang" in n.attrs else lang
        direction=attr(n,"dir") if "dir" in n.attrs else direction
        ident=attr(n,"id")
        if ident:
            if len(ident)>256:
                raise body.ReviewError("RESOURCE_LIMIT")
            if ident in identifiers:
                raise body.ReviewError("DUPLICATE_IDENTITY")
            identifiers.add(ident)
        elif "id" in n.attrs:
            diagnostics.add("EMPTY_NATIVE_ID")
        if tag in ("article","section","main") and ident:
            section=ident
        if role(n) in ITEM_ROLES:
            if ident:
                add(items,dict(id=ident,kind=ITEM_ROLES[role(n)],text=bound(lexical(n,set())),
                               language=lang,direction=direction))
            else:
                diagnostics.add("MISSING_ITEM_ID")
            in_item=True
        if tag in BLOCKS and not in_item:
            if not ident:
                diagnostics.add("MISSING_BLOCK_ID")
            if owner is not None:
                diagnostics.add("NESTED_BLOCK_STRUCTURE_NOT_RESOLVED")
            idx=add(blocks,dict(id=ident,kind=BLOCKS[tag],tag=tag,sectionId=section,
                                parentBlockIndex=owner,text=bound(lexical(n,set(BLOCKS)|CONTAINERS)),
                                language=lang,direction=direction,inline=[]))
            owner=idx
        if tag in MARKS:
            mark_stack=mark_stack+(tag,)
        if tag=="a":
            href=n.attrs.get("href") or ""
            if href.startswith("#") and len(href)>1 and "%" not in href and not any(c.isspace() for c in href):
                add(links,dict(sourceBlockIndex=owner,targetId=bound(href[1:]),
                               kind=LINK_ROLES.get(role(n),"cross-reference")))
            elif href:
                diagnostics.add("NONLOCAL_OR_ENCODED_LINK_NOT_RESOLVED")
            else:
                diagnostics.add("LINK_TARGET_NOT_AVAILABLE")
        if tag=="img":
            target=n.attrs.get("src") or ""
            # Do not copy data URIs, signed URLs or credentials into the report.
            add(media,dict(id=ident,sourceBlockIndex=owner,alternativeText=attr(n,"alt"),
                           targetKind="fragment" if target.startswith("#") else "unresolved" if target else "missing"))
        if tag not in BLOCKS and tag not in CONTAINERS and tag not in MARKS and tag not in VOID and tag not in ("body","a"):
            diagnostics.add("OTHER_HTML_ELEMENT_NOT_ASSESSED")
        for c in n.children:
            if isinstance(c,str):
                if owner is not None and not in_item and c:
                    inline=blocks[owner]["inline"]
                    add(inline,dict(text=bound(c),marks=list(mark_stack),language=lang,direction=direction))
            else:
                if c.tag=="br" and owner is not None and not in_item:
                    add(blocks[owner]["inline"],dict(text="\n",marks=list(mark_stack),language=lang,direction=direction))
                walk(c,lang,direction,owner,section,mark_stack,in_item)
    root=html[0]
    walk(direct(root,"body")[0],attr(root,"lang") or "und",attr(root,"dir"))
    item_types={i["id"]:i["kind"] for i in items}
    for link in links:
        target=link["targetId"]
        if target not in identifiers:
            diagnostics.add("UNRESOLVED_FRAGMENT")
        elif link["kind"] in ("note","citation") and item_types.get(target)!=("note" if link["kind"]=="note" else "bibliography"):
            diagnostics.add("REFERENCE_ROLE_MISMATCH")
    # Bound the complete serialization too, including repeated inline events.
    report=dict(profile=PROFILE,format="html",sourceDigest="sha256:"+hashlib.sha256(data).hexdigest(),
                coverage="partial",blocks=blocks,items=items,links=links,media=media,diagnostics=sorted(diagnostics))
    if len(json.dumps(report,ensure_ascii=False))>1000000:
        raise body.ReviewError("RESOURCE_LIMIT")
    return report


def compare(a,b):
    if any(x.get("profile")!=PROFILE or x.get("format")!="html" for x in (a,b)):
        return dict(outcome="indeterminate",diagnostics=["INCOMPATIBLE_OBSERVATION_SCOPE"])
    return dict(outcome="indeterminate",observedDifferences=[k for k in ("blocks","items","links","media") if a[k]!=b[k]],
                diagnostics=["PARTIAL_HTML_SCOPE"])


def main():
    if len(sys.argv)!=2:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        with Path(sys.argv[1]).open("rb") as stream:
            print(json.dumps(observe(stream.read(body.MAX_BYTES+1)),ensure_ascii=True))
        return 0
    except body.ReviewError as error:
        print(json.dumps({"code":str(error)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_UNAVAILABLE"}))
        return 1


if __name__=="__main__":
    sys.exit(main())
