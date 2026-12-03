# 01: The run launcher has two exits, a reported constraint and a keepable bound

Status: ready-for-agent
Blocked by: None (can start immediately)
Weight: Standard. Changes when every unattended run is allowed to stop.

**What to build:** spec sections 1–4 for autopilot only. Run's **Launcher** becomes the either/or condition: (a) the acceptance runner output and status table, with the last message stating whether any merge, tag or hard-stop action was taken (command and effect each); or (b) stopped early (about-N bound, a hard stop it would have needed, or a broken constraint) with the same table, each unfinished item's state and the reason. `No hard-stop action executed` and the exact `Stop after <N> turns` go. Run's **Report** keeps a running turn tally on the parent and stops dispatching at N minus 3. The sizing rule (about 10 turns per ticket per review round, plus 5 per long gate run, minimum 40) is stated once. Run's **Stop** reports "nothing takeable" under (b) instead of the condition naming it.

- [ ] `grep -n "No hard-stop action executed\|Stop after <N> turns" skills/autopilot/SKILL.md tests/` returns nothing.
- [ ] The filled launcher (realistic values) fits 4,000 characters; count it in the ticket comments.
- [ ] Dry read: the three failed runs in the spec each pass under (a) or (b), written out in the ticket comments.
- [ ] Tests pin: two branches present, no "never happened" clause, "about" before the bound, the sizing rule appears once.
- [ ] `python3 -m pytest -q` green.

## Comments

- The filled launcher is 1,259 characters, including `/goal` and excluding the Markdown fences. The count uses `zero-stack-213-autopilot` for the slug, `zero-stack#213` for the parent issue, and `70` for the turn bound.

Dry read against the run outcomes in the spec.

- zero-stack #213 passes under (a) with all three PRs and their passing gates in the status table and the 30-turn overrun noted.
- party-app passes under (b) with the current status table and the broken constraint listed as the stop reason. The builder ran `bun run doctor`, which contacted the remote.
- nonprofit-factory passes under (b) when the report lists each unfinished in-scope item individually and explains that new buildable issues kept appearing during the run.
