"""Read-only Mendeley Cite v3 SDT inventory and restricted CSL projection."""
import base64
import binascii
import copy
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE=Path(__file__).parent
spec=importlib.util.spec_from_file_location("normalization",HERE/"run-exchange-docx-citation-manager-normalization.py")
normalization=importlib.util.module_from_spec(spec)
spec.loader.exec_module(normalization)
inventory=normalization.inventory
body=inventory.body
W,W14,CT=body.W,body.W14,body.CT
WE="{http://schemas.microsoft.com/office/webextensions/webextension/2010/11}"
PROFILE="urn:omi:profile:reference-docx-mendeley-cite-v3-normalization:0.1.0"
INV_PROFILE="urn:omi:profile:reference-docx-mendeley-cite-v3-inventory:0.1.0"
PREFIX="MENDELEY_CITATION_v3_"
PART="word/document.xml"
EXT="word/webextensions/webextension1.xml"
MANAGER="mendeley-cite-v3"
BLOCKERS={"OTHER_CONTENT_CONTROL_NOT_INTERPRETED","UNSUPPORTED_MENDELEY_CITATION_VERSION",
          "MENDELEY_WEBEXTENSION_TAG_MISMATCH","MENDELEY_BIBLIOGRAPHY_NOT_MAPPED",
          "MENDELEY_NOTE_PART_NOT_SCANNED","MENDELEY_UNSUPPORTED_INLINE_NOT_SCANNED",
          "MENDELEY_UNSUPPORTED_CONTROL_LOCATION","MENDELEY_MANUAL_OVERRIDE_OR_EDIT_UNMAPPED"}

def fail(code):
    raise body.ReviewError(code)

def parse_tag(tag):
    if not isinstance(tag,str) or not tag.startswith(PREFIX):
        fail("INVALID_MENDELEY_TAG")
    value=tag[len(PREFIX):]
    if not value or len(value)>350000 or not re.fullmatch(r"[A-Za-z0-9+/]+={0,2}",value):
        fail("INVALID_MENDELEY_BASE64")
    try:
        raw=base64.b64decode(value+"="*((-len(value))%4),validate=True)
        canonical=base64.b64encode(raw).decode("ascii")
        if value not in (canonical,canonical.rstrip("=")) or len(raw)>inventory.MAX_FIELD:
            fail("INVALID_MENDELEY_BASE64")
        code=raw.decode("utf-8",errors="strict")
    except (UnicodeError,binascii.Error):
        fail("INVALID_MENDELEY_BASE64")
    # Reuse the inert JSON/identity validation, not the legacy producer label.
    parsed=inventory.parse_field("ADDIN CSL_CITATION "+code)
    if parsed is None:
        fail("INVALID_MENDELEY_TAG")
    # A tag must consist of JSON alone, not a legacy Word field switch.
    try:
        direct=json.loads(code,object_pairs_hook=inventory.unique,
                          parse_constant=lambda _:fail("INVALID_CITATION_JSON"))
    except (ValueError,RecursionError):
        fail("INVALID_CITATION_JSON")
    if direct!=parsed[1]:
        fail("INVALID_CITATION_JSON")
    return direct,canonical.rstrip("=")

def control_tag(node):
    props=node.findall(W+"sdtPr")
    contents=node.findall(W+"sdtContent")
    if len(props)!=1 or len(contents)!=1:
        fail("INVALID_CONTENT_CONTROL")
    tags=props[0].findall(W+"tag")
    if len(tags)!=1 or not tags[0].get(W+"val"):
        return "",contents[0]
    return tags[0].get(W+"val"),contents[0]

def visible(content,block=False):
    runs=[]
    if block:
        for p in content:
            if p.tag!=W+"p" or any(n.tag not in (W+"pPr",W+"r") for n in p):
                fail("UNSUPPORTED_MENDELEY_BIBLIOGRAPHY_CONTENT")
            runs.append("".join(inventory.plain_run(n) for n in p if n.tag==W+"r"))
        return "\n".join(runs)
    if any(n.tag!=W+"r" for n in content):
        fail("UNSUPPORTED_MENDELEY_CONTROL_CONTENT")
    return "".join(inventory.plain_run(n) for n in content)

