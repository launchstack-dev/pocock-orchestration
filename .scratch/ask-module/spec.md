# Spec: one Ask module for every question

**Status:** resolved via PR #11
**Source:** architecture candidate 2 (`ask-module`), planned with `/autopilot plan --auto-grill` against HEAD e38126d.

## Problem Statement

The owner can't tell, from reading `skills/autopilot/SKILL.md`, who answers a given question, where an unanswered one goes, or what it looks like when it gets there.

- **The rule lives in two places.** Build asks four attended questions with AskUserQuestion (setup check :207, stale verify map :219, untriaged work :229, missing edges :233). Run step 4 (:313) overrides all four at once: "Any AskUserQuestion that `build` or `plan` would ask … is answered by the charter's Autonomy tier". Every new question has to be remembered at its call site and again in run step 4. Run's first turn (:293) also says a missing setup "stop[s] and report[s], because setup is attended", which contradicts step 4 answering the setup question by tier.
- **The tiers don't cover build's questions.** The charter's Autonomy lines (:147-153) list planning topics (naming, seams, pricing, live actions). None of them is "the verify map is stale" or "these issues are untriaged", so "answered by the charter's Autonomy tier" has no defined result for them.
- **"Decision list" is used 11 times and defined nowhere.** Only run step 4 says where it lives (the parent issue's status comments). Its entry format is never given. run-guard.sh:26 tells a blocked agent to "put it on the decision list with the exact command and a recommended answer", and the closing list (:316) groups human decisions, hard-stop commands and returns. Nothing says how one entry is told apart from another, how the user answers, or how a resumed run reads the answer back. The `returned` ✗/👍 is processed only on a run's first turn (:293).
- **"Arbiter" names six jobs:** build's continue/park/scrap (:251), the `--auto-grill` approver (:167), the panel's answerer (:188), grilling's closing confirmation and the `/design-shotgun` pick under `--auto` (:184, :193), T3's disputed-finding resolver (T3.md:5, :62), and run step 6's ruling on a disputed acceptance check (:316). GLOSSARY.md defines it as "the role that resolves disputed judgments", which fits two of the six.
- **Pack skills' own questions have no unattended rule.** gstack skills under `plan --auto` (`/plan-design-review`, `/plan-eng-review`) have their own question protocol. Without `SESSION_KIND: spawned` they treat the session as interactive "however automated it looks" (gstack preamble, Tool resolution item 1) and call AskUserQuestion, which nobody answers. Build sets `GSTACK_SESSION_KIND=spawned` (:200) and `plan --auto` doesn't.

## Solution

One section of SKILL.md, **Ask**, holds the whole rule. A call site says `ask: <question> (recommended: <answer>)` and what each answer does. Ask decides who answers:

- **Attended:** AskUserQuestion, once.
- **Unattended:** the charter's Autonomy tier. `agent` accepts the recommended answer, `panel` runs the red team and the arbiter, `returned` runs the panel and records a redo, and `human` posts one decision-list entry at the parent in a defined format, so only the work that depends on it waits.

The same section defines the **decision list** (where it lives, one entry format, how replies are read back each turn) and the **arbiter**: one interface with six callers. Every other mention points to these definitions and doesn't restate them.

## User Stories

1. As the owner, I want one place in SKILL.md that says who answers a question, so that I can predict what an unattended run does without cross-reading build and run.
2. As the owner, I want a new question added to `build` or `plan` to be correct attended and unattended from its call site alone, so that I can't forget the run-step override.
3. As the owner, I want every question to carry a recommended answer with a one-line reason, so that I can approve it with 👍.
4. As the owner, I want every open decision on the parent issue in one format, so that I can scan them, answer them and see what each one holds up.
5. As the owner, I want a hard stop the guard blocked to appear as a decision-list entry with its exact command, so that the closing list gives me commands I can copy.
6. As the owner, I want my reply on an entry to be picked up on the run's next turn, not only when a new run starts, so that answering unblocks work promptly.
7. As the owner, I want a ✗ on a `returned` entry to move its redo ticket to `ready-for-agent`, and a 👍 to close it, so that a return costs one reply.
8. As the run lead after compaction, I want the decision list's state to come from the parent's comments, so that I don't post the same question twice or lose an answer.
9. As the run lead, I want questions from subagents to come back in their results and get posted once by me, so that entries aren't duplicated across concurrent units.
10. As the run lead, I want a question that no Autonomy line covers to have a defined tier, so that I don't improvise one.
11. As the run lead, I want questions whose answer is an attended command (setup, triage, charter) always to go to the human tier, so that I never run an attended command unattended.
12. As a planner under `plan --auto`, I want gstack skills' questions handled by gstack's own spawned mode, with only the irreversible ones and those above agent tier coming back to Ask, so that `/plan-eng-review` doesn't stall on AskUserQuestion.
13. As a planner under `--auto-grill` with no charter, I want a fixed default policy, so that the attended flag behaves the same in every repo.
14. As the owner, I want the arbiter to be one thing with one input and output shape, so that "the arbiter decided" means the same in a build report, a plan and a run status.
15. As the owner, I want an arbiter ruling to carry a confidence, so that a low-confidence ruling on something hard to reverse comes to me (the charter's `escalate` line) wherever the arbiter is used.
16. As a T3 orchestrator, I want disputed review findings to go to the same arbiter with the same inputs, so that routing the `arbiter` role covers every arbiter job.
17. As a maintainer, I want a test that fails when AskUserQuestion appears outside the Ask section, so that call sites can't bypass the module again.
18. As a maintainer, I want a test that the decision-list entry format is defined once and that run-guard's message points to the decision list, so that the format can't fork.
19. As a maintainer, I want the arbiter defined once and each caller to name it, so that a seventh job reuses the interface.
20. As a maintainer, I want SKILL.md not to grow from this change beyond the format block, so that every autopilot load doesn't pay for it.
21. As the owner reading a decision written before this format, I want it still read, so that runs already in flight in other repos keep working.

## Implementation Decisions

### The Ask module

- **Module:** a new `## Ask` section in `skills/autopilot/SKILL.md`, placed with the other cross-cutting sections (before `## Models`). Its first line says why it's autopilot's own: no pack decides who answers when the user isn't there. gstack's spawned mode and grilling's recommended-answer format are used inside it. Whether it joins the own-rules list is D1.
- **Interface** (everything a call site must know): `ask: <question> (recommended: <answer>: <reason>)`, plus what each answer does at the call site. Call sites never name AskUserQuestion, the tiers or the decision list. A call site may add `no reply: <action>` when the attended default differs. Only the stale-verify-map question uses this today, so its current behavior is kept.
- **Implementation** (hidden behind the interface):
  - **Attended or unattended.** Unattended under `/autopilot run`, `plan --auto`, `--auto-grill`, and in any subagent whose brief says unattended. Attended otherwise. Every subagent brief says which (this replaces run step 3's "no-questions rule" sentence).
  - **Attended:** AskUserQuestion, once, recommended option first.
  - **Unattended, tier selection:** match the question against the charter's Autonomy lines in the order human, returned, panel, agent. A question no line matches is `agent`. A question whose answer is an attended command (setup, triage, charter) is `human` whatever the charter says. With no charter, every unattended question is `human` (today's rule at :295). With `--auto-grill` and no charter, see D2.
  - **Tier semantics** move here verbatim from `plan --auto` (:187-190), and `plan --auto` keeps only a pointer:
    - `agent` takes the recommended answer and records it where the step records decisions: ADR or glossary for grilling, the build report otherwise.
    - `panel`, `returned`, `human` as today.
    - The attended rule "a new seam always goes to you" stays with `--auto-grill`, and the `plan --auto` override of it (:192) becomes part of tier selection.
  - **Subagents** return their asks in their result. The lead posts human-tier entries, so each is posted once (today's :310 rule, generalized).
  - **gstack skills, unattended,** run with `GSTACK_SESSION_KIND=spawned`, as build already sets it. gstack then takes its own recommended options, records them in its completion report, and leaves consent, destructive or irreversible choices as pending gate items. Each pending item is an ask. Each auto-pick on a topic the charter puts above `agent` is re-asked through Ask. (Accepted by the planner: this reuses the pack's own unattended mode instead of autopilot prose, and the recheck keeps the charter's panel topics.)
- **Seam:** the attended/unattended split already exists, spread over plan step 1, `plan --auto` and run step 4. Ask collects it. Two adapters (AskUserQuestion; the tier router) means a real seam, not a hypothetical one. This deepens an existing seam and doesn't create a new one.

### Call sites converted

- **Build:** setup check (:207, recommended: run setup), stale verify map (:219, recommended: refresh; no reply: build with the current map, as today), untriaged work (:229, recommended: run triage), missing edges (:233, recommended: re-slice). Unattended, setup and triage resolve to `human` (attended commands). Missing edges match the "ticket slicing" line, so `panel` by default. The stale map matches no line, so `agent`, which refreshes. Under a run, a missing setup becomes a human entry, nothing is takeable, and the run stops. That is today's :293 behavior, now derived instead of restated.
- **Setup:** pack install (:56) and run-guard registration (:61) become asks. Setup is always attended, so behavior is unchanged.
- **Plan:**
  - Step 1's `--auto-grill` (:167) points to Ask.
  - `plan --auto`'s "Nothing in `--auto` waits" paragraph (:184) keeps its list of covered skills and says each is an ask.
  - The `/design-shotgun` pick (:193) is an ask (core UX flow, so `panel`), with every variant linked from the answer.
  - Grilling's closing "shared understanding" confirmation is an arbiter call against the charter.
  - Wayfinder (:194): "get the same tiers" becomes "are asks". The override of wayfinder's human rule and the `## Notes` note stay.
- **Run:**
  - Step 4 (:313) shrinks to one line: questions go through Ask.
  - :299 "never asks with AskUserQuestion" is deleted, because Ask's unattended rule covers it.
  - Step 3's brief sentence (:310) is replaced by "the brief says unattended".
- **flows** `SKILL.md:55`: "Under `/autopilot plan --auto`, the charter's Autonomy tiers answer instead" becomes "Unattended, these are asks (autopilot's Ask)".
- **T3.md:56:** "return unresolved human decisions" becomes "return its asks; the orchestrator posts human-tier entries". T3.md:68's "outstanding decisions" checkpoint records open entry ids.

### The decision list

- **Location:** comments on the parent. That is the charter's `## Parent`. With no charter, it is the issue or spec the command was given (today's :295 "first named spec"). An attended session with neither prints the list at its end. A local tracker uses the issue file's `## Comments` (docs/agents/issue-tracker.md).
- **Entry format,** one comment per entry, defined once in Ask. It reuses grilling's ➡️ marker and the owner's 👍 convention:

  ```markdown
  **D<n> · <human | returned | hard stop>** · waits: <tickets or branch, or "nothing">
  <the question, one or two lines>
  ➡️ <recommended answer>: <one-line reason>
  `<exact command>`   <!-- hard stop only -->
  Reply 👍 to accept, or write your answer (✗ on a returned entry starts its redo).
  ```

- **Ids:** `D<n>` counts up per parent. Before posting, the poster reads the parent and skips a question already open there. That covers duplicates after compaction or a resume.
- **Read-back:** run step 1 (Reload state) reads replies on open entries every turn:
  - an answer settles the entry (post `Settled D<n>: <answer>`) and unblocks what waited;
  - ✗ on a returned entry moves its redo ticket to `ready-for-agent`, and 👍 closes it. This moves today's first-turn-only return processing (:293) into step 1;
  - a reply the lead can't map to an answer leaves the entry open, and the lead says what it couldn't read;
  - entries written before this format are read as free text.
- **Producers** all post an entry and stop restating the format:
  - human-tier asks;
  - returned decisions (the return label at :314 is a follow-up comment on that entry);
  - hard stops (run-guard's message);
  - parked units (:311) and parked PRs (build's park);
  - reflect/correct proposals (:309);
  - the missing-`acceptance.json` PR (:297).
- **Consumers:**
  - run step 5's "waiting on the user" and step 6's closing list are the open entries, grouped by kind: human decisions, then hard-stop commands, then returns. Owner checks still come from `acceptance.json`;
  - the build report's "decisions waiting on the user" (:277) is the same list.
- **run-guard.sh:26:** the message says "post a hard-stop entry on the decision list (autopilot SKILL.md, Ask) with this exact command and a recommended answer". The exit code and patterns are unchanged.

### The arbiter: one interface, six callers

- **Interface:** a fresh agent (Models: the arbiter) gets the question, the options with the recommended one marked, and the evidence. It does not get the asker's reasoning. It returns one option, a one-line reason, and a confidence of high or low. When confidence is low and the decision is hard to reverse, the ruling becomes a human-tier ask. That is the charter's existing `escalate` line, which stays in the template and now applies at every caller.
- **Callers,** each named at its site with its options and evidence:

  | Caller | Options | Evidence |
  |---|---|---|
  | Panel tier | the recommended answer or the red team's alternative | charter, question, objections |
  | `--auto-grill` approval | approve, or send to human | the draft and the charter or default policy |
  | Grilling's closing confirmation | the frontier is empty, or name the open branch | charter and design tree |
  | Build's failed check (:251) | continue, park, scrap | spec, tickets, every round's findings; park posts a decision-list entry |
  | T3 disputed finding (T3.md:5, :62) | uphold, dismiss | the finding, the builder's rebuttal, base and candidate SHAs |
  | Run step 6 disputed acceptance check | holds, red | charter, measure, check, verifier's objection |

- **Why one interface, not distinct names** (accepted by the planner): routes.md already routes one `arbiter` role, GLOSSARY.md has one term, and the Models table gives every arbiter job `opus`. Distinct names would add five terms and up to five route rows for one behavior. The deletion test applies: delete the interface and the inputs/outputs reappear at six call sites.
- **Build keeps** its 5-fixer cap and its scrap rule. Only the call shape changes.

### Size

- **Target:** SKILL.md grows by no more than about 12 lines net. The decision-list block is new, and the tier semantics, run step 4, :299 and the four AskUserQuestion sentences shrink or move.
- **Check:** each ticket's PR states the before and after `wc -l`.

## Testing Decisions

- **What a good test looks like here:** these are structure invariants of prose files, not phrases. Assert that a thing is defined once and cited where used, so wording can change freely (in line with candidate 6). Prior art is `tests/test_skills.py` (section splitting via `section()`) and `tests/test_run_guard.py` (runs the hook with a JSON payload).
- **New tests:**
  - AskUserQuestion appears in SKILL.md only inside `## Ask`.
  - Every `ask:` call site carries `(recommended:`.
  - The decision-list entry template appears exactly once, inside `## Ask`.
  - The arbiter's bold definition appears once, and the build, plan and run sections each mention the arbiter.
  - run-guard's blocked-command stderr mentions the decision list (one new assertion in `test_run_guard.py` on an existing blocked case).
- **Tests updated:**
  - `test_missing_setup_asks_then_runs_it` asserts an `ask:` with a recommended answer in build's preflight instead of the literal AskUserQuestion.
  - `test_setup_installs_packs_first_with_one_approval`: same change.
  - `test_plan_auto_never_waits_for_the_user` keeps its per-skill coverage check, which now asserts each skill is named in `plan --auto` and that the section points to Ask.
- **Manual proof, recorded in each PR:**
  - a walk-through of build's four questions under `run` with the default charter, showing which tier each resolves to and why;
  - one sample decision-list entry of each kind (human, returned, hard stop).
- **Gate:** `python3 -m pytest -q` (76 passing at HEAD e38126d) stays green.
- **No deployed-only boundaries.**

## Out of Scope

- Changing what the hard stops are (candidate 3), the role routes or the Models table rows (candidate 1), the acceptance runner (candidate 4), and moving the stale-verify-map check into `/autopilot verify` (candidate 5).
- Renaming step-number references (candidate 6).
- Any script to post or parse entries. Prose plus the tracker's comments is enough. Revisit only if a run double-posts or loses an answer in practice.
- pstack's `show-me-your-work` decision trail. It is left as is, and nothing here depends on it.
- The charter template's tier topics, which stay the owner's content. The `escalate` line is unchanged.

## Further Notes

### Design tree (grill-with-docs, `--auto-grill`; accepted by the planner unless marked)

1. **Collect the attended/unattended split into one section?** Yes. It already exists in three places.
2. **Call site passes a tier, or Ask classifies against the charter?** Ask classifies. A hard-coded tier wouldn't see charter edits. Call sites pass only the recommended answer.
3. **Tier for an unmatched question?** `agent`. The `human` line already catches anything irreversible, and "an empty human list means agents make every planning call" (:158) shows the charter's agent-first stance.
4. **Attended commands (setup, triage, charter) under a run?** Always `human`. This resolves the :293 vs :313 contradiction in favor of :293.
5. **Stale-map attended no-reply default?** Keep "build with the current map". The `no reply:` clause lives at the call site.
6. **gstack questions unattended?** Spawned mode, plus a recheck of above-agent topics.
7. **Decision-list location and format?** As above.
8. **Process replies each turn or only on the first turn?** Each turn, in Reload state.
9. **Arbiter: distinct names or one interface?** One interface.
10. **Own-rules list?** D1 (pending owner).
11. **`--auto-grill` default policy without a charter?** D2 (pending owner).

### plan-eng-review applied (unattended; recommended answers taken)

- **Scope:** about 10 files touched (SKILL.md, T3.md, flows/SKILL.md, run-guard.sh, two test files, GLOSSARY.md, a new ADR, CLAUDE.md, README.md). No new scripts or services. Each non-SKILL file changes 1–5 lines. The smaller arrangement would drop ticket 05 (own-rules lists), but it is held anyway by D1, so the original arrangement is kept.
- **Architecture:** one realistic failure per new path:
  - Duplicate entries after compaction: read-before-post rule.
  - A free-text reply the lead misreads: unclear replies leave the entry open.
  - A gstack auto-pick that changes the data model: the recheck re-asks above-agent topics.
  - A T3 Codex child that doesn't know Ask: the brief says unattended and names SKILL.md.
- **Code quality:** removes the run-step-4 duplication and the 11 undefined uses. The one new block is the entry format.
- **Tests:** covered above. Coverage is by structure, because behavior is model-followed prose.
- **Performance:** the token cost of loading SKILL.md stays flat or nearly so (see Size).

### Dependencies on other candidates

- **Depends on candidate 1 (`role-policy`):** the arbiter stays one role route. If candidate 1 rewrites the Models table, the "`plan --auto` red team and panel arbiter" row becomes "red team" and the arbiter row covers every caller. This spec doesn't edit the table.
- **Depends on candidate 3 (`hard-stops`):** run-guard.sh:26's message is edited by both. Whichever lands second rebases the one line. The hard-stop entry kind defined here is what candidate 3's single definition should point to.
- **Depends on candidate 4 (`acceptance-runner`):** run step 6's disputed-check ruling uses the arbiter interface. If candidate 4 moves the closing check into `bin/acceptance`, the arbiter call stays in prose at step 6.
- **Depends on candidate 5 (`verify-lifecycle`):** if the stale-map check moves into `/autopilot verify`, its `ask:` call moves with it unchanged.
- **Depends on candidate 6 (`named-steps`):** Ask is cited by name ("Ask"), never by step number. Candidate 6's consistency-test style is the model for the tests here. Merge order between the two only causes text conflicts.

## Decision list

**D1 · human** · waits: ticket 05
Ask becomes one of autopilot's own rules, replacing the separate "arbiter" and "charter and panel" entries in SKILL.md:10, CLAUDE.md's "Working in this repo" list and README:9.
➡️ Yes: no pack decides who answers when the user is absent. gstack's spawned mode and grilling's format are used inside it, not duplicated, and the own-rules list gets shorter. (This touches the CLAUDE.md rule "add a rule to SKILL.md only when no pack skill does the job".)
Reply 👍 to accept, or write your answer.

**D2 · human** · waits: nothing (ticket 02 builds the recommendation; a ✗ is a one-line revert)
`--auto-grill` with no charter sends to the human: a new seam, deleting an owner-facing command or flag, or contradicting an ADR or the repo's CLAUDE.md. The arbiter approves every other draft or sends it to the human. Today only a new seam goes to the human.
➡️ Yes: this is the policy the owner wrote for this planning run, and widening what reaches the human is the safe direction. (This changes what an owner-facing flag sends to the owner.)
Reply 👍 to accept, or write your answer.

## Glossary and ADR proposals

- **Ask:** the one rule for putting a question to whoever answers it. Attended, that is the user via AskUserQuestion. Unattended, it is the charter's Autonomy tier. Every ask carries a recommended answer.
- **Attended / Unattended:** whether a user started this command and is answering. Unattended is `/autopilot run`, `plan --auto`, `--auto-grill`, or a brief that says so.
- **Autonomy tier:** `agent`, `panel`, `returned` or `human`, the charter line that answers an unattended ask.
- **Decision list:** the open decision entries on the parent issue, one comment each, in Ask's format. Replies settle them.
- **Arbiter (redefined):** a fresh agent that picks one option for a question from the evidence, without the asker's reasoning, returning the option, a reason and a confidence. Its callers are the panel, `--auto-grill`, grilling's close, build's failed checks, disputed review findings and disputed acceptance checks. _Avoid:_ panel judge, fix judge.
- **ADR-0002 (draft), "The arbiter is one interface with many callers":** We considered distinct names for its jobs (fix arbiter, panel judge, check ruler) and chose one interface: a question, options with one recommended, and evidence in; an option, a reason and a confidence out. One role route and one model row cover them all, and a low-confidence, hard-to-reverse ruling escalates to the human the same way everywhere. Reopen only if one job needs a different model or route than the others.

## Owner decisions (2026-12-03)

The owner accepted every recommended answer on this spec's decision list. Items marked `(pending owner)` are settled as recommended.

## Build record

| Ticket | Role | Route | Base | Dispatch | Candidate | Result |
|---|---|---|---|---|---|---|
| 01 b1 | TDD worker | claude sonnet | 1b01617 | native Agent | 32dfb15 | 4 red as intended |
| 01 b1 | builder | codex gpt-6.2-sol medium | 32dfb15 | ask-module-01-b1-build-r1 (T3) | f0324bc | green, 191; SKILL.md 363→380 |
| 01 b2 | TDD worker | claude sonnet | f0324bc | native Agent | 4cbc050 | 6 red as intended |
| 01 b2 | builder | codex gpt-6.2-sol medium | 4cbc050 | ask-module-01-b2-build-r1 (T3) | 8fa1e57 | green, 197; 380→378; re-added a superseded stale-map ask |
| 01 fix | orchestrator | session | 8fa1e57 | direct | 86ca456 | stale-map ask dropped (verify-lifecycle supersedes); merged, 197 |
| 03 | TDD worker | claude sonnet | 297e9fb | native Agent | 9bd3d79 | 5 red as intended |
| 03 | builder | codex gpt-6.2-sol medium | 9bd3d79 | ask-module-03-build-r1 (T3) | aa0dbf7 | merged, 201; 378→377 |
| 02 | TDD worker | claude sonnet | 297e9fb | native Agent | 384798d | 4 red as intended |
| 02 | builder | codex gpt-6.2-sol medium | 384798d | ask-module-02-build-r1 (T3) | 2661ac1 | merged 385a571 (conflicts with 03 resolved; new-seam rule restored), 206 |
| 04 | TDD worker | claude sonnet | 297e9fb | native Agent | 61bc78b | 4 red as intended |
| 04 | builder | codex gpt-6.2-sol medium | 61bc78b | ask-module-04-build-r1 (T3) | ce0e1a7 | merged 9bd9fbe (conflicts with 02/03 resolved), 211; ADR 0003 |
| 05 | orchestrator (Lite) | session | 9bd9fbe | direct, test-first | 54a9d5c | 212; README has no own-rules list since role-policy |
| review fix r1–r4 | orchestrator | session | 54a9d5c | direct | 47d7e2e | four fixer rounds of five; 213 passed |
| recheck r4 | independent code review | claude claude-sonnet-5-5 | 0bd0a77 | pr11-recheck-r4 (T3) | 47d7e2e | CLEAN; PR #11 merged as 645b19b |

## Comments

- 2026-12-03, triage:

> *This was generated by AI during triage.*

Resolved: shipped in PR #11 into `autopilot/t3-routing-followups`; every ticket is resolved or wontfix. The stale `ready-for-agent` line was corrected at the owner's approval.
