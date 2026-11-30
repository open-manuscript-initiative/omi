"""Bounded UTF-8 BibTeX record exchange, not a TeX interpreter."""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE=Path(__file__).parent
spec=importlib.util.spec_from_file_location("contributors",HERE/"run-exchange-web-contributor-bibliography-roundtrip.py")
model=importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)
body,ref=model.body,model.ref
PROFILE="urn:omi:profile:reference-bibtex-record-exchange:0.1.0"
TYPES={"article":"journal","book":"book","incollection":"chapter"}
EXPORT={"journal":"article","book":"book","collection":"book","chapter":"incollection"}
FIELDS={"title":"title","journal":"journal","booktitle":"containerTitle","year":"year",
        "publisher":"publisher","address":"publisherPlace","volume":"volume","number":"issue",
        "doi":"doi","isbn":"isbn","issn":"issn"}
ALLOWED=set(FIELDS)|set(model.ROLES)|{"language","pages"}
TOKEN=re.compile(r"[A-Za-z][A-Za-z0-9_-]*")
KEY=re.compile(r"[A-Za-z_][A-Za-z0-9_.-]{0,127}")
PAGE=re.compile(r"([A-Za-z0-9]+)(?:--?([A-Za-z0-9]+))?")
AND=re.compile(r"\s+and\s+",re.I)
MAX_INPUT=body.MAX_BYTES

def fail(code):
    raise body.ReviewError(code)

def dump(value):
    raw=json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    if len(raw)>MAX_INPUT:
        fail("RESOURCE_LIMIT")
    return raw

def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result:
            fail("DUPLICATE_JSON_MEMBER")
        result[k]=v
    return result

def scalar(value):
    model.value(value)
    if any(c in value for c in "{}\\%$#&_^~<>") or any(127<=ord(c)<=159 for c in value):
        fail("UNSUPPORTED_BIBTEX_LITERAL")
    return value

def names(value,role):
    # Split only at a top-level name delimiter. Corporate names are one
    # brace-protected literal, with no arbitrary TeX grouping or macros.
    rows=[]
    start=0
    depth=0
    i=0
    while i<len(value):
        c=value[i]
        if c=="{":
            depth+=1
            if depth>1:
                fail("UNSUPPORTED_BIBTEX_NAME")
        elif c=="}":
            depth-=1
            if depth<0:
                fail("UNSUPPORTED_BIBTEX_NAME")
        if depth==0:
            match=AND.match(value,i)
            if match:
                rows.append(value[start:i].strip())
                i=match.end()
                start=i
                continue
        i+=1
    if depth:
        fail("UNSUPPORTED_BIBTEX_NAME")
    rows.append(value[start:].strip())
    if not 1<=len(rows)<=32:
        fail("RESOURCE_LIMIT")
    result=[]
    for row in rows:
        if row.startswith("{") and row.endswith("}"):
            result.append(dict(role=role,kind="organization",literal=scalar(row[1:-1])))
        elif row.count(",")==1:
            family,given=(s.strip() for s in row.split(","))
            result.append(dict(role=role,kind="person",family=scalar(family),given=scalar(given)))
        else:
            fail("AMBIGUOUS_BIBTEX_NAME")
    return result

def name_value(entry,role):
    out=[]
    for a in entry["contributors"]:
        if a["role"]!=role:
            continue
        if a["kind"]=="organization":
            out.append("{"+scalar(a["literal"])+"}")
        else:
            family,given=scalar(a["family"]),scalar(a["given"])
            if "," in family or "," in given or AND.search(family) or AND.search(given):
                fail("AMBIGUOUS_BIBTEX_NAME")
            out.append(family+", "+given)
    return " and ".join(out)

