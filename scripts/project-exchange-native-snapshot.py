"""Conservative six-format projection into the pinned exchange snapshot schema.

Local IDs identify observations, never assert cross-format identity. Whole
document coverage stays false. Selected-pair comparison requires explicit
correspondence, and cannot certify semantic equivalence.
"""
import hashlib
import importlib.util
import json
import sys
import unicodedata
from pathlib import Path


def load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


body = load("extract-exchange-body")
PROFILE = "urn:omi:profile:native-snapshot-projection:0.1.0"
FORMATS = ("docx", "odt", "jats", "html", "epub", "idml")
KINDS = {"p":"paragraph","blockquote":"quote","li":"list-item","td":"table-cell",
         "th":"table-cell","caption":"caption","figcaption":"caption",
         **{"h"+str(i):"heading" for i in range(1,7)}}
MAX = 256


def project(data, fmt):
    if fmt not in FORMATS:
        raise body.ReviewError("UNSUPPORTED_FORMAT")
    if not isinstance(data, bytes) or len(data) > body.MAX_BYTES:
        raise body.ReviewError("RESOURCE_LIMIT")
    blocks, provenance = [], []
    diagnostics = {"PARTIAL_PROJECTION", "ITEMS_AND_LINKS_NOT_PROJECTED",
                   "CROSS_FORMAT_IDENTITY_NOT_INFERRED"}
    total = 0
    def add(kind, text, lang, native, location, parent=None):
        nonlocal total
        if len(blocks) >= MAX or len(text) > body.MAX_TEXT or len(lang or "") > 256:
            raise body.ReviewError("RESOURCE_LIMIT")
        ident = "observation-" + str(len(blocks)+1)
        row = dict(id=ident,parentId=parent,kind=kind,text=text,language=lang or "und")
        origin = dict(id=ident,nativeId=native,location=location)
        total += len(json.dumps([row,origin],ensure_ascii=True))
        if total > 1000000:
            raise body.ReviewError("RESOURCE_LIMIT")
        blocks.append(row)
        provenance.append(origin)
        if not native:
            diagnostics.add("MISSING_NATIVE_BLOCK_ID")
        return ident

    try:
        if fmt in ("docx","odt","jats"):
            report = body.extract(data,fmt)
            diagnostics.update(report["diagnostics"])
            rows = report["snapshot"]["blocks"]
            translated = {b["id"]:"observation-"+str(i+1) for i,b in enumerate(rows)}
            for i,b in enumerate(rows):
                # The body extractor marks absent IDs with a synthetic prefix.
                # In the ambiguous case do not assert a native identity.
                native = b["id"] if not b["id"].startswith("unidentified-") else None
                parent = translated.get(b["parentId"])
                if b["parentId"] is not None and parent is None:
                    diagnostics.add("UNPROJECTED_PARENT")
                add(b["kind"],b["text"],b["language"],native,dict(blockIndex=i),parent)
        else:
            module = load("observe-exchange-"+fmt)
            try:
                report = module.observe(data)
            except module.body.ReviewError as exc:
                raise body.ReviewError(str(exc)) from None
            diagnostics.update(report["diagnostics"])
            if fmt == "html":
                for i,b in enumerate(report["blocks"]):
                    p=b["parentBlockIndex"]
                    if p is not None and not 0 <= p < i:
                        raise body.ReviewError("INVALID_PARENT_INDEX")
                    add(b["kind"],b["text"],b["language"],b["id"],dict(blockIndex=i),
                        blocks[p]["id"] if p is not None else None)
                diagnostics.add("SECTION_HIERARCHY_NOT_PROJECTED")
            elif fmt == "epub":
                documents={d["id"]:d for d in report["documents"]}
                diagnostics.add("EPUB_SECTION_AND_INLINE_HIERARCHY_NOT_PROJECTED")
                diagnostics.add("NESTED_LEXICAL_BLOCKS_MAY_OVERLAP")
                for i,ref in enumerate(report["spine"]):
                    # Non-linear resources are not part of this lexical sequence.
                    if ref["linear"]!="yes":
                        diagnostics.add("NONLINEAR_SPINE_NOT_PROJECTED")
                        continue
                    doc=documents.get(ref["idref"])
                    if doc is None:
                        diagnostics.add("MISSING_SPINE_DOCUMENT")
                        continue
                    for j,b in enumerate(doc["blocks"]):
                        add(KINDS[b["tag"]],b["text"],b["language"],b["id"],
                            dict(spineIndex=i,documentId=doc["id"],blockIndex=j))
            else:
                diagnostics.add("IDML_DECLARED_STORY_ORDER_ONLY")
                diagnostics.add("IDML_EFFECTIVE_LANGUAGE_AND_STYLES_NOT_PROJECTED")
                for i,s in enumerate(report["stories"]):
                    for j,p in enumerate(s["paragraphs"]):
                        # IDML style ranges are not stable block identities.
                        add("paragraph","".join(c["text"] for c in p["ranges"]),"und",None,
                            dict(storyIndex=i,storyId=s["id"],paragraphIndex=j))
    except body.ReviewError:
        raise
    if not blocks:
        diagnostics.add("NO_OBSERVED_BLOCKS")
    result=dict(profile=PROFILE,format=fmt,sourceDigest="sha256:"+hashlib.sha256(data).hexdigest(),
                diagnostics=sorted(diagnostics),provenance=provenance,
                snapshot=dict(profile=body.PROFILE,coverage=dict(blocks=False,items=False,links=False),
                              blocks=blocks,items=[],links=[]))
    if len(json.dumps(result,ensure_ascii=True))>1000000:
        raise body.ReviewError("RESOURCE_LIMIT")
    return result


def compare_selected(a,b,pairs,normalization="exact"):
    """Compare explicitly paired lexical observations, not a whole document."""
    if normalization not in ("exact","unicode-nfc"):
        raise body.ReviewError("UNKNOWN_NORMALIZATION")
    if any(x.get("profile")!=PROFILE for x in (a,b)):
        raise body.ReviewError("INCOMPATIBLE_OBSERVATION_SCOPE")
    if not isinstance(pairs,list) or not 1<=len(pairs)<=MAX:
        raise body.ReviewError("INVALID_CORRESPONDENCE")
    left={r["id"]:r for r in a["snapshot"]["blocks"]}
    right={r["id"]:r for r in b["snapshot"]["blocks"]}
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
        rows.append(dict(source=x,returned=y,text="equal" if norm(l["text"])==norm(r["text"]) else "different",
                         kind="equal" if l["kind"]==r["kind"] else "different",
                         language="unknown" if "und" in (l["language"],r["language"]) else
                         "equal" if l["language"]==r["language"] else "different"))
    return dict(outcome="indeterminate",normalization=normalization,observations=rows,
                unpairedSource=len(left)-len(seen_a),unpairedReturned=len(right)-len(seen_b),
                diagnostics=["EXPLICIT_CORRESPONDENCE_ONLY","PARTIAL_PROJECTION"])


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
