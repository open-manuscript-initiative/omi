"""Synthetic local adapter in a separate process. Return a receipt only after readback."""
import hashlib
import json
import os
from pathlib import Path
import sys

directory = Path(sys.argv[1])
data = sys.stdin.buffer.read()
target = directory / "stored.zip"
with target.open("xb") as stream:
    stream.write(data)
    stream.flush()
    os.fsync(stream.fileno())
fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
try:
    os.fsync(fd)
finally:
    os.close(fd)
stored = target.read_bytes()
if data != stored:
    raise IOError("Readback mismatch")
print(json.dumps({
    "profile": "urn:omi:profile:local-project-receipt:0.1.0",
    "placement": "local",
    "sizeBytes": len(stored),
    "sha256": hashlib.sha256(stored).hexdigest(),
}))
