#!/usr/bin/env python3
"""Run the unchanged technical contract checks for the current editorial package."""

import argparse
import datetime
import hashlib
import importlib.metadata
import json
import platform
import sys
import unittest
from pathlib import Path

import check


# Editorial/reservation metadata is separate from the unchanged 0.1.0 technical
# contract, schema identifiers and report format exposed through check.VERSION.
PACKAGE_REVISION = "0.1.1"
PROPOSED_SPECIFICATION_ID = "OMI-SPEC-311"
PROPOSED_REGISTRY_VERSION = "0.17.0"


class EvidenceResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = {}

    def startTest(self, test):
        super().startTest(test)
        method = getattr(test, test._testMethodName)
        self.records[test.id()] = {
            "test": test.id(),
            "requirementFamilies": getattr(method, "requirement_families", ["OCI-JSON"]),
            "outcome": "pass",
        }

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.records[test.id()]["outcome"] = "fail"

    def addError(self, test, err):
        super().addError(test, err)
        self.records[test.id()]["outcome"] = "error"

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.records[test.id()]["outcome"] = "skip"

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is not None:
            self.records[test.id()]["outcome"] = "fail" if issubclass(err[0], test.failureException) else "error"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=Path(__file__).with_name("results.json"))
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)
    suite = unittest.defaultTestLoader.discover(str(Path(__file__).parent), pattern="test_contract.py")
    result = unittest.TextTestRunner(verbosity=2 if args.verbose else 1, resultclass=EvidenceResult).run(suite)
    paths = sorted({
        *check.ROOT.glob("conformance/*.py"),
        check.ROOT / "conformance/README.md",
        check.ROOT / "conformance/requirement-coverage.json",
        *check.ROOT.glob("schemas/*.json"),
        *(path for path in (check.ROOT / "examples").rglob("*") if path.is_file()),
        check.ROOT / "requirements.txt",
    }, key=lambda path: path.relative_to(check.ROOT).as_posix())
    suite_files = [{"path": path.relative_to(check.ROOT).as_posix(),
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for path in paths]
    digest_input = "".join(item["path"] + "\0" + item["sha256"] + "\n" for item in suite_files).encode("utf-8")
    report = {
        "proposal": "open-compute-interface",
        "proposalVersion": check.VERSION,
        "suiteVersion": check.VERSION,
        "generatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
        "scope": "offline-contract-and-observation-checks",
        "execution": {
            "python": platform.python_version(),
            "jsonschema": importlib.metadata.version("jsonschema"),
            "cryptography": importlib.metadata.version("cryptography"),
            "platform": platform.platform(),
        },
        "bindings": {
            "suiteSha256": hashlib.sha256(digest_input).hexdigest(),
            "suiteDigestAlgorithm": "sha256-path-nul-filedigest-lf-v1",
            "draftSha256": hashlib.sha256((check.ROOT / "draft.md").read_bytes()).hexdigest(),
            "requirementCoverageSha256": hashlib.sha256((check.ROOT / "conformance/requirement-coverage.json").read_bytes()).hexdigest(),
            "studioBaselineCommit": "1ae90cc26017e20815b8438cc8308232bbc8cd68",
            "omiRegistryCommit": "d3cc789ecf760c1b6daa012057ee9bfde24e51dc",
        },
        "suiteFiles": suite_files,
        "summary": {"tests": result.testsRun, "failures": len(result.failures),
                    "errors": len(result.errors), "skipped": len(result.skipped)},
        "checks": list(result.records.values()),
        "limitations": [
            f"Package editorial revision {PACKAGE_REVISION}; proposalVersion and suiteVersion remain {check.VERSION} for the unchanged technical contract and test format. draftSha256 binds the exact current normative text.",
            "Offline schema, known-answer, semantic and supplied-observation checks; no live provider was contacted.",
            "No full Studio build, browser/native session, identity database, actual institutional service, or independent interoperability deployment was exercised.",
            "The framed artifact fixture is intentionally not a structurally valid PDF; matching its framing/digest proves no PDF, font, layout, PDF/X, or print quality claim.",
            "Observations are tester-supplied evidence, not remote attestation. Actual location, billing, resource isolation, filesystem cleanup and physical erasure require operational acceptance.",
            "Universal duplicate-member rejection, strict UTF-8/Unicode handling and closed local request acceptance include proposed receiver hardening beyond the pinned Studio baseline.",
            "Replay evidence is limited to one job and one process within the observed retention window; local POST has no remote ledger and probe restart protection is not asserted.",
            f"{PROPOSED_SPECIFICATION_ID} is a Reserved/Exploratory reservation proposed by registry {PROPOSED_REGISTRY_VERSION} review-branch changes. This report does not establish an official main-branch allocation, Draft adoption, a universal SPEC-350 claim schema, publication authority or production deployment.",
        ],
    }
    check.structure("test-report", report)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(f"Evidence report: {args.report}")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
