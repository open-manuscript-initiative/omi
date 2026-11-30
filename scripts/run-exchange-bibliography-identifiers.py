"""Offline, digest-bound scholarly identifier and relation evidence."""
import importlib.util
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

spec=importlib.util.spec_from_file_location("biblatex",Path(__file__).with_name("run-exchange-biblatex-records.py"))
bl=importlib.util.module_from_spec(spec)
spec.loader.exec_module(bl)
bib,body,ref=bl.bib,bl.body,bl.ref
PROFILE="urn:omi:profile:reference-bibliography-identifier-relations:0.1.0"
INPUT="urn:omi:profile:bibliography-identifier-context:0.1.0"
BASE32="0123456789abcdefghjkmnpqrstvwxyz"
SCOPES={"publication":{"doi","ark"},"edition":{"isbn","doi","ark"},
        "container":{"issn","isbn","doi","ark"},
        "person":{"orcid","isni"},"organization":{"ror","isni"},
        "affiliation":{"ror","isni"}}
RELATIONS={"Cites","IsCitedBy","IsPartOf","HasPart","IsVersionOf","HasVersion",
           "IsNewVersionOf","IsPreviousVersionOf","IsSupplementTo","IsSupplementedBy",
           "IsDerivedFrom","IsSourceOf","IsIdenticalTo"}
TARGETS={"publication":{"doi","ark"},"edition":{"isbn","doi","ark"},
         "container":{"issn","isbn","doi","ark"}}
MAX_CONTEXT=1024*1024

def fail(code):
    raise body.ReviewError(code)

def strip_prefix(value,prefixes):
    for prefix in prefixes:
        if value[:len(prefix)].lower()==prefix.lower():
            return value[len(prefix):]
    return value

def mod112(value):
    total=0
    for c in value[:-1]:
        total=(total+int(c))*2
    check=(12-total%11)%11
    return value[-1]==("X" if check==10 else str(check))

def normalize(scheme,value):
    if not isinstance(scheme,str) or not isinstance(value,str) or not 1<=len(value)<=2048 or value!=value.strip() or any(ord(c)<32 or 127<=ord(c)<=159 or 0xD800<=ord(c)<=0xDFFF for c in value):
        fail("INVALID_IDENTIFIER_VALUE")
    link=None
    checksum=False
    if scheme=="doi":
        v=strip_prefix(value,("https://doi.org/","http://doi.org/","https://dx.doi.org/","http://dx.doi.org/","doi:"))
        # Restricted unescaped ASCII name subset; never URL-decode or
        # silently remove a terminal punctuation character.
        if not re.fullmatch(r"10\.[0-9]{4,}(?:\.[0-9]+)*/[A-Za-z0-9._;()/:-]+",v):
            fail("UNSUPPORTED_DOI_SYNTAX")
        v=v.lower()
        link="https://doi.org/"+quote(v,safe="/")
    elif scheme=="ark":
        v=strip_prefix(value,("https://n2t.net/","http://n2t.net/"))
        if not re.fullmatch(r"ark:/?[0-9]{5,}/[A-Za-z0-9_-]+(?:[./][A-Za-z0-9_-]+)*",v):
            fail("UNSUPPORTED_ARK_SYNTAX")
        v="ark:"+v[4:].lstrip("/")
        link="https://n2t.net/"+v
    elif scheme=="isbn":
        if not re.fullmatch(r"[0-9Xx]+(?:[ -][0-9Xx]+)*",value):
            fail("INVALID_ISBN_SYNTAX")
        v=value.replace("-","").replace(" ","").upper()
        if re.fullmatch(r"[0-9]{9}[0-9X]",v):
            nums=[int(c) for c in v[:-1]]+[10 if v[-1]=="X" else int(v[-1])]
            if sum((10-i)*n for i,n in enumerate(nums))%11:
                fail("INVALID_ISBN_CHECKSUM")
            # ISBN-10 denotes the same ISBN-13 in the 978 namespace.
            base="978"+v[:9]
            v=base+str((-sum(int(c)*(1 if i%2==0 else 3) for i,c in enumerate(base)))%10)
        elif re.fullmatch(r"97[89][0-9]{10}",v):
            if sum(int(c)*(1 if i%2==0 else 3) for i,c in enumerate(v))%10:
                fail("INVALID_ISBN_CHECKSUM")
        else:
            fail("INVALID_ISBN_SYNTAX")
        checksum=True
    elif scheme=="issn":
        if not re.fullmatch(r"[0-9]{4}-?[0-9]{3}[0-9Xx]",value):
            fail("INVALID_ISSN_SYNTAX")
        v=value.replace("-","").upper()
        nums=[int(c) for c in v[:-1]]+[10 if v[-1]=="X" else int(v[-1])]
        if sum((8-i)*n for i,n in enumerate(nums))%11:
            fail("INVALID_ISSN_CHECKSUM")
        v=v[:4]+"-"+v[4:]
        checksum=True
    elif scheme in {"orcid","isni"}:
        if scheme=="orcid":
            v=strip_prefix(value,("https://orcid.org/","http://orcid.org/"))
            if not re.fullmatch(r"(?:[0-9]{4}-){3}[0-9]{3}[0-9Xx]|[0-9]{15}[0-9Xx]",v):
                fail("INVALID_ORCID_SYNTAX")
            v=v.replace("-","").upper()
        else:
            if not re.fullmatch(r"(?:[0-9]{4} ){3}[0-9]{3}[0-9Xx]|[0-9]{15}[0-9Xx]",value):
                fail("INVALID_ISNI_SYNTAX")
            v=value.replace(" ","").upper()
        if not mod112(v):
            fail("INVALID_NAME_IDENTIFIER_CHECKSUM")
        if scheme=="orcid":
            v="-".join(v[i:i+4] for i in range(0,16,4))
            link="https://orcid.org/"+v
        checksum=True
    elif scheme=="ror":
        v=strip_prefix(value,("https://ror.org/","http://ror.org/","ror.org/")).lower()
        if not re.fullmatch(r"0[0-9a-hjkmnp-tv-z]{6}[0-9]{2}",v):
            fail("INVALID_ROR_SYNTAX")
        n=0
        for c in v[:7]:
            n=n*32+BASE32.index(c)
        if int(v[-2:])!=98-(n*100)%97:
            fail("INVALID_ROR_CHECKSUM")
        checksum=True
        link="https://ror.org/"+v
    else:
        fail("UNSUPPORTED_IDENTIFIER_SCHEME")
    return dict(scheme=scheme,sourceValue=value,canonicalValue=v,resolver=link,
                validation="checksum" if checksum else "restricted-syntax",resolution="not-checked")

