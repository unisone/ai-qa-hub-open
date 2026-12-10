"""Regression tests for the supported evidence formats and CLI contract."""

import hashlib
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from ai_qa_hub.assessment import apply_policy, assess
from ai_qa_hub.evidence import MAX_EVIDENCE_BYTES

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
SUBJECT = "demo-v1"


class WorkflowTests(unittest.TestCase):
    def run_cli(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "ai_qa_hub", "assess", "--subject", SUBJECT, *arguments],
            check=False, capture_output=True, text=True, cwd=ROOT, timeout=10,
        )

    def test_demo_summary(self):
        result = self.run_cli("--junit", "examples/tests.xml", "--agent-eval", "examples/agent-eval.json")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout, (
            "demo-v1  /  hybrid\n"
            "conventional  passed (3 passed, 0 failed, 0 skipped)\n"
            "ai-agent      failed (2 passed, 1 failed, 0 skipped)\n"
            "recommendation: hold\n"
        ))

    def test_proceed_json_has_counts_reasons_and_input_hashes(self):
        inputs = [EXAMPLES / "tests.xml", EXAMPLES / "agent-eval-passing.json"]
        result = self.run_cli("--junit", str(inputs[0]), "--agent-eval", str(inputs[1]), "--json")
        self.assertEqual(result.returncode, 0)
        record = json.loads(result.stdout)
        self.assertEqual(record["schema"], "ai-qa-hub.readiness.v1")
        self.assertEqual(record["subject"], SUBJECT)
        self.assertEqual(record["recommendation"], "proceed")
        self.assertEqual(record["reason"], "required_tracks_passed")
        for track_name, path in zip(record["tracks"], inputs, strict=True):
            self.assertEqual(record["tracks"][track_name], {
                "state": "passed",
                "counts": {"passed": 3, "failed": 0, "skipped": 0},
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            })
        self.assertEqual(
            self.run_cli("--junit", str(inputs[0]), "--agent-eval", str(inputs[1]), "--json").stdout,
            result.stdout,
        )

    def test_missing_required_input_preserves_known_failure(self):
        result = self.run_cli("--agent-eval", "examples/agent-eval.json", "--json")
        self.assertEqual(result.returncode, 3)
        record = json.loads(result.stdout)
        self.assertEqual(record["recommendation"], "insufficient_evidence")
        self.assertEqual(record["tracks"]["conventional"], {
            "state": "missing", "issue": "path_not_supplied",
        })
        self.assertEqual(record["tracks"]["ai-agent"]["state"], "failed")

    def test_single_track_profiles(self):
        for profile, flag, path, excluded in (
            ("conventional-only", "--junit", "examples/tests.xml", "ai-agent"),
            ("agent-only", "--agent-eval", "examples/agent-eval-passing.json", "conventional"),
        ):
            with self.subTest(profile=profile):
                result = self.run_cli("--profile", profile, flag, path, "--json")
                self.assertEqual(result.returncode, 0)
                self.assertEqual(json.loads(result.stdout)["tracks"][excluded], {"state": "not_applicable"})

    def test_usage_error_is_distinct(self):
        result = self.run_cli("--profile", "agent-only", "--junit", "examples/tests.xml")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("--junit is outside the agent-only profile", result.stderr)

    def test_all_required_track_combinations(self):
        expected = {
            "passed": ("proceed", "hold", "insufficient_evidence", "insufficient_evidence", "insufficient_evidence"),
            "failed": ("hold", "hold", "insufficient_evidence", "insufficient_evidence", "insufficient_evidence"),
            "missing": ("insufficient_evidence",) * 5,
            "invalid": ("insufficient_evidence",) * 5,
            "incomplete": ("insufficient_evidence",) * 5,
        }
        for left, right in itertools.product(expected, repeat=2):
            with self.subTest(left=left, right=right):
                self.assertEqual(apply_policy((left, right))[0], expected[left][tuple(expected).index(right)])
        for (state, expectation) in zip(expected, expected["passed"], strict=True):
            self.assertEqual(apply_policy((state,))[0], expectation)
        self.assertEqual(apply_policy(())[0], "insufficient_evidence")
        self.assertEqual(apply_policy(("unrecognized",))[0], "insufficient_evidence")


