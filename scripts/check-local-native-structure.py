"""Bounded native container/root checks for SPEC-340. Not full format validators."""
import importlib.util
import io
import json
import stat
import sys
import zipfile
from pathlib import Path

spec = importlib.util.spec_from_file_location("body_probe", Path(__file__).with_name("extract-exchange-body.py"))
body = importlib.util.module_from_spec(spec)
spec.loader.exec_module(body)

MAX_BYTES = body.MAX_BYTES
FORMATS = ("docx", "odt", "jats", "html", "epub", "idml")
XHTML = "{http://www.w3.org/1999/xhtml}"
CONTAINER = "{urn:oasis:names:tc:opendocument:xmlns:container}"
OPF = "{http://www.idpf.org/2007/opf}"
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
MANIFEST = "{urn:oasis:names:tc:opendocument:xmlns:manifest:1.0}"
IDML = "{http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging}"


def require(condition, code):
    if not condition:
        raise body.ReviewError(code)


def archive(data):
    # Read every bounded entry, not only the selected XML parts; CRC is
    # checked by zipfile. Do not write to the filesystem or follow links.
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        infos = z.infolist()
        require(0 < len(infos) <= body.MAX_ENTRIES, "RESOURCE_LIMIT")
        require(sum(i.file_size for i in infos) <= MAX_BYTES, "RESOURCE_LIMIT")
        for i in infos:
            mode = i.external_attr >> 16
            require(not i.is_dir() and stat.S_IFMT(mode) in (0, stat.S_IFREG),
                    "UNSUPPORTED_PACKAGE_ENTRY")
        files = body.package(data, [i.filename for i in infos])
        first = infos[0]
        return files, first.filename == "mimetype" and first.compress_type == zipfile.ZIP_STORED and not first.extra


def root(files, path, tag):
    require(path in files, "MISSING_PACKAGE_PART")
    n = body.xml(files[path])
    require(n.tag == tag, "INVALID_DOCUMENT_ROOT")
    return n


def inspect(data, fmt):
    if fmt not in FORMATS:
        return {"status": "skipped", "code": "UNSUPPORTED_FORMAT"}
    if not isinstance(data, bytes) or len(data) > MAX_BYTES:
        return {"status": "skipped", "code": "RESOURCE_LIMIT"}
    try:
        if fmt in ("jats", "html"):
            n = body.xml(data)
            if fmt == "jats":
                require(n.tag == "article" and n.find("body") is not None, "INVALID_DOCUMENT_ROOT")
            else:
                require(n.tag in ("html", XHTML+"html"), "INVALID_DOCUMENT_ROOT")
                ns = XHTML if n.tag.startswith(XHTML) else ""
                require(n.find(ns+"body") is not None, "INVALID_DOCUMENT_ROOT")
        else:
            files, mime_first = archive(data)
            if fmt == "docx":
                types = root(files, "[Content_Types].xml", body.CT+"Types")
                require(any(n.tag == body.CT+"Override" and n.get("PartName") == "/word/document.xml"
                            and n.get("ContentType") == body.DOCX_TYPE for n in types), "INVALID_PACKAGE_TYPE")
                rels = root(files, "_rels/.rels", REL+"Relationships")
                require(any(n.tag == REL+"Relationship"
                            and n.get("Type") == "http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument"
                            and n.get("Target") in ("word/document.xml", "/word/document.xml")
                            and n.get("TargetMode") in (None, "Internal") for n in rels),
                        "UNSUPPORTED_MAIN_DOCUMENT_RELATION")
                n = root(files, "word/document.xml", body.W+"document")
                require(n.find(body.W+"body") is not None, "INVALID_DOCUMENT_ROOT")
            elif fmt == "odt":
                require(mime_first and files.get("mimetype") == body.ODT_TYPE, "INVALID_PACKAGE_TYPE")
                root(files, "META-INF/manifest.xml", MANIFEST+"manifest")
                n = root(files, "content.xml", body.O+"document-content")
                require(n.find(body.O+"body/"+body.O+"text") is not None, "INVALID_DOCUMENT_ROOT")
            elif fmt == "epub":
                require(mime_first and files.get("mimetype") == b"application/epub+zip", "INVALID_PACKAGE_TYPE")
                c = root(files, "META-INF/container.xml", CONTAINER+"container")
                roots = c.findall(CONTAINER+"rootfiles/"+CONTAINER+"rootfile")
                require(len(roots) == 1, "UNSUPPORTED_ROOTFILE_INVENTORY")
                path = roots[0].get("full-path")
                require(path and roots[0].get("media-type") == "application/oebps-package+xml", "INVALID_PACKAGE_TYPE")
                n = root(files, path, OPF+"package")
                require(n.find(OPF+"manifest") is not None and n.find(OPF+"spine") is not None,
                        "INVALID_DOCUMENT_ROOT")
            elif fmt == "idml":
                require(files.get("mimetype") == b"application/vnd.adobe.indesign-idml-package", "INVALID_PACKAGE_TYPE")
                n = root(files, "designmap.xml", "Document")
                stories = n.findall(IDML+"Story")
                for story in stories:
                    path = story.get("src")
                    require(path and path.startswith("Stories/") and path.endswith(".xml"), "UNSUPPORTED_STORY_REFERENCE")
                    root(files, path, IDML+"Story")
        return {"status": "pass", "code": "BOUNDED_STRUCTURE_CHECK_PASSED"}
    except body.ReviewError as exc:
        code = str(exc)
        # Unsupported encodings, syntax variants and resource ceilings are
        # not proof that the original document violates its native standard.
        unknown = code.startswith("UNSUPPORTED_") or code in ("RESOURCE_LIMIT", "UNSAFE_XML")
        return {"status": "skipped" if unknown else "fail", "code": code}
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, OSError, EOFError):
        return {"status": "fail", "code": "INVALID_ARCHIVE"}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in FORMATS:
        return 2
    data = sys.stdin.buffer.read(MAX_BYTES+1)
    print(json.dumps(inspect(data, sys.argv[1]), ensure_ascii=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
