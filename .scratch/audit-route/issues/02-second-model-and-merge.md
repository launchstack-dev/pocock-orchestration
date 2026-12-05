# 02: `--with <model>` adds an independent second session, then one merge

**What to build:** `/autopilot audit main --with astra` runs two fresh delegates in
parallel: one on the `audit` route and one on the `--with` target. Both get the same
brief (skill path, resolved scope, read-only, return the report verbatim), and neither
sees the other's output. The orchestrator runs neither audit. It merges the two reports
into one numbered ponytail report:

- duplicates are paired by same place and same problem;
- each finding is marked `both`, `A` or `B`, with A and B named by model in the header;
- each finding goes in the higher severity group, and both severities are shown when they differ (D3, no arbiter);
- `both` findings come first in each group, and findings are numbered once across groups;
- both `Not checked:` lines and both `Lean:` lines are kept, under one combined `Verdict:`.

Resolving `--with`:

- **Under T3,** the shorthand resolves first to a target in the routes file with its
  saved options (`astra` → `codex gpt-6.2-astra reasoningEffort=high`), then through the
  T3 guide's shorthand rule.
- **Under Claude native,** only Claude aliases resolve. A Codex-only target is reported
  and one session runs.
- **Same target twice:** one session runs, and the report says so.
- **One session fails:** the other's report is given, marked single-model, with the
  failure reason.

Weight: Standard. The merge rules are the core judgment of the feature, but they are
prose with no money, auth or data model.

Blocked by: 01

Status: ready-for-agent

- [ ] The audit section gains the **Merge** step and the two-target branch of **Dispatch**, with both adapters' behavior stated in one place each.
- [ ] Under T3, both delegates use `isolation: shared` and are launched before either is awaited.
- [ ] `--with <model>` is in the argument hint and the README options. A test (or candidate 6's flag check) asserts they agree.
- [ ] The no-Claude-form, same-target and one-failed cases are each stated with their output.
- [ ] Manual proof in the PR: `/autopilot audit main --with astra` under T3, showing both task IDs and targets, a merged report with at least one `both` finding (or a note that none overlapped), and the plan line naming both models.
- [ ] `python3 -m pytest -q` green.
