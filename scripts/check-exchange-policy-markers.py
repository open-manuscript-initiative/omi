"""SPEC-340 bounded policy observations. Never execute, extract, or fetch content."""
import hashlib
import importlib.util
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

spec = importlib.util.spec_from_file_location("local_structure", Path(__file__).with_name("check-local-native-structure.py"))
local = importlib.util.module_from_spec(spec)
spec.loader.exec_module(local)
body = local.body
MAX_BYTES = local.MAX_BYTES
CHECKS = ("active-content-markers", "external-resource-markers", "privacy-markers", "accessibility-markers")
X = body.X
XLINK = "{http://www.w3.org/1999/xlink}"
WEB = {"html", "epub"}
RESOURCE_TAGS = {"img", "image", "graphic", "inline-graphic", "audio", "video", "source", "track", "iframe", "embed", "object", "script", "link", "input"}
ACTIVE_TAGS = {"script", "iframe", "embed", "object", "applet"}
URL_ATTRIBUTES = {"src", "href", "data", "poster", "action", "formaction"}
REMOTE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//)", re.I)
ACTIVE_URI = re.compile(r"^(?:javascript|vbscript|data):", re.I)
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+:-]{0,127}\Z")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(data):
    return "sha256:"+sha(data)


def name(tag):
    return tag.rsplit("}",1)[-1]


def uri(value):
    # Conservative ASCII whitespace/control folding for scheme recognition.
    return re.sub(r"[\x00-\x20\x7f]", "", value)


def profile(fmt, version, private_data):
    if fmt not in local.FORMATS or not isinstance(version,str) or not TOKEN.fullmatch(version):
        raise ValueError("UNSUPPORTED_FORMAT")
    if private_data not in ("excluded","redacted","included"):
        raise ValueError("UNSUPPORTED_PRIVACY_POLICY")
    configuration = dict(profile="local-policy-observation-0.1.0",format=fmt,formatVersion=version,
                         privateData=private_data,activeContent="blocked",externalResources="blocked",
                         maxBytes=MAX_BYTES,maxMembers=body.MAX_ENTRIES,maxNodes=body.MAX_NODES)
    raw = json.dumps(configuration,sort_keys=True,separators=(",",":")).encode()
    manifest = dict(id="urn:omi:profile:local-policy-observation:"+fmt,version="0.1.0",
                    checks=[dict(id=k,version="0.1.0") for k in CHECKS])
    return dict(manifest=manifest,configuration=configuration,configurationDigest=digest(raw),
                validator=dict(id="omi-local-policy-observer",version="0.1.0",configurationDigest=digest(raw)))


