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

def main():
    try:
        cap=18*1024*1024
        raw=sys.stdin.buffer.read(cap+1)
        if len(raw)>cap:
            return 1
        data=json.loads(raw)
        if not isinstance(data,dict) or set(data) not in (set(bridge.NAMES),set(bridge.NAMES)|{"notes.json"}):
            return 1
        files={k:base64.b64decode(data[k],validate=True) for k in bridge.NAMES}
        bridge.reconstruct(files)
        if "notes.json" in data:
            try:
                indexes=note_indexes(base64.b64decode(data["notes.json"],validate=True),files)
            except Exception:
                print("INVALID_NOTE_CONTEXT",file=sys.stderr)
                return 1
            print(json.dumps(indexes))
        else:
            print("OK")
        return 0
    except Exception:
        # Never include manuscript content or internal paths in diagnostics.
        return 1

if __name__=="__main__":
    sys.exit(main())
