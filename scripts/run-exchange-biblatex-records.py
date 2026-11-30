"""Restricted BibLaTeX record extension, without Biber/TeX execution."""
import datetime
import importlib.util
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

spec=importlib.util.spec_from_file_location("bibtex",Path(__file__).with_name("run-exchange-bibtex-records.py"))
bib=importlib.util.module_from_spec(spec)
spec.loader.exec_module(bib)
body,ref=bib.body,bib.ref
PROFILE="urn:omi:profile:reference-biblatex-record-exchange:0.1.0"
TYPES={"article":"journal","book":"book","collection":"collection","incollection":"chapter",
       "proceedings":"proceedings","inproceedings":"conference-paper","thesis":"thesis",
       "report":"report","online":"online"}
EXPORT={v:k for k,v in TYPES.items()}
MAP={"title":"title","subtitle":"subtitle","journaltitle":"journal","booktitle":"containerTitle",
     "publisher":"publisher","location":"publisherPlace","volume":"volume","number":"issue",
     "doi":"doi","isbn":"isbn","issn":"issn","date":"publicationDate","year":"year",
     "urldate":"accessDate","url":"url","language":"languageLabel","langid":"localizationId",
     "institution":"institution","type":"genre","edition":"edition","series":"series",
     "eventtitle":"eventTitle","venue":"eventVenue","eventdate":"eventDate"}
COMMON={"title","subtitle","publicationDate","year","languageLabel","localizationId","doi","url","accessDate"}
BOOK={"publisher","publisherPlace","isbn","volume","edition","series"}
PAGE_FIELDS={"firstPage","lastPage"}
ALLOWED_BY_TYPE={
    "journal":COMMON|{"journal","volume","issue","issn"}|PAGE_FIELDS,
    "book":COMMON|BOOK|PAGE_FIELDS,
    "collection":COMMON|BOOK|PAGE_FIELDS,
    "chapter":COMMON|BOOK|{"containerTitle"}|PAGE_FIELDS,
    "proceedings":COMMON|BOOK|{"eventTitle","eventVenue","eventDate"},
    "conference-paper":COMMON|BOOK|{"containerTitle","eventTitle","eventVenue","eventDate"}|PAGE_FIELDS,
    "thesis":COMMON|{"institution","publisherPlace","genre"},
    "report":COMMON|{"institution","publisherPlace","genre","issue","series"},
    "online":COMMON,
}
REQUIRED={"journal":{"journal"},"book":{"publisher"},"collection":{"publisher"},
          "chapter":{"publisher","containerTitle"},"proceedings":{"eventTitle"},
          "conference-paper":{"containerTitle"},"thesis":{"institution","genre"},
          "report":{"institution","genre"},"online":{"url"}}
# Only aliases with exact field semantics are accepted; two spellings
# for the same property in one record are rejected, even if equal.
ALIASES={"journal":"journaltitle","address":"location"}
ROLES=bib.model.ROLES
DATE=re.compile(r"([0-9]{4})(?:-([0-9]{2})(?:-([0-9]{2}))?)?")
MAX_INPUT=bib.MAX_INPUT

def fail(code):
    raise body.ReviewError(code)

class Parser(bib.Parser):
    types=TYPES
    allowed=set(MAP)|set(ALIASES)|set(ROLES)|{"pages"}

def date(value):
    m=DATE.fullmatch(value)
    if not m:
        fail("UNSUPPORTED_BIBLATEX_DATE")
    y,mo,day=(int(x) if x else None for x in m.groups())
    try:
        datetime.date(y,mo or 1,day or 1)
    except ValueError:
        fail("INVALID_BIBLATEX_DATE")
    if mo==0 or day==0:
        fail("INVALID_BIBLATEX_DATE")
    return value

def url(value):
    # URI is inert metadata. Do not fetch it or infer a record identifier.
    try:
        parsed=urlsplit(value)
        valid=parsed.scheme in ("https","http") and bool(parsed.hostname) and parsed.username is None and parsed.password is None
        _=parsed.port
    except ValueError:
        valid=False
    if not valid or any(c.isspace() or c in "{}\\<>\"'\u007f" or ord(c)<32 for c in value):
        fail("INVALID_BIBLATEX_URL")
    return value

