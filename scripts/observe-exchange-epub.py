"""Restricted offline EPUB 3 package and XHTML observation; not EPUBCheck."""
import hashlib
import importlib.util
import json
import posixpath
import re
import sys
from pathlib import Path

_spec=importlib.util.spec_from_file_location("body",Path(__file__).with_name("extract-exchange-body.py"))
body=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(body)
C="{urn:oasis:names:tc:opendocument:xmlns:container}"
P="{http://www.idpf.org/2007/opf}"
D="{http://purl.org/dc/elements/1.1/}"
H="{http://www.w3.org/1999/xhtml}"
E="{http://www.idpf.org/2007/ops}"
X=body.X
PROFILE="urn:omi:profile:native-epub-observation:0.1.0"
MAX_RECORDS=256
BLOCKS=set("h1 h2 h3 h4 h5 h6 p blockquote li td th caption figcaption".split())
SKIP={H+n for n in ("script","style","template","iframe","object","embed","svg","math")}


def resolve(base,href):
    """Restricted literal package-relative paths, with optional plain fragment."""
    if not href or len(href)>1024 or not re.fullmatch(r"[A-Za-z0-9_.~/\-#]+",href):
        return None
    path,sep,fragment=href.partition("#")
    if "#" in fragment or path.startswith("/") or (sep and not fragment):
        return None
    target=posixpath.normpath(posixpath.join(posixpath.dirname(base),path)) if path else base
    if target in ("",".","..") or target.startswith(("../","/")):
        return None
    return target,fragment or None


def digest(data):
    return "sha256:"+hashlib.sha256(data).hexdigest()


