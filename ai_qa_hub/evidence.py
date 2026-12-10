"""Bounded readers for tests and agent evaluations that have already run."""

from collections import Counter
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import xml.etree.ElementTree as ET

MAX_EVIDENCE_BYTES = 2 * 1024 * 1024
AGENT_SCHEMA = "ai-qa-hub.agent-eval.v1"
OUTCOMES = ("passed", "failed", "skipped")
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}")
DTD = re.compile(r"<!\s*(?:DOCTYPE|ENTITY)\b", re.IGNORECASE)
JUNIT_METADATA = {"properties", "system-out", "system-err"}
JUNIT_MARKERS = {"failure": "failures", "error": "errors", "skipped": "skipped"}


@dataclass(frozen=True)
class Counts:
    passed: int
    failed: int
    skipped: int

    @property
    def state(self) -> str:
        if self.failed:
            return "failed"
        if self.skipped or self.passed == 0:
            return "incomplete"
        return "passed"

    def to_record(self) -> dict[str, int]:
        return {"passed": self.passed, "failed": self.failed, "skipped": self.skipped}


@dataclass(frozen=True)
class Track:
    state: str
    counts: Counts | None = None
    sha256: str | None = None
    issue: str | None = None

    def to_record(self) -> dict[str, object]:
        record: dict[str, object] = {"state": self.state}
        if self.counts is not None:
            record["counts"] = self.counts.to_record()
        if self.sha256 is not None:
            record["sha256"] = self.sha256
        if self.issue is not None:
            record["issue"] = self.issue
        return record


class EvidenceError(ValueError):
    """An input error with a stable, shareable code."""


def _read_file(path: Path) -> bytes:
    # On POSIX, open nonblocking so a named pipe can be rejected without waiting.
    with open(
        path, "rb", opener=lambda name, flags: os.open(name, flags | getattr(os, "O_NONBLOCK", 0))
    ) as handle:
        if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
            raise EvidenceError("not_a_regular_file")
        raw = handle.read(MAX_EVIDENCE_BYTES + 1)
    if len(raw) > MAX_EVIDENCE_BYTES:
        raise EvidenceError("file_too_large")
    return raw


def _junit_case(case: ET.Element) -> Counter[str]:
    if not case.get("name", "").strip():
        raise EvidenceError("missing_junit_case_name")
    if case.get("status") not in (None, "run") or case.get("result") not in (None, "completed"):
        raise EvidenceError("unsupported_junit_outcome")
    markers = [child.tag for child in case if child.tag not in JUNIT_METADATA]
    if len(markers) > 1 or any(tag not in JUNIT_MARKERS for tag in markers):
        raise EvidenceError("unsupported_junit_outcome")
    counts = Counter(tests=1)
    if markers:
        counts[JUNIT_MARKERS[markers[0]]] += 1
    return counts


def _junit_totals(node: ET.Element, depth: int = 0) -> Counter[str]:
    if depth > 32:
        raise EvidenceError("junit_nesting_limit")
    counts: Counter[str] = Counter()
    for child in node:
        if child.tag == "testsuite":
            counts.update(_junit_totals(child, depth + 1))
        elif node.tag == "testsuite" and child.tag == "testcase":
            counts.update(_junit_case(child))
        elif child.tag not in JUNIT_METADATA:
            raise EvidenceError("unsupported_junit_element")
    for name in ("tests", "failures", "errors", "skipped", "disabled"):
        supplied = node.get(name)
        if supplied is not None and (
            re.fullmatch(r"[0-9]{1,9}", supplied) is None or int(supplied) != counts[name]
        ):
            raise EvidenceError("junit_total_mismatch")
    return counts


def _parse_junit(raw: bytes) -> Counts:
    try:
        decoded = raw.decode("utf-8-sig")
        if DTD.search(decoded):
            raise EvidenceError("unsupported_junit_dtd")
        root = ET.fromstring(decoded)
    except (UnicodeError, ET.ParseError):
        raise EvidenceError("invalid_junit_xml") from None
    if root.tag not in {"testsuite", "testsuites"}:
        raise EvidenceError("invalid_junit_root")
    totals = _junit_totals(root)
    failed = totals["errors"] + totals["failures"]
    return Counts(totals["tests"] - failed - totals["skipped"], failed, totals["skipped"])


def _unique_json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise EvidenceError("duplicate_json_key")
        result[key] = value
    return result


def _parse_agent(raw: bytes, subject: str) -> Counts:
    try:
        report = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique_json_object)
    except EvidenceError:
        raise
    except (ValueError, RecursionError):
        raise EvidenceError("invalid_agent_json") from None
    if not isinstance(report, dict) or set(report) != {"schema", "subject", "cases"}:
        raise EvidenceError("invalid_agent_shape")
    if report["schema"] != AGENT_SCHEMA or not isinstance(report["cases"], list):
        raise EvidenceError("invalid_agent_shape")
    if report["subject"] != subject:
        raise EvidenceError("agent_subject_mismatch")

    seen: set[str] = set()
    totals: Counter[str] = Counter()
    for case in report["cases"]:
        if not isinstance(case, dict) or set(case) != {"id", "status"}:
            raise EvidenceError("invalid_agent_case")
        case_id, status = case["id"], case["status"]
        if not isinstance(case_id, str) or IDENTIFIER.fullmatch(case_id) is None:
            raise EvidenceError("invalid_agent_case_id")
        if case_id in seen:
            raise EvidenceError("duplicate_agent_case_id")
        if status not in OUTCOMES:
            raise EvidenceError("invalid_agent_status")
        seen.add(case_id)
        totals[status] += 1
    return Counts(totals["passed"], totals["failed"], totals["skipped"])


def read_track(name: str, path: Path | None, subject: str) -> Track:
    if path is None:
        return Track("missing", issue="path_not_supplied")
    try:
        raw = _read_file(path)
    except EvidenceError as exc:
        return Track("invalid", issue=str(exc))
    except OSError:
        return Track("invalid", issue="unreadable_file")

    digest = hashlib.sha256(raw).hexdigest()
    try:
        counts = _parse_junit(raw) if name == "conventional" else _parse_agent(raw, subject)
    except EvidenceError as exc:
        return Track("invalid", sha256=digest, issue=str(exc))
    return Track(counts.state, counts=counts, sha256=digest)
