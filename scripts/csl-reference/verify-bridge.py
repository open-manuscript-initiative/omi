"""Verify the exact bounded CSL bridge before passing it to the style engine."""
import base64
import importlib.util
import json
import sys
from pathlib import Path

spec=importlib.util.spec_from_file_location("bridge",Path(__file__).resolve().parents[1]/"run-exchange-csl-bibliography-bridge.py")
bridge=importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)

def main():
    try:
        cap=18*1024*1024
        raw=sys.stdin.buffer.read(cap+1)
        if len(raw)>cap:
            return 1
        data=json.loads(raw)
        if not isinstance(data,dict) or set(data)!=set(bridge.NAMES):
            return 1
        files={k:base64.b64decode(v,validate=True) for k,v in data.items()}
        bridge.reconstruct(files)
        print("OK")
        return 0
    except Exception:
        # Never include manuscript content or internal paths in diagnostics.
        return 1

if __name__=="__main__":
    sys.exit(main())
