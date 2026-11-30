"""Restricted UTF-8 RIS record exchange with explicit type-dependent mapping."""
import importlib.util
import json
import re
import sys
from pathlib import Path

spec=importlib.util.spec_from_file_location("biblatex",Path(__file__).with_name("run-exchange-biblatex-records.py"))
bl=importlib.util.module_from_spec(spec)
spec.loader.exec_module(bl)
bib,body,ref=bl.bib,bl.body,bl.ref
PROFILE="urn:omi:profile:reference-ris-record-exchange:0.1.0"
TYPES={"JOUR":"journal","BOOK":"book","EDBOOK":"collection","CHAP":"chapter",
       "CPAPER":"conference-paper","THES":"thesis","RPRT":"report","ELEC":"online"}
EXPORT={v:k for k,v in TYPES.items()}
# CONF is deliberately excluded: existing producers disagree on whether
# it denotes a complete proceedings volume or a conference contribution.
COMMON={"TI":"title","DO":"doi","UR":"url","LA":"languageLabel"}
REPEAT={"AU","A1","ED","A2","A3","A4"}
TAG=re.compile(r"([A-Z][A-Z0-9])  -(?: (.*))?")
MAX_INPUT=bib.MAX_INPUT

def fail(code):
    raise body.ReviewError(code)

def rows(raw):
    if not isinstance(raw,bytes) or len(raw)>MAX_INPUT:
        fail("RESOURCE_LIMIT")
    try:
        text=raw.decode("utf-8-sig")
    except UnicodeError:
        fail("INVALID_RIS_ENCODING")
    if "\r" in text.replace("\r\n",""):
        fail("INVALID_RIS_LINE_ENDING")
    result=[]
    entry=None
    for line in text.replace("\r\n","\n").split("\n"):
        if not line.strip():
            if entry is not None:
                fail("UNEXPECTED_RIS_BLANK_LINE")
            continue
        match=TAG.fullmatch(line)
        if not match:
            fail("INVALID_RIS_TAG_LINE")
        tag,value=match.group(1),match.group(2) or ""
        if tag=="TY":
            if entry is not None or value not in TYPES:
                fail("UNSUPPORTED_RIS_RECORD_TYPE_OR_BOUNDARY")
            entry=(value,{})
        elif tag=="ER":
            if entry is None or value:
                fail("INVALID_RIS_RECORD_BOUNDARY")
            result.append(entry)
            entry=None
            if len(result)>128:
                fail("RESOURCE_LIMIT")
        elif entry is None or not value or value!=value.strip() or len(value)>4096 or any(ord(c)<32 or 127<=ord(c)<=159 for c in value):
            fail("INVALID_RIS_VALUE")
        else:
            fields=entry[1]
            if tag in fields and tag not in REPEAT:
                fail("DUPLICATE_RIS_TAG")
            fields.setdefault(tag,[]).append(value)
            if len(fields[tag])>32 or len(fields)>64:
                fail("RESOURCE_LIMIT")
    if entry is not None or not result:
        fail("INVALID_RIS_RECORD_BOUNDARY")
    return result

def one(fields,*tags):
    found=[tag for tag in tags if tag in fields]
    if len(found)>1:
        fail("AMBIGUOUS_RIS_ALIAS")
    return fields.pop(found[0])[0] if found else None

def names(fields,role,*tags):
    found=[tag for tag in tags if tag in fields]
    if len(found)>1:
        fail("AMBIGUOUS_RIS_CREATOR_ALIAS")
    result=[]
    for value in fields.pop(found[0],[]) if found else []:
        if value.count(",")!=1:
            fail("AMBIGUOUS_RIS_NAME")
        family,given=value.split(",")
        if not family or family!=family.strip():
            fail("AMBIGUOUS_RIS_NAME")
        if given=="":
            result.append(dict(role=role,kind="organization",literal=bib.scalar(family)))
        elif given.startswith(" ") and given[1:]==given[1:].strip() and given[1:]:
            result.append(dict(role=role,kind="person",family=bib.scalar(family),given=bib.scalar(given[1:])))
        elif given==given.strip() and given:
            result.append(dict(role=role,kind="person",family=bib.scalar(family),given=bib.scalar(given)))
        else:
            fail("AMBIGUOUS_RIS_NAME")
    return result

