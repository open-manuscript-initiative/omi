"""Extend the restricted lexical projection with observed items and links.

No inferred correspondence, remote retrieval, or complete coverage claims.
Only digest-backed assets enter the shared asset value field.
"""
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
import importlib.util

_spec = importlib.util.spec_from_file_location("projection", Path(__file__).with_name("project-exchange-native-snapshot.py"))
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
body = base.body
PROFILE = "urn:omi:profile:native-item-link-projection:0.1.0"
NOTE_KINDS = {"footnote", "endnote", "note"}
DIGEST = re.compile(r"sha256:[a-f0-9]{64}")


def native_report(name, data, fmt, takes_format=True):
    observer = base.load(name)
    try:
        result = observer.observe(data, fmt) if takes_format else observer.observe(data)
    except observer.body.ReviewError as exc:
        raise body.ReviewError(str(exc)) from None
    return result


def native_source_counts(data, fmt):
    # The reference observer visits nested paragraphs too. Do not attach a
    # call to a projected block if its source ID is ambiguous in native XML.
    if fmt == "docx":
        root = body.xml(body.package(data, ["word/document.xml"])["word/document.xml"])
        key = body.W14 + "paraId"
    elif fmt == "odt":
        root = body.xml(body.package(data, ["content.xml"])["content.xml"])
        key = body.X + "id"
    else:
        root = body.xml(data)
        key = "id"
    return Counter(n.get(key) for n in root.iter() if n.get(key))


def project(data, fmt):
    report = base.project(data, fmt)
    snapshot = report["snapshot"]
    items, links = snapshot["items"], snapshot["links"]
    provenance = report["provenance"]
    diagnostics = set(report["diagnostics"])
    diagnostics.discard("ITEMS_AND_LINKS_NOT_PROJECTED")
    diagnostics.update({"PARTIAL_ITEM_LINK_PROJECTION", "INLINE_ANCHORS_NOT_PROJECTED",
                        "CONTRIBUTORS_NOT_PROJECTED", "ASSET_OWNER_LINKS_NOT_PROJECTED"})
    total = len(json.dumps(report, ensure_ascii=True))
    item_ids = {}
    block_ids = {}
    for p in provenance:
        native = p["nativeId"]
        if native:
            block_ids.setdefault(native, []).append(p["id"])
    block_set = {b["id"] for b in snapshot["blocks"]}

    def budget(row, limit, target):
        nonlocal total
        total += len(json.dumps(row, ensure_ascii=True))
        if len(target) >= limit or total > 1000000:
            raise body.ReviewError("RESOURCE_LIMIT")
        target.append(row)

    def add_item(kind, value, lang, native, location, register=False):
        if not isinstance(value,str) or len(value)>body.MAX_TEXT or len(lang or "")>256 or len(native or "")>256:
            raise body.ReviewError("RESOURCE_LIMIT")
        ident = "item-" + str(len(items)+1)
        budget(dict(id=ident,kind=kind,value=value,language=lang or "und"),base.MAX,items)
        budget(dict(id=ident,nativeId=native or None,location=location),base.MAX*2,provenance)
        if register:
            if not native or native in item_ids:
                raise body.ReviewError("DUPLICATE_OR_MISSING_ITEM_ID")
            item_ids[native] = (ident,kind)
        return ident

    def add_link(source, target, kind):
        if source is None or target is None or source not in block_set:
            diagnostics.add("UNPROJECTED_LINK_ENDPOINT")
            return
        budget(dict(**{"from":source,"to":target,"kind":kind}),base.MAX,links)

    def lookup_block(native,counts=None):
        values=block_ids.get(native,[])
        if len(values)!=1 or (counts is not None and counts[native]!=1):
            return None
        return values[0]

    def lookup_item(native,kind):
        value=item_ids.get(native)
        return value[0] if value and value[1]==kind else None

    def asset(native,digest,location):
        # Alt text is not evidence of the original binary asset. Do not emit
        # paths or URIs, including external targets with embedded credentials.
        if not isinstance(digest,str) or not DIGEST.fullmatch(digest):
            diagnostics.add("ASSET_BYTES_NOT_PROJECTED")
            return
        add_item("asset",digest,"und",native,location)

    if fmt in ("docx","odt","jats"):
        refs=native_report("observe-exchange-references",data,fmt)
        diagnostics.update(refs["diagnostics"])
        counts=native_source_counts(data,fmt)
        for i,r in enumerate(refs["records"]):
            kind="note" if r["kind"] in NOTE_KINDS else r["kind"]
            if kind not in ("note","bibliography"):
                diagnostics.add("UNSUPPORTED_ITEM_KIND")
                continue
            add_item(kind,r["text"],r["language"],r["id"],
                     dict(referenceIndex=i,nativeKind=r["kind"]),True)
        for c in refs["calls"]:
            kind="note" if c["kind"] in NOTE_KINDS else "citation"
            target_kind="note" if kind=="note" else "bibliography"
            add_link(lookup_block(c["sourceId"],counts),lookup_item(c["targetId"],target_kind),kind)
        media=native_report("observe-exchange-tables-media",data,fmt)
        diagnostics.update(media["diagnostics"])
        for i,a in enumerate(media["media"]):
            asset(a["nativeId"],a["digest"],dict(mediaIndex=i))
    elif fmt=="html":
        html=native_report("observe-exchange-html",data,fmt,False)
        diagnostics.update(html["diagnostics"])
        for i,r in enumerate(html["items"]):
            add_item(r["kind"],r["text"],r["language"],r["id"],
                     dict(referenceIndex=i,nativeKind=r["kind"]),True)
        # Parent-block indexes in the native report correspond exactly to
        # the lexical projection's order. Backlinks are out of schema scope.
        for c in html["links"]:
            i=c["sourceBlockIndex"]
            source=snapshot["blocks"][i]["id"] if isinstance(i,int) and 0<=i<len(snapshot["blocks"]) else None
            kind=c["kind"]
            if kind=="backlink":
                diagnostics.add("BACKLINK_NOT_PROJECTED")
                continue
            if kind=="cross-reference":
                target=lookup_block(c["targetId"])
            elif kind in ("note","citation"):
                target=lookup_item(c["targetId"],"note" if kind=="note" else "bibliography")
            else:
                diagnostics.add("UNSUPPORTED_LINK_KIND")
                continue
            add_link(source,target,kind)
        if html["media"]:
            diagnostics.add("ASSET_BYTES_NOT_PROJECTED")
    elif fmt=="epub":
        epub=native_report("observe-exchange-epub",data,fmt,False)
        diagnostics.update(epub["diagnostics"])
        for i,a in enumerate(epub["assets"]):
            asset(a["id"],a["digest"],dict(manifestAssetIndex=i))
        diagnostics.add("EPUB_NOTE_AND_LINK_OWNERSHIP_NOT_PROJECTED")
    else:
        diagnostics.add("IDML_NOTES_AND_MEDIA_NOT_PROJECTED")

    # The partial inventory cannot prove absence or whole-document equality.
    snapshot["coverage"] = dict(blocks=False,items=False,links=False)
    report["profile"]=PROFILE
    report["diagnostics"]=sorted(diagnostics)
    if len(json.dumps(report,ensure_ascii=True))>1000000:
        raise body.ReviewError("RESOURCE_LIMIT")
    return report


