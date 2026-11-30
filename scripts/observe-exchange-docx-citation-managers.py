"""Read-only, bounded DOCX citation field inventory; never executes fields."""
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

spec=importlib.util.spec_from_file_location("body",Path(__file__).with_name("extract-exchange-body.py"))
body=importlib.util.module_from_spec(spec)
spec.loader.exec_module(body)
W,W14,CT=body.W,body.W14,body.CT
PROFILE="urn:omi:profile:reference-docx-citation-manager-inventory:0.1.0"
PREFIXES=(("ADDIN ZOTERO_ITEM CSL_CITATION","zotero"),
          ("ADDIN CSL_CITATION","mendeley-legacy-compatible"))
PARTS=("word/document.xml","word/footnotes.xml","word/endnotes.xml")
MAX_FIELD=256*1024
MAX_CALLS=256
MAX_ITEMS=256

def fail(code):
    raise body.ReviewError(code)

def digest(raw):
    return "sha256:"+hashlib.sha256(raw).hexdigest()

def dump(value):
    try:
        raw=json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    except (ValueError,TypeError,RecursionError):
        fail("INVALID_CITATION_JSON")
    if len(raw)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    return raw

def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result:
            fail("DUPLICATE_JSON_MEMBER")
        result[k]=v
    return result

def bounded_json(value):
    stack=[(value,1)]
    count=0
    while stack:
        node,depth=stack.pop()
        count+=1
        if depth>32 or count>16000:
            fail("RESOURCE_LIMIT")
        if isinstance(node,dict):
            stack.extend((v,depth+1) for v in node.values())
        elif isinstance(node,list):
            stack.extend((v,depth+1) for v in node)
        elif isinstance(node,str):
            if len(node)>65536 or any(0xD800<=ord(c)<=0xDFFF for c in node):
                fail("INVALID_CITATION_JSON")
        elif type(node) not in (int,float,bool,type(None)):
            fail("INVALID_CITATION_JSON")
    dump(value)

def identity(value):
    if type(value) is int and abs(value)<=9007199254740991:
        return value
    if isinstance(value,str) and 1<=len(value)<=512 and value==value.strip() and not any(ord(c)<32 for c in value):
        return value
    fail("INVALID_CITATION_ITEM_ID")

def parse_field(instruction):
    if len(instruction)>MAX_FIELD:
        fail("RESOURCE_LIMIT")
    code=instruction.strip()
    for prefix,vendor in PREFIXES:
        if code==prefix or code.startswith(prefix+" "):
            raw=code[len(prefix):].lstrip()
            try:
                payload,end=json.JSONDecoder(object_pairs_hook=unique,parse_constant=lambda _:fail("INVALID_CITATION_JSON")).raw_decode(raw)
            except (ValueError,RecursionError) as exc:
                if isinstance(exc,body.ReviewError):
                    raise
                fail("INVALID_CITATION_JSON")
            if raw[end:].strip() not in ("",r"\* MERGEFORMAT"):
                fail("UNSUPPORTED_FIELD_SWITCH")
            bounded_json(payload)
            if not isinstance(payload,dict) or not isinstance(payload.get("citationItems"),list) or not 1<=len(payload["citationItems"])<=16:
                fail("INVALID_CITATION_GROUP")
            if "citationID" in payload:
                identity(payload["citationID"])
            for item in payload["citationItems"]:
                if not isinstance(item,dict) or "id" not in item:
                    fail("INVALID_CITATION_ITEM")
                identity(item["id"])
                if "itemData" in item:
                    data=item["itemData"]
                    if not isinstance(data,dict):
                        fail("INVALID_CITATION_ITEM_DATA")
                    if "id" in data:
                        identity(data["id"])
                if "uris" in item and (not isinstance(item["uris"],list) or len(item["uris"])>32 or
                        not all(isinstance(uri,str) and 1<=len(uri)<=4096 for uri in item["uris"])):
                    fail("INVALID_CITATION_URI")
            return vendor,payload
    return None

def plain_run(run):
    result=[]
    for n in run:
        if n.tag==W+"rPr":
            continue
        if n.tag==W+"t" and not len(n):
            result.append(n.text or "")
        elif n.tag==W+"tab":
            result.append("\t")
        elif n.tag in (W+"br",W+"cr") and n.get(W+"type","textWrapping")=="textWrapping":
            result.append("\n")
        elif n.tag in (W+"footnoteRef",W+"endnoteRef",W+"footnoteReference",W+"endnoteReference"):
            # A note marker is not a body-text code point in this profile.
            continue
        else:
            fail("UNSUPPORTED_RUN_CONTENT")
    return "".join(result)

