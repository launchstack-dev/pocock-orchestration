# Spec — Named steps: sections cite each other by name, one weight, tests check consistency

**Status:** resolved via PR #7

Source: architecture review of the autopilot skill stack, candidate 6 (`named-steps`). Planned with `/autopilot plan --auto-grill` using Pocock and gstack only (no pstack), at HEAD e38126d. Line numbers in Further Notes are from that HEAD.

## Problem Statement

The autopilot skill's sections talk to each other through step numbers. Build's steps run 6–10 (there is no 1–5; the old global numbering survived the engine deletion in 4b43dfc), harden's are 11 and 12, and `/autopilot run` sends the lead to "`harden` step 11". The arbiter reruns "steps 7–10", scrap goes "back to plan step 3", Prove says "go on to step 9", the T3 guide points at "step 6 of `/autopilot run`", and the README at setup's "step 0". The Effort table's Lite row, "5 → 6 → merge gate (add 8 with `--prove`)", already points at a step that does not exist, and since the first commit it has skipped the independent review that the merge gate requires, so a Lite build either never merges or quietly weakens the gate (the T3 guide resolves it the other way: Lite tickets get independent review).

The tests freeze this. Seven assertions split the build section on the literal `6. **Build.**`, others on `1. **Pocock.**`, `0. **Flows.**`, or on whole sentences such as "Nothing in `--auto` waits for the user". Renumbering or rewording a step breaks tests that say nothing about behaviour, and nothing catches a citation that points nowhere.

`--effort lite|standard|heavy` and the Lite/Standard/Heavy ticket weight are two inputs for one concept. The flag is read by nothing except the broken table; the weight already drives every real difference (DESIGN-IT-TWICE in plan, `/pstack:interrogate` in the independent review, the heavy-review route under T3). "Effort" is also the word the route editor uses for a model's reasoning setting.

Two smaller copies drift the same way: the `/autopilot help` table repeats the routing block's owners for bugs, review, ship, deploy and arena; and `fable-prompt-engine`'s front door restates build's setup check (a third copy) and carries a garbled fragment in its charter step.

## Solution

- Every reference from one section, file or skill to a step uses the step's **name**, never its number. Numbers stay only as reading order inside a list, restart per section, and are free to change.
- Build's steps renumber 1–5; build's three checks get name-first bold leads (**Setup check**, **Verify-skill check**, **Ticket-graph check**); harden's steps become 1. **Verify map** and 2. **Reflect and correct**.
- Ticket weight is the one input. `--effort` and the Effort table go (pending owner, D1); a short `## Ticket weight` section replaces the table: what each weight means, that it is recorded with a one-line reason, and what Heavy adds. Lite and Standard run the same build, so the merge gate holds for every ticket.
- The test suite checks consistency instead of wording: every citation resolves to a real step, no bare step numbers remain, every subcommand in the argument hint has a section and a help row, every flag in the argument hint is documented in the README, and every pack skill the skill names is on the installed-check lists. Behavioural tests (pack installed, run-guard) stay untouched.
- The routing block is the one owner map. The help table keeps only rows that lead to an autopilot subcommand and defers the rest to the routing block.
- `fable-prompt-engine`'s front door cites build's **Setup check** instead of copying it, and its charter step is rewritten as one sentence.

## User Stories

