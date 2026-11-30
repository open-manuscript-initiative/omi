"""Restricted offline body-text extraction for OMI-SPEC-340 review.

This is not a native-format validator or complete semantic extractor. It returns
partial snapshots and original-byte digests; no archive member is extracted.
"""
import hashlib
import io
import json
import re
import stat
import sys
import zipfile
import zlib
from pathlib import Path
from xml.etree import ElementTree as ET

MAX_BYTES = 4 * 1024 * 1024
MAX_ENTRIES = 128
MAX_NODES = 16000
MAX_DEPTH = 48
MAX_TEXT = 65536
PROFILE = "urn:omi:profile:exchange-semantic-snapshot:0.1.0"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
W14 = "{http://schemas.microsoft.com/office/word/2010/wordml}"
O = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
T = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
X = "{http://www.w3.org/XML/1998/namespace}"
CT = "{http://schemas.openxmlformats.org/package/2006/content-types}"
DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"
ODT_TYPE = b"application/vnd.oasis.opendocument.text"


class ReviewError(ValueError):
    """Stable diagnostic code, no source content."""


def xml(data):
    if len(data) > MAX_BYTES:
        raise ReviewError("RESOURCE_LIMIT")
    try:
        decoded = data.decode("utf-8-sig")
    except UnicodeError:
        raise ReviewError("UNSUPPORTED_XML_ENCODING") from None
    if "\x00" in decoded or re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", decoded, re.I):
        raise ReviewError("UNSAFE_XML")
    decl = re.match(r"\s*<\?xml\s+[^?]*encoding\s*=\s*(['\"])([^'\"]+)\1", decoded, re.I)
    if decl and decl.group(2).lower() not in ("utf-8", "utf8"):
        raise ReviewError("UNSUPPORTED_XML_ENCODING")
    try:
        root = ET.fromstring(decoded)
    except ET.ParseError:
        raise ReviewError("INVALID_XML") from None
    stack = [(root, 1)]
    count = 0
    while stack:
        node, depth = stack.pop()
        count += 1
        if count > MAX_NODES or depth > MAX_DEPTH:
            raise ReviewError("RESOURCE_LIMIT")
        stack.extend((c, depth + 1) for c in node)
    return root


def package(data, required, optional=()):
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            infos = z.infolist()
            if len(infos) > MAX_ENTRIES or sum(i.file_size for i in infos) > MAX_BYTES:
                raise ReviewError("RESOURCE_LIMIT")
            seen = set()
            for i in infos:
                n = i.filename
                parts = n.rstrip("/").split("/")
                mode = i.external_attr >> 16
                if (not n or "\x00" in i.orig_filename or n.startswith("/") or "\\" in n or ":" in n or
                    any(p in ("", ".", "..") for p in parts) or
                    n.casefold() in seen or stat.S_ISLNK(mode) or i.flag_bits & 1):
                    raise ReviewError("UNSAFE_ARCHIVE")
                seen.add(n.casefold())
                if i.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                    raise ReviewError("UNSUPPORTED_COMPRESSION")
            if any(n not in z.namelist() for n in required):
                raise ReviewError("MISSING_PACKAGE_PART")
            output = {}
            for n in dict.fromkeys([*required, *(n for n in optional if n in z.namelist())]):
                with z.open(n) as stream:
                    value = stream.read(MAX_BYTES + 1)
                if len(value) > MAX_BYTES:
                    raise ReviewError("RESOURCE_LIMIT")
                output[n] = value
            return output
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, OSError, EOFError, zlib.error):
        raise ReviewError("INVALID_ARCHIVE") from None


