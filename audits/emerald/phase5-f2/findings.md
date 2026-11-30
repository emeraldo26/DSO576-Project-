# F2 skill run findings

Run date: November 29, 2026 (America/Los_Angeles). Skill-guided review performed
by Codex in Emerald's chat, not by a separately spawned agent. Exact model
identifier is not exposed in this session. Reviewer decisions below are Codex's
implementation decisions; Emerald has not yet confirmed them personally.

## Findings and recommendations

### R1 Independent F2 arithmetic checks

**Observed:** PR #7's existing 18 backend/AppTest tests pass. The UI test checks
sort-option names, but no existing test independently reconstructs every task
mean or exercises the named F2 example. The stdlib-only audit checked all 755
occupations and 17,760 distinct matched SOC/task pairs. All stored task means
agree within 1e-12. There are 410 zero-exposure occupations; 52 have positive
task depth.

**Suggestion:** Add regressions using all matched tasks, including zeros; cover
Family Medicine Physicians, a second zero-exposure/positive-depth case, and a
positive-exposure control. Check both sort mappings and the table values.

**Decision: Accepted.** Added `analysis/tests/test_f2_metrics.py` and retained
`check_metrics.py` as a separately reproducible, backend-independent audit.

### R2 Surface the distinction at the decision point

**Observed:** In the PR #7 local baseline, the compact job card displays exposure
but task depth is in the collapsed All numbers table. The task chart displays
five tasks without saying that its subset is not the denominator of the task
mean. Family Medicine Physicians has 12 matched tasks, 2 positive values, and a
13.1341667% mean. Averaging only the displayed top five instead gives 31.522%.
Chiropractors has 11 matched tasks, one positive value, and 9.0909091% mean.

**Initial suggestion:** Add another prominent metric card for Task AI depth and
an explanation of the two metrics to every job card.

**Decision: Changed.** Keep the existing compact five-card layout. Put a concise
caption immediately above the task chart showing the actual depth, matched-task
count, inclusion of zero values, and the top-five subset. Show the additional
explanation only when exposure is exactly zero and task depth is positive. Put
both metrics together in All numbers as well. This makes the surprising cases
explicit without adding a sixth summary card or repeating the warning for every
occupation. These changes preserve Xiru's terminology and the underlying data,
score, and task rankings.

**Verification:** New UI regressions fail on the original local baseline (three
subcase failures across two methods for missing explanations) and pass after
the change. Independent arithmetic and sort/table tests pass before and after.
See `f2-before.log` and `final-tests.log`.

### R3 Deployment does not match the reviewed source

**Observed live:** The public URL opens without a sign-in, but still displays
"AI use (% of tasks)", "Average AI use", and "Where AI is used most". The
Family Medicine Physicians card shows "AI use 0%", with 13.13% under "Average
task penetration" in All numbers and 12/12 matched tasks. PR #7 local source
already uses different metric labels. Thus this is observable source/deployment
divergence, not proof of a particular deployed commit or its cause.

**Suggestion:** Verify the deployment repository, branch, entry point and latest
successful build, then recheck the public app after the approved code is
integrated. Do not mark F2 fully live-verified based solely on a local test.

**Decision: Recorded as remaining team deployment work.** No deployment settings
or main-branch changes were made by this skill. See `live-before.ax.txt` and
`live-before.jpg`. The final live check must be repeated after deployment.

## Scope and limits

The six original source files are unavailable in this clone, so source
reconstruction is skipped by the existing suite. The audit validates arithmetic
on the committed clean tables; it does not independently validate Anthropic's
original exposure formula, source coverage, or observation dates. Different
values are not evidence of an error and are not estimates of AI-caused job loss.

The initial terminal Playwright attempt could not launch the installed Chrome
in this sandbox (`TargetClosedError`, Chrome SIGABRT / kill EPERM). Browser
verification used the connected Codex in-app browser instead. Dependency setup
initially failed DNS resolution; it succeeded after network permission was
granted. Neither failure was an app defect.

## R3 follow-up after authorized merge and deployment

Resolved for the team's final app on November 29: PR #8 was merged and F2
behavior was verified at https://emeraldo26-dso576-project--app-k5ldx5.streamlit.app/. The old preview's source button points to
ChelseaChangZ/DSO576-Project-mvp on mvp-dashboard-update, explaining why this
repository's main updates were absent there. The existing emeraldo26 deployment
was woken and successfully loaded main/app.py. README now uses the verified URL.
See `deployment-verification.json` and the final live browser evidence.
