# 02: Every section and file cites steps by name; bare step numbers fail the suite

Status: ready-for-agent

Blocked by: 01

Weight: Lite. Mechanical rewrites behind the resolver that ticket 01 built; bounded, with clear criteria.

## Parent

`.scratch/named-steps/spec.md`

**What to build:** the rest of the citations move to names, and the suite bans `\bsteps? \d` in SKILL.md, the T3 guide and README (spec, check 3, with its fixture). Harden's steps become 1. **Verify map** and 2. **Reflect and correct**. Citations to rewrite:

- setup: "step 3 below" → the **Verify skill** step; "step 0 turns off" → the **Packs** step; `setup-pstack`'s steps 1–6, 7 and 8 → its step names (**Detect available models** … **Confirm**, **Offer a verification skill**, **Offer a formal verification skill**);
- architecture: `improve-codebase-architecture`'s steps 1, 2 and 3 → **Explore**, **Present candidates as an HTML report**, **Grilling loop**; "plan step 1" → plan's **Decide**;
- charter: "skip step 2" → the **Interview for gaps only** step;
- plan --auto: "(steps 0–1)", "(step 2)", "steps 3–5" → **Flows**/**Decide**, **UX**, **Architecture** through **Spec and slice**;
- arbiter scrap: "plan step 3" → plan's **Architecture**;
- run: "`/autopilot charter` step 1" → charter's **Draft**; "`harden` step 11" → harden's **Verify map**;
- T3 guide: "step 6 of `/autopilot run`" → run's **Stop**;
- README: setup's "step 0" → setup's **Packs**.

Fix `test_setup_installs_packs_first_with_one_approval`, which this ticket breaks ("Skip its step 7"): keep the order and the AskUserQuestion token, and let the resolver check the `setup-pstack` citation. Add one line to the repo CLAUDE.md "Working in this repo": cite steps by name (`build's **Prove**`), never by number; the suite enforces it.

- [ ] `grep -nE '\bsteps? [0-9]'` over SKILL.md, the T3 guide and README returns nothing.
- [ ] The resolver's floor is raised to the count after this ticket (10 or more), and every citation resolves. Pack-skill citations resolve against installed SKILL.md files and skip when the pack is missing.
- [ ] A fixture test proves the ban flags `step 6 of` and `steps 7–10`.
- [ ] `python3 -m pytest -q` is green. Mutation check: put "go on to step 9" back and the suite turns red; restore from a scratchpad backup.