def date(value):
    # Recognize ISO and explicit slash-separated RIS date components,
    # including the common empty trailing components, not free-text seasons.
    if "/" in value:
        match=re.fullmatch(r"([0-9]{4})(?:/([0-9]{2})(?:/([0-9]{2}))?)?/{0,3}",value)
        if not match or value.count("/")>3:
            fail("UNSUPPORTED_RIS_DATE")
        value="-".join(x for x in match.groups() if x is not None)
    return bl.date(value)

def native_date(value):
    return value.replace("-","/")+"/"

def field_mapping(kind):
    mapping=dict(COMMON)
    if kind=="journal":
        mapping.update(JF="journal",VL="volume",IS="issue",SN="issn",SP="firstPage",EP="lastPage")
    if kind in {"book","collection","chapter","conference-paper"}:
        mapping.update(PB="publisher",CY="publisherPlace",VL="volume",SN="isbn",ET="edition",T3="series")
    if kind in {"chapter","conference-paper"}:
        mapping.update(SP="firstPage",EP="lastPage")
    if kind=="chapter":
        mapping["T2"]="containerTitle"
    if kind=="conference-paper":
        # Explicit Zotero-compatible C3 convention, not a generic RIS rule.
        mapping.pop("CY")
        mapping.update(C3="containerTitle",T2="eventTitle",C1="publisherPlace")
    if kind in {"thesis","report"}:
        mapping.update(PB="institution",CY="publisherPlace",M3="genre")
    if kind=="report":
        mapping.update(SN="issue",T2="series")
    return mapping

def decode_with_evidence(raw):
    parsed=rows(raw)
    reserved=set()
    for _,tags in parsed:
        if "ID" in tags:
            ident=tags["ID"][0]
            if not bib.KEY.fullmatch(ident) or ident.casefold() in reserved:
                fail("INVALID_OR_DUPLICATE_RIS_ID")
            reserved.add(ident.casefold())
    records=[]
    identities=[]
    for ordinal,(typ,fields) in enumerate(parsed,1):
        kind=TYPES[typ]
        ident=one(fields,"ID")
        provided=ident is not None
        if not provided:
            ident="ris"+str(ordinal)
            while ident.casefold() in reserved:
                ident+="_"
            reserved.add(ident.casefold())
        identities.append(dict(ordinal=ordinal,id=ident,sourceId=ident if provided else None,generated=not provided))
        authors=names(fields,"author","AU","A1")
        # A2 is only a supported editor alias in article/chapter/conference
        # records. Book A2 can mean series editor, so use ED or A3 there.
        editors=names(fields,"editor",*(("ED","A3") if kind in {"book","collection"} else
                      ("ED","A2") if kind in {"journal","chapter","conference-paper"} else ("ED",)))
        translators=names(fields,"translator","A4") if kind!="conference-paper" else []
        contributors=authors+editors+translators
        if kind=="book" and not authors and editors:
            kind="collection"
        values={}
        title=one(fields,"TI","T1")
        if title is not None:
            values["title"]=title
        if kind=="journal":
            # JF and T2 are full-container conventions in this profile.
            # JO/J2/JA can contain abbreviations and are not equated.
            journal=one(fields,"JF","T2")
            if journal is not None:
                values["journal"]=journal
        for tag,key in field_mapping(kind).items():
            if tag in {"TI","JF"}:
                continue
            value=one(fields,tag)
            if value is not None:
                values[key]=value
        py=one(fields,"PY")
        da=one(fields,"DA","Y1")
        if py is not None:
            py=date(py)
        if da is not None:
            da=date(da)
            if py is not None and not (py==da or len(py)==4 and da[:4]==py):
                fail("CONFLICTING_RIS_DATES")
            values["publicationDate"]=da
        elif py is not None:
            values["year" if len(py)==4 else "publicationDate"]=py
        access=one(fields,"Y2")
        if access is not None:
            values["accessDate"]=date(access)
        if fields:
            fail("UNMAPPED_RIS_TAG")
        records.append(dict(id=ident,type=kind,contributors=contributors,fields=values))
    bl.validate(records)
    return records,identities

