"""Digest-bound multilingual bibliography evidence and explicit display selection."""
import importlib.util
import re
import sys
import json
from pathlib import Path

spec=importlib.util.spec_from_file_location("identifiers",Path(__file__).with_name("run-exchange-bibliography-identifiers.py"))
ids=importlib.util.module_from_spec(spec)
spec.loader.exec_module(ids)
bl,bib,body,ref=ids.bl,ids.bib,ids.body,ids.ref
PROFILE="urn:omi:profile:reference-multilingual-bibliography:0.1.0"
INPUT="urn:omi:profile:bibliography-language-context:0.1.0"
TITLE_FIELDS={"title","subtitle","journal","containerTitle"}
ROLES={"parallel","translation","transliteration"}
LANG=re.compile(r"([A-Za-z]{2,3})(?:-([A-Za-z]{4}))?(?:-([A-Za-z]{2}|[0-9]{3}))?")
MAX_CONTEXT=1024*1024

def fail(code):
    raise body.ReviewError(code)

def language(value):
    # Restricted BCP 47 shape: language, optional script and region.
    # No claim of IANA registry membership or canonical alias resolution.
    if not isinstance(value,str):
        fail("INVALID_LANGUAGE_TAG")
    m=LANG.fullmatch(value)
    if not m or m.group(1).lower()=="und":
        fail("INVALID_LANGUAGE_TAG")
    base,script,region=m.groups()
    canonical="-".join(x for x in (base.lower(),script.title() if script else None,
                                    region.upper() if region else None) if x)
    return canonical,base.lower(),script.title() if script else None

def literal(value):
    bib.model.value(value)
    if any(127<=ord(c)<=159 or c in "<>" or ord(c) in (0x2028,0x2029) for c in value):
        fail("UNSUPPORTED_MULTILINGUAL_LITERAL")
    return value

def variant_id(value):
    if not isinstance(value,str) or not bib.KEY.fullmatch(value):
        fail("INVALID_VARIANT_ID")
    return value

def name_value(value,contributor):
    keys={"family","given"} if contributor["kind"]=="person" else {"literal"}
    if not isinstance(value,dict) or set(value)!=keys:
        fail("NAME_VARIANT_KIND_MISMATCH")
    return {k:literal(value[k]) for k in sorted(keys)}

def field_key(owner,record):
    if not isinstance(owner,dict):
        fail("INVALID_LANGUAGE_OWNER")
    if set(owner)=={"field"}:
        field=owner["field"]
        if not isinstance(field,str) or field not in TITLE_FIELDS or field not in record["fields"]:
            fail("INVALID_LANGUAGE_OWNER")
        return ("field",field)
    if set(owner)=={"contributorOrdinal"}:
        ordinal=owner["contributorOrdinal"]
        if type(ordinal) is not int or not 1<=ordinal<=len(record["contributors"]):
            fail("INVALID_LANGUAGE_OWNER")
        return ("contributor",ordinal)
    fail("INVALID_LANGUAGE_OWNER")

def primary_value(record,key):
    kind,index=key
    if kind=="field":
        return literal(record["fields"][index])
    a=record["contributors"][index-1]
    return name_value({k:v for k,v in a.items() if k not in {"role","kind"}},a)

