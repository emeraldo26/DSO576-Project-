# Step 2. Agent / Skill Workflow

**Owner:** Emerald Ouyang

**Due:** Tuesday, December 1 night

**Status:** Skill run, scoped improvement, and local verification complete. The F2 branch is published for team review; team integration and final public deployment verification remain pending.

This section records work completed with Codex on November 29, 2026. The advice decisions below were made by Codex during implementation and should be reviewed by Emerald before submission; they do not claim that Emerald has already personally approved every suggestion.

## Task & Instructions

**Selected feedback ID and task:** F2 — independently validate the distinction between Anthropic's occupation-level AI exposure and mean Task AI depth, especially the 52 occupations with zero exposure but positive task depth. Extend Xiru's Step 1 fix with clearer job-level interpretation and regression checks.

**Why this task benefits from a skill or agent:** A repeatable review can compare the metric definitions, independently calculated values, and actual interface behavior. This helps prevent zero exposure from being read as evidence that every task has zero AI penetration, or a top-five task chart from being mistaken for the denominator of the occupation's task-depth average.

**Skill / agent name and repo path:** `metric-consistency-review`, at `.agents/skills/metric-consistency-review/SKILL.md`. It was read and executed by Codex in this chat; no separate agent was spawned. The skill passed the skill-creator validator.

**Repository:** https://github.com/emeraldo26/DSO576-Project-

**Review branch:** `phase5-f2-metric-validation`

