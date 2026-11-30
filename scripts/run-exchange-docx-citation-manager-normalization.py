"""Restricted DOCX citation-manager normalization into the existing CSL bridge."""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE=Path(__file__).parent
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

inventory=load("manager_inventory",HERE/"observe-exchange-docx-citation-managers.py")
verifier=load("manager_verifier",HERE/"csl-reference"/"verify-bridge.py")
bridge=verifier.bridge
body=inventory.body
PROFILE="urn:omi:profile:reference-docx-citation-manager-normalization:0.1.0"
FIELD_MAP={v:k for k,v in bridge.FIELDS.items()}
RECORD_KEYS=set(FIELD_MAP)|{"id","type","language","issued","container-title","page","page-first",*bridge.ROLES}
ITEM_KEYS={"id","itemData","uris",*verifier.OPTION_KEYS}
PROPERTY_KEYS={"noteIndex","formattedCitation","plainCitation"}
BLOCKING_INVENTORY={"CONTENT_CONTROL_PRESENT_NOT_INTERPRETED","UNSUPPORTED_BLOCK_NOT_SCANNED",
                    "UNSUPPORTED_PARAGRAPH_NOT_SCANNED","UNSUPPORTED_FIELD_LOCATION_NOT_SCANNED",
                    "OTHER_WORD_FIELDS_NOT_INTERPRETED","CONFLICTING_EMBEDDED_ITEM_DATA"}
PAGE=re.compile(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)?")

def fail(code):
    raise body.ReviewError(code)

def language(value):
    if not isinstance(value,str) or not bridge.ref.LANG.fullmatch(value) or value.lower()=="und":
        fail("EXPLICIT_LANGUAGE_REQUIRED")
    return value

def clean(value):
    if not isinstance(value,str) or "<" in value or ">" in value:
        fail("UNSUPPORTED_RECORD_TEXT")
    return value

def normalize_record(data,ident,fallback_language):
    if set(data)-RECORD_KEYS:
        fail("UNMAPPED_CSL_RECORD_FIELDS")
    kind={"article-journal":"journal","book":"book","chapter":"chapter"}.get(data.get("type")) if isinstance(data.get("type"),str) else None
    if kind is None:
        fail("UNSUPPORTED_CSL_RECORD_TYPE")
    if kind=="book" and not data.get("author") and data.get("editor"):
        kind="collection"
    lang=language(data.get("language",fallback_language))
    issued=data.get("issued")
    if not isinstance(issued,dict) or set(issued)!={"date-parts"}:
        fail("UNSUPPORTED_CSL_DATE")
    parts=issued["date-parts"]
    if not isinstance(parts,list) or len(parts)!=1 or not isinstance(parts[0],list) or len(parts[0])!=1 or type(parts[0][0]) is not int or not 1<=parts[0][0]<=9999:
        fail("UNSUPPORTED_CSL_DATE")
    fields={key:clean(data[csl]) for csl,key in FIELD_MAP.items() if csl in data}
    fields["year"]=str(parts[0][0]).zfill(4)
    if "container-title" in data:
        if kind not in ("journal","chapter"):
            fail("UNSUPPORTED_CONTAINER_TITLE")
        fields["journal" if kind=="journal" else "containerTitle"]=clean(data["container-title"])
    if "page" in data:
        page=data["page"]
        if not isinstance(page,str) or not PAGE.fullmatch(page):
            fail("UNSUPPORTED_PAGE_RANGE")
        ends=page.split("-")
        fields["firstPage"]=ends[0]
        if len(ends)==2:
            fields["lastPage"]=ends[1]
        if "page-first" in data and data["page-first"]!=ends[0]:
            fail("INCONSISTENT_PAGE_FIRST")
    elif "page-first" in data:
        fail("INCOMPLETE_PAGE_RANGE")
    contributors=[]
    for role in bridge.ROLES:
        if role not in data:
            continue
        names=data[role]
        if not isinstance(names,list) or not 1<=len(names)<=32:
            fail("UNSUPPORTED_CSL_NAME")
        for name in names:
            if not isinstance(name,dict):
                fail("UNSUPPORTED_CSL_NAME")
            if set(name)=={"family","given"}:
                contributors.append(dict(role=role,kind="person",family=clean(name["family"]),given=clean(name["given"])))
            elif set(name)=={"literal"}:
                contributors.append(dict(role=role,kind="organization",literal=clean(name["literal"])))
            else:
                fail("UNSUPPORTED_CSL_NAME")
    entry=dict(id=ident,type=kind,language=lang,contributors=contributors,fields=fields)
    try:
        # Validate even records that cannot join a complete document bridge.
        bridge.grouped.validate(dict(paragraphs=[dict(id="p",language=lang,text="x")],
                                     bibliography=[entry],citations=[]))
    except (ValueError,TypeError,KeyError,AttributeError) as exc:
        # Never echo third-party data or Python exception text.
        fail("UNSUPPORTED_REFERENCE_RECORD")
    expected=bridge.item(entry)
    # Only explicit language fallback, internal identity replacement and
    # derived page-first are allowed changes to the CSL record projection.
    original=dict(data)
    original["id"]=ident
    original.setdefault("language",lang)
    if "page" in original:
        original.setdefault("page-first",fields["firstPage"])
    if bridge.dump(original)!=bridge.dump(expected):
        fail("CSL_RECORD_PROJECTION_MISMATCH")
    return entry