1. As the owner editing SKILL.md, I want to insert or reorder a step without hunting for every "step N" elsewhere, so that a structural edit stays local to its section.
2. As the owner, I want a test to fail when a citation names a step that does not exist, so that a dangling reference like the Lite row's step 5 cannot recur.
3. As the owner, I want tests that keep passing when I reword a sentence, so that a red test means a broken contract, not a changed phrase.
4. As the owner, I want tests that still fail when an owner decision is lost (Prove gated by `--prove`, arena human-only, QA outside build, ship separate from deploy, build's checks before the first build step), so that loosening the wording does not loosen the policy.
5. As a build lead agent, I want "rerun from the **Design review** step" instead of "steps 7–10", so that I follow the right steps after a fixer pass even if the list changes.
6. As the `/autopilot run` lead, I want "harden's **Verify map**" instead of "`harden` step 11", so that the cadence rule survives harden being edited.
7. As a T3 orchestrator, I want "run's **Stop**" instead of "step 6 of `/autopilot run`", so that the closing-check dispatch stays attached to the right step.
8. As a planner, I want one place that says what Lite, Standard and Heavy mean and what each changes, so that I tag tickets against the same definition the builder and T3 router read.
9. As the owner, I want one input for how much process a ticket gets, so that a run flag and a ticket tag can never disagree.
10. As the owner, I want a Lite ticket to pass the same merge gate as any other, so that tagging a ticket Lite never merges unreviewed code.
11. As a user asking `/autopilot help`, I want the table to name autopilot's own commands and defer other jobs to the routing block, so that the two cannot give different owners.
12. As a user of `/autopilot help`, I want `/autopilot routes` listed, so that every subcommand is discoverable from help.
13. As a Fable run launcher, I want the front door to run build's **Setup check** by name, so that a change to the setup check reaches the front door without a third edit.
14. As a reader of `fable-prompt-engine`, I want its charter step to be a complete sentence, so that I know what the engine does there and what `/autopilot charter` does.
15. As the owner reading README, I want the flag list to match the skill's argument hint, so that I never pass a flag that does nothing.
16. As a maintainer after a pack upgrade, I want citations of a pack skill's steps (`setup-pstack`, `improve-codebase-architecture`) checked against that skill's installed SKILL.md when it is installed, so that a renamed pack step is caught by the same suite that catches a removed skill.
17. As another planning candidate's implementer (hard stops, Ask module, acceptance runner, verify lifecycle), I want build and run steps to have stable names, so that my edits and tests can cite them without depending on numbering.

## Implementation Decisions

### Grilling record (`--auto-grill`; accepted by the planner unless marked pending owner)

Round 1
- **Q1 Citation shape.** ➡️ Cross-section and cross-file: `<owner>'s **<Step name>**`, where owner is one of autopilot's sections (`setup`, `charter`, `plan`, `build`, `harden`, `run`, `architecture`, `triage`) or a backticked pack skill (`` `setup-pstack`'s **Offer a verification skill** ``). Within a section: `the **<Step name>** step`. Accepted: both shapes are plain prose and a regex can find them.
- **Q2 Keep numbered lists?** ➡️ Yes, as reading order only, restarting per section. Build's three checks keep their paragraph form with name-first bold leads instead of being folded into the numbered list (smaller diff; the resolver accepts bold leads and numbered items alike). Accepted.
- **Q3 Do pack skills' steps fall under the rule?** ➡️ Yes. `setup-pstack` and `improve-codebase-architecture` have named steps (`### 7. Offer a verification skill`, `### 3. Grilling loop`), and a pack upgrade renumbers as easily as we do. Citations resolve against the installed SKILL.md and skip when the skill isn't installed. Accepted.
- **Q4 `--effort`.** ➡️ Delete it; ticket weight is the only input, with no run-level override. **Pending owner (D1).**
- **Q5 Help table vs routing block.** ➡️ Keep the routing block as the one owner map (it lives in every repo's CLAUDE.md and every session reads it). The help table keeps rows that end in an autopilot subcommand, gains one for `/autopilot routes`, and drops bug, review-by-hand, ship, deploy and arena; its last row already defers to the routing block. Accepted: no command or flag is removed, only a printed copy.

Round 2 (unblocked by Q1, Q4)
- **Q6 What does Lite mean once the table goes?** ➡️ Lite and Standard run the same build; Lite is a recorded signal for triage, review routing and the retrospective. The Lite row has contradicted the merge gate since 4b43dfc, and the T3 guide already gives Lite tickets independent review. Folded into D1 because it removes the only behaviour `--effort lite` promised.
- **Q7 Where is weight defined?** ➡️ One `## Ticket weight` section in SKILL.md, replacing `## Effort`: Lite is a bounded change with clear acceptance criteria; Heavy is money, auth or the data model; Standard is the rest; record it with a one-line reason; Heavy adds DESIGN-IT-TWICE in plan's **Architecture** and `/pstack:interrogate` in build's **Independent review**. Plan's **Spec and slice** cites it; the T3 guide keeps who assesses weight and how weight picks the review route, and cites the section for the meaning. Accepted.
- **Q8 Run override for weight?** ➡️ None. Under T3, a run-scoped route override (`routes set heavy-review … for this run`) already covers "review harder this run", and a single ticket's weight is edited on the ticket. Part of D1.
- **Q9 Which tests go?** ➡️ Per the disposition table under Testing Decisions: sentence assertions go, ordering and owner-decision invariants are re-keyed on step names and tokens, and five consistency checks are added. Accepted.
- **Q10 Check "every role named in SKILL.md exists in routes"?** ➡️ Not here. SKILL.md's Models table and the T3 stage table use different role vocabularies, and the machine routes file lives outside the repo; giving roles one list is candidate 1's job. Accepted, recorded as a dependency.
- **Q11 Document the convention where?** ➡️ One line in the repo CLAUDE.md's "Working in this repo", plus the citation test's failure message. Not a SKILL.md rule. Accepted.

Round 3
- **Q12 fable-prompt-engine lives outside the repo, not under git.** ➡️ Edit it in place in the last ticket and append the before/after diff to that ticket's Comments as the record. It is the owner's own skill, not global config. Accepted, flagged under Further Notes.

### Module shape (codebase-design)

- **Module:** the autopilot skill file. Its sections (setup, plan, build, harden, run…) are modules too, and the T3 guide, README, fable-prompt-engine's front door and the test suite are their callers.
- **Interface today:** a step's position number. It is shallow and leaky: every caller has to know the current numbering, and inserting a step changes the interface for every caller. The Lite row shows the failure mode: a caller holding an interface that no longer exists, with nothing to report it.
- **Interface after:** the step's name, a stable identifier. Order, numbering and the step's text become implementation. The **seam** is the bold step name; callers and tests cross the same seam, so the resolver test exercises the interface rather than testing past it (as `split("6. **Build.**")` does).
- **Locality:** renumbering, inserting or reordering a step touches one section. **Leverage:** four callers (T3 guide, README, front door, tests) plus the cross-section prose stop changing when a section changes.
- **Deletion test on `--effort`:** delete it and nothing reappears elsewhere, because the weight already carries every effect. It was a pass-through. Delete.
- **Deletion test on the help table's pack-skill rows:** delete them and `help` reads the routing block, which already holds those owners. Delete.
- **No new seam.** The citation convention names something that already exists (bold step leads); the resolver is test code, not a runtime module.

### Engineering review (gstack `/plan-eng-review`, applied by the planner)

- **Scope challenge.** About 6 changed files, no new runtime module, no new script. Under the 8-file / 2-new-service gate, so no complexity selector. Already solved: bold step names exist on almost every step; the weight definition exists in the T3 guide. Minimum change: rename the 3 build checks and 2 harden steps, rewrite about 15 citations, move one definition, delete one table and one flag.
- **Architecture.** Coupling drops from positional to nominal. Failure mode: a citation regex that matches nothing passes vacuously. Mitigation: the test asserts a floor on the number of citations found and runs a fixture with a known-bad citation. Second failure mode: prefix collisions (`**Build` would match `**Build them as independent:**`). Mitigation: a name must be followed by `.`, `,`, `:` or the closing `**`.
- **Code quality.** Two consistency checks replace three ordering tests that each rebuilt the same split. One helper (`step(section, name)` → index) serves the resolver and the ordering tests. No helper for prose extraction beyond the regexes.
- **Tests.** Coverage diagram below. Regression rule: every owner decision a deleted sentence-test guarded is kept by a token or structure assertion, or is named as moving to the candidate that owns that rule (questions → candidate 2).
- **Performance.** Not applicable (text scan of four files).
- **Outside voice.** Skipped: the owner excluded pstack, and a gstack outside voice adds a model run for a text refactor. Each ticket's independent review covers it.

### Interfaces that change

- The build section's numbered steps renumber 1–5; its checks are addressed as **Setup check**, **Verify-skill check**, **Ticket-graph check**.
- Harden's steps are addressed as **Verify map** and **Reflect and correct**.
- The skill's argument hint and README lose `--effort` (pending D1).
- `## Effort` becomes `## Ticket weight` (pending D1; if D1 is rejected, the Lite row is rewritten by step name and made to keep the independent review, which is what the merge gate already needs).
- The help table loses five rows and gains `/autopilot routes`.

## Testing Decisions

A good test here asserts a contract another module relies on: a citation resolves, an order holds, a token that encodes an owner decision is present in the right section, two lists agree. It never asserts a sentence.

Prior art: `tests/test_skills.py` (section splitting, installed-skill checks) and `tests/test_run_guard.py` (behavioural, untouched).

### New checks

1. **Citations resolve.** Scan SKILL.md, the T3 guide, README and (when installed) fable-prompt-engine's SKILL.md for `<owner>'s **<Name>**` and, per `## ` section, `the **<Name>** step`. An autopilot owner resolves against that section, a pack-skill owner against its installed SKILL.md (skip if absent). A name resolves when the target has `**<Name>` followed by `.`, `,`, `:` or `**`, or a heading `#… [N.] <Name>`. Assert a floor on the number of citations found (at least 10) so a regex that stops matching fails.
2. **Checker fixture.** The resolver flags an inline string citing `build's **Nope**`, and the number ban flags `step 6 of` and `steps 7–10`.
3. **No bare step numbers** (`\bsteps? \d`) in SKILL.md, the T3 guide or README. fable-prompt-engine is exempt because its own "workflow steps 2–5" is internal to that skill.
4. **Subcommands agree.** Every subcommand in the argument hint has a `## `/autopilot <cmd>`` section, and every one except `help` appears in the help table.
5. **Flags agree.** The set of `--flags` in the argument hint equals the set the README documents.
6. **Named pack skills are checked.** Names matched by `/pstack:<x>`, `Pocock `<x>`` and `gstack `/<x>`` in SKILL.md are a subset of the GSTACK, POCOCK, PSTACK_SKILLS and OURS lists, so every skill named gets the installed check.

### Disposition of existing tests

| Test | Disposition |
|---|---|
| names_every_routed_skill, gstack_and_pocock_installed, pstack_installed | keep (behavioural) |
| build_announces_missing_verify_first + order part of build_requires_setup… + order part of checks_ticket_graph… | merge into one ordering test: **Setup check** < **Verify-skill check** < **Ticket-graph check** < **Build**, via `step()` |
| verify_map_refresh_only_up_front_or_in_harden | keep, re-keyed on `step(build, "Build")` |
| build_requires_setup_and_routing… (routing part) | keep: heading first, marker, not-used line |
| missing_setup_asks_then_runs_it | delete: asserts sentences; how questions are asked moves to candidate 2 |
| help_routes_every_subcommand | replaced by new check 4 |
| setup_installs_packs_first… | keep order **Packs** < **Pocock** via `step()` and the AskUserQuestion token; "Skip its step 7" becomes a resolved citation (check 1) |
| verify_subcommand_creates_or_refreshes | keep (tokens) |
| routing_separates_ship_from_deploy | keep (structure + owner decision) |
| setup_check_catches_legacy_glossary_name | keep, scoped to **Setup check** |
| checks_ticket_graph… (token part) | keep `Blocked by:` and `/autopilot triage` tokens; drop "Never build it" and "waves" |
| prove_is_off_unless_flagged | keep as tokens: `--prove` in build's **Prove** step and in **Verify-skill check**; drop "OFF by default" and "only with `--prove`" sentences |
| arena_is_human_only_and_not_in_build | keep (tokens) |
| models_are_assigned_per_delegation | keep (candidate 1 owns any change) |
| builders_escalate_and_can_be_overridden | keep the flag tokens; drop the "attempt 3 and later run on Opus" sentence; flags covered by check 5 |
| qa_routed_by_hand_and_waves… | `/qa-only` asserted in the routing block, not the help table; keep `Collisions` |
| triage_routes_ready_issues… | keep (tokens) |
| unattended_run_has_charter_bound… | keep (launcher tokens are the /goal contract) |
| plan_maps_flows_before_grilling | re-key on `step()` |
| plan_auto_never_waits_for_the_user | keep the per-skill loop; drop the sentence (candidate 2 owns the no-wait rule) |
| plan_auto_commits_its_files… | keep (tokens) |
| run_is_done_when_the_acceptance_checks_pass | keep (candidate 4 owns any change) |
| test_run_guard.py | untouched |

### Coverage diagram

```
CODE PATHS (test_skills.py)                         CONTRACTS
[+] citation resolver                               [+] cross-section references
  ├── [★★★] autopilot owner resolves / fails          ├── [★★★] build/plan/harden/run/charter/setup names
  ├── [★★ ] pack owner resolves, skips if absent      ├── [★★ ] setup-pstack / improve-codebase-architecture
  ├── [★★★] intra-section "the **X** step"            └── [★★★] T3 guide, README, front door callers
  └── [★★★] floor on matches (anti-vacuous)         [+] one-input weight
[+] number ban + fixture  [★★★]                       └── [★★ ] argument hint == README flags
[+] subcommands agree     [★★ ]                     [+] owner decisions (re-keyed, not deleted)
[+] pack names ⊆ lists    [★★ ]                       └── [★★ ] prove gated, arena/qa outside build, ship≠deploy
GAP (deliberate): roles named ⊆ routes → candidate 1
```

Acceptance for the suite: `python3 -m pytest -q` green, and a mutation check per check type (rename one cited step; reintroduce "step 9"; add `--effort` back to only the hint) turns it red. Back the file up to the scratchpad and copy it back; never `git checkout --`.

No deployed-environment boundaries: this is prompt text and local tests.

## Out of Scope

- A roles-named-exist-in-routes check, and reconciling the Models table with the T3 stage table (candidate 1, `role-policy`).
- Rewording how questions are asked or the `--auto` no-wait rule (candidate 2, `ask-module`); this spec only drops tests that froze those sentences.
- Hard stops text and run-guard (candidate 3), acceptance-check mechanics in run and charter (candidate 4), and the verify-skill lifecycle across build, verify and harden (candidate 5), beyond renaming the steps they live in.
- README's "adds only three rules" line, which undercounts the skill's own list of six; noted, not fixed.
- Regenerating this repo's own CLAUDE.md routing block, which lacks the `<!-- autopilot` marker that build's **Setup check** requires; noted, not fixed.

## Further Notes

### Where (HEAD e38126d)

- SKILL.md: argument hint :4; help table :26–45; routing block :74–92; setup cross-refs :60, :68; architecture :99, :111; charter :135; plan --auto :186, :193, :196; build checks :202–235 (setup check says "If either is missing" over three bullets, so fix it to "If any check fails"); build steps :237–249 numbered 6–10; Prove "go on to step 9" :239; arbiter "steps 7–10" :252, "plan step 3" :254; harden :286–287 numbered 11–12; run :293 ("build's setup check"), :297 ("`/autopilot charter` step 1"), :309 ("`harden` step 11"); Effort table :354–360.
- T3 guide: :34 (`ticket-weighting` "Assign effort"), :52 ("Weight selects effort … existing effort table"), :76 ("step 6 of `/autopilot run`").
- README: :58 (`--effort`), :52 ("Two options" over five bullets), :135 ("step 0").
- fable-prompt-engine SKILL.md (outside the repo, not in git): front door step 1 restates the setup check; step 2's sentence beginning "a draft from the user's goals" is a fragment.
- Tests: tests/test_skills.py :55, :61, :79, :85, :104, :106, :125, :130, :140, :186, :191.

### Decision list (pending owner)

- **D1. Delete `--effort lite|standard|heavy`; ticket weight is the only input, no run override; Lite and Standard run the same build, merge gate included.** ➡️ Yes. The flag is read only by a table that cites a missing step and skips the review the merge gate requires, and the weight already drives every real difference. If no: keep the flag as a run-level floor ("treat every ticket as at least X"), rewrite the Lite row by step name, and make it keep the independent review.

### Dependencies on other candidates

- **None blocking.** This is a prefactor: it gives the steps that candidates 2–5 edit stable names, and replaces the literal-split tests their changes would otherwise break. Landing it first is recommended.
- **Candidate 1 (`role-policy`):** the roles-exist check waits on one role list. The T3 guide's weight→review-route sentence stays where it is; if candidate 1 moves it into a role policy, it should cite `## Ticket weight` rather than redefine weight.
- **Candidate 2 (`ask-module`):** this spec deletes `test_missing_setup_asks_then_runs_it` and the `--auto` no-wait sentence assertion; candidate 2 should add its own contract test for the Ask module.
- **Candidate 5 (`verify-lifecycle`):** it rewrites **Verify-skill check** and **Verify map**. Whichever lands second rebases the citations; the resolver test will name any that dangle.

## Glossary and ADR proposals

- **Ticket weight**: Lite, Standard or Heavy, recorded on each ready ticket with a one-line reason; Heavy adds DESIGN-IT-TWICE and an interrogation to the independent review. _Avoid_: effort (that is a route's reasoning setting).
- **Step name**: not a glossary term (a writing convention, not domain language); it goes in CLAUDE.md "Working in this repo".
- No ADR. Deleting `--effort` is cheap to reverse, so it fails domain-modeling's hard-to-reverse test; D1 is recorded on the decision list and in the commit message instead.

## Owner decisions (2026-12-03)

The owner accepted every recommended answer on this spec's decision list. Items marked `(pending owner)` are settled as recommended.

## Build record

| Ticket | Role | Route | Round | Base | Dispatch key | Task | Candidate | Result |
|---|---|---|---|---|---|---|---|---|
| 01 | builder | codex gpt-6.2-sol medium | 1 | f553f41 | named-steps-01-r1 | named-steps-01-r1 (T3) | 5726b78 | merged, 79 passed |
| 02 | TDD worker | codex gpt-6.2-sol medium | 1 | d08a605 | named-steps-02-tdd-r1 | named-steps-02-tdd-r1 (T3) | 7dbab2e | 5 red as intended |
| 02 | builder | codex gpt-6.2-sol medium | 1 | 7dbab2e + 3d596a4 | named-steps-02-build-r1 | named-steps-02-build-r1 (T3) | c8d4826 | merged, 84 passed, tests/ untouched |
| 03 b1 | TDD worker | claude sonnet (run override) | 1 | 0ddcfcb | native Agent | a54e33e552775f549 | 4b1db04 | 1 red as intended |
| 03 b1 | builder | codex gpt-6.2-sol medium | 1 | 4b1db04 | named-steps-03-b1-build-r1 | named-steps-03-b1-build-r1 (T3) | b5d346e | green, 85 passed, tests/ untouched |
| 03 b2 | TDD worker | claude sonnet (run override) | 1 | b5d346e | native Agent | a79b1f9e824a0fcc6 | 714c2f2 | red: `--auto` undocumented in README |
| 03 b2 | builder | codex gpt-6.2-sol medium | 1 | 714c2f2 | named-steps-03-b2-build-r1 | named-steps-03-b2-build-r1 (T3) | cce1afe | merged, 86 passed, tests/ untouched |
| 04 | TDD worker (test-only ticket) | claude sonnet (run override) | 1 | 9a00cc4 | native Agent | a7ba4f95e20632fe1 | 49a985f | merged, 91 passed + 1 xfail |
| 05 b1 | TDD worker | claude sonnet (run override) | 1 | 956aa21 | native Agent | a583cf9c2eadc69d8 | 2096a3a | 2 red as intended |
| 05 b1 | builder | codex gpt-6.2-sol medium | 1 | 2096a3a | named-steps-05-b1-build-r1 | named-steps-05-b1-build-r1 (T3) | f4c1d31 | green, 93 passed, tests/ untouched |
| 05 b2 | TDD worker | claude sonnet (run override) | 1 | f4c1d31 | native Agent | ae48ee53c013e4e64 | 396afa3 | 2 red as intended |
| 05 b2 | builder | codex gpt-6.2-sol medium | 1 | 396afa3 | named-steps-05-b2-build-r1 | named-steps-05-b2-build-r1 (T3) | e77fc4f | green, 95 passed, tests/ untouched; engine diff in ticket |
| 05 b3 | TDD worker | claude sonnet (run override) | 1 | e77fc4f | native Agent | a6cb42793e584178c | ae50c22 | 2 red as intended |
| 05 b3 | builder | codex gpt-6.2-sol medium | 1 | ae50c22 | named-steps-05-b3-build-r1 | named-steps-05-b3-build-r1 (T3) | 0d28e68 | merged, 97 passed, tests/ untouched |
| review fix | TDD worker | claude sonnet (run override) | 1 | 8cc3ece | native Agent | a7c86f12251842f4a | 70e47a8 | 3 red as intended |
| review fix | builder | codex gpt-6.2-sol medium | 1 | 70e47a8 | named-steps-fix-build-r1 | named-steps-fix-build-r1 (T3) | none | stopped: comment test also matched the charter template's intended placeholders (test bug, back to TDD worker) |
| review fix | TDD worker | claude sonnet (run override) | 2 | 70e47a8 | native Agent | aa82e1c9f607f599a | ff007d5 | comment test ignores fenced blocks; 3 red as intended |
| review fix | builder | codex gpt-6.2-sol medium | 2 | ff007d5 | named-steps-fix-build-r2 | named-steps-fix-build-r2 (T3) | 24a0deb | merged, 102 passed, tests/ untouched |
| PR #7 | independent review | claude sonnet-5-5 high | 1 | f553f41...063810f | pr7-independent-review-r1 | pr7-independent-review-r1 (T3) | 063810f | changes requested (4 findings) |
| PR #7 | arbiter | claude opus | 1 | 063810f | native Agent | ad9299a5d31748a87 | | continue (fixer round 2/5): fix 1–4; spec's disposition table governs over ticket 04's prose; reject per-step skip notes and 'pins exact words'; defer regex/citation-list cleanup to review-debt |
| PR #7 fix 2 | TDD worker | claude sonnet (run override) | 2 | ad515d0 | native Agent | ad05a0e89bb4b38c7 | f15d0f2 | dropped 4 asserts + 1 test per disposition table; 7 red as intended |
| PR #7 fix 2 | builder | codex gpt-6.2-sol medium | 2 | f15d0f2 | pr7-fix2-build-r1 | pr7-fix2-build-r1 (T3) | none | stopped: README row selector couldn't match the requested label (test bug) |
| PR #7 fix 2 | TDD worker | claude sonnet (run override) | 2 | f15d0f2 | native Agent | ac9ce312b16604773 | 5402cb2 | selector fixed; same 7 red |
| PR #7 fix 2 | builder | codex gpt-6.2-sol medium | 2 | 5402cb2 | pr7-fix2-build-r2 | pr7-fix2-build-r2 (T3) | b1553b8 | merged, 108 passed, tests/ untouched |
| PR #7 | independent review (recheck) | claude sonnet-5-5 high | 2 | f553f41...57da10a | pr7-independent-review-r2 | pr7-independent-review-r2 (T3) | 57da10a | clean |
| PR #7 | merge gate | orchestrator | — | 57da10a | — | — | 255b3ea | merged: review clean at head, 108 passed locally, Prove off, /cso n/a |

## Comments

- 2026-12-03, triage:

> *This was generated by AI during triage.*

Resolved: shipped in PR #7 into `autopilot/t3-routing-followups`; every ticket is resolved or wontfix. The stale `ready-for-agent` line was corrected at the owner's approval.
