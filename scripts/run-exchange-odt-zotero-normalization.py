"""Read-only Zotero ODT citation ranges and explicit bookmark property chunks."""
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
O,T,X=body.O,body.T,body.X
META="{urn:oasis:names:tc:opendocument:xmlns:meta:1.0}"
MAN="{urn:oasis:names:tc:opendocument:xmlns:manifest:1.0}"
PROFILE="urn:omi:profile:reference-odt-zotero-normalization:0.1.0"
INV_PROFILE="urn:omi:profile:reference-odt-zotero-inventory:0.1.0"
BOOK=re.compile(r"ZOTERO_BREF_[A-Za-z0-9]{12}")
CHUNK=re.compile(r"(ZOTERO_BREF_[A-Za-z0-9]{12})_([1-9][0-9]{0,3})")
REF_PREFIX="ZOTERO_ITEM CSL_CITATION "
PART="content.xml"

def fail(code):
    raise body.ReviewError(code)

def properties(parts,prefix="ZOTERO_BREF_",pattern=CHUNK):
    result={}
    if "meta.xml" not in parts:
        return result
    root=body.xml(parts["meta.xml"])
    meta=root.find(O+"meta")
    if root.tag!=O+"document-meta" or meta is None:
        fail("INVALID_ODT_METADATA")
    for n in meta.findall(META+"user-defined"):
        name=n.get(META+"name","")
        if not name.startswith(prefix):
            continue
        match=pattern.fullmatch(name)
        if not match or len(n) or n.get(META+"value-type","string")!="string":
            fail("INVALID_ZOTERO_BOOKMARK_PROPERTY")
        ident,index=match.group(1),int(match.group(2))
        chunks=result.setdefault(ident,{})
        value=n.text or ""
        if index in chunks or not value or len(value.encode("utf-16-le"))//2>255:
            fail("INVALID_ZOTERO_BOOKMARK_PROPERTY")
        chunks[index]=value
    for chunks in result.values():
        if sorted(chunks)!=list(range(1,len(chunks)+1)):
            fail("MISSING_ZOTERO_BOOKMARK_CHUNK")
        if any(len(chunks[i].encode("utf-16-le"))//2!=255 for i in range(1,len(chunks))):
            fail("INVALID_ZOTERO_BOOKMARK_CHUNK_SIZE")
    return result

def field_payload(name,kind,props,used):
    if kind=="reference-mark":
        if not name.startswith(REF_PREFIX):
            return None
        match=re.fullmatch(r"(ZOTERO_ITEM CSL_CITATION [\s\S]+) RND[A-Za-z0-9]{10}",name)
        if not match:
            fail("INVALID_ZOTERO_REFERENCE_MARK")
        code=match.group(1)
    else:
        if not BOOK.fullmatch(name):
            if name.startswith("ZOTERO_BREF_"):
                fail("INVALID_ZOTERO_BOOKMARK_NAME")
            return None
        if name not in props:
            fail("MISSING_ZOTERO_BOOKMARK_PROPERTY")
        chunks=props[name]
        code="".join(chunks[i] for i in range(1,len(chunks)+1))
        if not code.startswith(REF_PREFIX):
            fail("UNSUPPORTED_ZOTERO_BOOKMARK_CODE")
        used.add(name)
    parsed=inventory.parse_field("ADDIN "+code)
    if parsed is None or parsed[0]!="zotero":
        fail("INVALID_ZOTERO_CITATION")
    return parsed[1],inventory.digest(code.encode("utf-8"))

def scan(data):
    return scan_ranges(data)

def scan_ranges(data,*,property_reader=properties,field_reader=field_payload,manager="zotero",
                profile=INV_PROFILE,inventory_diagnostic="RESTRICTED_ODT_ZOTERO_INVENTORY_ONLY",
                orphan_diagnostic="ORPHAN_ZOTERO_BOOKMARK_PROPERTY"):
    """Shared bounded paragraph-local range scanner for native manager profiles."""
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    parts=body.package(data,("mimetype",PART,"META-INF/manifest.xml"),("meta.xml",))
    if parts["mimetype"]!=body.ODT_TYPE:
        fail("INVALID_PACKAGE_TYPE")
    manifest=body.xml(parts["META-INF/manifest.xml"])
    if manifest.tag!=MAN+"manifest":
        fail("INVALID_ODT_MANIFEST")
    entries={}
    for n in manifest.findall(MAN+"file-entry"):
        name=n.get(MAN+"full-path")
        if name in entries:
            fail("DUPLICATE_MANIFEST_ENTRY")
        entries[name]=n
    for name,media in (("/",body.ODT_TYPE.decode()),(PART,"text/xml"),("meta.xml","text/xml")):
        if name=="meta.xml" and name not in parts:
            continue
        if name not in entries or entries[name].get(MAN+"media-type")!=media or len(entries[name]):
            fail("INVALID_ODT_MANIFEST")
    props=property_reader(parts)
    used=set()
    root=body.xml(parts[PART])
    main=root.find(O+"body/"+O+"text")
    if root.tag!=O+"document-content" or main is None:
        fail("INVALID_DOCUMENT_ROOT")
    diagnostics={inventory_diagnostic,"NO_FIELD_EXECUTION_OR_NETWORK_LOOKUP",
                 "NATIVE_APPLICATION_VALIDATION_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED"}
    paragraphs,calls,candidates=[],[],[]
    seen=set()
    observed={}
    total=0

    def scan_p(p,ordinal,note=None):
        nonlocal total
        loc=dict(part=PART if note is None else "content.xml#note",noteId=note,
                 paragraphOrdinal=ordinal,nativeParagraphId=p.get(X+"id"))
        text=[]
        active=None
        def append(value):
            if value:
                (text if active is None else active["label"]).append(value)
        def walk(parent):
            nonlocal active
            append(parent.text)
            for n in parent:
                tag=n.tag
                if tag in (T+"reference-mark-start",T+"bookmark-start"):
                    if active is not None or len(n) or n.text:
                        fail("NESTED_OR_INVALID_ZOTERO_RANGE")
                    kind="reference-mark" if tag==T+"reference-mark-start" else "bookmark"
                    name=n.get(T+"name","")
                    info=field_reader(name,kind,props,used)
                    if info is None:
                        diagnostics.add("OTHER_ODT_MARK_NOT_INTERPRETED")
                    else:
                        if name in seen:
                            fail("DUPLICATE_ZOTERO_MARK_NAME")
                        seen.add(name)
                    active=dict(kind=kind,name=name,info=info,label=[],offset=sum(map(len,text)))
                elif tag in (T+"reference-mark-end",T+"bookmark-end"):
                    if active is None or len(n) or n.text or tag!=T+active["kind"]+"-end" or n.get(T+"name")!=active["name"]:
                        fail("MISMATCHED_ZOTERO_RANGE")
                    label="".join(active["label"])
                    if active["info"] is None:
                        text.append(label)
                    else:
                        if not label or len(label)>body.MAX_TEXT:
                            fail("INVALID_CACHED_CITATION_LABEL")
                        payload,code_digest,*flags=active["info"]
                        diagnostics.update(flags)
                        calls.append(dict(**loc,offset=active["offset"],fieldKind=active["kind"],manager=manager,
                                          cachedLabel=label,instructionDigest=code_digest,payload=payload))
                    active=None
                elif tag==T+"span":
                    walk(n)
                elif tag==T+"s":
                    count=n.get(T+"c","1")
                    if not re.fullmatch(r"[1-9][0-9]{0,3}",count) or len(n) or n.text:
                        fail("UNSUPPORTED_ODT_SPACE")
                    append(" "*int(count))
                elif tag in (T+"tab",T+"line-break") and not len(n) and not n.text:
                    append("\t" if tag==T+"tab" else "\n")
                elif tag==T+"note":
                    if active is not None:
                        fail("NESTED_OR_INVALID_ZOTERO_RANGE")
                    diagnostics.add("ODT_NOTE_PLACEMENT_UNVERIFIED")
                    # Note contents are scanned separately, after body paragraphs.
                elif tag in (T+"bookmark",T+"reference-mark"):
                    if active is not None:
                        fail("NESTED_OR_INVALID_ZOTERO_RANGE")
                    if field_reader(n.get(T+"name",""),"bookmark" if tag==T+"bookmark" else "reference-mark",props,used) is not None:
                        fail("EMPTY_ZOTERO_RANGE")
                    diagnostics.add("OTHER_ODT_MARK_NOT_INTERPRETED")
                else:
                    fail("UNSUPPORTED_ODT_INLINE")
                append(n.tail)
        walk(p)
        if active is not None:
            fail("UNCLOSED_ZOTERO_RANGE")
        value="".join(text)
        total+=len(value)
        if len(value)>body.MAX_TEXT or total>1000000 or len(calls)>256 or len(paragraphs)>=256:
            fail("RESOURCE_LIMIT")
        paragraphs.append(dict(**loc,text=value))
    ordinal=0
    for p in main:
        if p.tag!=T+"p":
            diagnostics.add("UNSUPPORTED_BLOCK_NOT_SCANNED")
            continue
        ordinal+=1
        scan_p(p,ordinal)
    note_ids=set()
    for note in main.iter(T+"note"):
        ident=note.get(T+"id")
        container=note.find(T+"note-body")
        if not ident or ident in note_ids or container is None:
            fail("INVALID_ODT_NOTE")
        note_ids.add(ident)
        for i,p in enumerate(container,1):
            if p.tag!=T+"p":
                diagnostics.add("UNSUPPORTED_BLOCK_NOT_SCANNED")
                continue
            scan_p(p,i,ident)
    if set(props)-used:
        diagnostics.add(orphan_diagnostic)
    for i,c in enumerate(calls,1):
        c["occurrenceOrdinal"]=i
        for j,item in enumerate(c["payload"]["citationItems"],1):
            if len(candidates)>=256:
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
            candidates.append(dict(occurrenceOrdinal=i,itemOrdinal=j,manager=manager,sourceId=ident,
                                   itemDataPresent=record is not None,itemDataDigest=fingerprint))
    result=dict(profile=profile,outcome="indeterminate",coverage="incomplete",
                sourceDigest=inventory.digest(data),paragraphs=paragraphs,citations=calls,
                itemCandidates=candidates,diagnostics=sorted(diagnostics))
    inventory.dump(result)
    return result

def run(source,paragraph_language,record_language=None):
    return normalization.normalize_inventory(scan(source),paragraph_language,record_language,
        body_part=PART,profile=PROFILE,extra_blockers={"OTHER_ODT_MARK_NOT_INTERPRETED",
            "ORPHAN_ZOTERO_BOOKMARK_PROPERTY","ODT_NOTE_PLACEMENT_UNVERIFIED"},
        diagnostics=["RESTRICTED_ODT_ZOTERO_BODY_NORMALIZATION_ONLY","SOURCE_INVENTORY_RETAINED",
                     "GENERATED_IDENTIFIERS_NOT_PERSISTENT","NATIVE_NOTE_ORDER_NOT_ESTABLISHED",
                     "NO_ACTIVE_EXPORT_OR_LIBRARY_SYNC","MENDELEY_ODT_NOT_IMPORTED",
                     "STUDIO_ADAPTER_NOT_TESTED"])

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
