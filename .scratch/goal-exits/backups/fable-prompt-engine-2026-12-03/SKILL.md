---
name: fable-prompt-engine
description: launch long-running autonomous claude fable runs and write prompt packages for them. in a repo, turns goals, a feature list or wayfinder directions into an autopilot charter plus a /goal that has fable plan, build and organize itself through tracker tickets (/autopilot run). also writes file-backed /goal prompts for other harnesses, critiques existing prompts, and holds fable 5.2 prompting guidance. use when the user asks to engineer, package or critique a long prompt, set up an unattended fable or /goal run, or design autonomous agent instructions, guardrails or definitions of done.
---

# Fable Prompt Engine

Use this skill to turn a rough user intent into an agent-ready prompt package. Optimize for Claude Fable 5 / Claude Code style long-horizon work, but adapt the output to the target harness the user names.

The core move is **intent -> spec -> prompt package**, not template filling. First infer or elicit the real operating spec, then emit the prompt in the smallest durable form that will make a future agent do the right work autonomously.

## Operating principles

- Treat the user's initial wording as an intent hypothesis, not the whole spec.
- Preserve autonomy for the target agent: specify outcomes, constraints, evidence, checkpoints, and stop conditions; avoid brittle micro-steps unless order matters.
- Give the agent room to correct the prompt from repo/tool/source evidence. Never make stale prompt text higher authority than evidence.
- Make verification explicit. A long autonomous prompt should say how completion is proven, what artifacts must exist, and what safety-stop actions halt the run.
- Target Fable 5.2 by default (what `/model fable` runs); see `references/fable-5-agent-guidance.md` for the 5.0→5.2 reversals.
- Prefer one plain sentence over exhaustive behavioral lists, and no CAPS/"CRITICAL"/"think hard" — emphasis makes Fable over-apply rules; a rule that truly cannot bend belongs in a hook or deny rule. Write approval rules ("ask before X"), not bare "never X" (read as absolute on 5.2). Use detailed structure for deliverables and constraints, not reasoning choreography.
- Long autonomous runs need: an anti-premature-stop line, evidence-audited progress reports, a scope rule, file-based state that survives compaction (progress notes, JSON test list, local git checkpoints), a startup ritual for each new context window, a fresh-verifier check, and a `/goal` condition with completion and early-stop exits and an approximate turn bound. No token budgets in the prompt.
- Don't add standing "use subagents often" instructions (5.2 already delegates readily); name the specific delegations that pay.
- Do not ask the target model to reveal or reproduce private chain-of-thought. Ask for decisions, assumptions, evidence, progress summaries, critique, and test results instead.
- If the user asks for current/model-specific best practices, search the web and cite official or primary sources before relying on bundled reference notes.

## Workflow

1. **Classify the prompt job**
   - `autopilot-run` (default for planning or building inside a repo): Fable runs `/autopilot run` under `/goal`; autopilot is the harness, tickets are the delegation. See "Autopilot front door" below; it replaces workflow steps 2–5 and the split-output rules. The tracker, the charter and `docs/agents/acceptance.json` are the run's state. The acceptance list is this engine's `tests.json`: the definition of done, written as checks before building. Autopilot's run loop is the startup ritual and its launcher is the template, so skip progress.md, the divider and the rubric's launcher checks.
   - `goal-run`: a Claude Code `/goal` condition plus a referenced prompt file.
   - `autonomous-run`: a long build/review/research prompt with phases, guardrails, deliverables, and definition of done.
   - `spec-first`: an interview/calibration prompt that produces a spec before implementation.
   - `prompt-review`: critique and improve an existing prompt.
   - `skill-or-agent`: generate a Claude Code skill, subagent, or related agent asset.
   - `quick-prompt`: a compact prompt for a one-off task.

2. **Build an IntentSpec** (for `autopilot-run`, the charter interview below replaces this step)
   Use the schema in `references/intent-spec-schema.md` and the transformation rules in `references/intent-to-spec-framework.md`. Infer missing fields when safe. Ask at most three targeted questions only when the missing information would materially change the prompt and cannot be safely inferred. If the user wants autonomy or says not to ask, infer and label assumptions.