def scalar(key,value):
    bib.model.value(value)
    if key=="url":
        return url(value)
    bib.scalar(value)
    if key in {"publicationDate","accessDate","eventDate"}:
        date(value)
    if key=="year" and (not re.fullmatch(r"[0-9]{4}",value) or value=="0000"):
        fail("INVALID_BIBLATEX_DATE")
    if key=="localizationId" and not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}",value):
        fail("INVALID_BIBLATEX_LOCALIZATION_ID")
    # BibLaTeX language is a list of labels, not a BCP 47 language tag.
    # This profile supports one literal label only.
    if key=="languageLabel" and bib.AND.search(value):
        fail("UNSUPPORTED_BIBLATEX_LANGUAGE_LIST")
    if key in {"publisher","publisherPlace","institution"} and bib.AND.search(value):
        fail("UNSUPPORTED_BIBLATEX_LITERAL_LIST")
    return value

def validate(records):
    if not isinstance(records,list) or not 1<=len(records)<=128:
        fail("RESOURCE_LIMIT")
    seen=set()
    for entry in records:
        if not isinstance(entry,dict) or set(entry)!={"id","type","contributors","fields"}:
            fail("INVALID_REFERENCE_RECORD")
        ident,kind,contributors,fields=(entry[k] for k in ("id","type","contributors","fields"))
        if not isinstance(ident,str) or not bib.KEY.fullmatch(ident) or ident.casefold() in seen:
            fail("INVALID_OR_DUPLICATE_BIBLATEX_KEY")
        seen.add(ident.casefold())
        if not isinstance(kind,str) or kind not in EXPORT or not isinstance(fields,dict) or set(fields)-ALLOWED_BY_TYPE[kind] or not REQUIRED[kind]|{"title"}<=set(fields):
            fail("INCOMPATIBLE_BIBLATEX_FIELDS")
        if ("publicationDate" in fields)==("year" in fields):
            fail("EXPLICIT_SINGLE_PUBLICATION_DATE_REQUIRED")
        if "accessDate" in fields and "url" not in fields:
            fail("ACCESS_DATE_WITHOUT_URL")
        if "lastPage" in fields and "firstPage" not in fields:
            fail("INCOMPLETE_PAGE_RANGE")
        for key,value in fields.items():
            scalar(key,value)
            if key in PAGE_FIELDS and not re.fullmatch(r"[A-Za-z0-9]+",value):
                fail("UNSUPPORTED_BIBLATEX_PAGE_RANGE")
        if not isinstance(contributors,list) or not 1<=len(contributors)<=32:
            fail("INVALID_BIBLATEX_CONTRIBUTORS")
        roles=[]
        for a in contributors:
            if not isinstance(a,dict) or a.get("role") not in ROLES:
                fail("INVALID_BIBLATEX_CONTRIBUTORS")
            roles.append(a["role"])
            if a.get("kind")=="person" and set(a)=={"role","kind","family","given"}:
                bib.scalar(a["family"]);bib.scalar(a["given"])
            elif a.get("kind")=="organization" and set(a)=={"role","kind","literal"}:
                bib.scalar(a["literal"])
            else:
                fail("INVALID_BIBLATEX_CONTRIBUTORS")
        if roles!=sorted(roles,key=ROLES.index):
            fail("NONCANONICAL_CONTRIBUTOR_ROLE_ORDER")
        if kind in {"collection","proceedings"}:
            if "author" in roles or "editor" not in roles:
                fail("INVALID_BIBLATEX_COLLECTION_CONTRIBUTORS")
        elif "author" not in roles:
            fail("MISSING_AUTHOR")
    return records

def decode(raw):
    records=[]
    for typ,ident,fields in Parser(raw).entries():
        for alias,key in ALIASES.items():
            if alias in fields:
                if key in fields:
                    fail("DUPLICATE_BIBLATEX_ALIAS")
                fields[key]=fields.pop(alias)
        values={v:fields[k] for k,v in MAP.items() if k in fields}
        if "pages" in fields:
            m=bib.PAGE.fullmatch(fields["pages"])
            if not m:
                fail("UNSUPPORTED_BIBLATEX_PAGE_RANGE")
            values["firstPage"]=m.group(1)
            if m.group(2):
                values["lastPage"]=m.group(2)
        contributors=[a for role in ROLES if role in fields for a in bib.names(fields[role],role)]
        records.append(dict(id=ident,type=TYPES[typ],contributors=contributors,fields=values))
    return validate(records)

