"""Restricted native note/reference observation, not a complete exchange proof."""
import json
import sys
from pathlib import Path
import importlib.util

_spec = importlib.util.spec_from_file_location("exchange_body", Path(__file__).with_name("extract-exchange-body.py"))
body = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(body)
W, W14, O, T, X = body.W, body.W14, body.O, body.T, body.X
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
MAX_RECORDS = 256


def observe(data, fmt):
    # Retain the existing archive/XML preflight and bind observations to source bytes.
    base = body.extract(data, fmt)
    records, calls = [], []
    diagnostics = {"PARTIAL_REFERENCE_SCOPE", "INLINE_OFFSET_NOT_ASSESSED",
                   "NOTE_FORMATTING_NOT_ASSESSED", "ASSETS_NOT_ASSESSED"}
    seen = set()
    text_total = 0

    def record(identifier, kind, value, language="und"):
        nonlocal text_total
        if not identifier:
            diagnostics.add("MISSING_ITEM_ID")
            return
        if identifier in seen:
            raise body.ReviewError("DUPLICATE_IDENTITY")
        seen.add(identifier)
        text_total += len(value)
        if (len(records) >= MAX_RECORDS or len(identifier) > 256 or
                len(language) > 256 or len(value) > body.MAX_TEXT or text_total > 1000000):
            raise body.ReviewError("RESOURCE_LIMIT")
        records.append(dict(id=identifier, kind=kind, text=value, language=language or "und"))

    def call(source, target, kind):
        if not source or not target:
            diagnostics.add("MISSING_REFERENCE_ID")
            return
        if len(calls) >= MAX_RECORDS or max(len(source), len(target)) > 256:
            raise body.ReviewError("RESOURCE_LIMIT")
        calls.append(dict(sourceId=source, targetId=target, kind=kind))

    def jtext(node):
        return "".join(node.itertext())

    if fmt == "docx":
        parts = body.package(data, ["word/document.xml"],
                             ["word/_rels/document.xml.rels", "word/footnotes.xml", "word/endnotes.xml"])
        root = body.xml(parts["word/document.xml"])
        rels = body.xml(parts["word/_rels/document.xml.rels"]) if "word/_rels/document.xml.rels" in parts else None
        for kind in ("footnote", "endnote"):
            name = kind + "s.xml"
            path = "word/" + name
            declared = [] if rels is None else [r for r in rels if r.tag == REL + "Relationship"
                                                 and r.get("Type") == REL_TYPE + kind + "s"]
            if declared and (len(declared) != 1 or declared[0].get("Target") != name or
                             declared[0].get("TargetMode", "Internal") != "Internal"):
                diagnostics.add("UNSUPPORTED_NOTE_RELATIONSHIP")
                continue
            if path in parts and not declared:
                diagnostics.add("UNDECLARED_NOTE_PART")
                continue
            if declared and path not in parts:
                diagnostics.add("MISSING_NOTE_PART")
                continue
            if path in parts:
                notes = body.xml(parts[path])
                if notes.tag != W + kind + "s":
                    raise body.ReviewError("INVALID_NOTE_ROOT")
                for n in notes:
                    if n.tag != W + kind:
                        diagnostics.add("UNSUPPORTED_NOTE_CONTENT")
                        continue
                    if n.get(W + "type") in ("separator", "continuationSeparator", "continuationNotice"):
                        continue
                    native = n.get(W + "id")
                    if n.get(W + "type", "normal") != "normal":
                        diagnostics.add("UNSUPPORTED_NOTE_TYPE")
                        continue
                    value = "\n".join("".join(t.text or "" for t in p.iter(W + "t"))
                                      for p in n.iter(W + "p"))
                    record(kind + ":" + native if native else None, kind, value)
        for p in root.iter(W + "p"):
            for kind in ("footnote", "endnote"):
                for ref in p.iter(W + kind + "Reference"):
                    native = ref.get(W + "id")
                    call(p.get(W14 + "paraId"), kind + ":" + native if native else None, kind)
        diagnostics.add("DOCX_BIBLIOGRAPHY_NOT_ASSESSED")
    elif fmt == "odt":
        parts = body.package(data, ["mimetype", "content.xml"])
        root = body.xml(parts["content.xml"])
        main = root.find(O + "body/" + O + "text")
        parents = {child: parent for parent in main.iter() for child in parent}
        for note in main.iter(T + "note"):
            ancestors = []
            ancestor = parents.get(note)
            while ancestor is not None:
                ancestors.append(ancestor)
                ancestor = parents.get(ancestor)
            if any(n.tag == T + "note" for n in ancestors):
                diagnostics.add("NESTED_NOTE_NOT_ASSESSED")
                continue
            p = next((n for n in ancestors if n.tag in (T + "p", T + "h")), None)
            kind = note.get(T + "note-class")
            if kind not in ("footnote", "endnote"):
                diagnostics.add("UNSUPPORTED_NOTE_TYPE")
                continue
            native = note.get(T + "id") or note.get(X + "id")
            nbody = note.find(T + "note-body")
            if nbody is None:
                diagnostics.add("MISSING_NOTE_BODY")
                continue
            value = "\n".join(jtext(n) for n in nbody.findall(T + "p"))
            identifier = kind + ":" + native if native else None
            record(identifier, kind, value, note.get(X + "lang", p.get(X + "lang", "und") if p is not None else "und"))
            call(p.get(X + "id") if p is not None else None, identifier, kind)
        diagnostics.add("ODT_BIBLIOGRAPHY_NOT_ASSESSED")
    elif fmt == "jats":
        root = body.xml(data)
        lang = root.get(X + "lang", "und")
        for node in root.iter("fn"):
            native = node.get("id")
            record("note:" + native if native else None, "note",
                   "\n".join(jtext(p) for p in node.findall("p")), node.get(X + "lang", lang))
        for node in root.iter("ref"):
            native = node.get("id")
            record("bibliography:" + native if native else None, "bibliography", jtext(node),
                   node.get(X + "lang", lang))
        main = root.find("body")
        for p in main.iter("p"):
            for x in p.iter("xref"):
                kind = {"fn": "note", "bibr": "bibliography"}.get(x.get("ref-type"))
                if not kind:
                    diagnostics.add("OTHER_XREF_NOT_ASSESSED")
                    continue
                targets = x.get("rid", "").split()
                if not targets:
                    diagnostics.add("MISSING_REFERENCE_ID")
                for target in targets:
                    call(p.get("id"), kind + ":" + target, kind)
    else:
        raise body.ReviewError("UNSUPPORTED_FORMAT")

    kinds = {r["id"]: r["kind"] for r in records}
    for c in calls:
        if kinds.get(c["targetId"]) != c["kind"]:
            diagnostics.add("UNRESOLVED_REFERENCE")
    return {
        "profile": "urn:omi:profile:native-reference-observation:0.1.0",
        "format": fmt,
        "sourceDigest": base["sourceDigest"],
        "coverage": "partial",
        "records": records,
        "calls": calls,
        "diagnostics": sorted(diagnostics),
    }


