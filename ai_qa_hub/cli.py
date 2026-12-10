"""Command-line interface for the local QA evidence reader."""

import argparse
import json
from pathlib import Path

from .assessment import Assessment, EXIT_CODES, PROFILES, assess
from .evidence import IDENTIFIER


def _summary(result: Assessment) -> str:
    lines = [f"{result.subject}  /  {result.profile}"]
    for name, track in result.tracks.items():
        line = f"{name:<13} {track.state}"
        if track.counts is not None:
            counts = track.counts
            line += f" ({counts.passed} passed, {counts.failed} failed, {counts.skipped} skipped)"
        if track.issue is not None:
            line += f" ({track.issue})"
        lines.append(line)
    lines.append(f"recommendation: {result.recommendation}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="qa-hub", description="Review local QA evidence.")
    commands = parser.add_subparsers(dest="command", required=True)
    assessment = commands.add_parser("assess", help="Produce an advisory readiness record.")
    assessment.add_argument("--subject", required=True, help="A short build or release identifier.")
    assessment.add_argument("--profile", choices=PROFILES, default="hybrid")
    assessment.add_argument("--junit", type=Path, help="Path to a JUnit XML report.")
    assessment.add_argument("--agent-eval", type=Path, help="Path to an agent-evaluation JSON report.")
    assessment.add_argument("--json", action="store_true", help="Write the full evidence record.")
    args = parser.parse_args(argv)
    if IDENTIFIER.fullmatch(args.subject) is None:
        assessment.error("--subject must be a 1–80 character identifier using letters, digits, ., _ or -")
    if args.profile == "agent-only" and args.junit is not None:
        assessment.error("--junit is outside the agent-only profile")
    if args.profile == "conventional-only" and args.agent_eval is not None:
        assessment.error("--agent-eval is outside the conventional-only profile")

    result = assess(args.subject, args.profile, args.junit, args.agent_eval)
    print(json.dumps(result.to_record(), indent=2) if args.json else _summary(result))
    return EXIT_CODES[result.recommendation]