def decode(raw):
    return decode_with_evidence(raw)[0]

def encode(records):
    bl.validate(records)
    out=[]
    for record in records:
        kind=record["type"]
        if kind not in EXPORT:
            fail("UNSUPPORTED_RIS_RECORD_TYPE")
        fields=record["fields"]
        mapping=field_mapping(kind)
        supported=set(mapping.values())|{"year","publicationDate","accessDate"}
        if set(fields)-supported:
            fail("UNMAPPED_RIS_FIELD")
        lines=["TY  - "+EXPORT[kind],"ID  - "+record["id"]]
        for a in record["contributors"]:
            role=a["role"]
            if kind=="conference-paper" and role=="translator":
                fail("UNMAPPED_RIS_CREATOR_ROLE")
            tag={"author":"AU","editor":"ED","translator":"A4"}[role]
            if a["kind"]=="organization":
                if "," in a["literal"]:
                    fail("AMBIGUOUS_RIS_NAME")
                value=a["literal"]+","
            else:
                if "," in a["family"] or "," in a["given"]:
                    fail("AMBIGUOUS_RIS_NAME")
                value=a["family"]+", "+a["given"]
            lines.append(tag+"  - "+value)
        for tag,key in mapping.items():
            if key in fields:
                lines.append(tag+"  - "+fields[key])
        if "publicationDate" in fields:
            lines.append("DA  - "+native_date(fields["publicationDate"]))
        else:
            lines.append("PY  - "+fields["year"])
        if "accessDate" in fields:
            lines.append("Y2  - "+native_date(fields["accessDate"]))
        lines.append("ER  - ")
        out.append("\n".join(lines))
    raw=("\n\n".join(out)+"\n").encode("utf-8")
    if len(raw)>MAX_INPUT:
        fail("RESOURCE_LIMIT")
    if decode(raw)!=records:
        fail("RIS_RECORD_PROJECTION_MISMATCH")
    return raw

def run(source,route):
    if not isinstance(source,bytes) or len(source)>MAX_INPUT:
        fail("RESOURCE_LIMIT")
    if route=="import":
        records,identities=decode_with_evidence(source)
    elif route=="export":
        try:
            records=json.loads(source,object_pairs_hook=bib.unique,parse_constant=lambda _:fail("INVALID_JSON"))
        except (ValueError,UnicodeError,RecursionError):
            fail("INVALID_JSON")
        try:
            bl.validate(records)
        except (TypeError,KeyError,AttributeError,RecursionError):
            fail("INVALID_REFERENCE_RECORD")
        identities=[dict(ordinal=i,id=r["id"],sourceId=r["id"],generated=False) for i,r in enumerate(records,1)]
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
                  ("native-application-import","style-rendering","complete-format-coverage","canonical-omi-compatibility"))
    files={"records.json":bib.dump(records),"bibliography.ris":native}
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="incomplete",
                fixtureOutcome="pass" if all(c["outcome"]!="fail" for c in checks) else "fail",
                route=route,recordCount=len(records),identities=identities,checks=checks,
                artifacts=dict(source=ref.digest(source),**{k:ref.digest(v) for k,v in files.items()}),
                diagnostics=["RESTRICTED_RIS_TYPE_DEPENDENT_MAPPING","GENERATED_IDS_LOCAL_ONLY",
                             "NO_ATTACHMENT_OR_URI_RESOLUTION","NO_UNMAPPED_FIELD_DROPPING",
                             "NATIVE_APPLICATION_VALIDATION_NOT_RUN","STUDIO_ADAPTER_NOT_TESTED"])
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
