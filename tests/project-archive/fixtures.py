"""Generate reproducible synthetic inputs using the Python standard ZIP writer."""
from copy import deepcopy
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()


def pack(entries, link=None, method=zipfile.ZIP_STORED):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        for name, data in entries:
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = (0o120777 if name == link else 0o100600) << 16
            info.compress_type = method
            archive.writestr(info, data)
    return output.getvalue()


def samples():
    source = Path(__file__).resolve().parents[2] / "static/examples/research-project/mechanics-1.json"
    original = json.loads(source.read_bytes())
    project = deepcopy(original)
    graph, opaque = "resources/graph.json", "resources/future.json"
    files = {}
    for resource, path in zip(project["resources"][1:], [graph, opaque], strict=True):
        payload = files[path] = encode(resource.pop("inline"))
        resource.update(path=path, sizeBytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())

    def archive(value=project, members=files, extra=(), **options):
        envelope = value if isinstance(value, bytes) else encode(value)
        return pack([("project.json", envelope), *members.items(), *extra], **options)

    clean = archive()
    yield "mixed", clean
    yield "inline", archive(original, {})
    shared = deepcopy(project)
    shared["resources"].append(dict(shared["resources"][2], resourceId="another-reference"))
    yield "shared", archive(shared)
    yield "missing-envelope", pack(list(files.items()))
    yield "missing-member", archive(members={graph: files[graph]})
    yield "undeclared", archive(extra=[("extra.txt", b"unlisted")])
    yield "wrong-size", archive(members={**files, opaque: files[opaque][:-1]})
    yield "wrong-digest", archive(members={**files, opaque: files[opaque].replace(b"keep", b"lost")})
    yield "traversal", archive(extra=[("../other", b"")])
    yield "alias", archive(extra=[(graph.upper(), files[graph])])
    yield "link", archive(link=graph)
    yield "file-as-directory", archive(extra=[("resources", b"")])
    yield "compressed", archive(method=zipfile.ZIP_DEFLATED)
    yield "header", clean.replace(b"project.json", b"Project.json", 1)
    yield "crc", clean.replace(b"keep", b"lost", 1)
    yield "truncated", clean[:10]
    yield "duplicate-key", archive(b'{"title":"second",' + encode(project)[1:])
    yield "unsupported", archive(dict(project, version="9.0.0"))
    duplicate = deepcopy(project)
    duplicate["resources"][2]["resourceId"] = "beam-set"
    yield "duplicate-id", archive(duplicate)
    recursive = deepcopy(project)
    recursive["resources"][1]["path"] = "project.json"
    yield "recursive", archive(recursive)
    yield "foreign", archive(dict(project, projectId="urn:example:mechanics:2"))
    other = deepcopy(project)
    other["resources"][1]["resourceId"] = "other-graph"
    yield "other-id", archive(other)
    stale = deepcopy(project)
    stale["updatedAt"] = stale["createdAt"]
    stale["resources"][0]["inline"]["cases"][0]["tables"][2][0][2] = "-15"
    yield "stale", archive(stale)
    yield "too-many", archive(extra=[(f"x{i}", b"") for i in range(254)])


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    for key, data in samples():
        with (directory / (key + ".zip")).open("xb") as target:
            target.write(data)
