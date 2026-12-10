import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from run import EVAL_IDS, playwright_cases, promptfoo_cases, usable_cases


def evaluation():
    return {"results": {"version": 3, "stats": {"successes": 2, "failures": 0, "errors": 0}, "results": [
        {"testCase": {"description": case}, "success": True, "failureReason": 0,
         "provider": {"id": "synthetic-support-router"},
         "gradingResult": {"pass": True, "componentResults": [
             {"pass": True, "assertion": {"type": "equals"}}
         ]}}
        for case in EVAL_IDS
    ]}}


class ReportChecks(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.path = Path(scratch.name) / "report"

    def test_promptfoo_agrees_with_completed_runner(self):
        self.path.write_text(json.dumps(evaluation()), encoding="utf-8")
        self.assertEqual(usable_cases(promptfoo_cases, self.path, 0), dict.fromkeys(EVAL_IDS, "passed"))
        for runner_exit in (1, 100, None):
            with self.subTest(runner_exit=runner_exit):
                self.assertEqual(usable_cases(promptfoo_cases, self.path, runner_exit), {})

    def test_partial_or_malformed_promptfoo_exports_are_rejected(self):
        result = evaluation()
        result["results"]["results"].pop()
        for report in (json.dumps(result), '{"results":{},"results":{}}', '{'):
            with self.subTest(report=report):
                self.path.write_text(report, encoding="utf-8")
                self.assertEqual(usable_cases(promptfoo_cases, self.path, 0), {})

    def test_playwright_skips_survive_and_runner_errors_fail_closed(self):
        self.path.write_text(
            '<testsuites><testsuite><testcase name="shipping-form" />'
            '<testcase name="billing-form"><skipped /></testcase></testsuite></testsuites>',
            encoding="utf-8",
        )
        self.assertEqual(usable_cases(playwright_cases, self.path, 0), {
            "shipping-form": "passed", "billing-form": "skipped"
        })
        self.assertEqual(usable_cases(playwright_cases, self.path, 1), {})

    def test_playwright_test_errors_count_as_failed(self):
        for marker in ("failure", "error"):
            with self.subTest(marker=marker):
                self.path.write_text(
                    '<testsuites><testsuite><testcase name="shipping-form" />'
                    f'<testcase name="billing-form"><{marker} /></testcase></testsuite></testsuites>',
                    encoding="utf-8",
                )
                self.assertEqual(usable_cases(playwright_cases, self.path, 1), {
                    "shipping-form": "passed", "billing-form": "failed"
                })
                self.assertEqual(usable_cases(playwright_cases, self.path, 0), {})
