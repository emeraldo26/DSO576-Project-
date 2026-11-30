---
name: metric-consistency-review
description: Audit the AI Workforce Investment Planner's F2 distinction between occupation AI exposure and matched-task AI depth, using independent data checks and rendered interface evidence.
---

# Metric consistency review

## Purpose

Help a workforce program manager interpret AI exposure and Task AI depth when
prioritizing occupations for training review. Address feedback F2: occupation
exposure must not be described as the share of tasks using AI, and zero exposure
must not imply that every matched task has zero penetration.

## Outputs

- A run record identifying the date, tool/model if available, exact base commit,
  inputs and their hashes, commands, observations, and limitations.
- Independent recomputation of average task penetration from distinct matched
  occupation/task records, retaining genuine zeros. Identify occupations with
  zero exposure and positive task depth and examine representative cases.
- Findings comparing data, calculations, sort/table mappings, job details, and
  help text. For each finding give observed versus expected behavior and evidence.
- Substantive recommendations with reasons, followed by an explicit reviewer
  decision (accepted, changed, or rejected). Do not invent a recommendation or
  claim a human approved an AI decision merely to fill a reporting requirement.
- A verified improvement and targeted regression checks if supported by findings,
  plus a response-letter section with links or paths to instructions and evidence.

## Rules

- Read `docs/phase5/f2-feedback.md` before reviewing or changing the app. Limit
  changes to F2; preserve teammates' fixes and the agreed score and input data.
- Recompute task means without importing the cleaning or backend functions being
  checked. Compare with documented tolerances; distinguish absent, zero, and
  positive values. Never fill missing or zero occupation exposure from task depth.
- Do not infer the proprietary exposure formula, a data error, causation, job
  replacement, or training need from a discrepancy between these metrics.
- Distinguish per-task penetration, the mean across all matched tasks, and the
  displayed top-five tasks. Do not calculate the occupation mean from just five.
- Review the interface through Streamlit AppTest and, where available, a browser.
  Check the public live app separately. Record local and deployed observations
  separately; a local fix is not a verified deployment.
- Keep unavailable raw files and source release metadata explicit. Checks on
  committed clean tables do not prove original-source accuracy.
- Run the existing backend/UI checks and focused new regressions. When reporting
  a failure include the actual exception and resolution; report skipped checks.
- Leave publishing and merging outside this skill's authority. Do not claim
  instructor acceptance or personal human review that has not occurred.

## Tools

Use a terminal, Git for repository/version inspection, Python standard-library
CSV/statistics for independent arithmetic, unittest, Streamlit AppTest, and a
browser/Playwright for observed UI behavior. Use an isolated Python environment
with the repository requirements. Save evidence in `audits/emerald/phase5-f2/`.
Do not modify the live app or retrieve private course feedback without access.

## Sources

- `docs/phase5/f2-feedback.md`: user-supplied F2 feedback and Step 1 context.
- `app.py`, `analysis/backend.py`, `analysis/cleaning.py`, `BUILD_SPEC.md`.
- `analysis/tests/test_app.py`, `analysis/tests/test_backend.py`, and any F2 tests.
- `data/cleaned/occupation_clean_merged.csv` and
  `data/cleaned/occupation_task_matches.csv`.
- `data/README.md` and `data/cleaned/data_audit.json` for provenance and limits;
  use original files only when actually available and identify them separately.
- Live app URL in `README.md`, checked against the reviewed local version where
  possible. The complete live deployment commit may be unavailable.
