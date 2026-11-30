"""Legacy Mendeley ODT citation ranges; separate producer identity and inert evidence."""
import copy
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE=Path(__file__).parent
spec=importlib.util.spec_from_file_location("odt_ranges",HERE/"run-exchange-odt-zotero-normalization.py")
odt=importlib.util.module_from_spec(spec)
spec.loader.exec_module(odt)
normalization=odt.normalization
inventory=odt.inventory
body=odt.body
PROFILE="urn:omi:profile:reference-odt-mendeley-legacy-normalization:0.1.0"
INV_PROFILE="urn:omi:profile:reference-odt-mendeley-legacy-inventory:0.1.0"
MANAGER="mendeley-legacy-odt-compatible"
BOOK=re.compile(r"Mendeley_Bookmark_[A-Za-z0-9]{10}")
CHUNK=re.compile(r"(Mendeley_Bookmark_[A-Za-z0-9]{10})_([1-9][0-9]{0,3})")
PREFIXES=("ADDIN CSL_CITATION ","CSL_CITATION ")
# Earlier Mendeley field names without embedded JSON are not interpreted.
# A prefixed legacy field may embed CSL JSON after its old identity token.
LEGACY=re.compile(r"(?:Mendeley Citation|Mendeley Edited Citation)(?:[A-Za-z0-9{}_.;:-]{1,256})? CSL_CITATION ([\s\S]+)")
RND=re.compile(r"([\s\S]+) RND[A-Za-z0-9]{10}")

def fail(code):
    raise body.ReviewError(code)

def properties(parts):
    return odt.properties(parts,"Mendeley_Bookmark_",CHUNK)

def field_payload(name,kind,props,used):
    if kind=="bookmark" and BOOK.fullmatch(name):
        if name not in props:
            fail("MISSING_MENDELEY_BOOKMARK_PROPERTY")
        chunks=props[name]
        code="".join(chunks[i] for i in range(1,len(chunks)+1))
        used.add(name)
    elif kind=="bookmark":
        if name.startswith("Mendeley_Bookmark_"):
            fail("INVALID_MENDELEY_BOOKMARK_NAME")
        # No guessing of inline bookmark names or copied suffixes.
        return None
    else:
        if not name.startswith(PREFIXES+("Mendeley Citation","Mendeley Edited Citation")):
            return None
        match=RND.fullmatch(name)
        if not match:
            # Independently documented bare CSL mark representation.
            if name.startswith("CSL_CITATION "):
                code=name
            else:
                fail("INVALID_MENDELEY_REFERENCE_MARK")
        else:
            code=match.group(1)
    raw=None
    for prefix in PREFIXES:
        if code.startswith(prefix):
            raw=code[len(prefix):]
            break
    if raw is None:
        match=LEGACY.fullmatch(code)
        if match:
            raw=match.group(1)
        elif kind=="bookmark" and code.startswith(("Mendeley Bibliography","CSL_BIBLIOGRAPHY")):
            return None
        else:
            fail("UNSUPPORTED_MENDELEY_LEGACY_CODE")
    # Only complete JSON is accepted, not Word switches or trailing code.
    try:
        payload=json.loads(raw,object_pairs_hook=inventory.unique,
                           parse_constant=lambda _:fail("INVALID_CITATION_JSON"))
    except (ValueError,RecursionError):
        fail("INVALID_CITATION_JSON")
    parsed=inventory.parse_field("ADDIN CSL_CITATION "+raw)
    if parsed is None or parsed[1]!=payload:
        fail("INVALID_CITATION_JSON")
    flags=("MENDELEY_EDITED_CITATION_UNMAPPED",) if code.startswith("Mendeley Edited Citation") else ()
    return payload,inventory.digest(code.encode("utf-8")),*flags

def neutral_project(payload,label):
    # Original manager properties stay in the source inventory.
    result=copy.deepcopy(payload)
    ext=result.get("mendeley")
    # A narrowly recognized cache-only extension may be dropped from the
    # rendering copy when every cached form agrees with actual visible text.
    if isinstance(ext,dict) and set(ext)=={"formattedCitation","plainTextFormattedCitation","previouslyFormattedCitation"} and all(
            isinstance(v,str) and v==label for v in ext.values()):
        result.pop("mendeley")
    return result

def scan(data):
    return odt.scan_ranges(data,property_reader=properties,field_reader=field_payload,
        manager=MANAGER,profile=INV_PROFILE,inventory_diagnostic="RESTRICTED_ODT_MENDELEY_LEGACY_INVENTORY_ONLY",
        orphan_diagnostic="ORPHAN_MENDELEY_BOOKMARK_PROPERTY")

def run(source,paragraph_language,record_language=None):
    return normalization.normalize_inventory(scan(source),paragraph_language,record_language,
        body_part=odt.PART,profile=PROFILE,extra_blockers={"OTHER_ODT_MARK_NOT_INTERPRETED",
            "ORPHAN_MENDELEY_BOOKMARK_PROPERTY","ODT_NOTE_PLACEMENT_UNVERIFIED","MENDELEY_EDITED_CITATION_UNMAPPED"},
        payload_projector=neutral_project,
        diagnostics=["RESTRICTED_ODT_MENDELEY_LEGACY_BODY_NORMALIZATION_ONLY","SOURCE_INVENTORY_RETAINED",
                     "CACHE_ONLY_EXTENSION_PROJECTED_ONLY_WHEN_EXACT","GENERATED_IDENTIFIERS_NOT_PERSISTENT",
                     "NATIVE_NOTE_ORDER_NOT_ESTABLISHED","NO_ACTIVE_EXPORT_OR_LIBRARY_SYNC",
                     "MODERN_MENDELEY_CITE_NOT_AN_ODT_PROFILE","STUDIO_ADAPTER_NOT_TESTED"])

def main():
    if len(sys.argv) not in (4,5):
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        with Path(sys.argv[1]).open("rb") as stream:
            source=stream.read(body.MAX_BYTES+1)
        report,files=run(source,sys.argv[3],sys.argv[4] if len(sys.argv)==5 else None)
        out=Path(sys.argv[2])
        out.mkdir()
        for name,raw in files.items():
            with (out/name).open("xb") as stream:
                stream.write(raw)
        with (out/"report.json").open("xb") as stream:
            stream.write(inventory.dump(report))
        print(json.dumps({"profile":PROFILE,"bridgeReady":report["bridgeReady"],"blockerCount":len(report["blockers"])}))
        return 0 if report["bridgeReady"] else 1
    except body.ReviewError as exc:
        print(json.dumps({"code":str(exc)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
