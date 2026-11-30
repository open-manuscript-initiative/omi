"""Bounded comparison evidence, not a conversion job or a conformance claim."""
import hashlib
import importlib.util
import json
import sys
import unicodedata
from collections import Counter
from pathlib import Path

_spec=importlib.util.spec_from_file_location("items",Path(__file__).with_name("project-exchange-native-items.py"))
items=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(items)
body=items.body
PROFILE="urn:omi:profile:native-observed-loss-assessment:0.1.0"
MAX_PAIRS=256
MAX_EVENTS=4096
MAX_JSON=1000000
DISPOSITIONS=("preserved","normalized","degraded","omitted","unknown","unverifiable","opaque","policy-excluded")


def digest(value):
    return "sha256:"+hashlib.sha256(json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def assess(source_data,source_format,returned_data,returned_format,correspondence,normalization="exact"):
    """Read both native artifacts independently; correspondences are explicit local IDs."""
    if normalization not in ("exact","unicode-nfc"):
        raise body.ReviewError("UNKNOWN_NORMALIZATION")
    if not isinstance(correspondence,dict) or set(correspondence)!={"blocks","items"}:
        raise body.ReviewError("INVALID_CORRESPONDENCE")
    a=items.project(source_data,source_format)
    b=items.project(returned_data,returned_format)
    events=[]
    maps={}
    def emit(feature,source,returned,disposition,code,**extra):
        if len(events)>=MAX_EVENTS:
            raise body.ReviewError("RESOURCE_LIMIT")
        events.append(dict(feature=feature,sourceLocator=source,targetLocator=returned,
                           disposition=disposition,code=code,**extra))
    def compare_text(feature,x,y,l,r):
        if l==r:
            emit(feature,x,y,"preserved","OBSERVED_EXACT_MATCH")
        elif normalization=="unicode-nfc" and unicodedata.normalize("NFC",l)==unicodedata.normalize("NFC",r):
            emit(feature,x,y,"normalized","OBSERVED_NFC_MATCH")
        else:
            emit(feature,x,y,"degraded","OBSERVED_VALUE_DIFFERENCE")
    for group in ("blocks","items"):
        left={r["id"]:r for r in a["snapshot"][group]}
        right={r["id"]:r for r in b["snapshot"][group]}
        pairs=correspondence[group]
        if not isinstance(pairs,list) or len(pairs)>MAX_PAIRS:
            raise body.ReviewError("INVALID_CORRESPONDENCE")
        mapping={}
        used=set()
        for pair in pairs:
            if (not isinstance(pair,dict) or set(pair)!={"source","returned"} or
                    not all(isinstance(v,str) for v in pair.values())):
                raise body.ReviewError("INVALID_CORRESPONDENCE")
            x,y=pair["source"],pair["returned"]
            if x not in left or y not in right or x in mapping or y in used:
                raise body.ReviewError("INVALID_CORRESPONDENCE")
            mapping[x]=y
            used.add(y)
        maps[group]=mapping
        for x,l in left.items():
            y=mapping.get(x)
            if y is None:
                emit(group,x,None,"unverifiable","SOURCE_OBSERVATION_UNPAIRED")
                continue
            r=right[y]
            same_kind=l["kind"]==r["kind"]
            emit(group+".kind",x,y,"preserved" if same_kind else "degraded",
                 "OBSERVED_KIND_MATCH" if same_kind else "OBSERVED_KIND_DIFFERENCE")
            feature="blocks.text" if group=="blocks" else "items.value"
            if same_kind:
                compare_text(feature,x,y,l["text" if group=="blocks" else "value"],
                             r["text" if group=="blocks" else "value"])
            else:
                emit(feature,x,y,"unverifiable","INCOMPARABLE_KINDS")
            if "und" in (l["language"],r["language"]):
                emit(group+".language",x,y,"unknown","DECLARED_LANGUAGE_UNKNOWN")
            else:
                equal=l["language"]==r["language"]
                emit(group+".language",x,y,"preserved" if equal else "degraded",
                     "OBSERVED_LANGUAGE_MATCH" if equal else "OBSERVED_LANGUAGE_DIFFERENCE")
        for y in right:
            if y not in used:
                emit(group,None,y,"unverifiable","RETURNED_OBSERVATION_UNPAIRED")

    # Parent null may reflect incomplete extraction, not absence of hierarchy.
    left_blocks={r["id"]:r for r in a["snapshot"]["blocks"]}
    right_blocks={r["id"]:r for r in b["snapshot"]["blocks"]}
    for x,y in maps["blocks"].items():
        lp,rp=left_blocks[x]["parentId"],right_blocks[y]["parentId"]
        if lp is None or rp is None or lp not in maps["blocks"]:
            emit("blocks.parent",x,y,"unverifiable","PARENT_SCOPE_INCOMPLETE")
        elif maps["blocks"][lp]==rp:
            emit("blocks.parent",x,y,"preserved","OBSERVED_PARENT_MATCH")
        else:
            emit("blocks.parent",x,y,"degraded","OBSERVED_PARENT_DIFFERENCE")

    # Compare multiplicity only for observed link triples with paired endpoints.
    # An unobserved occurrence is not evidence that the underlying link vanished.
    combined={**maps["blocks"],**maps["items"]}
    reverse={v:k for k,v in combined.items()}
    def triples(report):
        return Counter((l["from"],l["to"],l["kind"]) for l in report["snapshot"]["links"])
    left_links=triples(a)
    right_links=triples(b)
    for (x,z,kind),count in sorted(left_links.items()):
        y,w=combined.get(x),combined.get(z)
        matched=min(count,right_links.get((y,w,kind),0)) if y and w else 0
        for i in range(matched):
            emit("links."+kind,x,y,"preserved","OBSERVED_LINK_OCCURRENCE_MATCH",sourceEndpoint=z,targetEndpoint=w,occurrence=i+1)
        for i in range(matched,count):
            emit("links."+kind,x,y,"unverifiable","SOURCE_LINK_OCCURRENCE_UNCONFIRMED",sourceEndpoint=z,targetEndpoint=w,occurrence=i+1)
    for (y,w,kind),count in sorted(right_links.items()):
        x,z=reverse.get(y),reverse.get(w)
        matched=min(count,left_links.get((x,z,kind),0)) if x and z else 0
        for i in range(matched,count):
            emit("links."+kind,x,y,"unverifiable","RETURNED_LINK_OCCURRENCE_UNCONFIRMED",sourceEndpoint=z,targetEndpoint=w,occurrence=i+1)

    counts=Counter(e["disposition"] for e in events)
    # Never infer omissions, policy exclusions, opaque retention or full success.
    # No raw manuscript values, file paths or native IDs enter this report.
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                normalization=normalization,source=dict(format=source_format,digest=a["sourceDigest"]),
                returned=dict(format=returned_format,digest=b["sourceDigest"]),
                correspondenceDigest=digest(correspondence),
                events=events,observedCounts={k:counts[k] for k in DISPOSITIONS if k in counts},
                diagnostics=["ACTUAL_CONVERSION_NOT_VERIFIED","COMPLETE_LOSS_COUNT_UNAVAILABLE",
                             "PARTIAL_OBSERVATIONS_ONLY"])
    if len(json.dumps(report,ensure_ascii=True))>MAX_JSON:
        raise body.ReviewError("RESOURCE_LIMIT")
    return report