class Parser:
    types=TYPES
    allowed=ALLOWED

    def __init__(self,data):
        if not isinstance(data,bytes) or len(data)>MAX_INPUT:
            fail("RESOURCE_LIMIT")
        try:
            self.s=data.decode("utf-8-sig")
        except UnicodeError:
            fail("INVALID_BIBTEX_ENCODING")
        if "\x00" in self.s:
            fail("INVALID_BIBTEX_ENCODING")
        self.i=0
    def ws(self):
        while self.i<len(self.s) and self.s[self.i] in " \t\r\n":
            self.i+=1
    def peek(self):
        self.ws()
        return self.s[self.i:self.i+1]
    def take(self,c):
        if self.peek()!=c:
            fail("INVALID_BIBTEX_SYNTAX")
        self.i+=1
    def token(self,pattern):
        self.ws()
        m=pattern.match(self.s,self.i)
        if not m:
            fail("INVALID_BIBTEX_SYNTAX")
        self.i=m.end()
        return m.group()
    def value(self,field):
        c=self.peek()
        if c not in ("{",'"'):
            if field!="year":
                fail("UNSUPPORTED_BIBTEX_EXPRESSION")
            return self.token(re.compile(r"[0-9]{4}"))
        self.i+=1
        start=self.i
        depth=0
        while self.i<len(self.s):
            ch=self.s[self.i]
            if ch=="\\":
                fail("UNSUPPORTED_BIBTEX_MACRO")
            if ch=="}" and c=="{" and depth==0 or ch=='"' and c=='"' and depth==0:
                result=self.s[start:self.i]
                self.i+=1
                if len(result)>65536:
                    fail("RESOURCE_LIMIT")
                return result
            if ch=="{":
                depth+=1
                if depth>1:
                    fail("UNSUPPORTED_BIBTEX_GROUP")
            elif ch=="}":
                depth-=1
                if depth<0:
                    fail("INVALID_BIBTEX_SYNTAX")
            self.i+=1
        fail("UNCLOSED_BIBTEX_VALUE")
    def entries(self):
        entries=[]
        seen=set()
        while self.peek():
            self.take("@")
            typ=self.token(TOKEN).lower()
            if typ not in self.types:
                fail("UNSUPPORTED_BIBTEX_ENTRY_TYPE")
            self.take("{")
            ident=self.token(KEY)
            if ident.casefold() in seen:
                fail("DUPLICATE_BIBTEX_KEY")
            seen.add(ident.casefold())
            self.take(",")
            fields={}
            while self.peek()!="}":
                field=self.token(TOKEN).lower()
                if field not in self.allowed or field in fields:
                    fail("UNKNOWN_OR_DUPLICATE_BIBTEX_FIELD")
                self.take("=")
                fields[field]=self.value(field)
                if self.peek()=="}":
                    break
                self.take(",")
            self.take("}")
            entries.append((typ,ident,fields))
            if len(entries)>128:
                fail("RESOURCE_LIMIT")
        if not entries:
            fail("EMPTY_BIBTEX_DATABASE")
        return entries

def validate(records):
    if not isinstance(records,list) or not 1<=len(records)<=128:
        fail("RESOURCE_LIMIT")
    seen=set()
    for entry in records:
        if not isinstance(entry,dict) or not isinstance(entry.get("id"),str) or not KEY.fullmatch(entry["id"]):
            fail("INVALID_BIBTEX_KEY")
        key=entry["id"].casefold()
        if key in seen:
            fail("DUPLICATE_BIBTEX_KEY")
        seen.add(key)
    # The existing record validator also requires a paragraph. This inert
    # validation-only row is never emitted or added to the record database.
    dummy="_omi_validation"
    while dummy.casefold() in seen:
        dummy+="_"
    model.validate(dict(paragraphs=[dict(id=dummy,language="en",text="x")],
                        bibliography=records,citations=[]))
    return records

def decode(data,language=None):
    if language is not None and (not isinstance(language,str) or not ref.LANG.fullmatch(language) or language.lower()=="und"):
        fail("EXPLICIT_LANGUAGE_REQUIRED")
    records=[]
    for typ,ident,raw in Parser(data).entries():
        lang=raw.get("language",language)
        if not isinstance(lang,str) or not ref.LANG.fullmatch(lang) or lang.lower()=="und":
            fail("EXPLICIT_LANGUAGE_REQUIRED")
        fields={v:scalar(raw[k]) for k,v in FIELDS.items() if k in raw}
        if "pages" in raw:
            match=PAGE.fullmatch(raw["pages"])
            if not match:
                fail("UNSUPPORTED_BIBTEX_PAGE_RANGE")
            fields["firstPage"]=match.group(1)
            if match.group(2):
                fields["lastPage"]=match.group(2)
        contributors=[a for role in model.ROLES if role in raw for a in names(raw[role],role)]
        kind=TYPES[typ]
        if typ=="book" and "author" not in raw and "editor" in raw:
            kind="collection"
        records.append(dict(id=ident,language=lang,type=kind,contributors=contributors,fields=fields))
    validate(records)
    return records