def web_inventory(parts):
    if EXT not in parts:
        return None
    root=body.xml(parts[EXT])
    if root.tag!=WE+"webextension":
        fail("INVALID_WEBEXTENSION_ROOT")
    values=[n.get("value") for n in root.iter(WE+"property") if n.get("name")=="MENDELEY_CITATIONS"]
    if not values:
        return None
    if len(values)!=1 or not isinstance(values[0],str) or len(values[0])>body.MAX_BYTES:
        fail("INVALID_MENDELEY_WEBEXTENSION")
    try:
        rows=json.loads(values[0],object_pairs_hook=inventory.unique,
                        parse_constant=lambda _:fail("INVALID_CITATION_JSON"))
    except (ValueError,RecursionError):
        fail("INVALID_MENDELEY_WEBEXTENSION")
    inventory.bounded_json(rows)
    if not isinstance(rows,list) or len(rows)>inventory.MAX_CALLS:
        fail("INVALID_MENDELEY_WEBEXTENSION")
    keys=[]
    for row in rows:
        if not isinstance(row,dict):
            fail("INVALID_MENDELEY_WEBEXTENSION")
        _,key=parse_tag(row.get("citationTag"))
        keys.append(key)
    if len(set(keys))!=len(keys):
        fail("DUPLICATE_MENDELEY_WEBEXTENSION_TAG")
    return rows,keys

def neutral_project(payload,label):
    """Only proven inactive v3 options may be removed from a rendering copy."""
    result=copy.deepcopy(payload)
    if result.get("isEdited") is False:
        result.pop("isEdited")
    override=result.get("manualOverride")
    if isinstance(override,dict) and set(override)=={"isManuallyOverridden","citeprocText","manualOverrideText"} and override["isManuallyOverridden"] is False and override["manualOverrideText"]=="" and override["citeprocText"]==label:
        result.pop("manualOverride")
    for item in result["citationItems"]:
        for key in ("isTemporary","suppress-author","author-only","composite"):
            if item.get(key) is False:
                item.pop(key)
        for key in ("prefix","suffix"):
            if item.get(key)=="":
                item.pop(key)
    return result

