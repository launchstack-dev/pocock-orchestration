# Fable Prompt Quality Rubric

Use this before finalizing a major prompt.

Score each item 0, 1, or 2.

- 0 = missing or weak
- 1 = present but vague
- 2 = strong and actionable

## 1. Intent clarity

- The mission states the outcome, audience, and why.
- The desired end state is concrete.
- The prompt avoids vague “make it better” goals without criteria.

## 2. Context and ground truth

- The prompt names the current state or starting theory.
- It defines what evidence outranks what.
- It distinguishes user-provided hypotheses from verified facts.

## 3. Prompt flex

- The agent is allowed to challenge stale prompt assumptions.
- There is a calibration artifact or equivalent mechanism.
- Hard constraints are not silently flexed.

## 4. Autonomy model

- The agent knows what to decide alone.
- The agent knows when not to ask questions.
- The agent knows when to stop.
- Tool failure behavior is specified.

## 5. Safety and side effects

- Irreversible, external, destructive, data-sensitive, or costly actions are safety-stopped.
- Reversible local actions are allowed when appropriate.
- The prompt does not create permission spam.

## 6. Execution arc

- The phases match the work mode.
- Grounding comes before conclusions or implementation.
- Verification and red-team occur before final recap.
- The arc is not overbuilt for a small task.

## 7. Deliverables

- Required files/artifacts are explicit.
- Deliverables help a future builder or decision-maker.
- There are no filler artifacts.

## 8. Verification

- The prompt defines tests, checks, artifacts, citations, screenshots, or other proof.
- The `/goal` condition is visible to the evaluator from the transcript.
- For split file-backed `/goal` prompts, the user-facing output includes both a CLI save command and the exact `/goal` launcher.
- Completion is not based on vibes.

## 9. Fable fit

- The prompt gives Fable enough autonomy for hard work.
- It does not ask for hidden chain-of-thought.
- It uses concise, principle-level instructions where possible.
- It requires evidence-backed progress claims.
- It uses subagents intentionally, not reflexively (no blanket "use subagents" line).
- No CAPS/"CRITICAL"/"think hard" emphasis; approval rules instead of bare "never".
- Long runs: anti-premature-stop line, scope rule, file-based state + startup ritual, no token budget in the prompt, turn/time bound in the `/goal` condition.

## 10. Readability

- A future human can skim the prompt and understand the run.
- The launcher is short enough for `/goal` when applicable.
- The final recap instruction re-grounds the reader.

## Minimum bar

For an important autonomous prompt, target at least 17 out of 20.

If any of these are zero, fix before finalizing:

- safety and side effects
- verification
- autonomy model
- ground truth
- split `/goal` packaging when applicable: missing CLI save command or missing `/goal` launcher is a hard fail
