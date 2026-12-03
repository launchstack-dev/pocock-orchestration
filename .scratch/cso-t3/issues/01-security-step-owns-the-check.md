# 01: Build's Security step owns the security check (tracer bullet, Claude native)

**What to build:** in plain Claude Code, `/autopilot build` runs the security check on the right diff and turns its result into a clear merge or park. A PR that holds a Heavy ticket, or whose diff touches auth, payments, email or secrets, is audited with static `/cso` in three steps:

1. against the merge-base with its base branch, in a clean checkout of exactly the head SHA;
2. it merges only when `/cso` reports **complete** and "No supported findings in the assessed scope";
3. otherwise it parks with one redacted decision-list entry whose 👍 sends a fixer and re-runs the checks.

The arbiter no longer handles security findings.

See the spec's "The module: build's Security step" and self-accepted answers 1–10.

Blocked by: None (can start immediately). If candidate 6 (`named-steps`) has landed, cite steps by its names. If candidate 2 (`ask-module`) has landed, the park entry uses its decision-list format.

Status: ready-for-agent

Weight: Standard, because it is prose plus two small tests, though it changes what the merge gate accepts for auth and payments PRs.

## Acceptance criteria

- [ ] **Build's Security step is one paragraph covering:**
  - the trigger (Heavy ticket, or the diff touches auth, payments, email or secrets), re-decided at every head;
  - static `--diff --base <merge-base SHA>`, never `--comprehensive`;
  - a clean checkout of exactly the head SHA;
  - the selected review route;
  - the record (run ID, first status line, base and head SHAs);
  - park, not arbiter, for any result other than clean;
  - the redacted entry (finding ID, severity, file:line, `gstack-cso inspect <run>`, never the scenario);
  - the 👍 path (one fixer, then the checks again from Design review);
  - partial or not assessed naming the prerequisite.
- [ ] **The merge gate's `/cso` line** defines clean as **complete** plus "No supported findings in the assessed scope" for the current head, with hypotheses not blocking.
- [ ] **The arbiter's trigger** reads "failed Prove or review check". The escalation sentence is unchanged.
- [ ] **No other line restates the Security step.** README's "`/cso` when risky" may stay as a summary; candidate 1 owns README's rules and Models text.
- [ ] **Test `/cso` launcher contract:** the launcher exists and is executable, and `--help` lists `start`, `--diff` and `--base`. Shown red once via a scratchpad copy pointing at a missing path. `python3 -m pytest -q` is green.
- [ ] **End-to-end proof in the PR:**
  - **The fixture:** a throwaway repo in the session scratchpad with a base commit, a benign commit, an auth-skipping commit, and a `main` advanced past the base.
  - **The runs:** run the step's exact `gstack-cso start --repo <clean checkout> --diff --base <merge-base>` for the benign head and for the auth head.
  - **Paste:** each report's first line and the changed-path list from `gstack-cso inspect`. The benign head is clean. The auth head has a supported finding. main's extra commit is absent from the changed paths.
  - **Show the decision-list entry** the step would post for the auth head, with no scenario text.
  - **Clean up:** delete the fixture with `cc-clean`.
- [ ] `wc -l skills/autopilot/SKILL.md` before and after is in the PR (expected growth: about 6 lines).