def observe(data):
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        raise body.ReviewError("RESOURCE_LIMIT")
    initial=body.package(data,["mimetype","META-INF/container.xml"],["META-INF/encryption.xml"])
    if initial["mimetype"]!=b"application/epub+zip":
        raise body.ReviewError("INVALID_PACKAGE_TYPE")
    if "META-INF/encryption.xml" in initial:
        raise body.ReviewError("ENCRYPTED_OR_OBFUSCATED_RESOURCES_NOT_ASSESSED")
    container=body.xml(initial["META-INF/container.xml"])
    roots=container.findall(C+"rootfiles/"+C+"rootfile")
    if container.tag!=C+"container" or len(roots)!=1:
        raise body.ReviewError("UNSUPPORTED_CONTAINER_ROOTFILES")
    rootfile=roots[0]
    resolved=resolve("",rootfile.get("full-path"))
    if not resolved or resolved[1] or rootfile.get("media-type")!="application/oebps-package+xml":
        raise body.ReviewError("INVALID_ROOTFILE")
    package_path=resolved[0]
    package=body.xml(body.package(data,[package_path])[package_path])
    if package.tag!=P+"package" or not re.fullmatch(r"3(?:\.[0-9]+)?",package.get("version","")):
        raise body.ReviewError("UNSUPPORTED_PACKAGE_VERSION")
    manifest_node=package.find(P+"manifest")
    spine_node=package.find(P+"spine")
    metadata_node=package.find(P+"metadata")
    if any(len(package.findall(P+k))!=1 for k in ("manifest","spine","metadata")):
        raise body.ReviewError("MISSING_PACKAGE_STRUCTURE")
    diagnostics={"PARTIAL_EPUB_SCOPE","EPUB_CONFORMANCE_NOT_ASSESSED",
                 "CSS_AND_RENDERING_NOT_ASSESSED","MEDIA_DECODING_NOT_ASSESSED",
                 "FALLBACK_AND_MEDIA_OVERLAYS_NOT_ASSESSED"}
    if package.get(X+"base") is not None or any(n.get(X+"base") is not None for n in package.iter()):
        raise body.ReviewError("UNSUPPORTED_XML_BASE")
    manifest={}
    paths=set()
    spine,metadata,documents,navigation,assets=[],[],[],[],[]
    total=0
    def add(dest,record):
        nonlocal total
        if len(dest)>=MAX_RECORDS:
            raise body.ReviewError("RESOURCE_LIMIT")
        total+=len(json.dumps(record,ensure_ascii=True))
        if total>1000000:
            raise body.ReviewError("RESOURCE_LIMIT")
        dest.append(record)
    for m in manifest_node.findall(P+"item"):
        ident=m.get("id")
        if not ident or ident in manifest:
            raise body.ReviewError("DUPLICATE_OR_MISSING_MANIFEST_ID")
        if len(manifest)>=body.MAX_ENTRIES or len(ident)>256:
            raise body.ReviewError("RESOURCE_LIMIT")
        target=resolve(package_path,m.get("href"))
        path=target[0] if target and not target[1] else None
        if path in paths:
            raise body.ReviewError("DUPLICATE_MANIFEST_PATH")
        if path:
            paths.add(path)
        else:
            diagnostics.add("UNSUPPORTED_MANIFEST_TARGET")
        manifest[ident]=dict(id=ident,path=path,mediaType=m.get("media-type",""),
                            properties=(m.get("properties") or "").split())
    for ref in spine_node.findall(P+"itemref"):
        ident=ref.get("idref")
        if ident not in manifest:
            raise body.ReviewError("UNRESOLVED_SPINE_IDREF")
        linear=ref.get("linear","yes")
        if linear not in ("yes","no"):
            raise body.ReviewError("INVALID_SPINE_LINEAR")
        add(spine,dict(idref=ident,linear=linear))
    if not spine:
        raise body.ReviewError("EMPTY_SPINE")
    for n in metadata_node:
        if n.tag in {D+k for k in ("title","identifier","language","creator","publisher","date","rights","subject","description")}:
            add(metadata,dict(kind=n.tag[len(D):],id=n.get("id"),text="".join(n.itertext()),
                              language=n.get(X+"lang")))
    nav_ids=[i for i,m in manifest.items() if "nav" in m["properties"]]
    if len(nav_ids)!=1:
        diagnostics.add("MISSING_OR_MULTIPLE_NAV_DOCUMENTS")
    selected=list(dict.fromkeys([s["idref"] for s in spine]+nav_ids))
    # Preflight all archive members and read each selected local part at most once.
    parts=body.package(data,[],list(paths))
    for m in manifest.values():
        path=m["path"]
        if path and path not in parts:
            diagnostics.add("MISSING_MANIFEST_PART")
        if m["mediaType"].startswith(("image/","audio/","video/")):
            add(assets,dict(id=m["id"],path=path,mediaType=m["mediaType"],
                            digest=digest(parts[path]) if path in parts else None))
    targets={}
    pending=[]
    for ident in selected:
        m=manifest[ident]
        path=m["path"]
        if m["mediaType"]!="application/xhtml+xml" or path not in parts:
            diagnostics.add("UNSUPPORTED_OR_MISSING_XHTML")
            continue
        # EPUB XHTML often carries the inert HTML5 doctype; permit only that exact
        # declaration, retaining the digest of the unmodified member bytes.
        raw=parts[path]
        raw=re.sub(br"\A((?:\xef\xbb\xbf)?\s*)(<\?xml[^?]*\?>\s*)?<!DOCTYPE html\s*>",lambda m:(m.group(1) or b"")+(m.group(2) or b""),raw,count=1)
        root=body.xml(raw)
        if any(n.get(X+"base") is not None or n.tag==H+"base" for n in root.iter()):
            raise body.ReviewError("UNSUPPORTED_DOCUMENT_BASE")
        main=root.find(H+"body")
        if root.tag!=H+"html" or main is None:
            raise body.ReviewError("INVALID_XHTML_ROOT")
        blocks,links=[],[]
        ids=set()
        targets[path]=ids
        def lexical(n):
            out=[n.text or ""]
            for ch in n:
                if ch.tag not in SKIP:
                    out.append("\n" if ch.tag==H+"br" else lexical(ch))
                out.append(ch.tail or "")
            return "".join(out)
        def walk(n,lang,direction,section=None):
            if n.tag in SKIP:
                diagnostics.add("ACTIVE_OR_UNSUPPORTED_CONTENT_NOT_ASSESSED")
                return
            lang=n.get(X+"lang",n.get("lang",lang))
            direction=n.get("dir",direction)
            ident=n.get("id")
            if ident:
                if len(ident)>256 or ident in ids:
                    raise body.ReviewError("DUPLICATE_OR_OVERSIZED_XHTML_ID")
                ids.add(ident)
            if n.tag in (H+"section",H+"article") and ident:
                section=ident
            if n.tag.startswith(H) and n.tag[len(H):] in BLOCKS:
                add(blocks,dict(id=ident,tag=n.tag[len(H):],sectionId=section,
                                text=lexical(n),language=lang,direction=direction))
            if n.tag in (H+"a",H+"img"):
                raw=n.get("href" if n.tag==H+"a" else "src")
                target=resolve(path,raw)
                row=dict(tag=n.tag[len(H):],id=ident,path=target[0] if target else None,
                         fragment=target[1] if target else None,role=n.get(E+"type"),
                         text=lexical(n) if n.tag==H+"a" else n.get("alt"))
                add(links,row)
                pending.append(row)
                if not target:
                    diagnostics.add("UNSUPPORTED_CONTENT_TARGET")
            for ch in n:
                walk(ch,lang,direction,section)
        walk(main,root.get(X+"lang",root.get("lang","und")),root.get("dir"))
        if ident in nav_ids:
            for nav in main.iter(H+"nav"):
                kinds=(nav.get(E+"type") or "").split()
                def navlist(ol,parent=None,depth=0):
                    if depth>body.MAX_DEPTH:
                        raise body.ReviewError("RESOURCE_LIMIT")
                    for li in ol.findall(H+"li"):
                        anchor=li.find(H+"a")
                        label=anchor if anchor is not None else li.find(H+"span")
                        target=resolve(path,anchor.get("href")) if anchor is not None else None
                        row=dict(documentId=ident,types=kinds,parentIndex=parent,
                                 label=lexical(label) if label is not None else None,
                                 path=target[0] if target else None,fragment=target[1] if target else None)
                        index=len(navigation)
                        add(navigation,row)
                        if anchor is not None:
                            pending.append(row)
                            if not target:
                                diagnostics.add("UNSUPPORTED_NAV_TARGET")
                        for sub in li.findall(H+"ol"):
                            navlist(sub,index,depth+1)
                for ol in nav.findall(H+"ol"):
                    navlist(ol)
        add(documents,dict(id=ident,path=path,digest=digest(parts[path]),blocks=blocks,links=links))
    for row in pending:
        path=row["path"]
        if path is None:
            continue
        if path not in paths or path not in parts:
            diagnostics.add("UNRESOLVED_PACKAGE_TARGET")
        elif row["fragment"]:
            if path not in targets:
                diagnostics.add("FRAGMENT_TARGET_NOT_ASSESSED")
            elif row["fragment"] not in targets[path]:
                diagnostics.add("UNRESOLVED_XHTML_FRAGMENT")
    report=dict(profile=PROFILE,format="epub",coverage="partial",sourceDigest=digest(data),
                packagePath=package_path,packageVersion=package.get("version"),
                metadata=metadata,manifest=list(manifest.values()),spine=spine,
                pageProgressionDirection=spine_node.get("page-progression-direction"),
                documents=documents,navigation=navigation,assets=assets,diagnostics=sorted(diagnostics))
    if len(json.dumps(report,ensure_ascii=True))>1000000:
        raise body.ReviewError("RESOURCE_LIMIT")
    return report


def compare(a,b):
    if any(x.get("profile")!=PROFILE for x in (a,b)):
        return dict(outcome="indeterminate",diagnostics=["INCOMPATIBLE_OBSERVATION_SCOPE"])
    keys=("metadata","manifest","spine","pageProgressionDirection","documents","navigation","assets")
    return dict(outcome="indeterminate",observedDifferences=[k for k in keys if a[k]!=b[k]],
                diagnostics=["PARTIAL_EPUB_SCOPE"])


def main():
    if len(sys.argv)!=2:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        with Path(sys.argv[1]).open("rb") as stream:
            print(json.dumps(observe(stream.read(body.MAX_BYTES+1)),ensure_ascii=True))
        return 0
    except body.ReviewError as error:
        print(json.dumps({"code":str(error)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_UNAVAILABLE"}))
        return 1


if __name__=="__main__":
    sys.exit(main())
