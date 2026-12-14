"""Positive, negative and known-answer cases for the proposal contract.

No live provider, Studio browser, institutional membership service or renderer is
used here. Fixture/observation checks and operational acceptance are distinct.
"""

import base64
import copy
import json
import re
import unittest

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

import check


def requirements(*families):
    def decorate(function):
        function.requirement_families = list(families)
        return function
    return decorate


def fixture(name):
    return check.strict_json((check.ROOT / "examples" / name).read_bytes())


class ContractCases(unittest.TestCase):
    def setUp(self):
        self.vector = fixture("crypto-vectors.json")
        self.offer = fixture("valid/capabilities-personal.json")
        self.completed = fixture("valid/receipt-completed.json")
        self.metadata = fixture("valid/artifact-metadata.json")
        self.pdf = (check.ROOT / "examples/valid/artifact-framing.bin").read_bytes()
        self.body = (check.ROOT / "examples/valid/input-utf8.json").read_bytes()
        self.trace = fixture("valid/client-trace.json")
        self.provider = fixture("valid/provider-observation.json")
        self.job = self.vector["job"]
        self.input = self.vector["input"]
        self.now = self.vector["issued"]

    def rejected(self, function, *args, family=None, **kwargs):
        with self.assertRaises(check.ContractError) as caught:
            function(*args, **kwargs)
        if family is not None:
            self.assertEqual(caught.exception.family, family)

    def header(self, name, value):
        result = copy.deepcopy(self.metadata)
        next(item for item in result["headers"] if item["name"] == name)["value"] = value
        return result

    def verify_artifact(self, metadata=None, data=None, completed=None, max_bytes=96 * 1024 * 1024):
        return check.artifact(metadata if metadata is not None else self.metadata,
                              data if data is not None else self.pdf, self.job, self.input,
                              max_bytes, completed if completed is not None else self.completed)

    def personal_args(self):
        return [self.vector["personal"]["syntheticKeyHex"], "job",
                self.vector["callerOrigin"], self.vector["providerOrigin"],
                self.offer, self.job, self.input, self.now]

    def institutional_args(self):
        return [self.vector["institutional"]["token"], self.vector["institutional"]["publicKeyHex"],
                self.vector["providerOrigin"], "HU", self.job, self.input, self.now + 1]

    def approval_context(self):
        current = {"input": self.input, "origin": self.vector["providerOrigin"],
                   "account": "synthetic-account", "documentRevision": "revision-1",
                   "settingsRevision": "settings-1", "offer": copy.deepcopy(self.offer)}
        prepared = {**copy.deepcopy(current), "preparedAt": 0, "expiresAt": 120000}
        confirmation = {"approved": True, "input": self.input, "origin": self.vector["providerOrigin"]}
        return prepared, current, confirmation

    @requirements("OCI-JSON")
    def test_schema_documents_are_valid_2020_12(self):
        for name in check.SCHEMA_FAMILY:
            with self.subTest(schema=name):
                self.assertIsNotNone(check.validator(name))

    @requirements("OCI-JSON")
    def test_requirement_matrix_identifies_every_clause_and_real_test_reference(self):
        matrix = check.strict_json((check.ROOT / "conformance/requirement-coverage.json").read_bytes())
        clauses = re.findall(r"^\*\*(OCI-[A-Z]+\.\d+)", (check.ROOT / "draft.md").read_text(), re.M)
        rows = matrix["requirements"]
        self.assertEqual(len(rows), len(clauses))
        self.assertEqual({row["requirement"] for row in rows}, set(clauses))
        for row in rows:
            self.assertTrue(row["externalReviewRequired"])
            self.assertIn(row["offlineStatus"], {"partial-offline", "review-required"})
            self.assertEqual(bool(row["tests"]), row["offlineStatus"] == "partial-offline")
            self.assertTrue(row["remainingEvidence"])
            for name in row["tests"]:
                self.assertTrue(callable(getattr(type(self), name, None)), name)

    @requirements("OCI-JSON", "OCI-CAPABILITY", "OCI-INPUT", "OCI-JOB", "OCI-ARTIFACT")
    def test_positive_fixture_corpus(self):
        for case in fixture("fixture-cases.json"):
            if case["valid"]:
                with self.subTest(file=case["file"]):
                    check.document(case["schema"], (check.ROOT / "examples" / case["file"]).read_bytes())

    @requirements("OCI-JSON", "OCI-CAPABILITY", "OCI-INPUT", "OCI-JOB")
    def test_negative_fixture_corpus(self):
        for case in fixture("fixture-cases.json"):
            if not case["valid"]:
                with self.subTest(file=case["file"]):
                    self.rejected(check.document, case["schema"], (check.ROOT / "examples" / case["file"]).read_bytes())

    @requirements("OCI-JSON")
    def test_duplicate_keys_at_any_depth_are_new_hardening(self):
        for raw in (b'{"a":1,"a":2}', b'{"a":{"b":1,"b":2}}', b'[{"a":0,"a":1}]'):
            with self.subTest(raw=raw):
                self.rejected(check.strict_json, raw, family="OCI-JSON")

    @requirements("OCI-JSON")
    def test_invalid_utf8_bom_surrogate_and_nonfinite_are_rejected(self):
        for raw in (b'{"a":"\xff"}', b'\xef\xbb\xbf{}', b'{"a":"\\ud800"}',
                    b'{"a":NaN}', b'{"a":Infinity}', b'{"a":1e9999}'):
            with self.subTest(raw=raw):
                self.rejected(check.strict_json, raw, family="OCI-JSON")

    @requirements("OCI-JSON", "OCI-CAPABILITY")
    def test_discovery_body_has_a_decoded_4096_byte_ceiling(self):
        raw = check.compact_json(self.offer)
        check.document("capabilities", raw + b" " * (4096 - len(raw)))
        self.rejected(check.document, "capabilities", raw + b" " * (4097 - len(raw)), family="OCI-JSON")

    @requirements("OCI-NEGOTIATE")
    def test_absent_local_advertisement_is_explicitly_unverified_legacy(self):
        self.assertEqual(check.negotiate_local(None), "legacy-unverified")

    @requirements("OCI-NEGOTIATE")
    def test_local_exact_advertisement_negotiates_verified_profile(self):
        self.assertEqual(check.negotiate_local(["render-pdf/1"]), "render-pdf/1")

    @requirements("OCI-NEGOTIATE")
    def test_local_unknown_empty_or_duplicate_advertisement_cannot_downgrade(self):
        for advertisement in ([""], ["render-pdf/2"], ["render-pdf/1", "render-pdf/1"], ["render-pdf/1, render-pdf/1"]):
            with self.subTest(advertisement=advertisement):
                self.rejected(check.negotiate_local, advertisement, family="OCI-NEGOTIATE")

    @requirements("OCI-INPUT")
    def test_input_known_answer_is_exact_utf8_envelope(self):
        self.assertEqual(len(self.body), self.vector["bodyBytes"])
        self.assertEqual(check.sha256(self.body), self.input)
        self.assertGreater(len(self.body), len(self.body.decode("utf-8")))
        check.request_body(self.body, self.input, "omi-personal-pdf/1")

    @requirements("OCI-INPUT")
    def test_raw_html_digest_is_not_request_envelope_digest(self):
        self.assertNotEqual(self.vector["rawHtmlSha256"], self.input)
        self.rejected(check.request_body, self.body, self.vector["rawHtmlSha256"], "omi-personal-pdf/1", family="OCI-INPUT")

    @requirements("OCI-INPUT")
    def test_semantically_equal_json_does_not_reuse_input_identity(self):
        changed = json.dumps(json.loads(self.body), ensure_ascii=False, indent=2).encode()
        self.assertEqual(json.loads(changed), json.loads(self.body))
        self.rejected(check.request_body, changed, self.input, "render-pdf/1", family="OCI-INPUT")
        check.request_body(changed, check.sha256(changed), "render-pdf/1")

    @requirements("OCI-INPUT")
    def test_private_provider_requires_its_exact_envelope_even_when_digest_matches(self):
        changed = self.body + b"\n"
        self.rejected(check.request_body, changed, check.sha256(changed), "omi-institutional-pdf/1", family="OCI-INPUT")
        value = json.loads(self.body)
        wrong_name = check.compact_json({**value, "fileName": "article.pdf"})
        self.rejected(check.request_body, wrong_name, check.sha256(wrong_name), "omi-personal-pdf/1", family="OCI-INPUT")

    @requirements("OCI-INPUT")
    def test_request_budget_counts_utf8_bytes_not_code_points(self):
        character_count = len(self.body.decode("utf-8"))
        self.rejected(check.request_body, self.body, self.input, "omi-personal-pdf/1", max_bytes=character_count, family="OCI-INPUT")
        check.request_body(self.body, self.input, "omi-personal-pdf/1", max_bytes=len(self.body))

    @requirements("OCI-INPUT")
    def test_probe_accepts_exact_specimen_and_rejects_manuscript_or_changed_sample(self):
        raw = (check.ROOT / "examples/valid/probe-input.json").read_bytes()
        self.assertEqual(raw, check.PROBE_BODY)
        check.request_body(raw, check.sha256(raw), "omi-pdf-probe/1")
        for altered in (raw.replace(b"OMI PDF 1", b"OMI PDF A"), self.body):
            with self.subTest(length=len(altered)):
                self.rejected(check.request_body, altered, check.sha256(altered), "omi-pdf-probe/1", family="OCI-INPUT")

    @requirements("OCI-INPUT", "OCI-JSON")
    def test_local_closed_request_is_new_provider_hardening(self):
        value = {**json.loads(self.body), "unrecognized": "field"}
        raw = check.compact_json(value)
        self.rejected(check.request_body, raw, check.sha256(raw), "render-pdf/1", family="OCI-INPUT")

    @requirements("OCI-CAPABILITY")
    def test_profile_field_sets_are_closed_and_distinct(self):
        for name in ("probe", "institutional"):
            offer = fixture(f"valid/capabilities-{name}.json")
            self.assertNotIn("currency", offer)
            self.assertNotIn("maxRenderSeconds", offer)
            for added in ({"currency": "EUR"}, {"maxRenderSeconds": 120}):
                with self.subTest(profile=name, field=next(iter(added))):
                    self.rejected(check.structure, "capabilities", {**offer, **added}, family="OCI-CAPABILITY")

    @requirements("OCI-CAPABILITY")
    def test_money_uses_exact_integer_micros_in_whole_cent_steps(self):
        for value in (0, 10000, 250000, 100000000):
            check.structure("capabilities", {**self.offer, "costMicros": value})
        for value in (-10000, 1, 9999, 250001, 100010000, 0.25, "250000", True):
            with self.subTest(value=value):
                self.rejected(check.structure, "capabilities", {**self.offer, "costMicros": value}, family="OCI-CAPABILITY")

    @requirements("OCI-CAPABILITY")
    def test_personal_limits_region_renderer_and_currency_are_constrained(self):
        cases = {"maxInputBytes": [0, 16777217], "maxOutputBytes": [0, 33554433],
                 "retentionSeconds": [179, 301], "maxRenderSeconds": [14, 121],
                 "region": ["GB", "hu"], "currency": ["USD"], "rendererVersion": ["11.0.5"]}
        for key, values in cases.items():
            for value in values:
                with self.subTest(field=key, value=value):
                    self.rejected(check.structure, "capabilities", {**self.offer, key: value}, family="OCI-CAPABILITY")

    @requirements("OCI-CAPABILITY")
    def test_free_only_budget_rejects_a_paid_offer(self):
        budget = {key: self.offer[key] for key in ("region", "costMicros", "maxInputBytes", "maxOutputBytes", "retentionSeconds", "maxRenderSeconds")}
        budget["costMicros"] = 0
        self.rejected(check.personal_budget, self.offer, budget, len(self.body), family="OCI-CAPABILITY")

    @requirements("OCI-CAPABILITY")
    def test_all_offer_limits_must_fit_the_user_budget(self):
        base = {key: self.offer[key] for key in ("region", "costMicros", "maxInputBytes", "maxOutputBytes", "retentionSeconds", "maxRenderSeconds")}
        check.personal_budget(self.offer, base, len(self.body))
        for key, value in (("maxOutputBytes", 1024), ("maxRenderSeconds", 30), ("retentionSeconds", 180), ("region", "DE"), ("maxInputBytes", 10)):
            with self.subTest(field=key):
                self.rejected(check.personal_budget, self.offer, {**base, key: value}, len(self.body), family="OCI-CAPABILITY")

    @requirements("OCI-CAPABILITY")
    def test_input_need_only_fit_both_ceilings_not_equal_advertised_input_capacity(self):
        budget = {key: self.offer[key] for key in ("region", "costMicros", "maxInputBytes", "maxOutputBytes", "retentionSeconds", "maxRenderSeconds")}
        budget["maxInputBytes"] = len(self.body)
        check.personal_budget(self.offer, budget, len(self.body))
        self.rejected(check.personal_budget, {**self.offer, "maxInputBytes": 10}, budget, len(self.body), family="OCI-CAPABILITY")

    @requirements("OCI-APPROVAL")
    def test_current_explicit_single_attempt_approval_is_accepted(self):
        check.approval(*self.approval_context(), 119999)

    @requirements("OCI-APPROVAL")
    def test_approval_expires_at_120_seconds_and_cannot_be_consumed_twice(self):
        self.rejected(check.approval, *self.approval_context(), 120000, family="OCI-APPROVAL")
        self.rejected(check.approval, *self.approval_context(), 1, used=True, family="OCI-APPROVAL")

    @requirements("OCI-APPROVAL")
    def test_every_bound_context_change_invalidates_approval(self):
        for key in ("input", "origin", "account", "documentRevision", "settingsRevision"):
            prepared, current, confirmation = self.approval_context()
            current[key] += "-changed"
            with self.subTest(field=key):
                self.rejected(check.approval, prepared, current, confirmation, 1, family="OCI-APPROVAL")

    @requirements("OCI-APPROVAL")
    def test_changed_offer_even_a_lower_price_requires_fresh_approval(self):
        prepared, current, confirmation = self.approval_context()
        current["offer"]["costMicros"] = 0
        self.rejected(check.approval, prepared, current, confirmation, 1, family="OCI-APPROVAL")

    @requirements("OCI-APPROVAL")
    def test_confirmation_must_be_boolean_true_and_match_origin_and_digest(self):
        prepared, current, confirmation = self.approval_context()
        for changed in ({**confirmation, "approved": False}, {**confirmation, "approved": 1},
                        {**confirmation, "input": "0" * 64}, {**confirmation, "origin": "https://different.example.org"}):
            self.rejected(check.approval, prepared, current, changed, 1, family="OCI-APPROVAL")

    @requirements("OCI-AUTH")
    def test_personal_hmac_matches_independent_node_and_pinned_studio_vector(self):
        args = self.personal_args()
        self.assertEqual(check.personal_message(*args[1:]).decode(), self.vector["personal"]["jobMessageUtf8"])
        self.assertEqual(check.personal_mac(*args), self.vector["personal"]["jobMacHex"])
        args[1] = "admit"
        self.assertEqual(check.personal_message(*args[1:]).decode(), self.vector["personal"]["admitMessageUtf8"])
        self.assertEqual(check.personal_mac(*args), self.vector["personal"]["admitMacHex"])

    @requirements("OCI-AUTH")
    def test_personal_field_order_is_reconstructed_before_hmac(self):
        args = self.personal_args()
        args[4] = dict(reversed(list(args[4].items())))
        self.assertEqual(check.personal_mac(*args), self.vector["personal"]["jobMacHex"])

    @requirements("OCI-AUTH")
    def test_job_proof_cannot_be_reflected_as_admission_proof(self):
        args = self.personal_args()
        args[1] = "admit"
        self.rejected(check.verify_personal_mac, self.vector["personal"]["jobMacHex"], *args, family="OCI-AUTH")

    @requirements("OCI-AUTH")
    def test_hmac_binds_both_origins_job_digest_time_and_key(self):
        changes = {0: "ff" * 32, 2: "https://another-studio.example.org", 3: "https://another-pdf.example.org", 5: "ff" * 16, 6: "ff" * 32, 7: self.now + 1}
        for index, value in changes.items():
            args = self.personal_args()
            args[index] = value
            with self.subTest(index=index):
                self.rejected(check.verify_personal_mac, self.vector["personal"]["jobMacHex"], *args, family="OCI-AUTH")

    @requirements("OCI-AUTH", "OCI-CAPABILITY")
    def test_hmac_binds_every_variable_offer_term(self):
        changes = {"region": "DE", "costMicros": 0, "maxInputBytes": 524288, "maxOutputBytes": 1048576,
                   "retentionSeconds": 180, "maxRenderSeconds": 30}
        for field, value in changes.items():
            args = self.personal_args()
            args[4] = {**self.offer, field: value}
            with self.subTest(field=field):
                self.rejected(check.verify_personal_mac, self.vector["personal"]["jobMacHex"], *args, family="OCI-AUTH")

    @requirements("OCI-AUTH")
    def test_institutional_ed25519_matches_independent_node_vector(self):
        self.assertEqual(check.verify_institutional(*self.institutional_args()), self.now)
        vector = self.vector["institutional"]
        signature = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(vector["syntheticSeedHex"])).sign(vector["messageUtf8"].encode())
        self.assertEqual(base64.urlsafe_b64encode(signature).rstrip(b"=").decode(), vector["signatureBase64url"])

    @requirements("OCI-AUTH")
    def test_institutional_signature_binds_destination_region_job_digest_and_key(self):
        changes = {1: "ff" * 32, 2: "https://different.example.org", 3: "DE", 4: "ff" * 16, 5: "ff" * 32}
        for index, value in changes.items():
            args = self.institutional_args()
            args[index] = value
            with self.subTest(index=index):
                self.rejected(check.verify_institutional, *args, family="OCI-AUTH")

    @requirements("OCI-AUTH")
    def test_institutional_nonce_cannot_be_changed_or_omitted(self):
        for token in (self.vector["institutional"]["token"].rsplit(".", 1)[0],
                      self.vector["institutional"]["token"].rsplit(".", 1)[0] + "." + "ff" * 32):
            args = self.institutional_args()
            args[0] = token
            self.rejected(check.verify_institutional, *args, family="OCI-AUTH")

    @requirements("OCI-AUTH")
    def test_institutional_signature_rejects_noncanonical_base64url_padding_bits(self):
        vector = self.vector["institutional"]
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
        signature = vector["signatureBase64url"]
        altered = signature[:-1] + alphabet[alphabet.index(signature[-1]) + 1]
        self.assertEqual(base64.urlsafe_b64decode(signature + "=="), base64.urlsafe_b64decode(altered + "=="))
        args = self.institutional_args()
        args[0] = args[0].replace(signature, altered)
        self.rejected(check.verify_institutional, *args, family="OCI-AUTH")

    @requirements("OCI-AUTH")
    def test_admission_window_is_separate_from_retention(self):
        for method in ("HEAD", "PUT"):
            check.authorization_window(self.now, self.now + 29.999, 300, method)
            self.rejected(check.authorization_window, self.now, self.now + 30, 300, method, family="OCI-AUTH")
        for method in ("GET", "DELETE"):
            check.authorization_window(self.now, self.now + 299.999, 300, method)
            self.rejected(check.authorization_window, self.now, self.now + 300, 300, method, family="OCI-AUTH")

    @requirements("OCI-AUTH")
    def test_future_and_pre_restart_authorizations_fail(self):
        self.rejected(check.authorization_window, self.now, self.now - 0.001, 300, "HEAD", family="OCI-AUTH")
        self.rejected(check.authorization_window, self.now, self.now + 1, 300, "HEAD", not_before=self.now + 1, family="OCI-AUTH")
        check.authorization_window(self.now, self.now + 1, 300, "HEAD", not_before=self.now)

    @requirements("OCI-AUTH", "OCI-CLEANUP")
    def test_polling_or_deletion_does_not_extend_private_authorization(self):
        for offset in (0, 10, 100, 200, 239):
            check.authorization_window(self.now, self.now + offset, 240, "GET")
        self.rejected(check.authorization_window, self.now, self.now + 240, 240, "DELETE", family="OCI-AUTH")

    @requirements("OCI-JOB")
    def test_receipt_sequence_allows_skipped_states_and_terminal_failure_progress_drop(self):
        running = fixture("valid/receipt-running.json")
        for end in (self.completed, fixture("valid/receipt-failed.json"), fixture("valid/receipt-cancelled.json")):
            with self.subTest(status=end["status"]):
                check.receipts([running, end], self.offer["protocol"], self.job, self.input)
        check.receipts([self.completed], self.offer["protocol"], self.job, self.input)

    @requirements("OCI-JOB")
    def test_running_cannot_return_to_queue_and_active_progress_cannot_regress(self):
        running = fixture("valid/receipt-running.json")
        for end in (fixture("valid/receipt-queued.json"), {**running, "progress": 9}):
            self.rejected(check.receipts, [running, end], self.offer["protocol"], self.job, self.input, family="OCI-JOB")

    @requirements("OCI-JOB")
    def test_receipt_identity_cannot_change(self):
        for field, value in (("job", "ff" * 16), ("input", "ff" * 32), ("protocol", "omi-pdf-probe/1")):
            self.rejected(check.receipts, [{**self.completed, field: value}], self.offer["protocol"], self.job, self.input, family="OCI-JOB")

    @requirements("OCI-JSON", "OCI-JOB")
    def test_hex_schema_patterns_cannot_accept_a_final_newline(self):
        for field in ("job", "input", "output"):
            self.rejected(check.structure, "job-receipt", {**self.completed, field: self.completed[field] + "\n"}, family="OCI-JOB")

    @requirements("OCI-JOB")
    def test_terminal_receipts_are_immutable(self):
        check.receipts([self.completed, self.completed], self.offer["protocol"], self.job, self.input)
        for end in ({**self.completed, "output": "ff" * 32}, fixture("valid/receipt-running.json"), fixture("valid/receipt-failed.json")):
            self.rejected(check.receipts, [self.completed, end], self.offer["protocol"], self.job, self.input, family="OCI-JOB")

    @requirements("OCI-ARTIFACT")
    def test_artifact_checks_actual_bytes_and_completed_receipt(self):
        self.assertEqual(self.verify_artifact(), self.completed["output"])

    @requirements("OCI-ARTIFACT")
    def test_artifact_tampering_truncation_and_extension_fail(self):
        for altered in (self.pdf.replace(b"Synthetic", b"Synthetix"), self.pdf[:-1], self.pdf + b" "):
            self.rejected(self.verify_artifact, data=altered, family="OCI-ARTIFACT")

    @requirements("OCI-ARTIFACT")
    def test_artifact_requires_status_200_without_redirect(self):
        for altered in ({**self.metadata, "status": 206}, {**self.metadata, "redirected": True}):
            self.rejected(self.verify_artifact, metadata=altered, family="OCI-ARTIFACT")

    @requirements("OCI-ARTIFACT")
    def test_artifact_rejects_missing_or_repeated_header(self):
        for headers in (self.metadata["headers"][:-1], self.metadata["headers"] + [self.metadata["headers"][0]]):
            self.rejected(self.verify_artifact, metadata={**self.metadata, "headers": headers}, family="OCI-ARTIFACT")

    @requirements("OCI-ARTIFACT", "OCI-JSON")
    def test_artifact_binding_and_header_values_cannot_smuggle_invalid_scalars(self):
        metadata = self.header("x-omi-compute-job", "bad-job")
        next(item for item in metadata["headers"] if item["name"] == "x-omi-compute-input")["value"] = "bad-input"
        self.rejected(check.artifact, metadata, self.pdf, "bad-job", "bad-input", family="OCI-ARTIFACT")
        self.rejected(check.structure, "artifact-metadata", self.header("content-type", "application/pdf\n"), family="OCI-ARTIFACT")

    @requirements("OCI-ARTIFACT")
    def test_artifact_binds_job_input_profile_media_type_renderer_and_output(self):
        changes = {"x-omi-compute-job": "ff" * 16, "x-omi-compute-input": "ff" * 32,
                   "x-omi-compute-profile": "render-pdf/2", "content-type": "application/pdf; charset=binary",
                   "x-omi-pdf-renderer": "different-engine", "x-omi-pdf-renderer-version": "11.0.5", "x-omi-compute-output": "ff" * 32}
        for key, value in changes.items():
            with self.subTest(header=key):
                self.rejected(self.verify_artifact, metadata=self.header(key, value), family="OCI-ARTIFACT")

    @requirements("OCI-ARTIFACT")
    def test_artifact_length_is_canonical_exact_and_bounded(self):
        for value in ("0" + str(len(self.pdf)), "+" + str(len(self.pdf)), str(len(self.pdf)) + ".0", str(len(self.pdf) + 1)):
            self.rejected(self.verify_artifact, metadata=self.header("content-length", value), family="OCI-ARTIFACT")
        self.rejected(self.verify_artifact, max_bytes=len(self.pdf) - 1, family="OCI-ARTIFACT")

    @requirements("OCI-ARTIFACT")
    def test_pdf_framing_has_exact_eof_window_and_whitespace(self):
        for trailer in (b"\t\n\f\r ", b" " * 1019):
            data = b"%PDF-1.7\n%%EOF" + trailer
            meta = self.header("content-length", str(len(data)))
            next(item for item in meta["headers"] if item["name"] == "x-omi-compute-output")["value"] = check.sha256(data)
            completed = {**self.completed, "output": check.sha256(data)}
            self.verify_artifact(meta, data, completed)
        for data in (b"prefix%PDF-1.7\n%%EOF\n", b"%PDF-1.7\n%%EOF\x00", b"%PDF-1.7\n%%EOF" + b" " * 1020):
            meta = self.header("content-length", str(len(data)))
            next(item for item in meta["headers"] if item["name"] == "x-omi-compute-output")["value"] = check.sha256(data)
            self.rejected(self.verify_artifact, meta, data, {**self.completed, "output": check.sha256(data)}, family="OCI-ARTIFACT")

    @requirements("OCI-ARTIFACT", "OCI-JOB")
    def test_completed_receipt_is_not_itself_artifact_verification(self):
        self.rejected(self.verify_artifact, completed={**self.completed, "output": "ff" * 32}, family="OCI-ARTIFACT")
        trace = copy.deepcopy(self.trace)
        trace["events"] = [event for event in trace["events"] if event["kind"] != "verified"]
        self.rejected(check.client_trace, trace)

    @requirements("OCI-ISOLATION")
    def test_provider_origin_is_canonical_independent_https_dns(self):
        caller = self.vector["callerOrigin"]
        check.canonical_provider_origin("https://pdf.example.org", caller)
        check.canonical_provider_origin("https://pdf.example.org:8443", caller)
        invalid = ["http://pdf.example.org", "https://127.0.0.1", "https://2130706433", "https://pdf.local", "https://pdf.example.org/path",
                   "https://pdf.example.org?job=x", "https://user:password@pdf.example.org", "https://pdf.example.org#result",
                   "https://PDF.EXAMPLE.ORG", "https://pdf.example.org/", "https://pdf.example.org:443", "https://xn--pda.example.org", caller]
        for origin in invalid:
            with self.subTest(origin=origin):
                self.rejected(check.canonical_provider_origin, origin, caller, family="OCI-ISOLATION")
        self.rejected(check.canonical_provider_origin, "https://api.example.org", caller, api_origin="https://api.example.org", family="OCI-ISOLATION")

    @requirements("OCI-ISOLATION")
    def test_caller_origin_is_nonopaque_canonical_and_profile_scoped(self):
        for caller in ("null", "", "https://studio.example.org/path", "https://studio.example.org/", "http://studio.example.org", "https://studio.example.org:443"):
            with self.subTest(caller=caller):
                self.rejected(check.canonical_provider_origin, "https://pdf.example.org", caller, family="OCI-ISOLATION")
        check.canonical_caller_origin("http://localhost:3000")
        check.canonical_caller_origin("http://127.0.0.1:3000")
        self.rejected(check.canonical_caller_origin, "tauri://localhost", family="OCI-ISOLATION")
        check.canonical_caller_origin("tauri://localhost", allow_native=True)

    @requirements("OCI-ISOLATION", "OCI-ARTIFACT")
    def test_artifact_projection_cannot_contain_credentials(self):
        metadata = {**self.metadata, "headers": self.metadata["headers"] + [{"name": "authorization", "value": "synthetic-only"}]}
        self.rejected(check.structure, "artifact-metadata", metadata, family="OCI-ARTIFACT")

    @requirements("OCI-JOB", "OCI-ARTIFACT", "OCI-CLEANUP")
    def test_full_trace_retains_timely_result_when_attempt_expires_during_cleanup(self):
        result = check.client_trace(self.trace)
        self.assertTrue(result["verified"] and result["delivered"] and result["cleanupConfirmed"])

    @requirements("OCI-JOB", "OCI-CLEANUP")
    def test_ambiguous_submission_recovers_original_job_once_without_reupload(self):
        result = check.client_trace(fixture("valid/client-trace-ambiguous.json"))
        self.assertEqual((result["submissions"], result["recoveries"]), (1, 1))

    @requirements("OCI-JOB")
    def test_second_source_upload_in_same_attempt_is_rejected(self):
        trace = fixture("valid/client-trace-ambiguous.json")
        trace["events"].insert(1, {**trace["events"][0], "atMs": 1})
        self.rejected(check.client_trace, trace, family="OCI-JOB")

    @requirements("OCI-JOB")
    def test_multiple_ambiguous_recovery_queries_are_rejected(self):
        trace = fixture("valid/client-trace-ambiguous.json")
        trace["events"].insert(2, {**trace["events"][1], "atMs": 2})
        self.rejected(check.client_trace, trace, family="OCI-JOB")

    @requirements("OCI-JOB", "OCI-ISOLATION")
    def test_poll_and_artifact_urls_are_fixed_by_the_client(self):
        for index in (0, 2, 6):
            trace = copy.deepcopy(self.trace)
            trace["events"][index]["path"] += "?redirect=another"
            with self.subTest(index=index):
                self.rejected(check.client_trace, trace, family="OCI-ISOLATION")

    @requirements("OCI-ISOLATION")
    def test_no_provider_switch_or_processing_api_relay(self):
        for extra in ({"kind": "switch-provider", "atMs": 0, "origin": "https://other.example.org"},
                      {"kind": "processing-api", "atMs": 0, "inputBytes": 0, "outputBytes": 0, "providerCredentialSent": False}):
            trace = copy.deepcopy(self.trace)
            trace["events"].insert(1, extra)
            self.rejected(check.client_trace, trace, family="OCI-ISOLATION")

    @requirements("OCI-JOB")
    def test_poll_limit_is_160_and_no_polling_after_completion(self):
        trace = copy.deepcopy(self.trace)
        request = trace["events"][2]
        receipt = trace["events"][1]
        events = trace["events"][:2]
        for index in range(161):
            events += [{**request, "atMs": index * 2 + 2}, {**receipt, "httpStatus": 200, "atMs": index * 2 + 3}]
        trace["events"] = events
        self.rejected(check.client_trace, trace, family="OCI-JOB")
        trace = copy.deepcopy(self.trace)
        trace["events"].insert(6, {**trace["events"][2], "atMs": 6})
        self.rejected(check.client_trace, trace, family="OCI-JOB")

    @requirements("OCI-ARTIFACT")
    def test_trace_rehashes_embedded_bytes_instead_of_trusting_a_verified_boolean(self):
        trace = copy.deepcopy(self.trace)
        trace["events"][7]["artifactBase64"] = base64.b64encode(self.pdf.replace(b"Synthetic", b"Synthetix")).decode()
        self.rejected(check.client_trace, trace, family="OCI-ARTIFACT")

    @requirements("OCI-ARTIFACT", "OCI-JOB")
    def test_artifact_verified_at_or_after_deadline_is_withheld(self):
        trace = copy.deepcopy(self.trace)
        trace["events"][7]["atMs"] = 60000
        self.rejected(check.client_trace, trace, family="OCI-ARTIFACT")

    @requirements("OCI-ARTIFACT", "OCI-APPROVAL", "OCI-CLEANUP")
    def test_caller_cancellation_or_context_change_still_withholds_timely_result(self):
        for extra in ({"kind": "cancel", "atMs": 61000}, {"kind": "invalidate", "atMs": 61000, "reason": "snapshot"}):
            trace = copy.deepcopy(self.trace)
            trace["events"].insert(-1, extra)
            self.rejected(check.client_trace, trace, family="OCI-ARTIFACT")

    @requirements("OCI-CLEANUP")
    def test_cleanup_uses_independent_budget_and_records_acknowledgement(self):
        trace = copy.deepcopy(self.trace)
        cleanup = next(event for event in trace["events"] if event["kind"] == "cleanup")
        cleanup["httpStatus"] = None
        result = check.client_trace(trace)
        self.assertTrue(result["delivered"])
        self.assertFalse(result["cleanupConfirmed"])
        cleanup["independent"] = False
        self.rejected(check.client_trace, trace, family="OCI-CLEANUP")

    @requirements("OCI-CLEANUP")
    def test_cleanup_cannot_exceed_five_seconds_or_be_omitted(self):
        trace = copy.deepcopy(self.trace)
        cleanup = next(event for event in trace["events"] if event["kind"] == "cleanup")
        cleanup["endAtMs"] = cleanup["atMs"] + 5001
        self.rejected(check.client_trace, trace, family="OCI-CLEANUP")

    @requirements("OCI-CLEANUP", "OCI-JOB")
    def test_processing_cannot_resume_after_cleanup_or_delete_another_job(self):
        trace = copy.deepcopy(self.trace)
        cleanup = next(event for event in trace["events"] if event["kind"] == "cleanup")
        trace["events"].remove(cleanup)
        cleanup.update(atMs=0, endAtMs=0)
        trace["events"].insert(1, cleanup)
        self.rejected(check.client_trace, trace, family="OCI-CLEANUP")
        trace = copy.deepcopy(self.trace)
        next(event for event in trace["events"] if event["kind"] == "cleanup")["job"] = "ff" * 16
        self.rejected(check.client_trace, trace, family="OCI-CLEANUP")
        trace["events"] = [event for event in trace["events"] if event["kind"] not in {"cleanup", "deliver"}]
        self.rejected(check.client_trace, trace, family="OCI-CLEANUP")

    @requirements("OCI-CLEANUP", "OCI-JOB")
    def test_cancelled_submission_still_has_cleanup_without_artifact(self):
        trace = copy.deepcopy(self.trace)
        cleanup = next(event for event in trace["events"] if event["kind"] == "cleanup")
        trace["events"] = trace["events"][:2] + [
            {"kind": "cancel", "atMs": 2},
            {**cleanup, "atMs": 3, "endAtMs": 4},
        ]
        result = check.client_trace(trace)
        self.assertFalse(result["verified"] or result["delivered"])
        self.assertTrue(result["cleanupConfirmed"])

    @requirements("OCI-JOB", "OCI-CLEANUP")
    def test_denied_submission_needs_no_cleanup_when_never_admitted(self):
        trace = copy.deepcopy(self.trace)
        trace["events"] = [{**trace["events"][0], "outcome": "rejected"}]
        result = check.client_trace(trace)
        self.assertFalse(result["verified"] or result["delivered"])

    @requirements("OCI-JOB", "OCI-CLEANUP")
    def test_provider_observation_accepts_bounded_idempotency_and_tombstone(self):
        result = check.provider_observation(self.provider)
        self.assertEqual(result["observedRenderCount"], 1)
        self.assertTrue(result["logicallyRemoved"])

    @requirements("OCI-JOB")
    def test_duplicate_put_cannot_execute_twice(self):
        evidence = copy.deepcopy(self.provider)
        evidence["observations"][1]["renderCount"] = 2
        self.rejected(check.provider_observation, evidence, family="OCI-JOB")

    @requirements("OCI-JOB")
    def test_provider_cannot_return_successful_artifact_without_an_execution(self):
        evidence = copy.deepcopy(self.provider)
        for observation in evidence["observations"]:
            observation["renderCount"] = 0
        self.rejected(check.provider_observation, evidence, family="OCI-JOB")

    @requirements("OCI-AUTH", "OCI-JOB")
    def test_another_principal_or_digest_cannot_reuse_a_job(self):
        for field, value in (("principal", "synthetic-other-owner"), ("input", "ff" * 32)):
            evidence = copy.deepcopy(self.provider)
            evidence["observations"][1][field] = value
            self.rejected(check.provider_observation, evidence, family="OCI-AUTH")

    @requirements("OCI-CLEANUP")
    def test_delete_before_put_blocks_late_admission(self):
        evidence = copy.deepcopy(self.provider)
        first = evidence["observations"][0]
        evidence["observations"] = [
            {**first, "action": "DELETE", "status": 204, "renderCount": 0},
            {**first, "atSeconds": first["atSeconds"] + 1, "status": 410, "renderCount": 0},
        ]
        self.assertTrue(check.provider_observation(evidence)["logicallyRemoved"])
        evidence["observations"][1]["status"] = 202
        self.rejected(check.provider_observation, evidence, family="OCI-CLEANUP")

    @requirements("OCI-CLEANUP")
    def test_deleted_artifact_cannot_remain_readable(self):
        evidence = copy.deepcopy(self.provider)
        evidence["observations"][5]["status"] = 200
        self.rejected(check.provider_observation, evidence, family="OCI-CLEANUP")

    @requirements("OCI-AUTH", "OCI-JOB")
    def test_private_duplicate_put_after_30_seconds_is_denied(self):
        evidence = copy.deepcopy(self.provider)
        evidence["observations"] = evidence["observations"][:2]
        evidence["observations"][1].update(atSeconds=self.now + 30, status=401)
        check.provider_observation(evidence)
        evidence["observations"][1]["status"] = 200
        self.rejected(check.provider_observation, evidence, family="OCI-AUTH")

    @requirements("OCI-JOB")
    def test_probe_does_not_gain_private_timestamp_semantics(self):
        evidence = copy.deepcopy(self.provider)
        evidence.update(protocol="omi-pdf-probe/1", retentionSeconds=300)
        evidence["observations"] = evidence["observations"][:2]
        evidence["observations"][1]["atSeconds"] = self.now + 31
        check.provider_observation(evidence)

    @requirements("OCI-JOB", "OCI-CLEANUP")
    def test_bounded_provider_observation_cannot_assert_global_replay_protection(self):
        evidence = copy.deepcopy(self.provider)
        evidence["observations"] = evidence["observations"][:1]
        evidence["observations"][0]["atSeconds"] = self.now + evidence["retentionSeconds"]
        self.rejected(check.provider_observation, evidence, family="OCI-JOB")
        evidence["protocol"] = "render-pdf/1"
        self.rejected(check.structure, "provider-observation", evidence, family="OCI-JOB")


if __name__ == "__main__":
    unittest.main()
