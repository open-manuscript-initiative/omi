"""Restricted offline IDML package observations, not an InDesign layout engine."""
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("body", Path(__file__).with_name("extract-exchange-body.py"))
body = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(body)
P = "{http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging}"
MIME = b"application/vnd.adobe.indesign-idml-package"
PROFILE = "urn:omi:profile:native-idml-observation:0.1.0"
MAX_RECORDS = 256
PARTS = {"Spread": "Spreads/Spread_", "MasterSpread": "MasterSpreads/MasterSpread_",
         "Story": "Stories/Story_", "Styles": "Resources/Styles.xml"}
STYLE_KINDS = {"ParagraphStyle", "CharacterStyle", "ObjectStyle"}
ITEMS = {"TextFrame", "Rectangle", "Oval", "Polygon", "GraphicLine", "Group"}


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def ref(node, key):
    value = node.get(key)
    if value in (None, "", "n"):
        return None
    if len(value) > 256:
        raise body.ReviewError("RESOURCE_LIMIT")
    return value


def part_path(kind, value):
    prefix = PARTS[kind]
    if kind == "Styles":
        return value == prefix
    return bool(value and re.fullmatch(re.escape(prefix) + r"[A-Za-z0-9_-]+\.xml", value))


def observe(data):
    if not isinstance(data, bytes) or len(data) > body.MAX_BYTES:
        raise body.ReviewError("RESOURCE_LIMIT")
    initial = body.package(data, ["mimetype", "designmap.xml"])
    if initial["mimetype"] != MIME:
        raise body.ReviewError("INVALID_PACKAGE_TYPE")
    design = body.xml(initial["designmap.xml"])
    if design.tag != "Document":
        raise body.ReviewError("INVALID_DESIGNMAP_ROOT")
    diagnostics = {"PARTIAL_IDML_SCOPE", "LAYOUT_RENDERING_NOT_ASSESSED",
                   "MASTER_OVERRIDES_NOT_ASSESSED", "EFFECTIVE_STYLES_NOT_ASSESSED",
                   "ANCHORED_AND_COMPLEX_STORY_CONTENT_NOT_ASSESSED",
                   "MEDIA_BYTES_NOT_ASSESSED"}
    declarations = []
    seen_parts = set()
    for node in design:
        if not node.tag.startswith(P):
            continue
        kind = node.tag[len(P):]
        if kind not in PARTS:
            diagnostics.add("OTHER_RESOURCE_PARTS_NOT_ASSESSED")
            continue
        path = node.get("src")
        if not part_path(kind, path):
            raise body.ReviewError("UNSUPPORTED_IDML_PART_PATH")
        if path in seen_parts:
            raise body.ReviewError("DUPLICATE_IDML_PART")
        seen_parts.add(path)
        declarations.append((kind, path))
    parts = body.package(data, [path for _, path in declarations])
    ids = set()
    total = 0
    spreads, stories, styles, frames, media, members = [], [], [], [], [], []
    pages = []
    def add(dest, record):
        nonlocal total
        total += len(json.dumps(record, ensure_ascii=True))
        if len(dest) >= MAX_RECORDS or total > 1000000:
            raise body.ReviewError("RESOURCE_LIMIT")
        dest.append(record)

    def identity(node):
        ident = ref(node, "Self")
        if not ident or ident in ids:
            raise body.ReviewError("DUPLICATE_OR_MISSING_IDML_ID")
        ids.add(ident)
        return ident

    def declared(node, *names):
        return {name: node.get(name) for name in names if node.get(name) is not None}

    def checked_xml(raw):
        root = body.xml(raw)
        if any(n.get(body.X + "base") is not None for n in root.iter()):
            raise body.ReviewError("UNSUPPORTED_XML_BASE")
        return root

    if any(n.get(body.X + "base") is not None for n in design.iter()):
        raise body.ReviewError("UNSUPPORTED_XML_BASE")
    for kind, path in declarations:
        raw = parts[path]
        root = checked_xml(raw)
        if root.tag != P + kind:
            raise body.ReviewError("INVALID_IDML_PART_ROOT")
        add(members, dict(kind=kind, path=path, digest=digest(raw)))
        if kind == "Styles":
            for node in root.iter():
                if node.tag not in STYLE_KINDS:
                    continue
                based = ref(node, "BasedOn")
                b = node.find("Properties/BasedOn")
                if b is not None and b.text:
                    based = b.text
                add(styles, dict(id=identity(node), kind=node.tag, name=node.get("Name"),
                                 basedOn=based, declarations=declared(node, "PointSize", "AppliedFont",
                                 "FontStyle", "Leading", "Justification", "AppliedLanguage")))
            continue
        nodes = root.findall(kind)
        if len(nodes) != 1:
            raise body.ReviewError("INVALID_IDML_PART_STRUCTURE")
        node = nodes[0]
        ident = identity(node)
        if kind == "Story":
            paragraphs = []
            for para in node.findall("ParagraphStyleRange"):
                ranges = []
                for char in para.findall("CharacterStyleRange"):
                    chunks = []
                    for child in char:
                        if child.tag == "Content" and not len(child):
                            chunks.append(child.text or "")
                        elif child.tag == "Br":
                            chunks.append("\n")
                        elif child.tag != "Properties":
                            diagnostics.add("UNSUPPORTED_STORY_EVENT")
                    value = "".join(chunks)
                    if len(value) > body.MAX_TEXT:
                        raise body.ReviewError("RESOURCE_LIMIT")
                    add(ranges, dict(style=ref(char,"AppliedCharacterStyle"), text=value,
                                     declarations=declared(char,"PointSize","FontStyle","AppliedLanguage")))
                if any(c.tag not in ("CharacterStyleRange","Properties") for c in para):
                    diagnostics.add("UNSUPPORTED_PARAGRAPH_EVENT")
                add(paragraphs, dict(style=ref(para,"AppliedParagraphStyle"), ranges=ranges,
                                     declarations=declared(para,"Justification","AppliedLanguage")))
            if any(c.tag not in ("ParagraphStyleRange","Properties","StoryPreference",
                                 "InCopyExportOption") for c in node):
                diagnostics.add("UNSUPPORTED_STORY_STRUCTURE")
            add(stories, dict(id=ident,path=path,paragraphs=paragraphs))
            continue
        add(spreads, dict(id=ident,kind=kind,path=path,
                          declarations=declared(node,"ItemTransform","PageCount")))
        def walk(n, parent=None):
            if n.tag == "Page":
                add(pages, dict(id=identity(n),spreadId=ident,name=n.get("Name"),
                                master=ref(n,"AppliedMaster"),
                                declarations=declared(n,"GeometricBounds","ItemTransform")))
            elif n.tag in ITEMS:
                item = identity(n)
                row = dict(id=item,kind=n.tag,spreadId=ident,parentItemId=parent,
                           objectStyle=ref(n,"AppliedObjectStyle"),
                           declarations=declared(n,"ItemTransform","Visible","Locked","ContentType"))
                if n.tag == "TextFrame":
                    row.update(storyId=ref(n,"ParentStory"),previous=ref(n,"PreviousTextFrame"),
                               next=ref(n,"NextTextFrame"))
                add(frames,row)
                parent=item
            elif n.tag == "Image":
                image_id=identity(n)
                # Link URIs may expose local filesystem paths or credentials.
                # Record only presence and link count, never the URI itself.
                add(media,dict(id=image_id,spreadId=ident,parentItemId=parent,
                               linkCount=len(n.findall("Link")),
                               declarations=declared(n,"ImageTypeName","ItemTransform")))
                return
            for child in n:
                if child.tag not in ("Properties","TextFramePreference"):
                    walk(child,parent)
        for child in node:
            walk(child)
    story_ids={s["id"] for s in stories}
    style_map={s["id"]:s for s in styles}
    spread_ids={s["id"] for s in spreads if s["kind"]=="MasterSpread"}
    declared_stories=design.get("StoryList")
    if declared_stories is not None:
        tokens=declared_stories.split()
        if len(tokens)!=len(set(tokens)) or set(tokens)!=story_ids:
            diagnostics.add("STORY_LIST_MISMATCH")
    if not styles:
        diagnostics.add("STYLE_RESOURCE_NOT_ASSESSED")
    def check_style(value,kind):
        if value and (value not in style_map or style_map[value]["kind"]!=kind):
            diagnostics.add("UNRESOLVED_OR_WRONG_STYLE_KIND")
    for s in styles:
        check_style(s["basedOn"],s["kind"])
        visited=set()
        current=s["id"]
        while current in style_map:
            if current in visited:
                diagnostics.add("STYLE_INHERITANCE_CYCLE")
                break
            visited.add(current)
            current=style_map[current]["basedOn"]
    for s in stories:
        for p in s["paragraphs"]:
            check_style(p["style"],"ParagraphStyle")
            for c in p["ranges"]:
                check_style(c["style"],"CharacterStyle")
    for p in pages:
        if p["master"] and p["master"] not in spread_ids:
            diagnostics.add("UNRESOLVED_MASTER_SPREAD")
    text_frames={f["id"]:f for f in frames if f["kind"]=="TextFrame"}
    for f in frames:
        check_style(f["objectStyle"],"ObjectStyle")
        if f["kind"]!="TextFrame":
            continue
        if f["storyId"] not in story_ids:
            diagnostics.add("UNRESOLVED_FRAME_STORY")
        for direction,reverse in (("next","previous"),("previous","next")):
            neighbor=f[direction]
            if neighbor is None:
                continue
            target=text_frames.get(neighbor)
            if target is None:
                diagnostics.add("UNRESOLVED_TEXT_FRAME_LINK")
            elif target[reverse]!=f["id"] or target["storyId"]!=f["storyId"]:
                diagnostics.add("INCONSISTENT_TEXT_FRAME_THREAD")
        visited=set()
        current=f["id"]
        while current in text_frames:
            if current in visited:
                diagnostics.add("TEXT_FRAME_THREAD_CYCLE")
                break
            visited.add(current)
            current=text_frames[current]["next"]
    report=dict(profile=PROFILE,format="idml",coverage="partial",sourceDigest=digest(data),
                designmapDigest=digest(initial["designmap.xml"]),domVersion=design.get("DOMVersion"),
                members=members,spreads=spreads,pages=pages,frames=frames,stories=stories,
                styles=styles,media=media,diagnostics=sorted(diagnostics))
    if len(json.dumps(report,ensure_ascii=True))>1000000:
        raise body.ReviewError("RESOURCE_LIMIT")
    return report


def compare(a,b):
    if any(x.get("profile")!=PROFILE for x in (a,b)):
        return dict(outcome="indeterminate",diagnostics=["INCOMPATIBLE_OBSERVATION_SCOPE"])
    fields=("domVersion","spreads","pages","frames","stories","styles","media")
    return dict(outcome="indeterminate",observedDifferences=[k for k in fields if a[k]!=b[k]],
                diagnostics=["PARTIAL_IDML_SCOPE"])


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
