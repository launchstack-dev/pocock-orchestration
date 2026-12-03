# Intent-to-Spec Framework

Use this framework to convert a vague user request into an autonomous agent prompt.

## Mental model

A strong Fable prompt is not just a task description. It is a loop specification:

1. Trigger: what launches the work.
2. Mission: what outcome the agent is pursuing.
3. Ground truth: what evidence the agent should trust.
4. Constraints: what must remain true.
5. Autonomy model: what the agent may decide alone.
6. Execution arc: how the work should unfold.
7. Verification: how the agent proves completion.
8. Stopping rule: when the run is done or must halt.
9. Memory/logging: how decisions, evidence, and state persist.

The user usually provides intent. Your job is to compile it into a spec.

## Intent definition

Capture these fields. If missing, infer where safe and label assumptions.

```yaml
intent:
  name: short human-readable name
  one_liner: what the run should accomplish
  why: why this matters or what the output enables
  target_agent: Claude Fable 5 | Claude Code | generic agent | unknown
  target_harness: /goal | normal Claude Code | API loop | chat | unknown
  work_mode: repo-review | build | ship | research | audit | eval | meta-prompt | other
  user_audience: who will use the result
  current_state: repo/docs/notes/context supplied by user
  desired_end_state: concrete finish line
  known_constraints: hard rules from user or domain
  known_non_goals: what must not be built or decided
  risk_surface: irreversible actions, data sensitivity, external side effects
  available_tools: repo, web, shell, browser, tests, MCP, connectors, docs
  deliverables: required files, reports, code, launchers, recaps
  verification: tests/checks/evidence that prove done
```

## Spec output sections

### 0. Launch command

For Claude Code `/goal`, keep the launcher short and evaluable. If the full prompt is long, instruct the agent to read a file.

Launcher should include the prompt file path, instruction to execute below a divider, completion evidence, constraints, and safety-stop behavior. If the prompt is split into a referenced file, the final answer must also include a paste-ready CLI command that writes the full prompt file at the same path.

### 1. Mission

State the end state in plain language. Include the larger why. Avoid vague verbs like “improve” unless paired with a measurable check.

### 2. Current theory / starting context

Summarize what the user believes is true. Mark it as a starting hypothesis, not gospel, unless the user has stated it is final.

### 3. Prompt flex / calibration

Use when the work depends on repo state, external facts, or uncertain user summaries.

Core language:

> This prompt is a strong starting hypothesis, not an infallible description. Trust repo evidence for current state, user intent for direction, and hard constraints for boundaries. Where they disagree, correct the prompt, log the correction, and continue.

### 4. Ground-truth hierarchy

Define what the agent should trust first. Example:

1. Safety and legal constraints.
2. User-stated hard constraints.
3. Repo files, tests, command output, and artifacts.
4. Official docs and primary sources.
5. Secondary sources.
6. Inferences, clearly labeled.

### 5. Load-bearing principles

List principles that should not be flexed silently. These can be architectural laws, privacy constraints, product strategy rules, or domain invariants.

Good pattern:

- Principle name
- What it means
- What would violate it
- How to flag violations

### 6. Guardrails and safety stops

Distinguish reversible local actions from irreversible or externally visible actions.

Include safety stops for production deploys, database migrations against real data, destructive file operations when not clearly reversible, public publishing, real messages, payments, secrets exposure, cloud infrastructure changes, committing/pushing if not requested, and regulated or sensitive data exposure.

Safety-stop output should include exact action, command or diff, expected effect, rollback plan, why it is needed, and safe work that can continue without it.

### 7. Autonomy protocol

Define what the agent should do instead of asking the user.

Examples:

- Inspect the repo before forming conclusions.
- Run safe commands to resolve uncertainty.
- Infer defaults and label them.
- Use subagents for independent workstreams.
- Keep a build log.
- Continue with the strongest safe partial result if a tool fails.
- Ask only for safety-stop actions or truly unavailable user-only inputs.

### 8. Orchestration model

For multi-agent-capable harnesses, define roles. For single-threaded harnesses, say to run them as phases.

Common roles: Repo Auditor, Researcher, Architect, Implementer, Constraint Judge, Eval Skeptic, Red-Team Reviewer, Completeness Critic, Packager.

Use subagents only when the task is independent, benefits from isolated context, or needs a fresh verifier.

### 9. Execution arc

Design phases as a story from grounding to verification.

Repo review arc: prompt calibration, inventory, honest state report, system abstraction, constraint audit, gap map, implementation brief, eval plan, goal tree, red-team, recap.

Build/ship arc: audit, gap-map, prioritize, build critical path, verify, harden, red-team, package.

Research arc: define success criteria, gather sources, competing hypotheses, evidence table, synthesis, recommendations, skeptic pass, source map.

### 10. Deliverables

Give a floor, not an infinite wish list. Every deliverable should help the next human or agent. Use exact paths when possible.

### 11. Definition of done

Make completion concrete and evaluable. Include a checklist.

Good definition:

> Done means a future builder can open `recap.md`, understand current state, see the evidence, know the next ranked work orders, and run or verify the outputs without asking the project owner for clarification.

### 12. Split-output instructions

For file-backed `/goal` packages, output both the save command and the launcher:

1. a repo-root CLI command that creates the prompt file with a quoted heredoc;
2. the exact `/goal` command that reads that file.

The paths must match. Do not leave placeholders inside the saved prompt unless they are intentional user-fill fields.

### 13. Final instruction

End with a direct imperative, not a question.

Examples:

- “Now review, abstract, and goalset the project.”
- “Now build the critical path and verify it.”
- “Now research, synthesize, and produce the decision memo.”

## Prompt flex taxonomy

Use this in repo-grounded prompts.

- **Level 0 — terminology cleanup**: Rename concepts to match repo terms. Record the mapping.
- **Level 1 — local interpretation change**: Reinterpret a phrase to match implementation reality. Explain the nuance.
- **Level 2 — status correction**: Change milestone or feature status when evidence disagrees.
- **Level 3 — plan reshaping**: Change the critical path if evidence proves a different sequence.
- **Level 4 — principle conflict**: If implementation contradicts a hard constraint, flag it as a high-severity finding. Do not normalize drift silently.