def location(row):
    return (row["part"],row["noteId"],row["paragraphOrdinal"])

def run(source,paragraph_language,record_language=None):
    return normalize_inventory(inventory.scan(source),paragraph_language,record_language)

def normalize_inventory(observed,paragraph_language,record_language=None,body_part="word/document.xml",profile=PROFILE,extra_blockers=(),diagnostics=None,payload_projector=None):
    """Internal shared projection of a freshly scanned trusted inventory."""
    language(paragraph_language)
    if record_language is not None:
        language(record_language)
    raw_inventory=inventory.dump(observed)
    blockers=[]
    def block(code,**where):
        blockers.append(dict(code=code,**where))
    for code in sorted(set(observed["diagnostics"])&(BLOCKING_INVENTORY|set(extra_blockers))):
        block(code)
    paragraphs=[]
    origins={}
    for i,p in enumerate(observed["paragraphs"],1):
        ident="p"+str(i)
        origins[location(p)]=ident
        if p["part"]!=body_part:
            continue
        paragraphs.append(dict(id=ident,language=paragraph_language,text=p["text"]))
    records=[]
    candidates=[]
    calls=[]
    options=[]
    ids={}
    for c in observed["citations"]:
        ordinal=c["occurrenceOrdinal"]
        payload=c["payload"]
        if payload_projector is not None:
            payload=payload_projector(payload,c["cachedLabel"])
        if c["part"]!=body_part:
            block("NOTE_ORDER_AND_PLACEMENT_UNVERIFIED",occurrenceOrdinal=ordinal)
        if set(payload)-{"citationID","citationItems","properties","schema","mendeley"}:
            block("UNMAPPED_CITATION_PROPERTIES",occurrenceOrdinal=ordinal)
        props=payload.get("properties",{})
        if not isinstance(props,dict) or set(props)-PROPERTY_KEYS:
            block("UNMAPPED_CITATION_PROPERTIES",occurrenceOrdinal=ordinal)
        elif "noteIndex" in props and (type(props["noteIndex"]) is not int or props["noteIndex"]!=0):
            block("NOTE_INDEX_NOT_BODY_ZERO",occurrenceOrdinal=ordinal)
        # Opaque vendor extension is retained in inventory but not rendered.
        if "mendeley" in payload:
            block("OPAQUE_MANAGER_CITATION_EXTENSION",occurrenceOrdinal=ordinal)
        targets=[]
        option_items=[]
        for j,item in enumerate(payload["citationItems"],1):
            where=dict(occurrenceOrdinal=ordinal,itemOrdinal=j)
            source_id=item["id"]
            candidate=dict(**where,manager=c["manager"],sourceId=source_id,uris=item.get("uris",[]),
                           recordId=None,status="unresolved")
            candidates.append(candidate)
            if set(item)-ITEM_KEYS:
                block("UNMAPPED_CITATION_ITEM_OPTIONS",**where)
            data=item.get("itemData")
            if data is None:
                block("MISSING_EMBEDDED_ITEM_DATA",**where)
                continue
            # Reuse only exact embedded copies with typed manager-scoped IDs
            # and the same ordered URI inventory, never DOI/title similarity.
            key=(c["manager"],type(source_id).__name__,source_id,
                 inventory.dump(item.get("uris",[])),inventory.dump(data))
            ident=ids.get(key)
            if ident is None:
                ident="r"+str(len(records)+1)
                try:
                    record=normalize_record(data,ident,record_language)
                except body.ReviewError as exc:
                    block(str(exc),**where)
                    continue
                ids[key]=ident
                records.append(record)
            candidate.update(recordId=ident,status="normalized")
            targets.append(ident)
            fields={k:item[k] for k in verifier.OPTION_KEYS if k in item}
            option_items.append(dict(id=ident,options=fields))
            if ("locator" in fields)!=("label" in fields):
                block("INVALID_CITATION_OPTIONS",**where)
            else:
                try:
                    if "label" in fields:
                        if not isinstance(fields["label"],str) or fields["label"] not in verifier.LABELS:
                            raise ValueError()
                        verifier.option_text(fields["locator"],256,trim=True)
                    for keyname in ("prefix","suffix"):
                        if keyname in fields:
                            verifier.option_text(fields[keyname],512)
                except (ValueError,TypeError):
                    block("INVALID_CITATION_OPTIONS",**where)
        if len(set(targets))!=len(targets):
            block("DUPLICATE_GROUP_TARGET",occurrenceOrdinal=ordinal)
        if len(targets)==len(payload["citationItems"]) and c["part"]==body_part:
            calls.append(dict(owner=origins[location(c)],offset=c["offset"],targets=targets,label=c["cachedLabel"]))
            options.append(dict(citationID="citation-"+str(len(calls)),items=option_items))
    if not records or not calls:
        block("NO_RENDERABLE_CITATION_INVENTORY")
    model=dict(paragraphs=paragraphs,bibliography=records,citations=calls)
    files={"inventory.json":raw_inventory}
    if not blockers:
        try:
            prepared=bridge.prepare(model)
            if bridge.reconstruct(prepared)!=model:
                fail("CSL_RECONSTRUCTION_MISMATCH")
            ctx=dict(profile=verifier.OPTIONS_PROFILE,
                     itemsDigest=bridge.ref.digest(prepared["items.json"]),
                     contextDigest=bridge.ref.digest(prepared["context.json"]),
                     citationsDigest=bridge.ref.digest(prepared["citations.json"]),citations=options)
            options_raw=bridge.dump(ctx)
            verifier.citation_options(options_raw,prepared)
            files.update(prepared)
            files["citation-options.json"]=options_raw
            files["model.json"]=bridge.dump(model)
        except (ValueError,TypeError,KeyError,AttributeError):
            block("BRIDGE_PROFILE_VALIDATION_FAILED")
            files={"inventory.json":raw_inventory}
    ready=not blockers
    report=dict(profile=profile,outcome="indeterminate",coverage="incomplete",
                bridgeReady=ready,sourceDigest=observed["sourceDigest"],
                paragraphLanguage=paragraph_language,explicitRecordLanguageFallback=record_language,
                normalizedRecords=records,itemCandidates=candidates,blockers=blockers,
                paragraphOrigins=[dict(id=origins[location(p)],**{k:p[k] for k in ("part","noteId","paragraphOrdinal","nativeParagraphId")})
                                  for p in observed["paragraphs"] if p["part"]==body_part],
                artifacts={k:inventory.digest(v) for k,v in files.items()},
                diagnostics=diagnostics if diagnostics is not None else ["RESTRICTED_BODY_CITATION_NORMALIZATION_ONLY","SOURCE_INVENTORY_RETAINED",
                             "GENERATED_IDENTIFIERS_NOT_PERSISTENT","NO_NATIVE_FIELD_EXPORT_OR_LIBRARY_SYNC",
                             "MODERN_MENDELEY_CITE_AND_ODT_NOT_IMPORTED","NATIVE_NOTE_ORDER_NOT_ESTABLISHED",
                             "STYLE_RENDERING_REQUIRES_SEPARATE_PROCESSOR","STUDIO_ADAPTER_NOT_TESTED"])
    inventory.dump(report)
    return report,files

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