def main():
    if len(sys.argv) not in (6,7):
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        _,sf,sp,rf,rp,cp,*options=sys.argv
        with Path(sp).open("rb") as stream:
            source=stream.read(body.MAX_BYTES+1)
        with Path(rp).open("rb") as stream:
            returned=stream.read(body.MAX_BYTES+1)
        with Path(cp).open("rb") as stream:
            raw=stream.read(MAX_JSON+1)
        if len(raw)>MAX_JSON:
            raise body.ReviewError("RESOURCE_LIMIT")
        def unique(pairs):
            obj={}
            for key,value in pairs:
                if key in obj:
                    raise body.ReviewError("INVALID_CORRESPONDENCE")
                obj[key]=value
            return obj
        try:
            correspondence=json.loads(raw,object_pairs_hook=unique)
        except (ValueError,UnicodeError,RecursionError) as exc:
            if isinstance(exc,body.ReviewError):
                raise
            raise body.ReviewError("INVALID_CORRESPONDENCE") from None
        print(json.dumps(assess(source,sf,returned,rf,correspondence,options[0] if options else "exact"),ensure_ascii=True))
        return 0
    except body.ReviewError as error:
        print(json.dumps({"code":str(error)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_UNAVAILABLE"}))
        return 1


if __name__=="__main__":
    sys.exit(main())
