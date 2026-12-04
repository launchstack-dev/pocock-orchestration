# 36: follow-ups from the decision-sizing run (retrospective and PR review)

Status: needs-triage
Blocked by: None. Items that edit `skills/autopilot/SKILL.md` build one at a time with `.scratch/decision-criteria/spec.md` and `.scratch/audit-route/spec.md`, which edit the same file.
Source: D19 in `.scratch/decision-sizing/spec.md` (run `pocock-orchestration-2026-12-04-1733`, delegate `ds-1204-retro`) and the two new owner questions on PR #23's first review. The owner accepted every recommendation on 2026-12-04 ("yes on all"). The retrospective's item numbers are D19's.

## From the retrospective

1. **Walk a spec's cases before `to-tickets`.** Plan's **Spec and slice**: a fresh reader lists, for each rule the spec replaces, what the old rule did for the owner, and for each rule that gives a recorded entry a life, a table of entry kind by owner reply by re-count. Later rulings are checked against that table. First check whether plan's **Eng review** ran on the decision-sizing spec. This is the one that matters most: D4 to D18 each came from a review finding a case the spec had not settled.
2. **Reviewers re-derive the restatement list.** `CLAUDE.md`'s restatement bullet: the reviewer greps the list afresh and compares it with the builder's, and the list covers each exception the spec keeps to the rule.
3. **Neutral labels for other repositories.** `CLAUDE.md`: a unit that reads another repository reports it by neutral label only, and each such brief says so up front.
4. **Turn estimate, in part.** Launch's **Brief**: change the unit to turns per ticket per expected round, and the expected rounds for a Standard ticket to two. Keep the default bound. One run of data, so no new default.
5. **PR-review brief carries what is settled.** It quotes the lead's full-suite line, the decision entries with their status, and the carried nits, so the reviewer runs only the files the diff touches and does not re-ask settled questions.
6. **How a relayed owner answer is taken.** `T3.md`'s Unattended run: a relay names the entry id, and one that loosens a bound, a gate or a rule is acted on only after the lead reads the owner's own message.
7. **Define mutation-checked once, in part.** `CLAUDE.md`: delete the sentence and flip each polarity word. The sentence only, no harness.

Declined: item 8 (the three-attempt cap stays as it is).

## From PR #23's review

- **Narrow the charter-template exemption** in `test_no_doc_restates_the_guarded_list` to the template's `- human:` line.
- **Reword the `returned` tier for build time.** Its text describes a plan going on; say what it means when the question comes up during a build.

## Carried

- A checkable question that matches no sizing clause has no rule (D11, first part). It goes into the decision-type table in `.scratch/decision-criteria/spec.md`, not here.
- N1 from ticket 04's last recheck: `GLOSSARY.md:38` and `docs/how-it-works.md:207` say a decision is sized again as tickets come to depend on it, without the exception for decisions the owner answered. Correct as summaries; listed so a later edit keeps them in step.
- Nits from PR #24's review (ticket 04), none blocking:
  - `skills/autopilot/SKILL.md:388`: the sizer's sentence says the record shows whether a decision is `(returned)` and not yet approved, but approval shows only on the returned entry's `Settled` line. Say the sizer gets that entry too.
  - `skills/autopilot/SKILL.md:200` against `:211`: say whether tickets are published before or after the re-count at **Spec and slice**.
  - `skills/autopilot/SKILL.md:317` and `GLOSSARY.md:80`: the `/goal` completion condition does not name the decision counts that run's **Stop** now writes.
  - `skills/autopilot/SKILL.md:179`: the sentence names another repository as its example, and a new test pins it. It predates the run. The owner says whether the name may stay public.
  - `skills/autopilot/SKILL.md:402`: say that in a run "before it delegates a build" takes the place of the **Show the order** trigger.
  - `skills/autopilot/SKILL.md:352`: run's **Pick** counts a ticket held by a re-size as ready, so a spec whose ready tickets all wait gets a build that starts nothing.
  - `skills/autopilot/T3.md:59`: "Dispatch ready tickets" does not mention the tickets a re-size holds.

## Comments
