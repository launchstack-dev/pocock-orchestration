# Undeclared decisions in past runs (2026-12-04)

Research for `.scratch/decision-sizing/issues/05-measure-undeclared-decisions.md` (spec: `.scratch/decision-sizing/spec.md`, **Two measurements, no rules**, story 31). Run `pocock-orchestration-2026-12-04-1733`. It measures and builds no detector.

**Result:** 51 changes of the four kinds across four merged tickets. 48 have a decision record and 3 do not (6%). All 3 are in the product repo's payment code, and one quietly amends a recorded decision. 12 of the 48 were recorded only after the fact, by the builder, in the same PR.

## Method

1. **Sample.** I picked four merged tickets by hand: two from a product-code run and two from this repo's skill-and-script runs. I chose tickets whose diffs were likely to hold the measured kinds (a migration, new routes, a new script with a CLI and a file format). The unit is the merged PR that carries the ticket, read as the net diff from the PR's base to its squash commit. Four is a small sample. It is chosen, not random, and it leans toward heavily planned tickets (see **What the method could not see**).
2. **List.** For each diff I listed every change to:
   - **persisted shape:** columns, stored values and their vocabulary, data files, and metadata written to an outside system;
   - **cross-module interfaces:** an exported function whose signature or failure behavior other modules depend on, a page's loader props, a caller-to-script contract;
   - **dependencies:** packages, runtimes, outside services and their configuration (a Stripe price, another tool's hook file);
   - **public contracts:** HTTP routes, request and response bodies, error codes, webhook handling, CLI arguments, output formats, exit codes.

   Test-only infrastructure was left out. Changes made and reverted within the PR were left out too, because the net diff doesn't show them.
3. **Match.** Each change is **declared** if a record written outside the code says what was decided: an ADR, a glossary entry, a spec or ticket body, a ticket comment or ruling, a decision-list or decision-trail entry (`D<n>`, panel table), a build-record row, or a review-debt ticket that lists the change. This is the set `skills/autopilot/SKILL.md` `## Ask` names as where answers are recorded, plus the planning documents. A commit message, a code comment or a setup runbook does not count. Those describe the code; they are not where an owner looks for decisions. A change is **undeclared** when no record says it.
4. **Timing.** A declared change is also marked **after the fact** when its only record was written by the builder in the same PR: an ADR amendment or an "As built" section, a build-record row, or a review-debt ticket that lists fixes already made.

One reader (this agent) did the classification, and nobody checked it.

## The four tickets

| # | Repo (visibility) | Ticket | PR / commit | Why picked |
|---|---|---|---|---|
| A | product repo A (private) | #47 (a one-time payment that unlocks one unit of the product), with its page twin #48 | PR #72, squash-merged | Product code: a migration, new API routes, webhook handling, an outside service (Stripe). Built in an autopilot-set-up repo with a committed charter. |
| B | product repo A (private) | #71 (a prepaid bundle of credits that a user buys and spends one at a time) | PR #74, squash-merged | Product code: a second migration on another table, a new route, an auth-config field, four review rounds that changed the design. Came from `/autopilot plan --auto`, with a 13-row decision trail on the ticket. |
| C | `orloworks/pocock-orchestration` (public) | hard-stops 01–03: the run guard owns the hard stops | PR #13, squash `1ef1ccd` | A script's CLI, exit codes, a stored marker-file format, and a contract with two harnesses' hook config. |
| D | `orloworks/pocock-orchestration` (public) | acceptance-runner 01–02: `bin/acceptance` decides when a run is done | PR #14, squash `aadfd40` | A new script whose output, exit codes and data-file format are read by other skills and by the `/goal` evaluator. |

For the private repo, changes are described by kind only, with no code, field names, route paths or prices.

## Changes and their records

### A. product repo A #47/#48 (PR #72): 17 changes, 15 declared, 2 undeclared

| # | Kind | Change | Record | Status |
|---|---|---|---|---|
| A1 | persisted | Adds a nullable column to the party table that records when the party was unlocked | #47 body; ADR-0018 | declared |
| A2 | persisted | Adds a second column recording which payment unlocked the party | lead's comment on #47, from the #71 plan; ADR-0018 amended | declared |
| A3 | persisted | Raises the default of the free-guest runtime setting from 0 | owner's answer on #42; #47 | declared |
| A4 | public contract | New host route that starts a Checkout for one party | #47; ADR-0018 | declared |
| A5 | public contract | New host route for the Checkout return, which unlocks before the webhook | #47; ADR-0018 | declared |
| A6 | public contract | The webhook handler also handles one-time payment events, and the live webhook needs one more event type | #47; ADR-0018 | declared |
| A7 | persisted (outside system) | The Checkout session carries the party and owner in its metadata | #47 | declared |
| A8 | persisted (outside system) | Deleting an unlocked party first marks the payment as used up, which refunds check | ADR-0018, amended in this PR | after the fact |
| A9 | public contract | New refusal errors (already unlocked; payments not set up, 503 with a message); every error body gains an optional message field | #47 (refusals and the 503 text) | declared |
| A10 | public contract | Checkout refuses once voting has closed or the closing time has passed | ADR-0018, amended in this PR | after the fact |
| A11 | public contract | A paid session that can never unlock is refunded, where #47 told the handler to acknowledge the event and record nothing | ADR-0018, amended in this PR, which says it goes beyond #47 | after the fact |
| A12 | public contract | The Remote's poll answer gains a flag that says the free limit is reached | #48 | declared |
| A13 | cross-module | The guest-limit function now takes the party's unlock state instead of its id | #47 (which says the function gives no limit for an unlocked party); ADR-0017 | declared |
| A14 | cross-module | The one delete function throws when Stripe fails, and its callers (retention) catch it | lead's comment on #47; ADR-0018 | declared |
| A15 | dependency | A new one-time Stripe price, created by the seed script | #47 | declared |
| A16 | public contract | The host's party answer gains two fields, one for its unlock state and one for whether it can be unlocked, and the read function now takes the time | commit message only | **undeclared** |
| A17 | dependency | Checkout refuses a Stripe price whose amount or currency differs from the one declared in code, so the live price and the code must be kept in step | commit message and the repo's setup runbook only | **undeclared** |

### B. product repo A #71 (PR #74): 11 changes, 10 declared, 1 undeclared

| # | Kind | Change | Record | Status |
|---|---|---|---|---|
| B1 | persisted | Adds a credit balance column to the user table, nullable rather than the ticket's default 0 | #71 body and decision trail Q1 and Q8; the nullable deviation in ADR-0019 "As built" | declared (deviation after the fact) |
| B2 | cross-module | The auth config declares the balance as a field no client can write | #71; decision trail Q8 | declared |
| B3 | persisted | The stored value recording what unlocked the party gains a second form for a credit spend | #71; decision trail Q1; ADR-0019 | declared |
| B4 | public contract | The Checkout route takes which offer (single or pack) | #71 (which says the route takes a choice of price); ADR-0019 "As built" names the shape | declared |
| B5 | public contract | New host route that spends a credit, with no Checkout | #71; ADR-0019 | declared |
| B6 | public contract | New 409 error for no credit to spend | #71 | declared |
| B7 | persisted (outside system) | The Checkout metadata also records the offer, and fulfilment treats a session as a pack if the metadata says so, even when its price's lookup key doesn't | review-round commit only. Decision trail Q9 and ADR-0019 both say pack size comes from the live session's price lookup key | **undeclared**, and it amends a recorded decision |
| B8 | dependency | A second one-time Stripe price for the pack | #71; ADR-0019 | declared |
| B9 | cross-module | The delete becomes compare-and-delete on the unlock value and retries, and the data-layer delete takes that value | ADR-0019 "As built", written in this PR | after the fact |
| B10 | public contract / cross-module | The host answers and the settings page loader carry the owner's balance | #71 (its section on the host API); #48's amendment | declared |
| B11 | public contract | Checkout also refuses a price that isn't one-time | #47 and #71 (prices declared non-recurring) | declared |

### C. pocock-orchestration hard-stops (PR #13): 11 changes, 11 declared

| # | Kind | Change | Record | Status |
|---|---|---|---|---|
| C1 | public contract | `run-guard.sh` gains `on`, `off` and `status` subcommands with their exit codes | spec, Interface and diagram | declared |
| C2 | persisted | The run marker holds the run id and its start time, and an empty legacy marker stays valid | spec | declared |
| C3 | public contract | Hook mode fails closed on a payload it cannot parse | spec, story 14 | declared |
| C4 | public contract | Hook mode reads the tool name and acts on shell calls only | spec build record, "review fix r1" row (named, no reason) | after the fact |
| C5 | public contract | A block message names its category, the run and the clearing command | spec, stories 4 and 9 | declared |
| C6 | public contract | The category set, including the new remote-data category | spec, Categories | declared |
| C7 | cross-module | `status` prints a `stops:` line that SKILL.md's Hard stops reads | spec | declared |
| C8 | dependency | Registration is checked against Claude's `settings.json` and Codex's `hooks.json` | spec; ticket 03 probe evidence | declared |
| C9 | cross-module | `off` with another run's id exits 1, because Stop trusts the exit | build-record row (the spec's diagram said only "untouched") | after the fact |
| C10 | cross-module | Setup checks Codex registration only when Codex is installed | build-record row | after the fact |
| C11 | public contract | The run id the guard's `on` and `off` take is launch's run id (repo folder name plus date), not the prompt slug; SKILL.md's run section says so | note on ticket 02 dated 2026-12-03 (run-launch D2), before the PR merged | declared |

