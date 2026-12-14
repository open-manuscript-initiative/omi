#!/usr/bin/env python3
"""Offline contract/observation checks for an unregistered LCC-13 proposal.

This program makes no network requests and invokes no renderer. A passing
observation proves only that the supplied evidence satisfies the checked rules.
It is not a service certificate, a complete HTML sandbox, or a PDF validator.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import ipaddress
import json
import math
import re
import sys
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0"
HEX32 = re.compile(r"[0-9a-f]{32}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
REGIONS = frozenset("AT BE BG HR CY CZ DE DK EE ES FI FR GR HU IE IT LT LU LV MT NL PL PT RO SE SI SK".split())
PATHS = {
    "omi-pdf-probe/1": "/omi/compute/v1",
    "omi-institutional-pdf/1": "/omi/institutional-pdf/v1",
    "omi-personal-pdf/1": "/omi/personal-pdf/v1",
}
PROBE_HTML = ('<!doctype html><html lang="hu"><head><meta charset="utf-8"><style>'
              '@page{size:A5;margin:18mm}h2{break-before:page}</style></head><body>'
              '<h1>OMI PDF 1</h1><p>Árvíztűrő tükörfúrógép</p><h2>OMI PDF 2</h2>'
              '<p>End of sample</p></body></html>')
PERSONAL_ORDER = (
    "protocol", "operation", "profile", "input", "output", "renderer",
    "rendererVersion", "specimenOnly", "region", "currency", "costMicros",
    "maxInputBytes", "maxOutputBytes", "retentionSeconds", "maxRenderSeconds",
)
PUBLIC_HEADERS = frozenset((
    "content-type", "content-length", "x-omi-compute-profile",
    "x-omi-compute-job", "x-omi-compute-input", "x-omi-compute-output",
    "x-omi-pdf-renderer", "x-omi-pdf-renderer-version",
))
SCHEMA_FAMILY = {
    "capabilities": "OCI-CAPABILITY", "render-request": "OCI-INPUT",
    "job-receipt": "OCI-JOB", "artifact-metadata": "OCI-ARTIFACT",
    "client-trace": "OCI-JOB", "provider-observation": "OCI-JOB",
    "test-report": "OCI-JSON",
}


class ContractError(ValueError):
    def __init__(self, family: str, message: str):
        self.family = family
        super().__init__(f"{family}: {message}")


def require(condition, family, message):
    if not condition:
        raise ContractError(family, message)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ContractError("OCI-JSON", "duplicate JSON member")
        result[key] = value
    return result


def _reject_constant(_):
    raise ContractError("OCI-JSON", "non-finite JSON number")


def _well_formed(value):
    if isinstance(value, str):
        value.encode("utf-8", errors="strict")
    elif isinstance(value, dict):
        for key, item in value.items():
            _well_formed(key)
            _well_formed(item)
    elif isinstance(value, list):
        for item in value:
            _well_formed(item)
    elif isinstance(value, float) and not math.isfinite(value):
        raise ContractError("OCI-JSON", "non-finite JSON number")


def strict_json(data: bytes, max_bytes: int | None = None):
    """New proposal hardening: duplicate members are rejected in all objects."""
    require(isinstance(data, bytes), "OCI-JSON", "expected raw bytes")
    require(max_bytes is None or len(data) <= max_bytes, "OCI-JSON", "JSON byte limit exceeded")
    try:
        text = data.decode("utf-8", errors="strict")
        value = json.loads(text, object_pairs_hook=_pairs, parse_constant=_reject_constant)
        _well_formed(value)
        return value
    except (UnicodeError, json.JSONDecodeError, RecursionError, OverflowError) as error:
        raise ContractError("OCI-JSON", "invalid UTF-8/JSON or Unicode scalar value") from error


def _integers(value):
    # JSON.stringify emits bounded integer Number values without '.0'.
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, dict):
        return {key: _integers(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_integers(item) for item in value]
    return value


def compact_json(value) -> bytes:
    """ECMAScript-compatible serialization for this profile's bounded values.

    This is not a general JSON canonicalization algorithm. Profile objects use
    an explicit field order; permitted numeric values are small safe integers.
    It must never be used to replace received bytes before computing input SHA.
    """
    try:
        _well_formed(value)
        return json.dumps(_integers(value), ensure_ascii=False, allow_nan=False,
                          separators=(",", ":")).encode("utf-8")
    except (ValueError, UnicodeError) as error:
        raise ContractError("OCI-JSON", "value cannot be serialized") from error


PROBE_BODY = compact_json({"html": PROBE_HTML, "fileName": "omi-probe.pdf"})


@lru_cache(maxsize=16)
def validator(name: str):
    require(name in SCHEMA_FAMILY, "OCI-JSON", "unknown local schema")
    schema = strict_json((ROOT / "schemas" / f"{name}.schema.json").read_bytes())
    Draft202012Validator.check_schema(schema)
    # Schemas are self-contained. No remote reference retrieval is necessary.
    return Draft202012Validator(schema, format_checker=FormatChecker())


def structure(name: str, value):
    errors = sorted(validator(name).iter_errors(value), key=lambda error: str(error.path))
    if errors:
        location = "/" + "/".join(map(str, errors[0].absolute_path))
        # Do not echo untrusted input or provider diagnostics in errors.
        raise ContractError(SCHEMA_FAMILY[name], f"structural constraint failed at {location}")
    return value


def document(name: str, data: bytes):
    limit = 4096 if name in {"capabilities", "job-receipt"} else None
    return structure(name, strict_json(data, limit))


def negotiate_local(advertised: list[str] | None) -> str:
    if not advertised:
        return "legacy-unverified"
    require(len(advertised) == 1 and advertised[0] == "render-pdf/1",
            "OCI-NEGOTIATE", "unknown, empty or repeated advertised profile")
    return "render-pdf/1"


def request_body(raw: bytes, digest: str, protocol: str, max_bytes: int | None = None):
    require(protocol in {"render-pdf/1", *PATHS}, "OCI-NEGOTIATE", "unsupported request profile")
    require(isinstance(digest, str) and HEX64.fullmatch(digest), "OCI-INPUT", "invalid input digest syntax")
    fixed_limit = 96 * 1024 * 1024 if protocol == "render-pdf/1" else (
        4096 if protocol == "omi-pdf-probe/1" else 16 * 1024 * 1024)
    limit = fixed_limit if max_bytes is None else min(fixed_limit, max_bytes)
    require(0 < len(raw) <= limit, "OCI-INPUT", "request byte limit exceeded")
    require(sha256(raw) == digest, "OCI-INPUT", "exact transmitted bytes do not match input SHA-256")
    value = document("render-request", raw)
    require(len(value["html"].encode("utf-8")) <= 48 * 1024 * 1024,
            "OCI-INPUT", "HTML byte limit exceeded")
    if protocol == "omi-pdf-probe/1":
        require(raw == PROBE_BODY, "OCI-INPUT", "probe accepts only its exact built-in specimen")
    elif protocol in {"omi-institutional-pdf/1", "omi-personal-pdf/1"}:
        require(value["fileName"] == "manuscript.pdf", "OCI-INPUT", "private profile file name mismatch")
        canonical = compact_json({"html": value["html"], "fileName": "manuscript.pdf"})
        require(raw == canonical, "OCI-INPUT", "private profile requires its exact envelope serialization")
    return value


def receipts(sequence: list[dict], protocol: str, job: str, digest: str):
    require(sequence, "OCI-JOB", "receipt sequence is empty")
    previous = None
    for current in sequence:
        structure("job-receipt", current)
        require((current["protocol"], current["job"], current["input"]) == (protocol, job, digest),
                "OCI-JOB", "receipt identity changed")
        if previous is not None:
            if previous["status"] in {"completed", "failed", "cancelled"}:
                require(current == previous, "OCI-JOB", "terminal receipt changed")
            require(not (previous["status"] == "running" and current["status"] == "queued"),
                    "OCI-JOB", "running job returned to queue")
            require(current["progress"] >= previous["progress"] or current["status"] in {"failed", "cancelled"},
                    "OCI-JOB", "active progress decreased")
        previous = current
    return previous


def artifact(metadata: dict, data: bytes, job: str, digest: str,
             max_bytes: int = 96 * 1024 * 1024, completed: dict | None = None):
    require(isinstance(job, str) and HEX32.fullmatch(job) and
            isinstance(digest, str) and HEX64.fullmatch(digest),
            "OCI-ARTIFACT", "invalid expected artifact binding")
    structure("artifact-metadata", metadata)
    require(metadata["status"] == 200 and not metadata["redirected"],
            "OCI-ARTIFACT", "artifact status or redirect is unacceptable")
    headers = {}
    for item in metadata["headers"]:
        require(item["name"] not in headers, "OCI-ARTIFACT", "repeated verification header")
        headers[item["name"]] = item["value"]
    require(set(headers) == PUBLIC_HEADERS, "OCI-ARTIFACT", "missing verification header")
    require(headers["x-omi-compute-profile"] == "render-pdf/1", "OCI-ARTIFACT", "artifact profile mismatch")
    require(headers["x-omi-compute-job"] == job and headers["x-omi-compute-input"] == digest,
            "OCI-ARTIFACT", "artifact identity mismatch")
    require(headers["content-type"] == "application/pdf", "OCI-ARTIFACT", "artifact media type mismatch")
    require(headers["x-omi-pdf-renderer"] == "vivliostyle-cli" and
            headers["x-omi-pdf-renderer-version"] == "11.0.4",
            "OCI-ARTIFACT", "renderer identity mismatch")
    raw_length = headers["content-length"]
    require(re.fullmatch(r"[1-9][0-9]*", raw_length) is not None,
            "OCI-ARTIFACT", "noncanonical content length")
    length = int(raw_length)
    require(5 <= length <= min(max_bytes, 96 * 1024 * 1024) and len(data) == length,
            "OCI-ARTIFACT", "artifact length or budget mismatch")
    require(data[:5] == b"%PDF-" and re.search(br"%%EOF[\t\n\f\r ]*\Z", data[-1024:]),
            "OCI-ARTIFACT", "PDF framing mismatch")
    output = headers["x-omi-compute-output"]
    require(HEX64.fullmatch(output) is not None and hmac.compare_digest(sha256(data), output),
            "OCI-ARTIFACT", "actual output bytes do not match SHA-256")
    if completed is not None:
        structure("job-receipt", completed)
        require(completed["status"] == "completed" and completed["job"] == job and
                completed["input"] == digest and completed["output"] == output,
                "OCI-ARTIFACT", "artifact does not match the completed receipt")
    return output


def canonical_caller_origin(origin: str, allow_native: bool = False):
    if allow_native and origin in {"tauri://localhost", "http://tauri.localhost"}:
        return origin
    try:
        url = urlsplit(origin)
        host, port = url.hostname or "", url.port
        require(bool(host) and host.isascii() and not url.username and not url.password and
                not url.path and not url.query and not url.fragment,
                "OCI-ISOLATION", "caller must be a nonopaque canonical Origin")
        loopback = host == "localhost"
        try:
            address = ipaddress.ip_address(host)
            loopback = loopback or address.is_loopback
            display_host = f"[{host}]" if address.version == 6 else host
        except ValueError:
            require(all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                        for label in host.split(".")), "OCI-ISOLATION", "invalid caller hostname")
            display_host = host
        require(url.scheme == "https" or url.scheme == "http" and loopback,
                "OCI-ISOLATION", "caller origin scheme is unsupported")
        default = 443 if url.scheme == "https" else 80
        require(port != default and (port is None or 1 <= port <= 65535) and
                origin == url.scheme + "://" + display_host + (f":{port}" if port is not None else ""),
                "OCI-ISOLATION", "caller Origin is not canonical")
        return origin
    except (ValueError, TypeError) as error:
        if isinstance(error, ContractError):
            raise
        raise ContractError("OCI-ISOLATION", "invalid caller Origin") from error


def canonical_provider_origin(origin: str, caller_origin: str, api_origin: str | None = None,
                              allow_native_caller: bool = False):
    try:
        canonical_caller_origin(caller_origin, allow_native_caller)
        url = urlsplit(origin)
        host = url.hostname or ""
        labels = host.split(".")
        port = url.port
        valid = (url.scheme == "https" and not url.username and not url.password and
                 not url.path and not url.query and not url.fragment and
                 3 <= len(host) <= 253 and len(labels) >= 2 and
                 all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label) and
                     not label.startswith("xn--") for label in labels) and
                 re.fullmatch(r"[a-z]{2,63}", labels[-1]) and
                 not re.search(r"\.(localhost|local|localdomain|internal|lan|home|arpa)$", host) and
                 (port is None or 1 <= port <= 65535) and port != 443 and
                 origin == "https://" + host + (f":{port}" if port is not None else ""))
        forbidden = {(urlsplit(value).hostname or "").lower().rstrip(".")
                     for value in (caller_origin, api_origin) if value}
        require(valid and host not in forbidden, "OCI-ISOLATION", "noncanonical or disallowed provider origin")
        return origin
    except (ValueError, TypeError) as error:
        if isinstance(error, ContractError):
            raise
        raise ContractError("OCI-ISOLATION", "invalid provider origin") from error


def personal_budget(offer: dict, budget: dict, input_bytes: int):
    structure("capabilities", offer)
    require(offer["protocol"] == "omi-personal-pdf/1", "OCI-CAPABILITY", "personal offer required")
    bounded_offer = dict(offer)
    bounded_offer.update(budget)
    structure("capabilities", bounded_offer)
    needed = {"region", "costMicros", "maxInputBytes", "maxOutputBytes", "retentionSeconds", "maxRenderSeconds"}
    require(set(budget) == needed, "OCI-CAPABILITY", "budget field set mismatch")
    require(offer["region"] == budget["region"] and 0 < input_bytes <= min(offer["maxInputBytes"], budget["maxInputBytes"]),
            "OCI-CAPABILITY", "region or input budget mismatch")
    for key in ("costMicros", "maxOutputBytes", "retentionSeconds", "maxRenderSeconds"):
        require(offer[key] <= budget[key], "OCI-CAPABILITY", "offer exceeds an approved budget")


def approval(prepared: dict, current: dict, confirmation: dict, now_ms: int, used: bool = False):
    keys = {"input", "origin", "account", "documentRevision", "settingsRevision", "offer"}
    require(set(prepared) == keys | {"preparedAt", "expiresAt"} and set(current) == keys,
            "OCI-APPROVAL", "approval context field set mismatch")
    require(not used and confirmation.get("approved") is True and
            confirmation == {"approved": True, "origin": prepared["origin"], "input": prepared["input"]},
            "OCI-APPROVAL", "missing, mismatched or consumed confirmation")
    require(prepared["preparedAt"] <= now_ms < prepared["expiresAt"] and
            0 < prepared["expiresAt"] - prepared["preparedAt"] <= 120000,
            "OCI-APPROVAL", "confirmation is stale")
    require(all(prepared[key] == current[key] for key in keys),
            "OCI-APPROVAL", "snapshot, account, settings, origin or offer changed")


def canonical_personal_capabilities(capabilities: dict):
    structure("capabilities", capabilities)
    require(capabilities["protocol"] == "omi-personal-pdf/1", "OCI-AUTH", "personal profile required")
    return {key: capabilities[key] for key in PERSONAL_ORDER}


def _binding(job, digest, issued):
    require(isinstance(job, str) and HEX32.fullmatch(job) and isinstance(digest, str) and HEX64.fullmatch(digest),
            "OCI-AUTH", "invalid authorization binding")
    require(type(issued) is int and 1000000000 <= issued <= 9999999999,
            "OCI-AUTH", "issuance must be a ten-digit integer Unix time")


def personal_message(direction, caller_origin, provider_origin, capabilities, job, digest, issued):
    _binding(job, digest, issued)
    require(direction in {"job", "admit"}, "OCI-AUTH", "invalid proof direction")
    canonical_provider_origin(provider_origin, caller_origin)
    return compact_json(["omi-personal-pdf/1", direction, caller_origin, provider_origin,
                         canonical_personal_capabilities(capabilities), job, digest, issued])


def personal_mac(secret_hex: str, direction, caller_origin, provider_origin, capabilities, job, digest, issued):
    require(isinstance(secret_hex, str) and HEX64.fullmatch(secret_hex), "OCI-AUTH", "test key must be 32 bytes")
    message = personal_message(direction, caller_origin, provider_origin, capabilities, job, digest, issued)
    return hmac.new(bytes.fromhex(secret_hex), message, hashlib.sha256).hexdigest()


def verify_personal_mac(expected_mac: str, secret_hex: str, direction, caller_origin,
                        provider_origin, capabilities, job, digest, issued):
    require(isinstance(expected_mac, str) and HEX64.fullmatch(expected_mac), "OCI-AUTH", "invalid proof syntax")
    actual = personal_mac(secret_hex, direction, caller_origin, provider_origin, capabilities, job, digest, issued)
    require(hmac.compare_digest(actual, expected_mac), "OCI-AUTH", "HMAC proof mismatch")


def authorization_window(issued: int, now_seconds: float, retention_seconds: int,
                         method: str, not_before: int = 0):
    require(method in {"HEAD", "PUT", "GET", "DELETE"}, "OCI-AUTH", "unknown authorization phase")
    require(type(issued) is int and type(not_before) is int and
            type(retention_seconds) is int and 180 <= retention_seconds <= 300 and
            type(now_seconds) in {int, float} and math.isfinite(now_seconds),
            "OCI-AUTH", "invalid authorization time")
    require(not_before <= issued <= now_seconds < issued + retention_seconds,
            "OCI-AUTH", "future, expired or pre-restart authorization")
    if method in {"HEAD", "PUT"}:
        require(now_seconds < issued + 30, "OCI-AUTH", "admission window expired")


def institutional_message(provider_origin, region, job, digest, proof, issued):
    _binding(job, digest, issued)
    require(region in REGIONS and isinstance(proof, str) and HEX64.fullmatch(proof),
            "OCI-AUTH", "invalid institutional region or nonce commitment")
    return compact_json(["omi-institutional-pdf/1", provider_origin, region, job, digest, proof, issued])


def verify_institutional(token: str, public_key_hex: str, provider_origin: str, region: str,
                         job: str, digest: str, now_seconds: float, method: str = "HEAD",
                         not_before: int = 0):
    pattern = r"omipdf2_([1-9][0-9]{9})\.([A-Za-z0-9_-]{86})\.([0-9a-f]{64})"
    match = re.fullmatch(pattern, token)
    require(match is not None, "OCI-AUTH", "invalid institutional token shape")
    require(HEX64.fullmatch(public_key_hex) is not None, "OCI-AUTH", "invalid Ed25519 public key")
    issued = int(match[1])
    proof = sha256(bytes.fromhex(match[3]))
    message = institutional_message(provider_origin, region, job, digest, proof, issued)
    try:
        signature = base64.b64decode(match[2] + "==", altchars=b"-_", validate=True)
        require(base64.urlsafe_b64encode(signature).rstrip(b"=").decode() == match[2],
                "OCI-AUTH", "noncanonical signature encoding")
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_key_hex)).verify(signature, message)
    except (InvalidSignature, ValueError) as error:
        if isinstance(error, ContractError):
            raise
        raise ContractError("OCI-AUTH", "institutional signature mismatch") from error
    authorization_window(issued, now_seconds, 300, method, not_before)
    return issued


def client_trace(trace: dict):
    structure("client-trace", trace)
    cap = trace["capabilities"]
    protocol = cap["protocol"]
    origin = canonical_provider_origin(trace["providerOrigin"], trace["callerOrigin"],
                                       allow_native_caller=protocol == "omi-pdf-probe/1")
    job, digest = trace["job"], trace["input"]
    path = PATHS[protocol] + "/jobs/" + job
    budget = trace["attemptBudgetMs"]
    require(budget <= cap.get("maxRenderSeconds", 120) * 1000, "OCI-JOB", "attempt exceeds profile deadline")
    count = recovery = polls = cleanup = deliveries = 0
    seq = []
    last_time = 0
    outcome = None
    awaiting = None
    invalid = failed = verified = fetched = False
    cleanup_confirmed = False
    for event in trace["events"]:
        kind, at = event["kind"], event["atMs"]
        require(at >= last_time, "OCI-JOB", "observation time moved backwards")
        last_time = at
        if kind in {"submit", "recover", "poll", "artifact-fetch", "receipt", "verified"}:
            require(cleanup == 0, "OCI-CLEANUP", "processing resumed after cleanup")
        if kind in {"submit", "recover", "poll", "artifact-fetch"}:
            require(not invalid and not failed and at < budget, "OCI-JOB", "request continued after invalidation/deadline")
            expected_path = path + ("/artifact" if kind == "artifact-fetch" else "")
            require((event["origin"], event["path"], event["job"], event["input"]) ==
                    (origin, expected_path, job, digest), "OCI-ISOLATION", "request target or binding changed")
        if kind == "submit":
            count += 1
            require(count == 1, "OCI-JOB", "more than one source upload in an attempt")
            outcome = event["outcome"]
            awaiting = "submit" if outcome == "accepted" else None
            failed = outcome == "rejected"
        elif kind == "recover":
            recovery += 1
            require(count == 1 and outcome == "ambiguous" and recovery == 1 and not seq,
                    "OCI-JOB", "invalid ambiguous-submission recovery")
            awaiting = "recover"
        elif kind == "poll":
            polls += 1
            require(seq and seq[-1]["status"] in {"queued", "running"} and
                    awaiting is None and polls <= 160,
                    "OCI-JOB", "invalid status poll")
            awaiting = "poll"
        elif kind == "receipt":
            require(awaiting is not None and not invalid and not failed and at < budget,
                    "OCI-JOB", "receipt without an active request")
            require(event["httpStatus"] == 200 or awaiting == "submit",
                    "OCI-JOB", "noninitial receipt must be HTTP 200")
            seq.append(event["receipt"])
            state = receipts(seq, protocol, job, digest)
            awaiting = None
            if state["status"] in {"failed", "cancelled"}:
                failed = True
        elif kind == "artifact-fetch":
            require(seq and seq[-1]["status"] == "completed" and not fetched,
                    "OCI-JOB", "artifact fetched without one completed receipt")
            fetched = True
        elif kind == "verified":
            require(fetched and not verified and not invalid and not failed and at < budget,
                    "OCI-ARTIFACT", "artifact verified after deadline, failure or invalidation")
            try:
                data = base64.b64decode(event["artifactBase64"], validate=True)
            except ValueError as error:
                raise ContractError("OCI-ARTIFACT", "invalid artifact byte encoding") from error
            artifact(event["metadata"], data, job, digest, cap["maxOutputBytes"], seq[-1])
            verified = True
        elif kind in {"cancel", "invalidate"}:
            invalid = True
        elif kind == "attempt-timeout":
            require(at >= budget, "OCI-JOB", "early timeout observation")
            # A result verified before deadline remains usable during cleanup.
            failed = failed or not verified
        elif kind == "failure":
            failed = True
        elif kind == "cleanup":
            cleanup += 1
            require(count == 1 and cleanup == 1 and event["independent"] and
                    0 <= event["endAtMs"] - at <= event["budgetMs"] <= 5000,
                    "OCI-CLEANUP", "cleanup did not use an independent bounded attempt")
            require((event["origin"], event["path"], event["job"], event["input"]) ==
                    (origin, path, job, digest), "OCI-CLEANUP", "cleanup target or binding changed")
            require(verified or failed or invalid or outcome == "ambiguous" or
                    seq and seq[-1]["status"] in {"completed", "failed", "cancelled"},
                    "OCI-CLEANUP", "cleanup precedes an end or cancellation of the attempt")
            last_time = event["endAtMs"]
            cleanup_confirmed = event["httpStatus"] == 204
        elif kind == "deliver":
            deliveries += 1
            require(verified and not failed and not invalid and cleanup == 1 and deliveries == 1,
                    "OCI-ARTIFACT", "result delivered without current verified evidence and cleanup outcome")
        elif kind in {"switch-provider", "processing-api"}:
            raise ContractError("OCI-ISOLATION", "fallback or Studio processing relay observed")
    require(count == 1, "OCI-JOB", "trace must contain one attempted submission")
    require(outcome == "rejected" or cleanup == 1, "OCI-CLEANUP", "submitted/uncertain job lacks cleanup evidence")
    require(outcome != "ambiguous" or recovery <= 1, "OCI-JOB", "recovery repeated")
    return {"submissions": count, "recoveries": recovery, "polls": polls,
            "verified": verified, "delivered": deliveries == 1,
            "cleanupConfirmed": cleanup_confirmed}


def provider_observation(evidence: dict):
    structure("provider-observation", evidence)
    protocol = evidence["protocol"]
    start = evidence["issuedOrAdmittedAt"]
    retention = evidence["retentionSeconds"]
    require(protocol == "omi-personal-pdf/1" or retention == 300,
            "OCI-CAPABILITY", "fixed profile retention changed")
    owner = digest = None
    accepted = deleted = False
    prior_count = 0
    last_time = start
    for observation in evidence["observations"]:
        at, action, status, count = (observation[key] for key in ("atSeconds", "action", "status", "renderCount"))
        require(last_time <= at < start + retention, "OCI-JOB", "observation lies outside the bounded ledger window")
        require(prior_count <= count <= 1, "OCI-JOB", "render was repeated for this job ID")
        require(accepted or count == 0 or action == "PUT" and status in {200, 202},
                "OCI-JOB", "render without accepted input")
        last_time = at
        denied = owner is not None and (observation["principal"] != owner or observation["input"] != digest)
        if denied:
            require(status in {401, 403, 422} and count == prior_count,
                    "OCI-AUTH", "changed principal/input gained access to an existing job")
        elif action == "PUT" and protocol != "omi-pdf-probe/1" and at >= start + 30:
            require(status in {401, 403} and count == prior_count,
                    "OCI-AUTH", "new admission outlived its authorization window")
        elif action == "DELETE":
            require(status == 204 and count == prior_count,
                    "OCI-CLEANUP", "delete must remove logical access without execution")
            owner, digest = observation["principal"], observation["input"]
            deleted = True
        elif deleted:
            require(status == 410 and count == prior_count,
                    "OCI-CLEANUP", "deleted job was admitted or readable again")
        elif action == "PUT":
            if accepted:
                require(status == 200, "OCI-JOB", "duplicate accepted job did not return its existing receipt")
            elif status in {200, 202}:
                accepted = True
                owner, digest = observation["principal"], observation["input"]
            else:
                require(status in {400, 401, 403, 422, 429, 503} and count == prior_count,
                        "OCI-JOB", "rejected input triggered execution")
        elif action == "GET_ARTIFACT":
            require(status in ({200, 409} if accepted else {404}) and
                    (status != 200 or count == 1),
                    "OCI-JOB", "unexpected artifact visibility")
        prior_count = count
    return {"observedRenderCount": prior_count, "logicallyRemoved": deleted,
            "scope": "one job, one process, bounded observed window"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    command = sub.add_parser("schema", help="strict JSON plus structural schema check")
    command.add_argument("schema", choices=sorted(SCHEMA_FAMILY))
    command.add_argument("file", type=Path)
    command = sub.add_parser("input", help="check raw request bytes against an expected digest/profile")
    command.add_argument("file", type=Path)
    command.add_argument("--protocol", required=True, choices=["render-pdf/1", *PATHS])
    command.add_argument("--sha256", required=True)
    command.add_argument("--max-bytes", type=int)
    command = sub.add_parser("artifact", help="check actual artifact bytes, public headers and completed receipt")
    command.add_argument("metadata", type=Path)
    command.add_argument("bytes", type=Path)
    command.add_argument("--job", required=True)
    command.add_argument("--input", required=True)
    command.add_argument("--max-bytes", type=int, default=96 * 1024 * 1024)
    command.add_argument("--receipt", type=Path)
    for name in ("trace", "provider"):
        command = sub.add_parser(name, help="check local observations; makes no network request")
        command.add_argument("file", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "schema":
            document(args.schema, args.file.read_bytes())
            result = {"accepted": True, "scope": "structure and strict JSON only"}
        elif args.command == "input":
            request_body(args.file.read_bytes(), args.sha256, args.protocol, args.max_bytes)
            result = {"accepted": True, "scope": "request envelope and exact bytes; HTML safety not checked"}
        elif args.command == "artifact":
            receipt = document("job-receipt", args.receipt.read_bytes()) if args.receipt else None
            value = artifact(document("artifact-metadata", args.metadata.read_bytes()), args.bytes.read_bytes(),
                             args.job, args.input, args.max_bytes, receipt)
            result = {"accepted": True, "sha256": value, "scope": "transport integrity, not PDF validity/fidelity"}
        elif args.command == "trace":
            result = client_trace(document("client-trace", args.file.read_bytes()))
        else:
            result = provider_observation(document("provider-observation", args.file.read_bytes()))
        print(json.dumps(result, indent=2))
        return 0
    except (ContractError, OSError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