def extract(data, fmt):
    if not isinstance(data, bytes) or len(data) > MAX_BYTES:
        raise ReviewError("RESOURCE_LIMIT")
    blocks = []
    diagnostics = set()
    complete = True
    ids = set()
    total = 0

    def incomplete(code):
        nonlocal complete
        complete = False
        diagnostics.add(code)

    def add(node, identifier, parent, kind, text, lang):
        nonlocal total
        if not identifier:
            # Positional identifiers cannot establish semantic identity.
            identifier = "unidentified-" + str(len(blocks) + 1)
            incomplete("MISSING_NATIVE_ID")
        if identifier in ids:
            raise ReviewError("DUPLICATE_IDENTITY")
        ids.add(identifier)
        total += len(text)
        if len(blocks) >= 256 or len(text) > MAX_TEXT or total > 1000000:
            raise ReviewError("RESOURCE_LIMIT")
        if len(identifier) > 256 or len(lang) > 256:
            raise ReviewError("RESOURCE_LIMIT")
        blocks.append(dict(id=identifier, parentId=parent, kind=kind, text=text, language=lang or "und"))
        return identifier

    def check_container_text(node):
        if (node.text or '').strip() or any((c.tail or '').strip() for c in node):
            incomplete('UNSUPPORTED_MIXED_CONTENT')

    def simple_text(node):
        if len(node):
            incomplete("UNSUPPORTED_INLINE")
        return "".join(node.itertext())

    if fmt == "docx":
        parts = package(data, ["[Content_Types].xml", "word/document.xml"])
        types = xml(parts["[Content_Types].xml"])
        if types.tag != CT + "Types" or not any(
            c.tag == CT + "Override" and c.get("PartName") == "/word/document.xml"
            and c.get("ContentType") == DOCX_TYPE for c in types
        ):
            raise ReviewError("INVALID_PACKAGE_TYPE")
        root = xml(parts["word/document.xml"])
        body = root.find(W + "body")
        if root.tag != W + "document" or body is None:
            raise ReviewError("INVALID_DOCUMENT_ROOT")
        check_container_text(body)
        for p in body:
            if p.tag == W + "sectPr":
                continue
            if p.tag != W + "p":
                incomplete("UNSUPPORTED_BLOCK")
                continue
            check_container_text(p)
            text = []
            for run in p:
                if run.tag != W + "r":
                    incomplete("UNSUPPORTED_INLINE_OR_STYLE")
                    continue
                check_container_text(run)
                for n in run:
                    if n.tag == W + "t":
                        text.append(simple_text(n))
                    else:
                        incomplete("UNSUPPORTED_INLINE_OR_STYLE")
            add(p, p.get(W14 + "paraId"), None, "paragraph", "".join(text), "und")
    elif fmt == "odt":
        parts = package(data, ["mimetype", "content.xml"])
        if parts["mimetype"] != ODT_TYPE:
            raise ReviewError("INVALID_PACKAGE_TYPE")
        root = xml(parts["content.xml"])
        body = root.find(O + "body/" + O + "text")
        if root.tag != O + "document-content" or body is None:
            raise ReviewError("INVALID_DOCUMENT_ROOT")
        for p in body:
            if p.tag not in (T + "p", T + "h"):
                incomplete("UNSUPPORTED_BLOCK")
                continue
            if p.attrib.keys() - {X + "id", X + "lang", T + "outline-level"}:
                incomplete("UNSUPPORTED_STYLE")
            if p.tag == T + "h":
                incomplete("UNSUPPORTED_OUTLINE_HIERARCHY")
            add(p, p.get(X + "id"), None, "heading" if p.tag == T + "h" else "paragraph",
                simple_text(p), p.get(X + "lang", "und"))
    elif fmt == "jats":
        root = xml(data)
        body = root.find("body")
        if root.tag != "article" or body is None:
            raise ReviewError("INVALID_DOCUMENT_ROOT")

        def walk(container, parent, lang):
            check_container_text(container)
            lang = container.get(X + "lang", lang)
            for p in container:
                local_lang = p.get(X + "lang", lang)
                if p.tag == "sec":
                    titles = p.findall("title")
                    if len(titles) != 1:
                        incomplete("UNSUPPORTED_SECTION")
                        continue
                    title = titles[0]
                    key = add(title, p.get("id"), parent, "heading", simple_text(title),
                              title.get(X + "lang", local_lang))
                    walk(p, key, local_lang)
                elif p.tag == "title" and container.tag == "sec":
                    continue
                elif p.tag == "p":
                    add(p, p.get("id"), parent, "paragraph", simple_text(p), local_lang)
                else:
                    incomplete("UNSUPPORTED_BLOCK")

        walk(body, None, root.get(X + "lang", "und"))
    else:
        raise ReviewError("UNSUPPORTED_FORMAT")
    diagnostics.add("BODY_SCOPE_ONLY")
    diagnostics.add("ITEMS_AND_LINKS_NOT_ASSESSED")
    return {
        "format": fmt,
        "sourceDigest": "sha256:" + hashlib.sha256(data).hexdigest(),
        "scope": "restricted-body-text",
        "diagnostics": sorted(diagnostics),
        "snapshot": {
            "profile": PROFILE,
            "coverage": {"blocks": complete, "items": False, "links": False},
            "blocks": blocks,
            "items": [],
            "links": [],
        },
    }


def main():
    if len(sys.argv) != 3:
        print(json.dumps({"code": "USAGE"}))
        return 2
    try:
        with Path(sys.argv[2]).open("rb") as stream:
            data = stream.read(MAX_BYTES + 1)
        print(json.dumps(extract(data, sys.argv[1]), ensure_ascii=True))
        return 0
    except ReviewError as error:
        print(json.dumps({"code": str(error)}))
        return 1
    except OSError:
        print(json.dumps({"code": "INPUT_UNAVAILABLE"}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