### D. pocock-orchestration acceptance-runner (PR #14): 12 changes, 12 declared

| # | Kind | Change | Record | Status |
|---|---|---|---|---|
| D1 | public contract | New command `bin/acceptance <ref>` | spec | declared |
| D2 | persisted | `docs/agents/acceptance.json` changes from an array to an object with optional `setup` and per-check `timeout`, with no compatibility shim | spec A5 (the per-check `timeout` is A6) | declared |
| D3 | public contract | Fixed stdout table ending in one `verdict:` line | spec A7 | declared |
| D4 | public contract | Exit codes 0, 1 and 2 | spec A8 | declared |
| D5 | persisted | Validation narrowed: ids without whitespace, timeout capped at a day | review-debt 26 ("Fixed in PR #14") | after the fact |
| D6 | public contract | Checks run with `pipefail`, so a red command piped into another now reads red | review-debt 26 | after the fact |
| D7 | cross-module | Callers pass the full remote ref and run the runner in the background with an `exit=` log | review-debt 26 | after the fact |
| D8 | cross-module | A caller's SIGTERM or SIGHUP stops the check's process group and removes the checkout | review-debt 26 | after the fact |
| D9 | dependency | Python standard library only, not coreutils `timeout` | spec | declared |
| D10 | public contract | A PR that changes the acceptance list parks at the merge gate | spec, D2 | declared |
| D11 | cross-module | The `/goal` completion condition and T3.md's done record read the verdict line | spec, caller table | declared |
| D12 | public contract | Every check and the setup command run with `CI=true` in their environment unless already set | spec A6; ticket 01 | declared |