3. **Convert IntentSpec to PromptSpec**
   Choose the right prompt architecture: direct prompt, file-backed `/goal`, project prompt, skill/subagent, or multi-file package. Use `references/prompt-patterns.md` and `references/fable-5-agent-guidance.md` for Fable-specific autonomy, scaffolding, verification, memory, and subagent guidance. For file-backed `/goal`, set the prompt file path and launcher before drafting so they stay consistent.

4. **Draft the prompt package**
   Include only sections that carry weight for the task. Common sections:
   - launch command or usage block
   - mission
   - prompt calibration / evidence supremacy
   - authority hierarchy
   - target environment
   - guardrails and safety-stop policy
   - autonomy policy and question policy
   - context/research policy
   - orchestration/subagent guidance
   - work arc or phases
   - deliverables
   - definition of done
   - self-grade / red-team checklist

5. **Validate the package**
   Run the split-output checklist in `references/cli-goal-output.md`, the prompt patterns in `references/prompt-patterns.md`, and the scorecard in `references/quality-rubric.md`: clear end state, measurable checks, no hidden contradictions, no over-prescription, no unsafe autonomy, no unsupported factual claims, no chain-of-thought extraction request, and correct packaging for the target harness.

6. **Emit the user-facing result**

   **Save-first rule (file-backed packages):** when the package references a prompt file and you are running inside the target repo with Write access (the normal Claude Code case), SAVE the prompt file yourself with the Write tool at the referenced path — do not hand the user a heredoc to paste. Confirm the saved path in your reply, then give the launcher. Only fall back to emitting a paste-ready save command when you genuinely cannot write the file (no file tools, wrong machine, user is taking the package to another environment, or the user asked for a shell command). If it is ambiguous which repo/path the file belongs in, ask before writing.

   Default output:
   - a concise rationale for the design choices
   - the generated prompt or file-backed prompt package (saved to disk per the save-first rule, with the path stated; inline otherwise)
   - the launch command, when applicable
   - a one-shot file creation command only in the fallback case above; use `scripts/make_heredoc.py` if a local prompt file exists

   **Mandatory split-output behavior:** when the generated prompt is split into a referenced file plus a `/goal` launcher, the user must always end up with both pieces:
   1. the full prompt file existing at the path referenced by the launcher — written by you when possible (save-first rule), otherwise via a paste-ready CLI save command, and
   2. the exact `/goal` prompt the user should run once the file exists.

   Do this even if the user only asks for the prompt, because a split `/goal` is incomplete without both pieces. See `references/cli-goal-output.md`.

## Autopilot front door

For `autopilot-run`, the engine writes no pipeline of its own. Autopilot (`~/.claude/skills/autopilot/SKILL.md`, user-only, so read and follow it) owns planning, tickets, building, gates and the run loop. The engine:

1. **Runs** build's **Setup check**. If it fails, run `/autopilot setup` with the user first. The tracker is whatever `docs/agents/issue-tracker.md` names.
2. **Runs `/autopilot charter`** and commits the charter through a PR. Draft it from the user's goals, feature list or wayfinder directions. Interview the user only about gaps, offer a recommended answer to each question, and always ask about Autonomy. Show the acceptance list with each Success measure's check so the user can 👍 what done means. Run every check once in the dry run and show the results. With "don't ask", skip the interview, label the assumptions, and still show the dry run. Launch may go ahead before the PR merges when triaged specs are ready. The `run` command builds those specs and holds planning until the charter lands.
3. **Writes a short prompt file** `./prompts/<slug>.md` covering the mission and why, a one-sentence statement of done (every acceptance check other than `owner` green on the base branch), the authority order (hard stops, then the charter and acceptance list, then repo evidence, then this prompt), the prompt flex block, pointers to the charter, the acceptance list and the parent issue, the run bound, the reporting cadence and any run-specific constraints. Loop and gate rules live in autopilot and the charter; don't restate them.
4. **Emits the launcher** from autopilot's `/autopilot run` section, with the paths and approximate turn bound filled in. Size N at about 10 turns per ticket per expected review round, plus 5 per long gate run the agent must wait for, with a minimum of 40 turns. For `<parent issue>`, use the charter's `## Parent` link, which `/autopilot charter` creates before launch. Tell the user to start the session on Fable at high effort; the run turns on autopilot's run guard itself.

