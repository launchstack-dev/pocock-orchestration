# 01: Build's steps are cited by name, and a test resolves every citation

Status: resolved

Blocked by: None (can start immediately)

Weight: Standard. New test logic (the citation resolver) that every later ticket relies on; no money, auth or data model.

## Parent

`.scratch/named-steps/spec.md`

**What to build:** the tracer bullet through all four layers for one section. Build's checks get name-first bold leads (**Setup check**, **Verify-skill check**, **Ticket-graph check**) and its steps renumber 1–5. Every citation of a build step, in the build section and anywhere else, uses the step's name: the arbiter's "steps 7–10" becomes "from the **Design review** step on", Prove's "go on to step 9" becomes "go on to the **Independent review** step", and run's first turn runs "build's **Setup check**". The suite gains the citation resolver, run against every file the spec names, and the tests that split on `6. **Build.**` are re-keyed on a `step(section, name)` helper. Leave the Effort table alone (ticket 03 owns it).

While in the setup check, fix "If either is missing" (three bullets) to "If any check fails".

- [ ] Build's three checks open with `**Setup check**`, `**Verify-skill check**` and `**Ticket-graph check**`; its steps are numbered 1–5 and keep their names (**Build**, **Design review**, **Prove**, **Independent review**, **Security**).
- [ ] No text anywhere cites a build step by number.
- [ ] The suite has a resolver test (spec, Testing Decisions, check 1) covering the `<owner>'s **Name**` and intra-section `the **Name** step` shapes, with the "followed by `.`, `,`, `:` or `**`" rule and a floor on matches. Set the floor to the number found after this ticket; ticket 02 raises it.
- [ ] A fixture test proves the resolver flags `build's **Nope**`.
- [ ] No test contains the literal `6. **Build.**`; the ordering tests use `step()`.
- [ ] `python3 -m pytest -q` is green. Mutation check: rename **Prove** to **Proof** in the build section and the suite turns red, naming the dangling citation; restore it from a scratchpad backup, never `git checkout --`.

## Comments

- Named the build checks, renumbered the workflow, and updated its prose references. The citation resolver checks both reference shapes with a floor of five, and the build ordering tests use `step()`. `python3 -m pytest -q` passed with 79 tests. Renaming **Prove** to **Proof** produced one failure naming the dangling **Prove** citation. Restoring from the scratchpad backup returned the suite to green.
- 2026-12-03: merged in PR #7 (squash 255b3ea on autopilot/t3-routing-followups) after a clean independent recheck at 57da10a.
