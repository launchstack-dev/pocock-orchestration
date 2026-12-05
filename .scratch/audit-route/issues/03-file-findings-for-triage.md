# 03: File audit findings for triage when the repo has a tracker

**What to build:** after the report, in a repo with `docs/agents/issue-tracker.md`, the
owner is asked once whether to file the findings for `/autopilot triage`. The
recommended answer is "every Must fix and every `both` finding". The owner can instead
pick all, a list of numbers, or none. Filing follows architecture's **File** step, cited
by name rather than copied:

- one parent issue, `Audit <YYYY-MM-DD>: <scope>`, naming the models and SHAs;
- one sub-issue per chosen finding, with its four parts, its `path:line` and its agreement mark;
- labels `needs-triage` plus `bug` (Must fix) or `enhancement` (otherwise);
- no `Blocked by:` order and no diagrams.

In a repo with no tracker, no question is asked.

Weight: Lite. A bounded prose step that reuses an existing filing rule, with clear
acceptance criteria.

Blocked by: 02 (the agreement mark comes from the merged report, and both tickets
edit the same section)

Status: ready-for-agent

- [ ] The audit section gains the **File** step. It is an `ask:` call site with a recommended answer (or one AskUserQuestion with the recommended option first, if ask-module 01 hasn't landed).
- [ ] Architecture's **File** step is cited by name, and only the differences are stated.
- [ ] No question is asked when `docs/agents/issue-tracker.md` is absent.
- [ ] Manual proof in the PR: one filing run on this repo's local tracker (a parent file and sub-issue files under `.scratch/audit-<date>/`), then removed with `cc-clean` or kept as the owner decides.
- [ ] `python3 -m pytest -q` green.