def encode(records):
    validate(records)
    entries=[]
    for entry in records:
        values={}
        for role in ROLES:
            value=bib.name_value(entry,role)
            if value:
                values[role]=value
        fields=entry["fields"]
        for key,target in MAP.items():
            if target in fields:
                values[key]=fields[target]
        if "firstPage" in fields:
            values["pages"]=fields["firstPage"]+("--"+fields["lastPage"] if "lastPage" in fields else "")
        lines=["@"+EXPORT[entry["type"]]+"{"+entry["id"]+","]
        lines.extend("  "+k+" = {"+v+"}," for k,v in values.items())
        lines.append("}")
        entries.append("\n".join(lines))
    raw=("\n\n".join(entries)+"\n").encode()
    if len(raw)>MAX_INPUT:
        fail("RESOURCE_LIMIT")
    if decode(raw)!=records:
        fail("BIBLATEX_RECORD_PROJECTION_MISMATCH")
    return raw

def core_projection(records,language):
    """Optional exact subset projection; never conflate language and langid."""
    validate(records)
    if not isinstance(language,str) or not ref.LANG.fullmatch(language) or language.lower()=="und":
        fail("EXPLICIT_LANGUAGE_REQUIRED")
    result=[]
    supported=set(bib.FIELDS.values())|PAGE_FIELDS
    for entry in records:
        if entry["type"] not in bib.EXPORT:
            fail("BIBLATEX_CORE_PROJECTION_UNSUPPORTED")
        fields=dict(entry["fields"])
        if "publicationDate" in fields:
            if not re.fullmatch(r"[0-9]{4}",fields["publicationDate"]):
                fail("BIBLATEX_CORE_PROJECTION_UNSUPPORTED")
            fields["year"]=fields.pop("publicationDate")
        if set(fields)-supported:
            fail("BIBLATEX_CORE_PROJECTION_UNSUPPORTED")
        result.append(dict(id=entry["id"],language=language,type=entry["type"],
                           contributors=entry["contributors"],fields=fields))
    return bib.validate(result)

def run(source,route):
    if not isinstance(source,bytes) or len(source)>MAX_INPUT:
        fail("RESOURCE_LIMIT")
    if route=="import":
        records=decode(source)
    elif route=="export":
        try:
            records=json.loads(source,object_pairs_hook=bib.unique,parse_constant=lambda _:fail("INVALID_JSON"))
        except (ValueError,UnicodeError,RecursionError):
            fail("INVALID_JSON")
    else:
        fail("UNSUPPORTED_ROUTE")
    try:
        native=encode(records)
    except (TypeError,KeyError,AttributeError,RecursionError):
        fail("INVALID_REFERENCE_RECORD")
    restored=decode(native)
    checks=[dict(id=name,outcome="pass" if [e[k] for e in records]==[e[k] for e in restored] else "fail")
            for name,k in (("record-identity","id"),("publication-type","type"),("contributor-order-and-roles","contributors"),("structured-fields","fields"))]
    checks.extend(dict(id=name,outcome="indeterminate") for name in
                  ("native-biber-processing","style-rendering","complete-format-coverage","canonical-omi-compatibility"))
    files={"records.json":bib.dump(records),"bibliography.bib":native}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(c["outcome"]!="fail" for c in checks) else "fail",
                route=route,recordCount=len(records),checks=checks,
                artifacts=dict(source=ref.digest(source),**{k:ref.digest(v) for k,v in files.items()}),
                diagnostics=["RESTRICTED_BIBLATEX_EXTENSION_MODEL","LANGUAGE_LABEL_AND_LOCALIZATION_ID_DISTINCT",
                             "NO_TEX_MACRO_OR_INHERITANCE_EXECUTION","NO_URI_LOOKUP","NO_CITATION_ANCHOR_TRANSFER",
                             "BIBER_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED"])
    return report,files

def main():
    if len(sys.argv)!=4:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        with Path(sys.argv[2]).open("rb") as stream:
            source=stream.read(MAX_INPUT+1)
        report,files=run(source,sys.argv[1])
        out=Path(sys.argv[3])
        out.mkdir()
        for name,data in files.items():
            with (out/name).open("xb") as stream:
                stream.write(data)
        with (out/"report.json").open("xb") as stream:
            stream.write(bib.dump(report))
        print(json.dumps({"profile":PROFILE,"recordCount":report["recordCount"],"fixtureOutcome":report["fixtureOutcome"]}))
        return 0 if report["fixtureOutcome"]=="pass" else 1
    except body.ReviewError as exc:
        print(json.dumps({"code":str(exc)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_OR_OUTPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())
