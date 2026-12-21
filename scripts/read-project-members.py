"""Private bridge to the SPEC-330 ZIP byte reader. Never extract files."""
import base64
import importlib.util
import json
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location(
    "archive", Path(__file__).with_name("container-archive-review.py")
)
archive = importlib.util.module_from_spec(spec)
spec.loader.exec_module(archive)


def read_project(data):
    try:
        archive.require(len(data) <= archive.MAX_BYTES, "RESOURCE_LIMIT", "indeterminate")
        files = archive.members(data)
        archive.require("project.json" in files, "PROJECT_ENVELOPE_MISSING")
        return {"entries": [
            [path, base64.b64encode(payload).decode("ascii")]
            for path, payload in files.items()
        ]}
    except archive.Rejected as error:
        return {"outcome": error.outcome, "code": error.code}


if __name__ == "__main__":
    json.dump(read_project(sys.stdin.buffer.read(archive.MAX_BYTES + 1)), sys.stdout)