**Implementation and evidence commit:** [92af468](https://github.com/emeraldo26/DSO576-Project-/commit/92af4682bea7702f2a90fbc408304b5aae9e8a4d)

**Publication status:** GitHub authentication was restored and the branch was pushed on November 29, 2026. [Skill instructions](https://github.com/emeraldo26/DSO576-Project-/blob/phase5-f2-metric-validation/.agents/skills/metric-consistency-review/SKILL.md) and [audit evidence](https://github.com/emeraldo26/DSO576-Project-/tree/phase5-f2-metric-validation/audits/emerald/phase5-f2/) are available for team review.

### Full PORTS instructions actually used

The following is the complete PORTS body of the executed skill. Its YAML metadata identifies the skill name and description; the five instruction sections are reproduced verbatim below.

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


### Run details

- **Tool / model:** Codex in Emerald's chat; exact model identifier was not exposed. Python 3.12.8, Streamlit 1.67.0, pandas 2.3.3, NumPy 2.5.5, Plotly 6.9.0. Browser checks used the connected in-app browser after a sandboxed Chrome launch failed.
- **Date:** November 29, 2026, America/Los_Angeles.
- **Starting version:** Latest `main`, `ff985eb76840b5b241ca1702d17dbc1774fdfa8a`, pulled from GitHub; includes PR #7.
- **Inputs:** The supplied F2 action-list text, current source/tests, the committed occupation and matched-task CSVs, and the live app. The six original raw files were unavailable. Hashes and commands are recorded in `audits/emerald/phase5-f2/run.json`.
- **Independent output:** `audits/emerald/phase5-f2/independent-metrics.json`, generated by `check_metrics.py` using standard-library CSV and statistics, without importing backend or cleaning code.
- **Review output:** `audits/emerald/phase5-f2/findings.md` and `browser-checks.md`, plus before/after screenshots, accessibility snapshots and test logs.

## Advice Review & Results

### Suggestion 1 — Verify the two measures independently

**Suggestion:** Add checks that independently calculate occupation task-depth means from every matched task, including zeros, and test representative zero-exposure/positive-depth occupations and both sort mappings.

**Decision:** Accepted as an implementation decision, pending Emerald's review.

**Reason and human changes:** The existing tests verified renamed sort options but did not independently reconstruct task means or exercise the named F2 example. Codex added four F2 test methods and a standalone audit. No human edits have been recorded yet.

**Result and evidence:** All 755 stored occupation task means agreed with independent calculations within an absolute tolerance of 1e-12 across 17,760 distinct SOC/task pairs. There are 410 zero-exposure occupations, including 52 with positive depth. Family Medicine Physicians has 0% exposure and 13.13% depth across 12 matched tasks; Chiropractors has 0% and 9.09% across 11 tasks. The two sort choices continue to use separate underlying fields. See `independent-metrics.json` and `analysis/tests/test_f2_metrics.py` in implementation commit `92af468`. The arithmetic checks pass before and after the interface change.

### Suggestion 2 — Make the distinction visible in the job card

**Suggestion:** Add a prominent additional Task AI depth metric card and an explanation of both metrics to every job card.

**Decision:** Changed as an implementation decision, pending Emerald's review.

**Reason and human changes:** Codex kept the existing compact five-card layout and instead added a caption above the task chart with the mean depth, matched-task count, and explanation that the chart shows only the top five matched tasks. A contextual notice appears only when exposure is zero and depth is positive. Both values now also appear together in All numbers. This preserves Xiru's terminology and the score/data while providing context where the apparent contradiction occurs. No human edits have been recorded yet.

**Result and evidence:** Before the change, task depth was in the collapsed All numbers table and the top-five chart did not explain the averaging population. After the change, Family Medicine Physicians explicitly shows 13.13% across 12 matched tasks and explains why 0% exposure can coexist with positive task penetration. Its displayed top-five mean would be 31.522%, demonstrating why the population explanation matters. Computer Programmers shows 53.09% across 17 tasks without the zero-exposure notice. The new UI checks fail on the original baseline and pass after the improvement; evidence is in `f2-before.log`, `final-tests.log`, `local-after.ax.txt` and `local-after.jpg`, in commit `92af468`.

### Verification summary

- Existing backend and AppTest baseline: **18 tests passed**.
- New F2 tests against the baseline: **4 methods executed; 3 subcase failures across 2 methods**, caused by the missing new card explanations. Arithmetic and sort/table checks passed.
- Final test discovery: **22 tests passed**, with **one source-reconstruction class skipped** because all six original raw input files are missing.
- Independent audit: **755 occupation means checked, 17,760 task pairs checked, zero arithmetic mismatches**.
- Browser: revised local Family Medicine Physicians card rendered with 0% exposure, 13.13% task depth, 12 matched tasks, and the contextual explanation.

**Live-app verification:** The public app was reachable without sign-in, but it still displayed older labels, including “AI use (% of tasks),” “Average AI use,” and “Where AI is used most.” The live Family Medicine Physicians case displayed 0% AI use and 13.13% Average task penetration in All numbers. This differs from the reviewed latest-main source. The deployed commit and cause of the mismatch were not established. **The new improvement is locally verified, not yet verified on the final public deployment.** See `live-before.ax.txt`, `live-before.jpg` and `browser-checks.md`.

**Overall improvement and remaining limitations:** The skill produced reusable independent checks and a clearer interpretation of the two measures at the job-decision point. It did not alter source values, score weights, rankings, or the retained task chart. Original-source reconstruction, the Anthropic exposure formula, and source observation dates were not independently verified. Before submission, the team must review and integrate the published branch, ensure the live app serves the intended repository/branch/build, and repeat the documented live checks. Emerald should review the skill output and advice decisions before presenting them as personal judgments.

**Verifiable contribution:** Emerald's assigned Step 2 work is the F2 metric-review skill, independent validation, job-card explanation improvement, and four regression tests, completed with Codex assistance. Xiru's Step 1 metric rename and Chang's other fixes remain credited to their owners.

## Review and deployment handoff

The branch is published at [phase5-f2-metric-validation](https://github.com/emeraldo26/DSO576-Project-/tree/phase5-f2-metric-validation). The earlier authentication failure was resolved through GitHub CLI device authorization for emeraldo26. No main-branch merge or deployment was performed.

Review the skill instructions, the accepted/changed advice decisions, the scoped app change, and the four F2 regression tests. After team approval and integration, verify the public app using the cases in [browser-checks.md](https://github.com/emeraldo26/DSO576-Project-/blob/phase5-f2-metric-validation/audits/emerald/phase5-f2/browser-checks.md). Record the final deployed version and evidence before claiming a live fix.