def compare_items(a,b,pairs,normalization="exact"):
    """Selected item comparisons; a digest match proves only observed bytes."""
    if normalization not in ("exact","unicode-nfc"):
        raise body.ReviewError("UNKNOWN_NORMALIZATION")
    if any(x.get("profile")!=PROFILE for x in (a,b)):
        raise body.ReviewError("INCOMPATIBLE_OBSERVATION_SCOPE")
    if not isinstance(pairs,list) or not 1<=len(pairs)<=base.MAX:
        raise body.ReviewError("INVALID_CORRESPONDENCE")
    left={r["id"]:r for r in a["snapshot"]["items"]}
    right={r["id"]:r for r in b["snapshot"]["items"]}
    seen_a,seen_b=set(),set()
    rows=[]
    def norm(value):
        return unicodedata.normalize("NFC",value) if normalization=="unicode-nfc" else value
    for pair in pairs:
        if (not isinstance(pair,dict) or set(pair)!={"source","returned"} or
                not all(isinstance(v,str) for v in pair.values())):
            raise body.ReviewError("INVALID_CORRESPONDENCE")
        x,y=pair["source"],pair["returned"]
        if x not in left or y not in right or x in seen_a or y in seen_b:
            raise body.ReviewError("INVALID_CORRESPONDENCE")
        seen_a.add(x)
        seen_b.add(y)
        l,r=left[x],right[y]
        rows.append(dict(source=x,returned=y,
                         kind="equal" if l["kind"]==r["kind"] else "different",
                         value="unknown" if l["kind"]!=r["kind"] else
                         "equal" if norm(l["value"])==norm(r["value"]) else "different",
                         language="unknown" if "und" in (l["language"],r["language"]) else
                         "equal" if l["language"]==r["language"] else "different"))
    return dict(outcome="indeterminate",normalization=normalization,observations=rows,
                unpairedSource=len(left)-len(seen_a),unpairedReturned=len(right)-len(seen_b),
                diagnostics=["EXPLICIT_CORRESPONDENCE_ONLY","PARTIAL_ITEM_LINK_PROJECTION"])


def main():
    if len(sys.argv)!=3:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        with Path(sys.argv[2]).open("rb") as stream:
            print(json.dumps(project(stream.read(body.MAX_BYTES+1),sys.argv[1]),ensure_ascii=True))
        return 0
    except body.ReviewError as error:
        print(json.dumps({"code":str(error)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_UNAVAILABLE"}))
        return 1


if __name__=="__main__":
    sys.exit(main())
