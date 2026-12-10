"""Run the synthetic producers and publish only reviewed evidence fields."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
TOOLS = HERE / "node_modules" / ".bin"
BROWSER_IDS = ("shipping-form", "billing-form")
EVAL_IDS = ("shipping-route", "billing-route")
MAX_REPORT_BYTES = 2 * 1024 * 1024


def require(condition):
    if not condition:
        raise ValueError("Unexpected report")


def report_text(path):
    with path.open("rb") as handle:
        data = handle.read(MAX_REPORT_BYTES + 1)
    require(len(data) <= MAX_REPORT_BYTES)
    return data.decode("utf-8")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result)
        result[key] = value
    return result


def playwright_cases(path, runner_exit):
    require(runner_exit in (0, 1))
    xml = report_text(path)
    require(not re.search(r"<!\s*(DOCTYPE|ENTITY)\b", xml, re.I))
    root = ET.fromstring(xml)
    require(root.tag == "testsuites")
    states = {}
    for case in root.findall(".//testcase"):
        case_id = case.get("name")
        require(case_id in BROWSER_IDS and case_id not in states)
        markers = [child.tag for child in case if child.tag not in {"system-out", "system-err"}]
        require(markers in ([], ["failure"], ["error"], ["skipped"]))
        states[case_id] = {"failure": "failed", "error": "failed", "skipped": "skipped"}.get(
            markers[0] if markers else None, "passed"
        )
    require(states.keys() == set(BROWSER_IDS))
    require(runner_exit == (1 if "failed" in states.values() else 0))
    return states


def promptfoo_cases(path, runner_exit):
    require(runner_exit in (0, 100))
    export = json.loads(report_text(path), object_pairs_hook=unique_object)["results"]
    require(export["version"] == 3)
    states = {}
    for row in export["results"]:
        case_id = row["testCase"]["description"]
        require(case_id in EVAL_IDS and case_id not in states)
        passed = row["success"]
        grade = row["gradingResult"]
        components = grade["componentResults"]
        require(
            type(passed) is bool
            and row["provider"]["id"] == "synthetic-support-router"
            and row["failureReason"] == (0 if passed else 1)
            and grade["pass"] is passed
            and len(components) == 1
            and components[0]["assertion"]["type"] == "equals"
            and components[0]["pass"] is passed
        )
        states[case_id] = "passed" if passed else "failed"
    require(states.keys() == set(EVAL_IDS))
    failures = sum(state == "failed" for state in states.values())
    stats = export["stats"]
    require(
        stats["errors"] == 0
        and stats["failures"] == failures
        and stats["successes"] == len(states) - failures
        and runner_exit == (100 if failures else 0)
    )
    return states


def usable_cases(reader, path, runner_exit):
    try:
        return reader(path, runner_exit)
    except (OSError, ValueError, TypeError, KeyError, ET.ParseError, RecursionError):
        return {}


def run_tool(command, cwd, env):
    try:
        return subprocess.run(
            command, cwd=cwd, env=env, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, timeout=150, check=False
        ).returncode
    except (OSError, subprocess.TimeoutExpired):
        return None


def write_json(path, document):
    path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def describe_run(name, runner_exit, states, *, requested=True):
    if not requested:
        return f"- {name} was omitted for the missing-input control."
    if runner_exit is None:
        return f"- {name} could not finish. Check local installation and runner health."
    if not states:
        return f"- {name} exited {runner_exit}. No complete, recognized report was accepted."
    failures = ", ".join(f"`{case}`" for case, state in sorted(states.items()) if state == "failed")
    message = f"- {name} reported {len(states)} checks (runner exit {runner_exit})."
    return message + (f" Failed check(s) {failures}." if failures else "")


def render_summary(record, exit_code, notes):
    lines = [
        "## AI QA Hub · PR evidence",
        "",
        f"**{record['recommendation']}** · exit `{exit_code}` · subject `{record['subject']}`",
        "",
        "| Track | State | Passed | Failed | Skipped |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for name, track in record["tracks"].items():
        counts = track.get("counts", {})
        state = track["state"]
        if issue := track.get("issue"):
            state += f" (`{issue}`)"
        cells = [str(counts.get(key, "—")) for key in ("passed", "failed", "skipped")]
        lines.append(f"| {name} | {state} | {' | '.join(cells)} |")
    return "\n".join([*lines, "", *notes, ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="A new evidence directory")
    parser.add_argument("--subject", default="support-routing")
    parser.add_argument("--omit-eval", action="store_true", help="Demonstrate missing evidence")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", args.subject):
        parser.error("Use a short ASCII identifier for --subject")
    try:
        args.output.mkdir(parents=True, exist_ok=False)
    except OSError:
        parser.error("--output must be a new writable directory")

    with TemporaryDirectory(prefix="qa-hub-evidence-") as temporary:
        scratch = Path(temporary)
        env = {"PATH": os.environ["PATH"], "HOME": temporary, "CI": "true"}
        junit = scratch / "junit.xml"
        browser_exit = run_tool(
            [TOOLS / "playwright", "test", "--output", scratch / "browser"],
            HERE, {**env, "PLAYWRIGHT_BROWSERS_PATH": "0", "QA_JUNIT_OUTPUT": str(junit)}
        )
        browser = usable_cases(playwright_cases, junit, browser_exit)

        evaluation = {}
        eval_exit = None
        if not args.omit_eval:
            raw_eval = scratch / "promptfoo.json"
            eval_exit = run_tool(
                [TOOLS / "promptfoo", "eval", "--config", HERE / "eval/promptfooconfig.yaml",
                 "--output", raw_eval, "--no-cache", "--no-share", "--no-write",
                 "--no-progress-bar", "--no-table"],
                scratch,
                {**env, "PROMPTFOO_CONFIG_DIR": str(scratch / "promptfoo-home"),
                 "PROMPTFOO_DISABLE_TELEMETRY": "1", "PROMPTFOO_DISABLE_UPDATE": "1",
                 "QA_DEMO_BILLING_REGRESSION": os.environ.get("QA_DEMO_BILLING_REGRESSION", "")}
            )
            evaluation = usable_cases(promptfoo_cases, raw_eval, eval_exit)

        command = [sys.executable, "-I", "-m", "ai_qa_hub", "assess", "--json", "--subject", args.subject]
        if browser:
            command += ["--junit", junit]
        if evaluation:
            normalized = args.output / "agent-eval.json"
            write_json(normalized, {
                "schema": "ai-qa-hub.agent-eval.v1",
                "subject": args.subject,
                "cases": [{"id": case, "status": evaluation[case]} for case in EVAL_IDS],
            })
            command += ["--agent-eval", normalized.resolve()]
        result = subprocess.run(command, cwd=scratch, env=env, capture_output=True, check=False)

    if result.returncode not in (0, 1, 3):
        print("AI QA Hub could not assess the reports. Check the installed CLI.", file=sys.stderr)
        return 2

    record = json.loads(result.stdout)
    write_json(args.output / "readiness.json", record)
    summary = render_summary(record, result.returncode, [
        describe_run("Playwright", browser_exit, browser),
        describe_run("Promptfoo", eval_exit, evaluation, requested=not args.omit_eval),
    ])
    (args.output / "summary.md").write_text(summary, encoding="utf-8")
    print(summary, end="")
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
