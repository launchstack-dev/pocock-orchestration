# 01: Build's Security step owns the security check (tracer bullet, Claude native)

**What to build:** in plain Claude Code, `/autopilot build` runs the security check on the right diff and turns its result into a clear merge or park. A PR that holds a Heavy ticket, or whose diff touches auth, payments, email or secrets, is audited with static `/cso` in three steps:

1. against the merge-base with its base branch, in a clean checkout of exactly the head SHA;
2. it merges only when `/cso` reports **complete** and "No supported findings in the assessed scope";
3. otherwise it parks with one redacted decision-list entry whose 👍 sends a fixer and re-runs the checks.

The arbiter no longer handles security findings.

See the spec's "The module: build's Security step" and self-accepted answers 1–10.

Blocked by: None (can start immediately). If candidate 6 (`named-steps`) has landed, cite steps by its names. If candidate 2 (`ask-module`) has landed, the park entry uses its decision-list format.

Status: resolved (merged to integration)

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

## Comments

Ran the installed launcher in static diff mode on both clean detached heads with the explicit merge-base. Main advanced to `e710c760056a6351071b195409329e66d8e2e2de`. Its `main-only.txt` is absent from both changed-path lists.

| Head | Run ID | First status line | Changed paths from `gstack-cso inspect` |
| --- | --- | --- | --- |
| benign `e859e20e1e05d7ce5b27ea91f50b078c2350a921` | `1796326843679-2e17f95d0ce77fbf` | complete — default (diff against a79fc44b9897df3edcd9fe2b2e5d062d241b447e) | `README.md` |
| auth `9ace10c8c3f6d5b3a73e0141b9322220997dcb62` | `1796326845244-e9e7c62aa3ebb97f` | complete — default (diff against a79fc44b9897df3edcd9fe2b2e5d062d241b447e) | `app.py` |

The benign report says “No supported findings in the assessed scope.” The auth report contains one supported finding. The helper search returned `INVALID_SCHEMA: Search worker failed`. Full helper reads of the captured files and changed-file history covered the fixture.

Redacted decision-list entry for the auth head using an example PR number

> **D1 · human** · waits: PR #1
>
> `2b3d65610254edc66efa788bb1f3ca6c`, medium, `app.py:11`. `gstack-cso inspect 1796326845244-e9e7c62aa3ebb97f`
>
> ➡️ Approve one fixer to apply the repair in the private report.
>
> Reply 👍 to accept, or write your answer.

The launcher contract failed in a scratchpad copy pointed at a missing executable and passed with the installed launcher. `wc -l skills/autopilot/SKILL.md` went from 363 to 369.