def compare_observations(a, b):
    """Compare observed records by native identity; never assert complete equivalence."""
    if (a.get("profile") != "urn:omi:profile:native-reference-observation:0.1.0"
            or b.get("profile") != a.get("profile") or a.get("format") != b.get("format")):
        return {"outcome": "indeterminate", "diagnostics": ["INCOMPATIBLE_OBSERVATION_SCOPE"]}
    def rows(o, key):
        return sorted(json.dumps(x, sort_keys=True, ensure_ascii=True) for x in o[key])
    differences = [key for key in ("records", "calls") if rows(a, key) != rows(b, key)]
    return {"outcome": "indeterminate", "observedDifferences": differences,
            "diagnostics": ["PARTIAL_REFERENCE_SCOPE"]}


def main():
    if len(sys.argv) != 3:
        print(json.dumps({"code": "USAGE"}))
        return 2
    try:
        with Path(sys.argv[2]).open("rb") as stream:
            data = stream.read(body.MAX_BYTES + 1)
        print(json.dumps(observe(data, sys.argv[1]), ensure_ascii=True))
        return 0
    except body.ReviewError as error:
        print(json.dumps({"code": str(error)}))
        return 1
    except OSError:
        print(json.dumps({"code": "INPUT_UNAVAILABLE"}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
