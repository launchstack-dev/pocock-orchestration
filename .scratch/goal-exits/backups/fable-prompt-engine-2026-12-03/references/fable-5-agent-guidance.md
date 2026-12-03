# Fable and Claude Code Agent Guidance

Use this when creating prompts for Claude Fable (5.x), Claude Code, `/goal`, loops, subagents, or long autonomous runs.

Version note (refreshed 2026-11-24): `/model fable` in Claude Code is **Fable 5.2**. Anthropic publishes separate prompting guides for 5, 5.1 and 5.2, and some 5.0 advice is reversed in 5.2 (subagent use, "owner" framing). Default to the 5.2 guidance; re-check `references/research-basis.md` sources when the model changes. Re-test scaffolding on every model change; drop lines that only existed to patch an older model.

## A. Steering style

1. **One plain sentence beats a list.** Fable is steered by a single clear instruction. Don't enumerate every behavior.
2. **No shouting.** CAPS, "CRITICAL", stacked emphasis make the model over-apply the rule. A rule that truly cannot bend belongs in a hook or permission deny rule, not louder prose.
3. **Drop effort-nagging.** "Think hard", "be thorough", "keep going, don't be lazy" cause over-work, not fewer stalls. Use the effort setting instead: `high` for long unattended runs, `xhigh` only where measured to help. Effort barely changes reply length; prompt for length if it matters.
4. **"Never" is absolute on 5.2.** Write the approval rule you mean ("ask before deleting files outside `build/`"), not "never delete files". Name the routine steps that need no approval. Accumulated cautions in prompts/memory make the model ask for approvals it doesn't need.
5. **Explain the why.**

   ```text
   I'm working on [larger effort] for [audience]. They need [output] so they can [decision/action]. With that in mind, [task].
   ```

6. **Style rules are followed literally (5.2).** Hard style limits (word caps, "no bullets ever") make prose choppy. State the reader and purpose instead.

## B. Long-run failure modes and drop-ins

Include the drop-ins that match the run's risks. Keep their wording; Anthropic tested them as written.

**Premature stopping** (ends the turn on "I'll now run X", "Shall I…?", or a list of remaining work; worse at low/medium effort). 5.2 drop-in (halved unfinished sessions, ~30% more output tokens):

```text
Please avoid stopping while you still owe work the user asked for. Be persistent and do not stop unless needed. If you notice yourself inviting the user to redirect you or offering to wait, instead proceed on the next part of the task.
```

For 5.0/5.1 targets, use the autonomy block that opens "You are operating autonomously. The user is not watching in real time…" and ends with a last-paragraph check (if it is a plan or a promise of undone work, do that work now with tool calls). Keep its opening sentence verbatim.

**Fabricated progress** — "nearly eliminated fabricated status reports":

```text
Before reporting progress, audit each claim against a tool result from this session. Only report work you can point to evidence for. If tests fail, say so with the output. If a step was skipped, say that. When something is done and verified, state it plainly.
```

**Scope creep:**

```text
The scope is the deliverable: don't quietly narrow, widen, or swap it. If you find a pre-existing bug, don't fix, optimize or extend it in this change unless the requested behavior cannot work without it; report it as a follow-up.
```

Do **not** add "You are the owner and long-term maintainer of this codebase" when the code is the user's: on 5.2 it drives consolidation and unrequested changes (+70–80% tokens), and a scope rule does not cancel it.

**Unrequested state changes:**

```text
Before running a command that changes system state, check that the evidence actually supports that specific action.
```

**Test tampering / hard-coding:**

```text
Tests are there to verify correctness, not to define the solution. It is unacceptable to remove or edit tests to make them pass. If a test looks wrong, report it rather than working around it.
```

## C. State across context windows

Long runs outlive one context window. Put state in files, not in conversation.

- **First window vs later windows.** The first window sets up the scaffolding: test list, `init.sh` (how to start/verify the app), progress notes. Later windows resume from it. A startup ritual for every window:

  ```text
  At the start of each session: run pwd, read progress.md, tests.json and recent git log, then run one fundamental end-to-end check before starting new work.
  ```