def scan_paragraph(p,location,diagnostics):
    text=[]
    calls=[]
    field=None
    def emit(code,label,kind):
        parsed=parse_field(code)
        if parsed is None:
            diagnostics.add("OTHER_WORD_FIELDS_NOT_INTERPRETED")
            text.append(label)
            return
        vendor,payload=parsed
        if not label or len(label)>body.MAX_TEXT:
            fail("INVALID_CACHED_CITATION_LABEL")
        calls.append(dict(**location,offset=sum(map(len,text)),fieldKind=kind,manager=vendor,
                          cachedLabel=label,instructionDigest=digest(code.encode("utf-8")),payload=payload))
        if len(calls)>MAX_CALLS:
            fail("RESOURCE_LIMIT")
    for node in p:
        if node.tag in (W+"pPr",W+"bookmarkStart",W+"bookmarkEnd",W+"proofErr"):
            if field is not None and node.tag==W+"pPr":
                fail("INVALID_FIELD_STRUCTURE")
            continue
        if node.tag==W+"fldSimple":
            if field is not None or any(n.tag!=W+"r" for n in node):
                fail("NESTED_FIELD_UNSUPPORTED")
            code=node.get(W+"instr")
            if code is None:
                fail("INVALID_FIELD_STRUCTURE")
            emit(code,"".join(plain_run(n) for n in node),"simple")
            continue
        if node.tag!=W+"r":
            # Never use an offset that silently omitted arbitrary rich text.
            fail("UNSUPPORTED_PARAGRAPH_CONTENT")
        content=[n for n in node if n.tag!=W+"rPr"]
        markers=[n for n in content if n.tag==W+"fldChar"]
        instructions=[n for n in content if n.tag==W+"instrText"]
        if markers:
            if len(content)!=1 or len(markers[0]):
                fail("INVALID_FIELD_STRUCTURE")
            kind=markers[0].get(W+"fldCharType")
            if kind=="begin" and field is None:
                field={"phase":"code","code":[],"label":[],"size":0}
            elif kind=="separate" and field is not None and field["phase"]=="code" and field["code"]:
                field["phase"]="label"
            elif kind=="end" and field is not None and field["phase"]=="label":
                emit("".join(field["code"]),"".join(field["label"]),"complex")
                field=None
            else:
                fail("INVALID_FIELD_STRUCTURE")
        elif instructions:
            if field is None or field["phase"]!="code" or len(content)!=len(instructions) or any(len(n) for n in instructions):
                fail("INVALID_FIELD_STRUCTURE")
            chunk="".join(n.text or "" for n in instructions)
            field["size"]+=len(chunk)
            if field["size"]>MAX_FIELD:
                fail("RESOURCE_LIMIT")
            field["code"].append(chunk)
        else:
            chunk=plain_run(node)
            if field is None:
                text.append(chunk)
            elif field["phase"]=="label":
                field["label"].append(chunk)
            elif chunk:
                fail("INVALID_FIELD_STRUCTURE")
    if field is not None:
        fail("UNCLOSED_WORD_FIELD")
    result="".join(text)
    if len(result)>body.MAX_TEXT:
        fail("RESOURCE_LIMIT")
    return dict(**location,text=result),calls