def check(records_raw,context_raw):
    records=ids.read_json(records_raw,bib.MAX_INPUT)
    try:
        bl.validate(records)
    except (TypeError,KeyError,AttributeError,RecursionError):
        fail("INVALID_REFERENCE_RECORD")
    ctx=ids.read_json(context_raw,MAX_CONTEXT)
    if not isinstance(ctx,dict) or set(ctx)!={"profile","recordsDigest","records","selections","translationLinks"} or ctx["profile"]!=INPUT:
        fail("INVALID_LANGUAGE_CONTEXT")
    if ctx["recordsDigest"]!=ref.digest(records_raw):
        fail("LANGUAGE_CONTEXT_BINDING_MISMATCH")
    rows,choices,links=ctx["records"],ctx["selections"],ctx["translationLinks"]
    if not isinstance(rows,list) or len(rows)!=len(records) or not isinstance(choices,list) or len(choices)>1024 or not isinstance(links,list) or len(links)>128:
        fail("INVALID_LANGUAGE_CONTEXT_INVENTORY")
    byid={r["id"]:r for r in records}
    observed=[]
    lookup={}
    work_languages={}
    variant_count=0
    for row,record in zip(rows,records):
        rid=record["id"]
        if not isinstance(row,dict) or set(row)!={"recordId","workLanguage","primary","variants"} or row["recordId"]!=rid:
            fail("LANGUAGE_CONTEXT_RECORD_MISMATCH")
        work_languages[rid]=language(row["workLanguage"])[0]
        primary,variants=row["primary"],row["variants"]
        if not isinstance(primary,list) or not isinstance(variants,list) or len(variants)>128:
            fail("RESOURCE_LIMIT")
        expected={("field",k) for k in TITLE_FIELDS if k in record["fields"]}
        expected.update(("contributor",i) for i in range(1,len(record["contributors"])+1))
        if len(primary)!=len(expected):
            fail("INCOMPLETE_PRIMARY_LANGUAGE_INVENTORY")
        owners={}
        primary_rows=[]
        for p in primary:
            if not isinstance(p,dict) or set(p)!={"owner","language"}:
                fail("INVALID_PRIMARY_LANGUAGE")
            key=field_key(p["owner"],record)
            if key in owners:
                fail("DUPLICATE_PRIMARY_LANGUAGE")
            tag=language(p["language"])
            value=primary_value(record,key)
            owners[key]=(tag,value)
            primary_rows.append(dict(owner=p["owner"],language=tag[0],sourceLanguage=p["language"],value=value))
        if set(owners)!=expected:
            fail("INCOMPLETE_PRIMARY_LANGUAGE_INVENTORY")
        seen=set()
        seen_semantics=set()
        variant_rows=[]
        for v in variants:
            variant_count+=1
            if variant_count>1024:
                fail("RESOURCE_LIMIT")
            if not isinstance(v,dict) or not isinstance(v.get("role"),str) or v["role"] not in ROLES:
                fail("INVALID_LANGUAGE_VARIANT")
            role=v["role"]
            required={"id","owner","role","language","value"}
            if role=="transliteration":
                required.add("scheme")
            if set(v)!=required:
                fail("INVALID_LANGUAGE_VARIANT")
            ident=variant_id(v["id"])
            if ident.casefold() in seen:
                fail("DUPLICATE_VARIANT_ID")
            seen.add(ident.casefold())
            key=field_key(v["owner"],record)
            origin,original=owners[key]
            tag=language(v["language"])
            if role=="transliteration":
                if tag[1]!=origin[1] or not tag[2] or not origin[2] or tag[2]==origin[2]:
                    fail("INVALID_TRANSLITERATION_LANGUAGE")
                literal(v["scheme"])
            elif tag[1]==origin[1]:
                fail("INVALID_TRANSLATION_LANGUAGE")
            if key[0]=="field":
                value=literal(v["value"])
            else:
                value=name_value(v["value"],record["contributors"][key[1]-1])
            semantic=(key,role,tag[0],v.get("scheme"),bib.dump(value))
            if semantic in seen_semantics:
                fail("DUPLICATE_LANGUAGE_VARIANT")
            seen_semantics.add(semantic)
            entry=dict(id=ident,owner=v["owner"],role=role,language=tag[0],
                       sourceLanguage=v["language"],value=value)
            if role=="transliteration":
                entry["scheme"]=v["scheme"]
            variant_rows.append(entry)
            lookup[(rid,ident)]=(key,entry)
        observed.append(dict(recordId=rid,workLanguage=work_languages[rid],
                             sourceWorkLanguage=row["workLanguage"],primary=primary_rows,variants=variant_rows))
    # A translated publication is a separate record. Its original title is
    # read from the explicitly linked original record, not from a guessed
    # translated-title variant on the same manifestation.
    graph={}
    relation_rows=[]
    for link in links:
        if not isinstance(link,dict) or set(link)!={"recordId","originalRecordId"}:
            fail("INVALID_TRANSLATION_LINK")
        rid,orig=link["recordId"],link["originalRecordId"]
        if not isinstance(rid,str) or not isinstance(orig,str) or rid not in byid or orig not in byid or rid==orig or rid in graph:
            fail("INVALID_TRANSLATION_LINK")
        if language(work_languages[rid])[1]==language(work_languages[orig])[1]:
            fail("TRANSLATION_LINK_LANGUAGE_MISMATCH")
        graph[rid]=orig
        relation_rows.append(dict(recordId=rid,originalRecordId=orig,
                                  originalTitle=byid[orig]["fields"]["title"],
                                  originalWorkLanguage=work_languages[orig],
                                  originalTitleLanguage=next(p["language"] for p in observed[list(byid).index(orig)]["primary"]
                                                             if p["owner"]=={"field":"title"})))
    for rid in graph:
        seen=set()
        cursor=rid
        while cursor in graph:
            if cursor in seen:
                fail("CYCLIC_TRANSLATION_LINK")
            seen.add(cursor)
            cursor=graph[cursor]
    selections={}
    for choice in choices:
        if not isinstance(choice,dict) or set(choice)!={"recordId","variantId"} or not isinstance(choice["recordId"],str) or not isinstance(choice["variantId"],str):
            fail("INVALID_LANGUAGE_SELECTION")
        rid,ident=choice["recordId"],choice["variantId"]
        if (rid,ident) not in lookup:
            fail("UNRESOLVED_LANGUAGE_SELECTION")
        key,entry=lookup[(rid,ident)]
        if (rid,key) in selections:
            fail("DUPLICATE_LANGUAGE_SELECTION")
        selections[(rid,key)]=entry
    display=[]
    for rec,inventory in zip(records,observed):
        rid=rec["id"]
        selected=[]
        for primary in inventory["primary"]:
            key=field_key(primary["owner"],rec)
            v=selections.get((rid,key))
            selected.append(dict(owner=primary["owner"],value=v["value"] if v else primary["value"],
                                 language=v["language"] if v else primary["language"],
                                 variantId=v["id"] if v else None,role=v["role"] if v else "primary"))
        display.append(dict(recordId=rid,workLanguage=work_languages[rid],selected=selected))
    evidence=dict(profile=PROFILE,records=observed,translationLinks=relation_rows)
    view=dict(profile=PROFILE,kind="display-selection-only",records=display)
    files={"records.json":records_raw,"language-context.json":context_raw,
           "multilingual.json":bib.dump(evidence),"display-selection.json":bib.dump(view)}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",fixtureOutcome="pass",
                recordCount=len(records),variantCount=variant_count,selectionCount=len(choices),
                translationLinkCount=len(links),artifacts={k:ref.digest(v) for k,v in files.items()},
                diagnostics=["EXPLICIT_MULTILINGUAL_METADATA_ONLY","RESTRICTED_LANGUAGE_TAG_SYNTAX",
                             "NO_AUTOMATIC_TRANSLATION_OR_TRANSLITERATION","DISPLAY_SELECTION_NOT_RECORD_MUTATION",
                             "TRANSLATION_LINKS_ASSERTED_NOT_VERIFIED","NO_NATIVE_FORMAT_OR_CSL_MULTILINGUAL_MAPPING",
                             "STUDIO_ADAPTER_NOT_TESTED"])
    return report,files

def main():
    if len(sys.argv)!=4:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        with Path(sys.argv[1]).open("rb") as f:
            records=f.read(bib.MAX_INPUT+1)
        with Path(sys.argv[2]).open("rb") as f:
            context=f.read(MAX_CONTEXT+1)
        report,files=check(records,context)
        out=Path(sys.argv[3])
        out.mkdir()
        for name,raw in files.items():
            with (out/name).open("xb") as f:
                f.write(raw)
        with (out/"report.json").open("xb") as f:
            f.write(bib.dump(report))
        print(json.dumps({"profile":PROFILE,"variantCount":report["variantCount"],"selectionCount":report["selectionCount"]}))
        return 0
    except body.ReviewError as exc:
        print(json.dumps({"code":str(exc)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