def encode(records):
    validate(records)
    out=[]
    for entry in records:
        raw={}
        for role in model.ROLES:
            value=name_value(entry,role)
            if value:
                raw[role]=value
        raw["language"]=scalar(entry["language"])
        fields=entry["fields"]
        for key,target in FIELDS.items():
            if target in fields:
                raw[key]=scalar(fields[target])
        if "firstPage" in fields:
            value=fields["firstPage"]
            if "lastPage" in fields:
                value+="--"+fields["lastPage"]
            if not PAGE.fullmatch(value) or "-" in fields["firstPage"] or "-" in fields.get("lastPage",""):
                fail("UNSUPPORTED_BIBTEX_PAGE_RANGE")
            raw["pages"]=value
        lines=["@"+EXPORT[entry["type"]]+"{"+entry["id"]+","]
        lines.extend("  "+k+" = {"+v+"}," for k,v in raw.items())
        lines.append("}")
        out.append("\n".join(lines))
    data=("\n\n".join(out)+"\n").encode("utf-8")
    if len(data)>MAX_INPUT:
        fail("RESOURCE_LIMIT")
    # Reject semantic ambiguities introduced by export instead of claiming
    # a successful round trip on the serializer's own unchecked output.
    if decode(data)!=records:
        fail("BIBTEX_RECORD_PROJECTION_MISMATCH")
    return data

def run(source,route,language=None):
    if route=="import":
        records=decode(source,language)
        returned=encode(records)
    elif route=="export":
        if language is not None:
            fail("UNEXPECTED_LANGUAGE_FALLBACK")
        try:
            records=json.loads(source,object_pairs_hook=unique,parse_constant=lambda _:fail("INVALID_JSON"))
        except (ValueError,UnicodeError,RecursionError):
            fail("INVALID_JSON")
        try:
            returned=encode(records)
        except (KeyError,TypeError,AttributeError,RecursionError):
            fail("INVALID_REFERENCE_RECORD")
    else:
        fail("UNSUPPORTED_ROUTE")
    restored=decode(returned)
    checks=[]
    for ident,key in (("record-identity","id"),("record-language","language"),
                      ("publication-type","type"),("contributor-order-and-roles","contributors"),
                      ("structured-fields","fields")):
        checks.append(dict(id=ident,outcome="pass" if [r[key] for r in records]==[r[key] for r in restored] else "fail"))
    checks.extend(dict(id=key,outcome="indeterminate") for key in ("native-bibtex-processing","style-rendering","complete-format-coverage"))
    files={"records.json":dump(records),"bibliography.bib":returned}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(c["outcome"]!="fail" for c in checks) else "fail",
                route=route,recordCount=len(records),explicitLanguageFallback=language,checks=checks,
                artifacts=dict(source=ref.digest(source),**{k:ref.digest(v) for k,v in files.items()}),
                diagnostics=["RESTRICTED_UTF8_BIBTEX_SUBSET","LANGUAGE_TRANSLATOR_AND_IDENTIFIER_EXTENSION_FIELDS",
                             "NO_TEX_MACRO_EXECUTION","NO_CROSSREF_OR_STRING_EXPANSION","NO_CITATION_ANCHOR_TRANSFER",
                             "NATIVE_BIBTEX_ENGINE_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED"])
    return report,files

def main():
    if len(sys.argv) not in (4,5):
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        with Path(sys.argv[2]).open("rb") as stream:
            source=stream.read(MAX_INPUT+1)
        if len(source)>MAX_INPUT:
            fail("RESOURCE_LIMIT")
        report,files=run(source,sys.argv[1],sys.argv[4] if len(sys.argv)==5 else None)
        out=Path(sys.argv[3])
        out.mkdir()
        for name,data in files.items():
            with (out/name).open("xb") as stream:
                stream.write(data)
        with (out/"report.json").open("xb") as stream:
            stream.write(dump(report))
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