def scan(data):
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    parts=body.package(data,("[Content_Types].xml",PART),(EXT,"word/footnotes.xml","word/endnotes.xml"))
    types=body.xml(parts["[Content_Types].xml"])
    if types.tag!=CT+"Types" or not any(n.get("PartName")=="/"+PART and n.get("ContentType")==body.DOCX_TYPE for n in types.findall(CT+"Override")):
        fail("INVALID_PACKAGE_TYPE")
    root=body.xml(parts[PART])
    main=root.find(W+"body")
    if root.tag!=W+"document" or main is None:
        fail("INVALID_DOCUMENT_ROOT")
    diagnostics={"RESTRICTED_MENDELEY_CITE_V3_INVENTORY_ONLY","NO_FIELD_EXECUTION_OR_NETWORK_LOOKUP",
                 "NATIVE_APPLICATION_VALIDATION_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED"}
    if "word/footnotes.xml" in parts or "word/endnotes.xml" in parts:
        diagnostics.add("MENDELEY_NOTE_PART_NOT_SCANNED")
    web=web_inventory(parts)
    paragraphs,calls,candidates,bibliographies=[],[],[],[]
    tags=set()
    observed={}
    total=0

    def scan_control(node,loc,offset):
        tag,content=control_tag(node)
        if tag=="MENDELEY_BIBLIOGRAPHY":
            diagnostics.add("MENDELEY_BIBLIOGRAPHY_NOT_MAPPED")
            bibliographies.append(dict(**loc,cachedText=visible(content,block=all(n.tag==W+"p" for n in content))))
            return ""
        if not tag.startswith(PREFIX):
            diagnostics.add("UNSUPPORTED_MENDELEY_CITATION_VERSION" if tag.startswith("MENDELEY_CITATION") else "OTHER_CONTENT_CONTROL_NOT_INTERPRETED")
            return ""
        payload,key=parse_tag(tag)
        if key in tags:
            fail("DUPLICATE_MENDELEY_CITATION_TAG")
        tags.add(key)
        label=visible(content)
        if not label or len(label)>body.MAX_TEXT:
            fail("INVALID_CACHED_CITATION_LABEL")
        projected=neutral_project(payload,label)
        if "isEdited" in projected or "manualOverride" in projected:
            diagnostics.add("MENDELEY_MANUAL_OVERRIDE_OR_EDIT_UNMAPPED")
        calls.append(dict(**loc,offset=offset,fieldKind="content-control-v3",manager=MANAGER,cachedLabel=label,
                          instructionDigest=inventory.digest(tag.encode("utf-8")),payload=payload))
        if len(calls)>inventory.MAX_CALLS:
            fail("RESOURCE_LIMIT")
        return ""

    ordinal=0
    for p in main:
        if p.tag==W+"sectPr":
            continue
        if p.tag==W+"sdt":
            tag,content=control_tag(p)
            if tag=="MENDELEY_BIBLIOGRAPHY":
                scan_control(p,dict(part=PART,noteId=None,paragraphOrdinal=None,nativeParagraphId=None),0)
            else:
                # A block SDT cannot be attached to a preceding paragraph
                # without inventing its anchor. Preserve it as evidence.
                diagnostics.add("MENDELEY_UNSUPPORTED_CONTROL_LOCATION")
                if tag.startswith(PREFIX) and len(content)==1 and content[0].tag==W+"p":
                    ordinal+=1
                    loc=dict(part=PART,noteId=None,paragraphOrdinal=ordinal,nativeParagraphId=content[0].get(W14+"paraId"))
                    payload,key=parse_tag(tag)
                    if key in tags:
                        fail("DUPLICATE_MENDELEY_CITATION_TAG")
                    tags.add(key)
                    label=visible(content,block=True)
                    if not label or len(label)>body.MAX_TEXT:
                        fail("INVALID_CACHED_CITATION_LABEL")
                    paragraphs.append(dict(**loc,text=""))
                    calls.append(dict(**loc,offset=0,fieldKind="block-content-control-v3",manager=MANAGER,cachedLabel=label,
                                      instructionDigest=inventory.digest(tag.encode("utf-8")),payload=payload))
            continue
        if p.tag!=W+"p":
            diagnostics.add("UNSUPPORTED_BLOCK_NOT_SCANNED")
            continue
        ordinal+=1
        loc=dict(part=PART,noteId=None,paragraphOrdinal=ordinal,nativeParagraphId=p.get(W14+"paraId"))
        text=[]
        if any(n.tag not in (W+"pPr",W+"r",W+"sdt",W+"bookmarkStart",W+"bookmarkEnd",W+"proofErr") for n in p):
            diagnostics.add("MENDELEY_UNSUPPORTED_INLINE_NOT_SCANNED")
            continue
        for n in p:
            if n.tag==W+"r":
                text.append(inventory.plain_run(n))
            elif n.tag==W+"sdt":
                scan_control(n,loc,sum(map(len,text)))
        value="".join(text)
        total+=len(value)
        if len(value)>body.MAX_TEXT or total>1000000 or len(paragraphs)>=256:
            fail("RESOURCE_LIMIT")
        paragraphs.append(dict(**loc,text=value))
    if web is not None and set(web[1])!=tags:
        diagnostics.add("MENDELEY_WEBEXTENSION_TAG_MISMATCH")
    if len(calls)>inventory.MAX_CALLS or len(paragraphs)>256:
        fail("RESOURCE_LIMIT")
    for i,c in enumerate(calls,1):
        c["occurrenceOrdinal"]=i
        for j,item in enumerate(c["payload"]["citationItems"],1):
            if len(candidates)>=inventory.MAX_ITEMS:
                fail("RESOURCE_LIMIT")
            ident=item["id"]
            record=item.get("itemData")
            fingerprint=inventory.digest(inventory.dump(record)) if record is not None else None
            if record is None:
                diagnostics.add("MISSING_EMBEDDED_ITEM_DATA")
            else:
                copies=observed.setdefault((type(ident).__name__,ident),set())
                copies.add(fingerprint)
                if len(copies)>1:
                    diagnostics.add("CONFLICTING_EMBEDDED_ITEM_DATA")
            candidates.append(dict(occurrenceOrdinal=i,itemOrdinal=j,manager=MANAGER,sourceId=ident,
                                   itemDataPresent=record is not None,itemDataDigest=fingerprint))
    result=dict(profile=INV_PROFILE,outcome="indeterminate",coverage="incomplete",
                sourceDigest=inventory.digest(data),paragraphs=paragraphs,citations=calls,
                itemCandidates=candidates,bibliographies=bibliographies,
                webextensionInventory=None if web is None else web[0],diagnostics=sorted(diagnostics))
    inventory.dump(result)
    return result

def run(source,paragraph_language,record_language=None):
    return normalization.normalize_inventory(scan(source),paragraph_language,record_language,
        body_part=PART,profile=PROFILE,extra_blockers=BLOCKERS,payload_projector=neutral_project,
        diagnostics=["RESTRICTED_MENDELEY_CITE_V3_BODY_NORMALIZATION_ONLY","SOURCE_INVENTORY_RETAINED",
                     "NEUTRAL_OPTIONS_REMOVED_ONLY_IN_RENDERING_COPY","GENERATED_IDENTIFIERS_NOT_PERSISTENT",
                     "NO_ACTIVE_EXPORT_OR_LIBRARY_SYNC","WEBEXTENSION_NOT_ACTIVATED",
                     "NATIVE_APPLICATION_VALIDATION_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED"])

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
