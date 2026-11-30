# F2 feedback and review scope

Provided by Emerald in this chat, 2026-11-29. This is the team's supplied action
list wording, not a direct download of the instructor's private feedback.

**F2 (required):** "The app says AI use is the share of tasks that use AI. The data
is Anthropic's exposure score instead. 52 jobs show 0% AI use but have tasks with
AI use."

**Step 1 response, owner Xiru Zhang:** Renamed metrics to AI exposure and Task AI
depth and clarified their different meanings in help text, charts, and job
details. Verify the sort-by help and Family Medicine Physicians job card.

**Integration:** PR #7, base commit
`ff985eb` (full hash recorded in the run metadata). Step 2 extends the verification
and user-facing interpretation of this fix; it does not claim ownership of
Xiru's Step 1 rename or Chang's other fixes.

**User authorization:** Pull latest repository, review F2 code/tests, create and
run a skill, and document results for Emerald's Step 2 section.

**Phase 5 requirements relevant to this run:** Use a task from the action list;
include all five PORTS parts in the actual instructions; name the skill and its
GitHub location; document one suggestion accepted and one changed or rejected;
show the resulting improvement and evidence. The instructor may use cases beyond
the video. Final live-app claims must be checked on the public deployment.
