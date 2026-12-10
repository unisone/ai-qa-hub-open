# Where the evidence goes

| Step | Owner | Output |
| --- | --- | --- |
| Run conventional checks | Your test runner | JUnit XML |
| Run agent checks | Your evaluator and its adapter | `ai-qa-hub.agent-eval.v1` JSON |
| Assess one build | `qa-hub assess` | Recommendation, exit, and optional JSON readiness record |
| Decide whether to ship | Release owner or CI policy | A release decision |

AI QA Hub evaluates the supplied bytes. A SHA-256 digest lets a reviewer
compare the record with a report they already have. The producer, build identity,
and retention of the original report are the caller's responsibility. Run the
producers for the same commit and use it as `--subject` in the normalized input
and at assessment time.

## Repository boundaries

- [Evidence readers](../ai_qa_hub/evidence.py) validate and count cases from
  external reports.
- [Assessment](../ai_qa_hub/assessment.py) combines required track states using
  the selected profile and assigns the exit code.
- [CLI](../ai_qa_hub/cli.py) exposes the command and formats the record.
- [CI example](../examples/ci/README.md) runs Playwright and Promptfoo outside the
  CLI. It checks that each producer completed and supplies just the evidence
  expected by the assessment.

In the example workflow, raw reports are temporary. GitHub retains the normalized
agent checks, assessment record, and sanitized summary for seven days. Decide
how your own workflow will store source reports before pointing it at real data.
Keep prompts, responses, and test logs within the access boundary of the
system that produced them.