- **Structured state in JSON, notes in prose.** A feature/test list as JSON with `"passes": false` fields; the model is less likely to rewrite JSON inappropriately than Markdown. Free-text `progress.md` for what was tried and decided.
- **Git as checkpoint.** One feature per increment, commit (locally) after each verified increment, so a later window can diff and roll back. Only when the run is allowed to commit; otherwise a progress log with file lists.
- **Compaction is fine; budgets aren't.** Modern Fable handles auto-compaction without "context anxiety", so no forced fresh-session resets. Do **not** put token budgets or remaining-context countdowns in the prompt (a shown budget changes spend). If the harness shows one anyway, add: "You have ample context remaining. Do not stop, summarize, or suggest a new session on account of context limits."
- **Compaction can drop conversational rules.** Anything that must survive the whole run (no push, no deploy) goes in the prompt file the run re-reads, or better a permission deny rule/hook — not only in chat.
- **Memory hygiene:** "Store one lesson per file with a one-line summary at the top; delete notes that turn out to be wrong."

## D. Verification

- **Fresh verifiers beat self-critique.** Ask for checks at an interval against the spec using a separate fresh-context subagent: "Establish a method for checking your own work every [N increments], verifying with a fresh subagent against the specification."
- **Evidence, not assertions.** Require the command and its output, not "all tests pass".
- **Bound the reviewer.** A reviewer always finds something: "Report gaps that affect correctness; skip style."
- **Agree on done before building.** Hard per-criterion thresholds (a "sprint contract") in the prompt file; unprompted evaluators talk themselves into approving.
- **Test like a user.** End-to-end (browser, CLI invocation, real request), not only unit tests.

## E. Boundaries and stops

Distinguish: assessment-only, reversible local changes, destructive local changes, external/public actions, real data/money/deploys/messages/secrets. Proceed on reversible work that follows from the request; stop only for the rest or for user-only input. Narrow stop rules work ("stop and report at the first failed migration dry-run"); broad ones ("stop if unsure") cause stalls.

```text
Pause for the user only when the work genuinely requires them: a destructive or irreversible action, a real scope change, an external/public action, or input only they can provide. If you hit one, surface the exact plan and stop. For reversible actions that follow from the original request, proceed without asking.
```

## F. Subagents

Fable 5.2 delegates readily when the harness invites it. **Don't add standing "use subagents frequently" instructions** (that was 5.0 advice). Name specific delegations where they pay: independent parallel research, isolated noisy exploration, and the fresh verifier. Let the lead keep working while subagents run. If a run over-delegates, remove delegation language rather than adding prohibitions.

## G. Reasoning and reports

- **Never ask for chain-of-thought.** Requests to reveal/transcribe reasoning can trigger a `reasoning_extraction` refusal (not retried by fallback). Ask for decisions, evidence, assumptions, and a short summary of actions taken.
- **Final report for a low-context reader:**

  ```text
  Write the final message for an intelligent but low-context reader: it is their first look at any of this. Open with the outcome, then supporting detail in complete sentences. Reintroduce project-specific terms; no working shorthand, arrow chains, or unexplained labels.
  ```

## H. `/goal` mechanics (code.claude.com/docs/en/goal)

- `/goal` is a session-scoped prompt-based Stop hook. After each turn a small fast model (Haiku by default) reads the condition plus the conversation and returns not-met (its reason steers the next turn), met, or **impossible** (clears the goal as failed).
- The evaluator **does not call tools**: it judges only what Claude surfaced. The condition must demand surfaced evidence (command + output, file list, artifact paths, checklist status). If completion needs real file/command checks, use a `type: "agent"` Stop hook instead (experimental).
- Condition hard limit: **4,000 characters**. A good condition has a completion exit with a stated check (`npm test exits 0`) and an early-stop exit. The final message reports any actions taken against the constraints.
- **No built-in cap.** Use the early-stop exit for the approximate turn bound ("If not done by about 40 turns, stop under (b)."). See `cli-goal-output.md` for sizing. Headless: `--max-turns` / `--max-budget-usd`.
- Loop auto-stops after several turns with no tool use (goal stays set). Evaluation is skipped while a subagent/background shell runs; check-ins after 30 min (`CLAUDE_CODE_GOAL_CHECKIN_MINUTES`).
- An unrecoverable error (e.g. context overflow compaction couldn't clear) clears the goal. On resume the condition carries over but the turn count and timer reset — keep state in files so resume is cheap.

### File-backed launcher

```text
/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. <parent>'s checklist is updated. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
```
