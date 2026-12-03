# Prompt Patterns

Use these as building blocks. Adapt terms and sections to the user’s project.

## File-backed prompt skeleton

```markdown
# <Project / Task> — Autonomous <Mode> Run

This is a file-backed prompt for Claude Fable 5 / Claude Code.

## 0. Launch command

```text
/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. <parent>'s checklist is updated. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
```

Everything below the divider is the actual goal.

===================================================================

# Mission

<What to accomplish, why it matters, who the output is for, and what “good” enables.>

# Current theory

<The user’s starting summary. Treat as a hypothesis if repo evidence may disagree.>

# Prompt flex

This prompt is a strong starting hypothesis, not an infallible description. Trust repo evidence for current state, user intent for direction, and hard constraints for boundaries. Where they disagree, correct the prompt, log the correction, and continue.

# Ground-truth hierarchy

1. Safety and policy constraints.
2. User-stated hard constraints.
3. Repo files, tests, command output, and artifacts.
4. Official docs and primary sources.
5. Secondary sources.
6. Labeled inference.

# Load-bearing constraints

<Principles that must not be silently flexed.>

# Guardrails

<Allowed actions, disallowed actions, safety stops, logging, no-new-spending, privacy.>

# Autonomy protocol

<How to resolve uncertainty without asking, how to use tools, how to continue on failure.>

# Run state

<Where state lives so a new context window can resume: progress.md (prose notes), tests.json (JSON list with "passes": false), local git commits per verified increment if allowed. Startup ritual: pwd, read progress.md + tests.json + recent git log, run one end-to-end check, then continue.>

# Persistence and reporting

Please avoid stopping while you still owe work the user asked for. Be persistent and do not stop unless needed. If you notice yourself inviting the user to redirect you or offering to wait, instead proceed on the next part of the task.

Before reporting progress, audit each claim against a tool result from this session. Only report work you can point to evidence for.

The scope is the deliverable: don't quietly narrow, widen, or swap it. Report pre-existing bugs as follow-ups instead of fixing them, unless the requested behavior cannot work without the fix.

# Orchestration

<Only the delegations that pay: parallel independent research, noisy exploration, a fresh-context verifier against the spec every N increments.>

# Execution arc

<Phases with deliverables.>

# Deliverables

<Required and optional files/artifacts.>

# Definition of done

<Checklist that proves completion.>

Now <verb phrase>.
```



## Split `/goal` CLI output pattern

When the generated prompt uses a referenced file, always output both the file-save command and the `/goal` launcher.

````markdown
Run this from the repo root to create the prompt file:

```bash
mkdir -p prompts && cat > prompts/<slug>.md <<'FABLE_PROMPT_EOF'
# <Project / Task> — Autonomous Run

## 0. Launch command

```text
/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. <parent>'s checklist is updated. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
```

Everything below the divider is the actual goal.

===================================================================

# Mission

<full instructions>
FABLE_PROMPT_EOF
```

Then run this `/goal`:

```text
/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. <parent>'s checklist is updated. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
```
````

The two paths must match exactly. Do not output a split prompt without both commands.

## Prompt calibration section

```markdown
# Prompt calibration

Before producing main artifacts, calibrate this prompt against the highest-trust evidence.

Create `00-prompt-calibration.md` with:

1. Prompt assumptions accepted
2. Prompt assumptions corrected
3. Prompt assumptions downgraded
4. Prompt assumptions rejected
5. New evidence-discovered truths
6. Resulting review stance

Use the calibrated understanding for the rest of the run. Do not keep following a wrong assumption because it appears in this prompt.
```

## Safety-stop section

```markdown
# Safety-stop rule

Halt and surface a plan/diff, but do not execute, before any irreversible or real-world action:

- production deploys
- database migrations against real data
- destructive operations that are not clearly reversible
- sending real emails/messages/notifications
- public publishing
- payments, trades, purchases, or new paid services
- changing cloud infrastructure
- committing or pushing code unless explicitly requested
- exposing secrets, credentials, private data, or prohibited data

For a safety-stop, write:

- exact action you would take
- exact command/diff if applicable
- expected effect
- rollback plan
- why it is needed
- what can be done safely without it

Then stop.
```

## Evidence-over-vibes section

```markdown
# Evidence over vibes

Every claim about current state must trace to one of:

- a file path
- a command you ran
- a test output
- an artifact
- a source URL
- a measured result
- an explicitly labeled inference

Do not make unsupported claims sound certain. If evidence is missing, label the gap and continue with the safest useful plan.
```

## Autonomous uncertainty section

```markdown
# Handling uncertainty

Do not ask the user for clarification unless continuing would require a safety-stop action or input only the user can provide.

For every question you would normally ask:

1. inspect available evidence
2. run the smallest safe command or search that can clarify it
3. compare docs, code, tests, and artifacts
4. choose the most likely answer
5. label confidence as evidence-backed, likely inference, weak inference, unknown, or contradicted
6. continue
```

## Orchestration section

```markdown
# What orchestration means here

Name only the roles the run needs; Fable 5.2 delegates readily, so do not add a blanket "use subagents" instruction. If the harness is single-threaded, run the roles sequentially. Always keep the verifier separate from the builder (fresh context beats self-critique).

Roles:

1. Repo Auditor / Researcher — finds evidence.
2. Architect — abstracts system concepts.
3. Implementer / Planner — turns gaps into work.
4. Constraint Judge — checks hard principles.
5. Eval Skeptic — tries to disprove evidence and completion.
6. Completeness Critic — checks final artifacts against the definition of done.

Delegate only when work is independent, benefits from isolated context, or needs a fresh verifier.
```

## Review and goalset arc

Use only the phases whose artifact the end state needs; the full arc is for a deep repo review, not the default. Inside an autopilot repo, put review findings on the tracker (`/autopilot architecture`, `triage`) instead of numbered files.

```markdown
# Review arc

## Phase 0 — Prompt calibration
Produce `00-prompt-calibration.md`.

## Phase 1 — Grounding inventory
Read docs, repo structure, configs, tests, scripts, artifacts, TODOs, and run safe discovery commands. Produce `01-current-state-inventory.md`.

## Phase 2 — Honest state report
What works, what is done, what is partial, what is missing, what is risky, what is unknown. Produce `02-honest-state-report.md`.

## Phase 3 — System abstraction
Abstract purpose, actors, inputs, outputs, lifecycle, nouns, verbs, seams, invariants, and non-goals. Produce `03-system-abstraction.md`.

## Phase 4 — Constraint audit
Audit hard principles. Produce `04-constraint-audit.md`.

## Phase 5 — Gap map
Define next meaningful increment and gaps. Produce `05-gap-map.md`.

## Phase 6 — Implementation brief
Design the next critical-path work. Produce `06-implementation-brief.md`.

## Phase 7 — Eval and hardening plan
Define checks, metrics, fixtures, and regression gates. Produce `07-eval-hardening-plan.md`.

## Phase 8 — Goal tree and work orders
Produce `08-goal-tree.md` and `09-ranked-work-orders.md`.

## Phase 9 — Red-team and self-grade
Produce `10-red-team.md` and `11-self-grade.md`.

## Phase 10 — Recap
Produce `recap.md` that a future builder can read in 10 minutes.
```
