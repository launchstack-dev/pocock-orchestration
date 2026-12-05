# 01: The run launcher has two exits, a reported constraint and a keepable bound

Status: resolved
Blocked by: None (can start immediately)
Weight: Standard. Changes when every unattended run is allowed to stop.

**What to build:** spec sections 1–4 for autopilot only. Run's **Launcher** becomes the either/or condition: (a) the acceptance runner output and status table, with the last message stating whether any merge, tag or hard-stop action was taken (command and effect each); or (b) stopped early (about-N bound, a hard stop it would have needed, or a broken constraint) with the same table, each unfinished item's state and the reason. `No hard-stop action executed` and the exact `Stop after <N> turns` go. Run's **Report** keeps a running turn tally on the parent and stops dispatching at N minus 3. The sizing rule (about 10 turns per ticket per review round, plus 5 per long gate run, minimum 40) is stated once. Run's **Stop** reports "nothing takeable" under (b) instead of the condition naming it.

- [ ] `grep -n "No hard-stop action executed\|Stop after <N> turns" skills/autopilot/SKILL.md tests/` returns nothing.
- [ ] The filled launcher (realistic values) fits 4,000 characters; count it in the ticket comments.
- [ ] Dry read: the three failed runs in the spec each pass under (a) or (b), written out in the ticket comments.
- [ ] Tests pin: two branches present, no "never happened" clause, "about" before the bound, the sizing rule appears once.
- [ ] `python3 -m pytest -q` green.

## Comments

- The filled launcher is 1,318 characters, including `/goal` and excluding the Markdown fences. The count uses `zero-stack-213-autopilot` for the slug, `zero-stack#213` for the parent issue, and `70` for the turn bound.

Dry-read final messages based on the spec. Brackets mark run-specific evidence the spec does not include.

**zero-stack #213** passes under (a) with the bracketed evidence filled in.

```text
Tracker query for #213 [output]. The parent checklist is updated. Base HEAD acceptance checks [commands and exit codes].
Spec | State | Merge gates
[Spec 1] | Merged [PR link] | All passed [results]
[Spec 2] | Merged [PR link] | All passed [results]
[Spec 3] | Merged [PR link] | All passed [results]
The run exceeded the original 30-turn bound. Closing list [owner checks, decisions with recommendations, hard stops and returns]. Actions [merge commands and effects for all three PRs, plus tag or hard-stop actions if taken].
```

**party-app** passes under (b) for the broken constraint.

```text
Stopped early after a builder broke the remote-contact constraint.
Spec | Current state
[Affected spec] | [Last recorded state when the run stopped]
[Each other checklist spec, one row each] | [Last recorded state]
The builder ran `bun run doctor`, which contacted the remote. [Other actions against constraints, if any.]
```

**nonprofit-factory** passes under (b) at the turn bound.

```text
Stopped at the turn bound. New buildable issues kept appearing while the run was classifying the open issues.
Checklist item | Current state
[First unfinished issue] | [Last recorded state]
[Next unfinished issue] | [Last recorded state]
[One row per remaining checklist issue, including any completed items.] [Actions against constraints, if any.]
```
- 2026-12-03: merged in PR #10 (squash f8b7bbd on autopilot/t3-routing-followups) after a clean recheck at ea12eb8.