class EvidenceTests(unittest.TestCase):
    def use_evidence(self, raw: bytes, track: str):
        with TemporaryDirectory() as saved:
            path = Path(saved) / "input"
            path.write_bytes(raw)
            if track == "conventional":
                return assess(SUBJECT, "conventional-only", path, None).tracks[track]
            return assess(SUBJECT, "agent-only", None, path).tracks[track]

    def test_junit_counts_nested_suites_and_never_emits_logs(self):
        result = self.use_evidence(b"""<testsuites tests="4" failures="1" errors="1" skipped="1">
          <testsuite>
            <testcase name="a"/>
            <testsuite>
              <testcase name="b"><failure>example message</failure></testcase>
              <testcase name="c"><error/></testcase>
              <testcase name="d"><skipped/></testcase>
              <system-out>example log text</system-out>
            </testsuite>
          </testsuite>
        </testsuites>""", "conventional")
        self.assertEqual(result.state, "failed")
        self.assertEqual(result.to_record()["counts"], {"passed": 1, "failed": 2, "skipped": 1})
        self.assertNotIn("example", str(result.to_record()))

    def test_junit_empty_or_skipped_is_incomplete(self):
        for raw in (
            b"<testsuite/>",
            b'<testsuite><testcase name="a"><skipped/></testcase></testsuite>',
        ):
            with self.subTest(input=raw):
                self.assertEqual(self.use_evidence(raw, "conventional").state, "incomplete")

    def test_junit_rejects_bad_or_inconsistent_reports(self):
        inputs = (
            (b"<!DOCTYPE testsuite><testsuite/>", "unsupported_junit_dtd"),
            (b"<testsuite>", "invalid_junit_xml"),
            (b"<other/>", "invalid_junit_root"),
            (b"<testsuite><testcase/></testsuite>", "missing_junit_case_name"),
            (b'<testsuite failures="1"><testcase name="a"/></testsuite>', "junit_total_mismatch"),
            (b'<testsuite tests="9999999999999999999"/>', "junit_total_mismatch"),
            (b'<testsuite><testcase name="a"><unexpected/></testcase></testsuite>', "unsupported_junit_outcome"),
            (b'<testsuite><testcase name="a" status="notrun"/></testsuite>', "unsupported_junit_outcome"),
            (b'<testsuite><testcase name="a"><failure/><skipped/></testcase></testsuite>', "unsupported_junit_outcome"),
        )
        for raw, issue in inputs:
            with self.subTest(issue=issue):
                result = self.use_evidence(raw, "conventional")
                self.assertEqual(result.state, "invalid")
                self.assertEqual(result.issue, issue)
                self.assertEqual(result.sha256, hashlib.sha256(raw).hexdigest())

    def agent(self, cases: list, subject: str = SUBJECT):
        return self.use_evidence(json.dumps({
            "schema": "ai-qa-hub.agent-eval.v1", "subject": subject, "cases": cases
        }).encode(), "ai-agent")

    def test_agent_empty_or_skipped_is_incomplete(self):
        self.assertEqual(self.agent([]).state, "incomplete")
        self.assertEqual(self.agent([{"id": "case-a", "status": "skipped"}]).state, "incomplete")

    def test_agent_rejects_wrong_subject_duplicate_case_and_unknown_status(self):
        report = [{"id": "case-a", "status": "passed"}]
        self.assertEqual(self.agent(report, "other").issue, "agent_subject_mismatch")
        self.assertEqual(self.agent(report * 2).issue, "duplicate_agent_case_id")
        self.assertEqual(self.agent([{"id": "case-a", "status": []}]).issue, "invalid_agent_status")
        self.assertEqual(self.agent([{"id": "case-a", "status": "passed", "trace": []}]).issue, "invalid_agent_case")

    def test_agent_rejects_duplicate_json_keys_and_bad_encoding(self):
        self.assertEqual(self.use_evidence(b'{"schema":"a","schema":"b"}', "ai-agent").issue, "duplicate_json_key")
        self.assertEqual(self.use_evidence(b"\xff", "ai-agent").issue, "invalid_agent_json")

    def test_regular_file_and_size_bounds(self):
        self.assertEqual(self.use_evidence(b" " * (MAX_EVIDENCE_BYTES + 1), "ai-agent").issue, "file_too_large")
        with TemporaryDirectory() as saved:
            directory = Path(saved)
            self.assertEqual(assess(SUBJECT, "agent-only", None, directory / "absent").tracks["ai-agent"].issue,
                             "unreadable_file")
            if hasattr(os, "mkfifo"):
                pipe = directory / "pipe"
                os.mkfifo(pipe)
                self.assertEqual(assess(SUBJECT, "agent-only", None, pipe).tracks["ai-agent"].issue,
                                 "not_a_regular_file")