## Counts

| Ticket | Listed | Declared | of which after the fact | Undeclared |
|---|---|---|---|---|
| A (product) | 17 | 15 | 3 | 2 |
| B (product) | 11 | 10 | 2 | 1 |
| C (skill script) | 11 | 11 | 3 | 0 |
| D (skill script) | 12 | 12 | 4 | 0 |
| **Total** | **51** | **48** | **12** | **3** |

What the 3 undeclared changes have in common:

- All three are in product code, and all three were added by builders or in review rounds, not at planning time.
- None is a new table, a new dependency package or a new route. Planning caught all of those. Each one is a payload field or a rule for how the code reads an outside system.
- B7 is the only one that changes a recorded decision. It came in a fourth review round, and the ADR was amended in that same PR for a different point but not for this one.
- No sampled ticket added a package dependency.

## What the method could not see

- **Implicit contracts.** Only changes that show up as a named field, column, route, code or file were counted. Several kinds are invisible in a diff read this way:
  - payload shapes a page relies on without naming them;
  - ordering assumptions, for example that the data writes in one batch go in a fixed order. ADR-0019 happens to record this one, but a reader of the diff alone would not have found it;
  - the test suite's assumption that one browser spec runs after another because both set the same global setting. This was recorded in a commit message only, and it was left out as test infrastructure;
  - semantics that changed inside an unchanged signature.
- **Decisions reverted within the PR.** A net diff hides designs that were built and then replaced. In B, the delete went through three designs (a freeze, an expiring freeze, a stamped freeze) before compare-and-delete. In C, an advisory lock was added and then dropped. Each was a real decision, made and unmade with only commit-message records.
- **Behavior inside a declared category.** Pattern edits inside a guard category that already had a record, and threshold numbers inside a declared rule, were not counted as separate changes.
- **What counts as a record.** Counting the setup runbook as a record would make A17 declared. Not counting after-the-fact records would make 15 of 51 undeclared instead of 3. The headline depends on that line.
- **Sample bias.** All four tickets came from heavily planned work: a Heavy ticket with its own ADR, a ticket with a 13-row panel trail, and two specs with numbered interface sections. Lighter tickets would likely show more undeclared changes. So would repos with fewer ADRs: product repo B has 2 ADRs against product repo A's 18. Neither was sampled. This count is a floor for planned work, not a rate for all work.
- **Access.** GitHub's API timed out several times during the reading. Issue bodies and comments for product repo A #42, #47, #48 and #71 were read in full, but PR review threads were not. A decision recorded only in a PR review comment would be miscounted here as undeclared.
- **One unchecked reader.** The kind, the match and the status are one agent's judgment.

## Recommendation

**Against a detector rule for now.** Only 3 of 51 changes (6%) in planned work had no record, all small payload or outside-system rules from builder or review rounds, and this sample is a floor for planned work, not a rate for lighter work.
