# Research Basis

This reference summarizes the research basis behind the framework. Refresh with web research when the user asks for current Fable, Claude Code, or prompting best practices.

## Anthropic and Claude documentation themes

Anthropic prompt engineering guidance emphasizes defining success criteria and empirical tests before prompt iteration; using clear, direct instructions; adding context about why the task matters; using examples; structuring complex prompts clearly; and making outputs auditable.

Claude Code guidance emphasizes giving Claude a way to verify its work, exploring before planning before coding for complex changes, providing specific context and rich inputs, keeping persistent instructions concise, using skills for task-specific reusable workflows, and using subagents for isolated review or investigation.

Claude Code `/goal` is best for substantial work with a verifiable end state. The evaluator judges only what Claude has surfaced in the conversation, so a good `/goal` condition needs observable evidence: command outputs, file lists, test results, artifact paths, and constraints.

Anthropic’s agent design guidance emphasizes starting simple, adding complexity only when it improves outcomes, maintaining transparency, and carefully designing the agent-computer interface.

Claude Fable 5-specific guidance emphasizes long-horizon autonomy, strong instruction following, explicit progress grounding against tool results, clear boundaries for action, appropriate subagent delegation, memory/log artifacts, and avoiding requests to reproduce hidden reasoning.

## 2026-11-24 refresh (Fable 5.2)

- `/model fable` = Fable 5.2; separate guides exist for 5, 5.1, 5.2. Reversed since 5.0: "use subagents frequently" (now over-delegates) and "owner/maintainer" framing (drives unrequested changes).
- Tested drop-ins: anti-premature-stop (5.2, halved unfinished sessions), progress audit ("nearly eliminated fabricated status reports"), scope rule (5.1), low-context final report (5.2).
- Emphasis, "think hard", "don't be lazy" cause over-work; effort setting controls thinking. "Never" read as absolute.
- Long-horizon state: first-window scaffolding, JSON test list, progress notes, git checkpoints, startup ritual; compaction is fine on modern models, budgets in prompt are not.
- `/goal`: Haiku evaluator, no tool calls, met/not-met/impossible, 4,000-char condition, no built-in cap (write the bound into the condition), auto-stops after tool-less turns, turn count resets on resume.
- Chain-of-thought requests can trigger a `reasoning_extraction` refusal.

## External practitioner themes

Reports on Boris Cherny’s Claude Code usage emphasize moving from step-by-step prompting toward autonomous loops, persistent sessions, subagents, and routines. Treat these as secondary-source signals unless directly verified from primary talks or posts.

Recent loop-engineering discussion frames the object of design as a reusable loop specification: trigger, goal, verification step, stopping rule, memory, and terminal states. This skill incorporates that idea but keeps prompt engineering alive as the human-readable specification layer.

## Practical synthesis

For Fable prompt engineering, the best artifact is usually not a single clever prompt. It is a structured run spec with:

- intent definition
- ground-truth hierarchy
- constraints
- autonomy protocol
- evidence loop
- safety-stop rule
- deliverables
- definition of done
- recap requirements

The prompt should let Fable flex on tactics and stale assumptions while refusing to flex silently on principles, safety, and verification.

## Source URLs to check when refreshing

- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview
- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5
- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
- https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- https://www.anthropic.com/engineering/harness-design-long-running-apps
- https://code.claude.com/docs/en/hooks-guide
- https://code.claude.com/docs/en/best-practices
- https://code.claude.com/docs/en/goal
- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/memory
- https://www.anthropic.com/engineering/building-effective-agents