Goal and spec: the condition points at `docs/agents/acceptance.json` and the parent issue and asks for surfaced check output and tracker output; it never copies the checks, because the condition stays fixed on resume and a copy would drift. The run may not edit the spec or tickets to finish. A spec that turns out wrong gets parked as a conflict, and that decision goes back to planning.

## File-backed /goal rule

For Claude Code `/goal`, do not stuff a long prompt into the goal condition. Emit a short measurable `/goal` launcher that tells Claude to read a file, then put the full instructions in that file. The `/goal` evaluator sees only the conversation. Name the closed scope and use two exits, one for surfaced completion proof and one for an early stop that reports unfinished work and why the run stopped. Apply the approximate bound with `If not done by about <N> turns, stop under (b).` Require both exits to report actions taken against constraints. Keep the prohibitions in the prompt file. See `references/cli-goal-output.md` for the template and checklist.

When using this split form, the user must end up with:

1. **The prompt file on disk:** write it yourself with the Write tool when you have repo access (save-first rule above); emit a one-shot shell save command (`mkdir -p prompts && cat > prompts/<slug>.md <<'EOF' ... EOF`) only when you cannot write it.
2. **Run command:** the exact `/goal Read ./prompts/<slug>.md ...` launcher.

The saved file path and the path in the `/goal` launcher must match exactly. Prefer repo-relative paths such as `./prompts/<slug>.md`, not sandbox paths. Keep the `/goal` launcher under the applicable command length limit.

## Prompt flex block

For repo-aware or evidence-aware runs, include a prompt-flex section that says:

> this prompt is a strong starting hypothesis, not an infallible description. the repo, docs, tests, artifacts, tool results, and verified sources outrank stale prompt assumptions for current state. the non-negotiable constraints and safety rules remain law unless the project has intentionally changed direction; if they conflict with evidence, surface the conflict as a major finding rather than silently normalizing it.

Use flex levels when helpful:

- level 0: terminology cleanup
- level 1: local interpretation change
- level 2: milestone/status correction
- level 3: plan reshaping
- level 4: architecture contradiction requiring a high-severity finding

## Bundled references

- `references/intent-to-spec-framework.md`: intent -> spec transformation rules.
- `references/intent-spec-schema.md`: compact YAML schema for capturing the user intent and prompt spec.
- `references/fable-5-agent-guidance.md`: research-backed Fable 5 and Claude Code patterns to incorporate.
- `references/prompt-patterns.md`: reusable prompt skeletons, calibration blocks, safety-stop blocks, and review arcs.
- `references/cli-goal-output.md`: mandatory split-output format for CLI save commands plus matching `/goal` launchers.
- `references/examples.md`: compact examples for build, review/goalset, and prompt-calibration prompts.
- `references/quality-rubric.md`: scoring rubric and hard-fail checks for major prompt packages.
- `references/research-basis.md`: source notes from Anthropic/Claude Code docs and practitioner commentary; browse for current facts when freshness matters.

## Utility script

Use `scripts/make_heredoc.py` when the user wants a shell command that creates a generated prompt file in one shot:

```bash
python scripts/make_heredoc.py path/to/source.md prompts/output.md > create_prompt.sh
```

To emit the save command plus a printed `/goal` launcher in one generated setup block:

```bash
python scripts/make_heredoc.py path/to/source.md prompts/output.md --launcher --done-state "the required artifacts exist and verification evidence was surfaced" --max-turns 40 > setup_goal_prompt.sh
```

The script chooses safe heredoc delimiters and emits `mkdir -p` plus `cat > ... <<'EOF'` content.
