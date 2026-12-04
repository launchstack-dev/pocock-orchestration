# 30: gstack removed `/cso`, and the installed copy can't report complete

Status: needs-triage
Blocked by: None
Source: D4 in `.scratch/post-review-fixes/spec.md` (run `pocock-orchestration-2026-12-03`). The owner answered yes to "upgrade gstack so `/cso` search works". The upgrade was not run, because checking it first showed it removes `/cso`.

Facts, checked on 2026-12-03:

- The installed gstack is 1.103.2.0 (commit `f34b7aac`, a git install). Its `gstack-cso search` fails every time with `INVALID_SCHEMA` "Search worker failed", so all three `/cso` runs in the run above ended partial. Build's **Security** step treats partial as not clean, so any PR whose merge needs `/cso` parks.
- Upstream `main` is 1.107.0.0, 189 commits ahead. Commit `2fae1d78` (2026-11-25) is "Remove the /cso security audit skill, since a plain audit request finds more (#4833)". Its message: "/cso is gone: the skill, its native helper programs, scanner images, CI jobs, docs and the rest of its tests. Upgrading removes gstack's own `/cso` entries and old helper files, and leaves a skill of your own named `cso` alone." Its stated reason: on 52 real advisories, a plain request to audit the code caught more than `/cso` (13 against 7 on one model, 12 against 8 of 51 on another, the second within the margin of error).
- gstack's `update_check` is off on this machine, so nothing prompted for the upgrade.
- Autopilot names `/cso` in build's **Security** step, the merge gate, `T3.md`'s Security dispatch, the route table's `cso` stage, `README.md` and `tests/test_skills.py`. The suite checks that every skill `SKILL.md` names is installed, so upgrading gstack today turns the suite red.

The choices:

- **(a) Stay pinned** at 1.103.2.0. Nothing changes, and every `/cso` run stays partial, so every PR that triggers Security parks.
- **(b) Replace the step.** Build's **Security** step becomes a plain security audit by a fresh delegate on the review route, with autopilot's own report format and its own definition of clean for the merge gate. Then upgrade gstack.
- **(c) Keep a `cso` skill of our own.** Upstream leaves one alone on upgrade, but the helper programs would be ours to build and fix.

➡️ Recommended: (b), and stay pinned until it lands. Upstream's own measurement says the plain audit finds more, and it removes the helper that is failing. It is a design decision (what "clean" means without `/cso`'s status line), so this needs the owner before it is `ready-for-agent`. Issue 29's items 5 and 6 edit the same step and should be built after it.

## Comments