def read_json(raw,limit):
    if not isinstance(raw,bytes) or len(raw)>limit:
        fail("RESOURCE_LIMIT")
    try:
        return json.loads(raw.decode("utf-8"),object_pairs_hook=bib.unique,parse_constant=lambda _:fail("INVALID_JSON"))
    except (ValueError,UnicodeError,RecursionError):
        fail("INVALID_JSON")

def check(records_raw,context_raw):
    records=read_json(records_raw,bib.MAX_INPUT)
    try:
        bl.validate(records)
    except (TypeError,KeyError,AttributeError,RecursionError):
        fail("INVALID_REFERENCE_RECORD")
    ctx=read_json(context_raw,MAX_CONTEXT)
    if not isinstance(ctx,dict) or set(ctx)!={"profile","recordsDigest","identifiers","relations"} or ctx["profile"]!=INPUT:
        fail("INVALID_IDENTIFIER_CONTEXT")
    if ctx["recordsDigest"]!=ref.digest(records_raw):
        fail("IDENTIFIER_CONTEXT_BINDING_MISMATCH")
    identifiers,relations=ctx["identifiers"],ctx["relations"]
    if not isinstance(identifiers,list) or len(identifiers)>1024 or not isinstance(relations,list) or len(relations)>512:
        fail("RESOURCE_LIMIT")
    byid={r["id"]:r for r in records}
    result=[]
    keys=set()
    own={}
    for row in identifiers:
        if not isinstance(row,dict) or not isinstance(row.get("recordId"),str) or row["recordId"] not in byid or not isinstance(row.get("scope"),str) or row["scope"] not in SCOPES:
            fail("INVALID_IDENTIFIER_OWNER")
        rid,scope=row["recordId"],row["scope"]
        rec=byid[rid]
        required={"recordId","scope","scheme","value"}
        index=None
        affiliation=None
        if scope in {"person","organization","affiliation"}:
            required.add("contributorOrdinal")
            index=row.get("contributorOrdinal")
            if type(index) is not int or not 1<=index<=len(rec["contributors"]):
                fail("INVALID_CONTRIBUTOR_OWNER")
            contributor=rec["contributors"][index-1]
            if contributor["kind"]!=("organization" if scope=="organization" else "person"):
                fail("IDENTIFIER_SCOPE_MISMATCH")
        if scope=="affiliation":
            required.add("affiliationName")
            affiliation=row.get("affiliationName")
            bib.model.value(affiliation)
        if set(row)!=required or not isinstance(row["scheme"],str) or row["scheme"] not in SCOPES[scope]:
            fail("IDENTIFIER_SCOPE_MISMATCH")
        n=normalize(row["scheme"],row["value"])
        key=(rid,scope,index,affiliation,n["scheme"],n["canonicalValue"])
        if key in keys:
            fail("DUPLICATE_SCOPED_IDENTIFIER")
        keys.add(key)
        result.append(dict(owner={k:row[k] for k in required-{"scheme","value"}},**n))
        if scope in {"publication","edition"}:
            own.setdefault((n["scheme"],n["canonicalValue"]),set()).add(rid)
    # Legacy scalar identifiers are not silently replaced or reassigned.
    # Require explicit binding to the proper entity; chapter ISBN refers
    # to its containing book, journal ISSN to its containing serial.
    for rec in records:
        for scheme in ("doi","isbn","issn"):
            if scheme not in rec["fields"]:
                continue
            scope={"doi":"publication","isbn":"container" if rec["type"] in {"chapter","conference-paper"} else "edition","issn":"container"}[scheme]
            n=normalize(scheme,rec["fields"][scheme])
            if (rec["id"],scope,None,None,scheme,n["canonicalValue"]) not in keys:
                fail("LEGACY_IDENTIFIER_BINDING_MISSING")
    edges=[]
    edge_keys=set()
    for row in relations:
        if not isinstance(row,dict) or set(row)!={"recordId","relation","target"} or not isinstance(row["recordId"],str) or row["recordId"] not in byid or not isinstance(row["relation"],str) or row["relation"] not in RELATIONS:
            fail("INVALID_RELATED_IDENTIFIER")
        target=row["target"]
        if not isinstance(target,dict) or set(target)!={"scope","scheme","value"} or not isinstance(target["scope"],str) or target["scope"] not in TARGETS or not isinstance(target["scheme"],str) or target["scheme"] not in TARGETS[target["scope"]]:
            fail("INVALID_RELATED_IDENTIFIER_TARGET")
        n=normalize(target["scheme"],target["value"])
        k=(row["recordId"],row["relation"],target["scope"],n["scheme"],n["canonicalValue"])
        if k in edge_keys:
            fail("DUPLICATE_RELATED_IDENTIFIER")
        if row["recordId"] in own.get((n["scheme"],n["canonicalValue"]),set()):
            fail("SELF_RELATED_IDENTIFIER")
        edge_keys.add(k)
        edges.append(dict(recordId=row["recordId"],relation=row["relation"],target=dict(scope=target["scope"],**n)))
    collisions=[dict(scheme=k[0],canonicalValue=k[1],recordIds=sorted(v))
                for k,v in sorted(own.items()) if len(v)>1]
    result_doc=dict(profile=PROFILE,identifiers=result,relations=edges,sharedPublicationIdentifiers=collisions)
    files={"records.json":records_raw,"identifier-context.json":context_raw,"identifiers.json":bib.dump(result_doc)}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",fixtureOutcome="pass",
                recordCount=len(records),identifierCount=len(result),relationCount=len(edges),
                artifacts={k:ref.digest(v) for k,v in files.items()},
                diagnostics=["OFFLINE_IDENTIFIER_EVIDENCE_ONLY","CHECKSUM_NOT_REGISTRATION_OR_OWNERSHIP",
                             "NO_NETWORK_RESOLUTION_OR_AUTOMATIC_RECORD_MERGE","RELATIONS_ASSERTED_NOT_VERIFIED",
                             "DOI_AND_ARK_RESTRICTED_SYNTAX","STUDIO_ADAPTER_NOT_TESTED"]+
                             (["SHARED_PUBLICATION_IDENTIFIER_REVIEW_REQUIRED"] if collisions else []))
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
        print(json.dumps({"profile":PROFILE,"identifierCount":report["identifierCount"],"relationCount":report["relationCount"]}))
        return 0
    except body.ReviewError as exc:
        print(json.dumps({"code":str(exc)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
