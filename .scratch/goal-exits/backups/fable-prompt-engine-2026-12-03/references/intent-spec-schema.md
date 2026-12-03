# Intent → Spec Schema

Use this schema to convert a fuzzy user request into a prompt specification before writing the prompt.

## Compact YAML template

```yaml
intent_spec:
  name: ""
  user_intent: ""
  target:
    model_or_agent: "fable-5 | claude-code | chatgpt | codex | generic-agent"
    harness: "chat | claude-code-cli | claude-code-goal | api | desktop | web | other"
    execution_mode: "interactive | file-backed | autonomous-goal | loop | routine | ci"
  outcome:
    north_star: ""
    concrete_done_state: ""
    non_goals: []
  context:
    work_surface: []
    starting_materials: []
    source_of_truth_order: []
    stale_or_uncertain_assumptions: []
  autonomy:
    level: "0-5"
    decisions_agent_may_make: []
    decisions_agent_must_surface: []
    prompt_flex_policy: "none | terminology | status | plan | architecture"
    clarification_policy: "ask-first | ask-up-to-3 | assume-and-log | never-ask-except-safety"
  constraints:
    hard_laws: []
    style_constraints: []
    security_privacy_constraints: []
    allowed_actions: []
    safety_stop_actions: []
  tools:
    required_tools: []
    allowed_tools: []
    forbidden_tools: []
    connectors_or_mcp: []
    web_research_policy: "none | if-current | required | primary-sources-only"
  workflow:
    phases: []
    roles_or_subagents: []
    state_files: []
    memory_policy: "none | session-log | lessons-folder | durable-memory"
  deliverables:
    required: []
    optional: []
    output_format: "markdown | files | zip | html | code diff | other"
  verification:
    evidence_required: []
    tests_or_checks: []
    review_pattern: "self-check | fresh-context reviewer | red-team | tournament"
    done_rubric: []
  launcher:
    needs_short_launcher: true
    split_into_file: true
    prompt_file_path: "./prompts/<slug>.md"
    emit_cli_save_command: true
    emit_goal_launcher: true
    command_type: "/goal | claude -p | chat copy-paste | api"
    max_command_chars: 4000
  risks:
    likely_failure_modes: []
    mitigations: []
```

## Required interpretation rules

- Treat `user_intent` as the purpose, not necessarily the exact implementation.
- Make `concrete_done_state` measurable enough that another evaluator can judge it from surfaced evidence.
- Put contradictions in `stale_or_uncertain_assumptions`, then resolve them in the prompt through calibration or prompt flex.
- Use `source_of_truth_order` for projects where repo/docs/tests may contradict the user's summary.
- Use `safety_stop_actions` to preserve autonomy without allowing irreversible or external side effects.
- Use `review_pattern: fresh-context reviewer` or `red-team` for long autonomous runs.

## Common autonomy levels

- **0 — Draft only**: The agent writes or critiques a prompt but takes no tool actions.
- **1 — Guided interview**: The agent asks clarifying questions and drafts after answers.
- **2 — Research and synthesize**: The agent browses/reads/files and creates a prompt/spec, but does not modify source systems.
- **3 — Local implementation**: The agent may edit local/reversible files and run tests.
- **4 — Autonomous goal run**: The agent keeps working until a definition of done or safety stop.
- **5 — Multi-agent loop/routine**: The agent orchestrates subagents, recurring loops, or long-running parallel work with periodic verification.

## Intent-to-spec questions

Ask only the questions that materially change the prompt. Default to assumptions when the user wants momentum.

1. What should be true when the run is done?
2. What surface will the agent work on: repo, docs, internet, tools, data, or chat only?
3. What actions are allowed without approval, and what actions must safety-stop?
4. What evidence should count as proof?
5. Should the prompt optimize for speed, depth, autonomy, safety, or reproducibility?
6. Does the agent have permission to challenge the user's framing if evidence disagrees?

## Output mapping

- If `execution_mode` is `autonomous-goal`, generate a file-backed prompt plus a short `/goal` launcher. When split into a file and launcher, emit both a CLI command that saves the prompt file and the exact `/goal` launcher.
- If `execution_mode` is `loop`, include trigger, work cycle, verification interval, memory, terminal states, and escalation rules.
- If `execution_mode` is `interactive`, create a concise prompt with a scoped interview section.
- If `work_surface` includes a repo, include repo-grounding, command logging, test discovery, and evidence-backed state reporting.
- If `web_research_policy` is `required`, include primary-source browsing and citations.
