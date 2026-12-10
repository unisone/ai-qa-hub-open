# Evidence formats

`qa-hub assess` reads UTF-8 files of up to 2 MiB each. It emits a terminal
summary by default and a deterministic `ai-qa-hub.readiness.v1` JSON record
with `--json`. The record carries counts, states, digests, and fixed diagnostic
codes. Test names, case IDs, failure text, file paths, and captured logs stay
in the source evidence.

## Conventional tests

Supply `--junit path/to/results.xml`. The supported JUnit subset uses a
`testsuite` or `testsuites` root, named `testcase` elements inside suites, and
at most one `failure`, `error`, or `skipped` child per case. Cases with no outcome
child count as passing. Alternate `status` or `result` attributes are accepted only
as `run` or `completed`, respectively. Aggregate `tests`, `failures`, `errors`, and `skipped`
attributes are checked when present. A `disabled` aggregate is supported only
when zero. Nested suites are supported up to 32 levels. DTDs and entity
declarations are rejected.

The CLI associates a JUnit file with the caller's `--subject`. Choose reports
from that build before running the assessment.

## Agent evaluations

Supply `--agent-eval path/to/cases.json`. Convert completed evaluation outcomes
into the following envelope.

```json
{
  "schema": "ai-qa-hub.agent-eval.v1",
  "subject": "demo-v1",
  "cases": [
    {"id": "cite-help-article", "status": "passed"},
    {"id": "escalate-billing-question", "status": "failed"}
  ]
}
```

The subject must equal `--subject`. Use the same case ID for the same check
across builds. IDs within a file must be unique. Subject and case IDs use 1–80
ASCII letters, digits, dots, underscores, or hyphens, starting with a letter or
digit. Use `passed`, `failed`, or `skipped` for each status. Duplicate JSON
keys and fields outside the envelope are rejected.

## Assessment records

The JSON record includes the subject, the selected profile, the recommendation,
a policy reason, and both track states. `sha256` hashes the exact bytes read.
The digests support file comparison and integrity checks. Evidence collection
and producer authentication remain the caller's responsibility.

A valid track with at least one failure is `failed`. A track with zero cases
or a skip and no failure is `incomplete`. A required track with no input path
is `missing`. A supplied but unreadable, oversized, or malformed file is
`invalid` with an `issue` code such as `unreadable_file`,
`junit_total_mismatch`, or `agent_subject_mismatch`. An excluded track is
`not_applicable`. Invalid command-line arguments exit `2`.

## Recommendation and exit

| Recommendation | Condition | Exit |
| --- | --- | ---: |
| `proceed` | Every required track is passing | 0 |
| `hold` | Every required track is resolved and one or more failed | 1 |
| `insufficient_evidence` | A required track is missing, invalid, or incomplete | 3 |

The default `hybrid` profile requires both tracks. Select `conventional-only`
or `agent-only` if your release requires just one. An unresolved required
track takes precedence over a known failure, and both observations stay in
the record. Use the [CI example](../examples/ci/README.md) to see how producer
failures propagate through a pull request.
