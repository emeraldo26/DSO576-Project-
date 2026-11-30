# F2 browser verification

Date: November 29, 2026, America/Los_Angeles. Performed in Codex's connected
in-app browser. These are actual observed states, not a Playwright launch that
failed. Browser sessions were fresh, without authentication to the public app.

## Public deployment

URL: https://dso576-mvp-preview.streamlit.app/

1. Open the app and choose Prioritize jobs.
2. In Pick a job, type Family Medicine and select Family Medicine Physicians
   (29-1215).
3. Open All numbers.

Observed: the job card says AI use 0%; the task chart is titled Where AI is used
most and includes two positive bars (85% and 72%, rounded) and three zero bars.
All numbers shows Average task penetration 13.13% and 12 / 12 matched tasks.
The bubble axis still says AI use (% of tasks). These labels differ from the
reviewed PR #7 source on local main.

Evidence: `live-before.ax.txt`, `live-before.jpg`. Deployed SHA is unknown.
**Result: live F2 verification is incomplete; deployment does not reflect the
reviewed latest main.** No deployment configuration was changed.

## Local revised app

Command:

```sh
python -m streamlit run app.py --server.headless true --server.port 8525 --browser.gatherUsageStats false
```

URL: http://localhost:8525/

1. Choose Prioritize jobs and select Family Medicine Physicians (29-1215).
2. Inspect the summary, task-chart caption and contextual notice.

Observed: AI exposure remains 0%; the caption displays Task AI depth 13.13%
across 12 matched tasks including zero-valued matches. It says the chart shows
only the 5 highest-penetration matched tasks, not all tasks used in the average.
The notice explains that zero exposure does not imply no task AI activity.
The existing chart retains its task values. The page renders without an error.

Evidence: `local-after.ax.txt`, `local-after.jpg`. The screenshot shows the
occupation title, exposure card, caption, notice, and positive task bars together.
AppTest additionally checks Chiropractors (9.09%, 11 matched tasks), Computer
Programmers (53.09%, 17 matched tasks, no zero-exposure notice), both sort modes,
and the paired metrics in All numbers.

## Required verification after integration and deployment

- Repeat the Family Medicine Physicians steps on the public URL. Expect AI
  exposure 0%, Task AI depth 13.13%, 12 matched tasks and the explanatory notice.
- Select Chiropractors: expect 0%, 9.09%, 11 tasks and the same notice.
- Select Computer Programmers: expect 74.51% exposure (the summary rounds this),
  53.09% task depth, 17 tasks and no zero-exposure notice.
- Confirm the public labels now say AI exposure, not AI use (% of tasks), and
  both metrics appear in All numbers. Record deployment version and evidence.

## Final deployed verification on November 29

The F2 changes were merged in PR #8 and verified at https://emeraldo26-dso576-project--app-k5ldx5.streamlit.app/. The earlier preview
URL was linked to Chelsea's separate repository, not this repository's main.
The emeraldo26 deployment already pointed to `main` / `app.py`; it was woken
from sleep, cloned the repository, installed dependencies, and started.

Family Medicine Physicians: 0% exposure, 13.13% depth, 12 matched tasks, notice
present. Chiropractors: 0%, 9.09%, 11, notice present. Computer Programmers:
53.09%, 17, notice absent; exposure summary rounds to 75%. The public-sharing
checkbox was already enabled. No access settings were changed.

See `deployment-verification.json`, `deployment-startup.ax.txt`,
`live-family-verified.ax.txt`, `live-family-verified.jpg`,
`live-chiropractors-verified.ax.txt`, `live-programmers-verified.ax.txt`,
and `live-public-access.ax.txt`. Exact runtime SHA was not exposed; observed
repository/branch and behavior match the merged source.