def scan(data, fmt, private_data="excluded"):
    findings = {k:set() for k in CHECKS}
    unknown = {k:False for k in CHECKS}
    def add(k,code):
        findings[k].add(code)
    def skip(k,code):
        unknown[k]=True
        add(k,code)
    if fmt not in local.FORMATS or private_data not in ("excluded","redacted","included"):
        raise ValueError("UNSUPPORTED_INPUT")
    if not isinstance(data,bytes) or len(data)>MAX_BYTES:
        raise ValueError("RESOURCE_LIMIT")
    try:
        if fmt in ("jats","html"):
            files={"document.xml":data}
        else:
            files,_=local.archive(data)
    except (body.ReviewError,ValueError,OSError,RuntimeError,EOFError,local.zipfile.BadZipFile):
        return {k:("skipped",["PACKAGE_REVIEW_UNAVAILABLE"]) for k in CHECKS}
    active,external,privacy,a11y=CHECKS
    web_roots=0
    total_nodes=0
    for path,raw in sorted(files.items()):
        lower=path.casefold()
        if fmt=="docx":
            if lower.endswith("vbaproject.bin") or lower.startswith(("word/activex/","word/embeddings/")):
                add(active,"OFFICE_ACTIVE_OR_EMBEDDED_PAYLOAD")
            if lower.startswith("word/comments") or lower in ("docprops/core.xml","docprops/custom.xml") or lower.startswith("customxml/"):
                skip(privacy,"POTENTIAL_PRIVATE_METADATA")
        if fmt=="odt" and lower.startswith(("basic/","scripts/","object ")):
            add(active,"OFFICE_ACTIVE_OR_EMBEDDED_PAYLOAD")
        if fmt=="odt" and lower=="meta.xml":
            skip(privacy,"POTENTIAL_PRIVATE_METADATA")
        if lower.endswith((".js",".mjs",".vbs",".swf")):
            add(active,"ACTIVE_PAYLOAD_MEMBER")
        if not (lower.endswith((".xml",".rels",".xhtml",".html",".htm",".opf",".svg"))):
            continue
        try:
            root=body.xml(raw)
        except body.ReviewError:
            for k in CHECKS: skip(k,"XML_SCOPE_UNAVAILABLE")
            continue
        is_web=fmt in WEB and root.tag in ("html",local.XHTML+"html")
        if is_web:
            web_roots+=1
            language=root.get(X+"lang") or root.get("lang")
            if not language or not language.strip():
                add(a11y,"DOCUMENT_LANGUAGE_MISSING")
        for node in root.iter():
            total_nodes+=1
            if total_nodes>body.MAX_NODES:
                for k in CHECKS: skip(k,"RESOURCE_LIMIT")
                break
            tag=name(node.tag).lower()
            web_context=fmt in WEB or fmt=="jats" or node.tag.startswith(local.XHTML) or node.tag.startswith("{http://www.w3.org/2000/svg}")
            if web_context and tag in ACTIVE_TAGS:
                add(active,"ACTIVE_MARKUP")
            if fmt=="odt" and node.tag.startswith("{urn:oasis:names:tc:opendocument:xmlns:script:1.0}"):
                add(active,"ACTIVE_MARKUP")
            if fmt=="docx" and node.tag==local.REL+"Relationship":
                target=node.get("Target","")
                typ=node.get("Type","")
                if ACTIVE_URI.match(uri(target)):
                    add(active,"ACTIVE_URI")
                if (node.get("TargetMode")=="External" or REMOTE.match(uri(target))) and not typ.endswith("/hyperlink"):
                    add(external,"EXTERNAL_PACKAGE_RESOURCE")
            if fmt=="docx" and node.tag in {body.W+t for t in ("ins","del","moveFrom","moveTo","commentRangeStart","commentReference")}:
                skip(privacy,"POTENTIAL_PRIVATE_REVIEW_CONTENT")
            if fmt=="odt" and tag in ("annotation","tracked-changes","changed-region"):
                skip(privacy,"POTENTIAL_PRIVATE_REVIEW_CONTENT")
            for key,value in node.attrib.items():
                attr=name(key).lower()
                if web_context and attr.startswith("on"):
                    add(active,"ACTIVE_EVENT_HANDLER")
                if attr in URL_ATTRIBUTES or key==XLINK+"href":
                    address=uri(value)
                    if ACTIVE_URI.match(address):
                        add(active,"ACTIVE_URI")
                    # An ordinary hyperlink is not a resource dereference.
                    if REMOTE.match(address) and (tag in RESOURCE_TAGS or
                        (fmt=="odt" and tag in ("image","object","object-ole","plugin"))):
                        add(external,"EXTERNAL_RESOURCE_REFERENCE")
            if is_web and tag=="img" and not node.tag.startswith("{http://www.w3.org/2000/svg}"):
                # An explicit empty alt is a declaration, not proof of correct
                # decorative-image treatment or of meaningful alternative text.
                if "alt" not in node.attrib:
                    add(a11y,"IMAGE_ALT_ATTRIBUTE_MISSING")
        if total_nodes>body.MAX_NODES:
            break
    if not web_roots:
        skip(a11y,"ACCESSIBILITY_SCOPE_UNSUPPORTED")
    if private_data!="included" and findings[privacy]:
        # Presence of a review or metadata construct alone does not establish
        # confidentiality, authorization or actual disclosure.
        skip(privacy,"PRIVACY_CLASSIFICATION_REQUIRED")
    result={}
    for k in CHECKS:
        codes=sorted(findings[k])
        hard=any(c not in ("XML_SCOPE_UNAVAILABLE","RESOURCE_LIMIT","ACCESSIBILITY_SCOPE_UNSUPPORTED") for c in codes) and k!=privacy
        result[k]=("fail" if hard else "skipped" if unknown[k] else "pass",codes)
    return result


def execute(data, fmt, version, private_data="excluded", created_at=None):
    p=profile(fmt,version,private_data)
    results=scan(data,fmt,private_data)
    checks,diagnostics=[],[]
    for ref in p["manifest"]["checks"]:
        status,codes=results[ref["id"]]
        ids=[]
        for code in codes:
            ident="policy-"+str(len(diagnostics))
            ids.append(ident)
            diagnostics.append(dict(id=ident,checkId=ref["id"],checkVersion=ref["version"],
                                    code=code,severity="error" if status=="fail" else "warning",path=""))
        checks.append(dict(**ref,status=status,complete=status in ("pass","fail") and
                           not any(c in ("XML_SCOPE_UNAVAILABLE","RESOURCE_LIMIT") for c in codes),
                           truncated="RESOURCE_LIMIT" in codes,knownError=status=="fail",diagnosticIds=ids))
    complete=all(c["complete"] and not c["truncated"] for c in checks)
    summary=dict(outcome="invalid" if any(c["knownError"] for c in checks) else "valid" if complete else "indeterminate",
                 complete=complete,errors=sum(d["severity"]=="error" for d in diagnostics),
                 warnings=sum(d["severity"]=="warning" for d in diagnostics),info=0)
    report=dict(profile="urn:omi:profile:validation-report-review:0.1.0",id="policy-"+fmt+"-"+sha(data),
                createdAt=created_at or datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00","Z"),
                manifest=p["manifest"],subject=dict(kind="raw-file",representation=fmt+"-"+version,
                stateDigest=dict(algorithm="sha256",value=sha(data),canonicalization="raw-file-bytes")),
                checks=checks,diagnostics=diagnostics,summary=summary,
                exclusions=["Restricted marker checks only; no proof of safe execution, authorization, privacy, complete resource inventory or accessibility conformance.",
                            "CSS, opaque binaries, semantic reading order, meaningful alt text, table associations and note navigation not assessed."])
    return dict(profile=p,report=report)


def main():
    if len(sys.argv)!=4:
        return 2
    try:
        data=sys.stdin.buffer.read(MAX_BYTES+1)
        result=execute(data,*sys.argv[1:])
        print(json.dumps(result,ensure_ascii=True))
        outcome=result["report"]["summary"]["outcome"]
        return 1 if outcome=="invalid" else 3 if outcome=="indeterminate" else 0
    except (ValueError,OSError):
        return 2


if __name__=="__main__":
    sys.exit(main())