def scan(data):
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    source_digest=digest(data)
    parts=body.package(data,("[Content_Types].xml",PARTS[0]),PARTS[1:]+("word/_rels/document.xml.rels",))
    types=body.xml(parts["[Content_Types].xml"])
    if types.tag!=CT+"Types":
        fail("INVALID_PACKAGE_TYPE")
    overrides={n.get("PartName"):n.get("ContentType") for n in types if n.tag==CT+"Override"}
    if overrides.get("/"+PARTS[0])!=body.DOCX_TYPE:
        fail("INVALID_PACKAGE_TYPE")
    diagnostics={"RESTRICTED_DOCX_FIELD_INVENTORY_ONLY","NO_FIELD_EXECUTION_OR_NETWORK_LOOKUP",
                 "NATIVE_MENDELEY_CITE_CONTENT_CONTROLS_NOT_IMPORTED","NATIVE_APPLICATION_VALIDATION_NOT_RUN",
                 "CSL_SCHEMA_VALIDATION_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED"}
    paragraphs,calls=[],[]
    total=0
    for part in PARTS:
        if part not in parts:
            continue
        root=body.xml(parts[part])
        if part==PARTS[0]:
            main=root.find(W+"body")
            if root.tag!=W+"document" or main is None:
                fail("INVALID_DOCUMENT_ROOT")
            containers=[(None,main)]
        else:
            kind="footnote" if part==PARTS[1] else "endnote"
            if root.tag!=W+kind+"s" or overrides.get("/"+part)!="application/vnd.openxmlformats-officedocument.wordprocessingml."+kind+"s+xml":
                fail("INVALID_NOTE_PART")
            # Only inspect conventional, internally linked note parts.
            rels=body.xml(parts.get("word/_rels/document.xml.rels",b""))
            relns="{http://schemas.openxmlformats.org/package/2006/relationships}"
            relation="http://schemas.openxmlformats.org/officeDocument/2006/relationships/"+kind+"s"
            found=[n for n in rels if n.tag==relns+"Relationship" and n.get("Type")==relation]
            if rels.tag!=relns+"Relationships" or len(found)!=1 or found[0].get("Target")!=kind+"s.xml" or found[0].get("TargetMode","Internal")!="Internal":
                fail("UNSUPPORTED_NOTE_RELATIONSHIP")
            containers=[]
            ids=set()
            for n in root:
                if n.tag!=W+kind:
                    fail("INVALID_NOTE_PART")
                if n.get(W+"type") in ("separator","continuationSeparator","continuationNotice"):
                    continue
                ident=n.get(W+"id")
                if not isinstance(ident,str) or not re.fullmatch(r"[0-9]{1,9}",ident) or ident in ids:
                    fail("INVALID_NOTE_ID")
                ids.add(ident)
                containers.append((ident,n))
        if any(n.tag==W+"sdt" for n in root.iter()):
            diagnostics.add("CONTENT_CONTROL_PRESENT_NOT_INTERPRETED")
        for note,container in containers:
            ordinal=0
            for p in container:
                if p.tag!=W+"p":
                    if p.tag!=W+"sectPr":
                        diagnostics.add("UNSUPPORTED_BLOCK_NOT_SCANNED")
                    continue
                ordinal+=1
                location=dict(part=part,noteId=note,paragraphOrdinal=ordinal,nativeParagraphId=p.get(W14+"paraId"))
                # Rich paragraphs are outside the profile; do not silently
                # skip them if they contain citation instructions or fields.
                if any(n.tag not in (W+"pPr",W+"bookmarkStart",W+"bookmarkEnd",W+"proofErr",W+"r",W+"fldSimple") for n in p):
                    diagnostics.add("UNSUPPORTED_PARAGRAPH_NOT_SCANNED")
                    if any(n.tag in (W+"fldChar",W+"instrText",W+"fldSimple") for n in p.iter()):
                        diagnostics.add("UNSUPPORTED_FIELD_LOCATION_NOT_SCANNED")
                    continue
                paragraph,occurrences=scan_paragraph(p,location,diagnostics)
                paragraphs.append(paragraph)
                calls.extend(occurrences)
                total+=len(paragraph["text"])+sum(len(c["cachedLabel"]) for c in occurrences)
                if len(paragraphs)>256 or len(calls)>MAX_CALLS or total>1000000:
                    fail("RESOURCE_LIMIT")
    # Keep every occurrence and candidate item. IDs are manager-scoped and
    # never used to merge records across applications or conflicting copies.
    candidates=[]
    observed={}
    for i,c in enumerate(calls,1):
        c["occurrenceOrdinal"]=i
        for j,item in enumerate(c["payload"]["citationItems"],1):
            if len(candidates)>=MAX_ITEMS:
                fail("RESOURCE_LIMIT")
            ident=item["id"]
            data=item.get("itemData")
            key=(c["manager"],type(ident).__name__,ident)
            if data is None:
                diagnostics.add("MISSING_EMBEDDED_ITEM_DATA")
            else:
                raw=dump(data)
                prior=observed.setdefault(key,set())
                prior.add(digest(raw))
                if len(prior)>1:
                    diagnostics.add("CONFLICTING_EMBEDDED_ITEM_DATA")
            candidates.append(dict(occurrenceOrdinal=i,itemOrdinal=j,manager=c["manager"],sourceId=ident,
                                   itemDataPresent=data is not None,itemDataDigest=digest(dump(data)) if data is not None else None))
    result=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                sourceDigest=source_digest,paragraphs=paragraphs,citations=calls,
                itemCandidates=candidates,diagnostics=sorted(diagnostics))
    dump(result)
    return result

def main():
    if len(sys.argv)!=3:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        with Path(sys.argv[1]).open("rb") as stream:
            source=stream.read(body.MAX_BYTES+1)
        result=scan(source)
        with Path(sys.argv[2]).open("xb") as stream:
            stream.write(dump(result)+b"\n")
        print(json.dumps({"profile":PROFILE,"citationCount":len(result["citations"]),"itemCount":len(result["itemCandidates"])}))
        return 0
    except body.ReviewError as exc:
        print(json.dumps({"code":str(exc)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
