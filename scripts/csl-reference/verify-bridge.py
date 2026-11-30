"""Verify the exact bounded CSL bridge before passing it to the style engine."""
import base64
import importlib.util
import json
import sys
from pathlib import Path

spec=importlib.util.spec_from_file_location("bridge",Path(__file__).resolve().parents[1]/"run-exchange-csl-bibliography-bridge.py")
bridge=importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)

NOTE_PROFILE="urn:omi:profile:reference-csl-note-context:0.1.0"

def note_indexes(raw,files):
    """Validate explicit note sequence against the unchanged bridge bytes."""
    if len(raw)>65536:
        raise ValueError("limit")
    ctx=bridge.load(raw)
    if not isinstance(ctx,dict) or set(ctx)!={"profile","contextDigest","citationsDigest","notes"} or ctx["profile"]!=NOTE_PROFILE:
        raise ValueError("profile")
    if ctx["contextDigest"]!=bridge.ref.digest(files["context.json"]) or ctx["citationsDigest"]!=bridge.ref.digest(files["citations.json"]):
        raise ValueError("binding")
    clusters=bridge.load(files["citations.json"])
    rows=ctx["notes"]
    if not isinstance(rows,list) or len(rows)!=len(clusters):
        raise ValueError("inventory")
    indexes=[]
    for row,cluster in zip(rows,clusters):
        if not isinstance(row,dict) or set(row)!={"citationID","noteIndex"} or row["citationID"]!=cluster["citationID"]:
            raise ValueError("identity")
        n=row["noteIndex"]
        if type(n) is not int or not 1<=n<=1000000 or (indexes and n<indexes[-1]):
            raise ValueError("order")
        indexes.append(n)
    return indexes

OPTIONS_PROFILE="urn:omi:profile:reference-csl-citation-options:0.1.0"
# Deliberately bounded subset of CSL citation-item locator labels.
LABELS={"book","chapter","column","figure","folio","issue","line","note","page",
        "paragraph","part","section","table","verse","volume"}
OPTION_KEYS={"locator","label","prefix","suffix"}
OPTIONS_MAX=512*1024

def option_text(value,limit,trim=False):
    if (not isinstance(value,str) or not value.strip() or len(value)>limit
            or (trim and value!=value.strip())
            or any(ord(c)<32 or 127<=ord(c)<=159 or 0xD800<=ord(c)<=0xDFFF
                   or ord(c) in (0xFFFE,0xFFFF) or c in "<>" for c in value)):
        raise ValueError("text")
    return value

def citation_options(raw,files):
    """Validate all per-item options against the original bridge inventory."""
    if len(raw)>OPTIONS_MAX:
        raise ValueError("limit")
    ctx=bridge.load(raw)
    if not isinstance(ctx,dict) or set(ctx)!={"profile","itemsDigest","contextDigest","citationsDigest","citations"} or ctx["profile"]!=OPTIONS_PROFILE:
        raise ValueError("profile")
    for key,name in (("itemsDigest","items.json"),("contextDigest","context.json"),("citationsDigest","citations.json")):
        if ctx[key]!=bridge.ref.digest(files[name]):
            raise ValueError("binding")
    clusters=bridge.load(files["citations.json"])
    rows=ctx["citations"]
    if not isinstance(rows,list) or len(rows)!=len(clusters):
        raise ValueError("inventory")
    result=[]
    for row,cluster in zip(rows,clusters):
        if not isinstance(row,dict) or set(row)!={"citationID","items"} or row["citationID"]!=cluster["citationID"]:
            raise ValueError("identity")
        items=row["items"]
        original=cluster["citationItems"]
        if not isinstance(items,list) or len(items)!=len(original):
            raise ValueError("item inventory")
        options=[]
        for item,source in zip(items,original):
            if not isinstance(item,dict) or set(item)!={"id","options"} or item["id"]!=source["id"]:
                raise ValueError("item identity")
            fields=item["options"]
            if not isinstance(fields,dict) or set(fields)-OPTION_KEYS or ("locator" in fields)!=("label" in fields):
                raise ValueError("fields")
            if "label" in fields:
                if not isinstance(fields["label"],str) or fields["label"] not in LABELS:
                    raise ValueError("label")
                option_text(fields["locator"],256,trim=True)
            for key in ("prefix","suffix"):
                if key in fields:
                    option_text(fields[key],512)
            options.append(fields)
        result.append(options)
    return result

def main():
    try:
        cap=18*1024*1024
        raw=sys.stdin.buffer.read(cap+1)
        if len(raw)>cap:
            return 1
        data=json.loads(raw)
        if not isinstance(data,dict) or not set(bridge.NAMES)<=set(data)<=set(bridge.NAMES)|{"notes.json","citation-options.json"}:
            return 1
        files={k:base64.b64decode(data[k],validate=True) for k in bridge.NAMES}
        bridge.reconstruct(files)
        indexes=None
        if "notes.json" in data:
            try:
                indexes=note_indexes(base64.b64decode(data["notes.json"],validate=True),files)
            except Exception:
                print("INVALID_NOTE_CONTEXT",file=sys.stderr)
                return 1
        if "citation-options.json" in data:
            try:
                options=citation_options(base64.b64decode(data["citation-options.json"],validate=True),files)
            except Exception:
                print("INVALID_CITATION_OPTIONS",file=sys.stderr)
                return 1
            print(json.dumps(dict(noteIndexes=indexes,citationOptions=options),ensure_ascii=True,separators=(",",":")))
        elif indexes is not None:
            print(json.dumps(indexes))
        else:
            print("OK")
        return 0
    except Exception:
        # Never include manuscript content or internal paths in diagnostics.
        return 1

if __name__=="__main__":
    sys.exit(main())
