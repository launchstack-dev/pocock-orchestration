# 02: fable-prompt-engine's launcher templates get the same two exits

Status: resolved
Blocked by: 01, and the owner's yes to edit the global ~/.claude/skills/fable-prompt-engine (back up first; not under git, so record the diff in this ticket's Comments)
Weight: Lite. Same wording as ticket 01 in the engine's references, examples, SKILL.md lines and make_heredoc.py.

**What to build:** spec section 5 plus the engine files listed under "Files to change": cli-goal-output.md template, Rules and checklist; examples.md; prompt-patterns.md and fable-5-agent-guidance.md launchers (they carry the same "Stop after <N> turns" ending); SKILL.md launcher lines; make_heredoc.py `--launcher` output (run it once and paste the output).

- [ ] `grep -rn "Stop after" ~/.claude/skills/fable-prompt-engine` returns nothing.
- [ ] make_heredoc.py --launcher output matches the new template.
- [ ] A fresh reviewer confirms no remaining clause in either skill can become permanently false (spec acceptance 4).

## Comments

The engine diff below is relative to the approved backup. With the sample scope and checks filled in, the six documented launchers are 979–1,034 characters. The generated launcher is 983 characters.

~~~~~diff
diff -ru /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits/SKILL.md /Users/jensencarlsen/.claude/skills/fable-prompt-engine/SKILL.md
--- /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits/SKILL.md	2026-12-03 10:53:18
+++ /Users/jensencarlsen/.claude/skills/fable-prompt-engine/SKILL.md	2026-12-03 10:55:21
@@ -17,7 +17,7 @@
 - Make verification explicit. A long autonomous prompt should say how completion is proven, what artifacts must exist, and what safety-stop actions halt the run.
 - Target Fable 5.2 by default (what `/model fable` runs); see `references/fable-5-agent-guidance.md` for the 5.0→5.2 reversals.
 - Prefer one plain sentence over exhaustive behavioral lists, and no CAPS/"CRITICAL"/"think hard" — emphasis makes Fable over-apply rules; a rule that truly cannot bend belongs in a hook or deny rule. Write approval rules ("ask before X"), not bare "never X" (read as absolute on 5.2). Use detailed structure for deliverables and constraints, not reasoning choreography.
-- Long autonomous runs need: an anti-premature-stop line, evidence-audited progress reports, a scope rule, file-based state that survives compaction (progress notes, JSON test list, local git checkpoints), a startup ritual for each new context window, a fresh-verifier check, and a turn/time bound in the `/goal` condition. No token budgets in the prompt.
+- Long autonomous runs need: an anti-premature-stop line, evidence-audited progress reports, a scope rule, file-based state that survives compaction (progress notes, JSON test list, local git checkpoints), a startup ritual for each new context window, a fresh-verifier check, and a `/goal` condition with completion and early-stop exits and an approximate turn bound. No token budgets in the prompt.
 - Don't add standing "use subagents often" instructions (5.2 already delegates readily); name the specific delegations that pay.
 - Do not ask the target model to reveal or reproduce private chain-of-thought. Ask for decisions, assumptions, evidence, progress summaries, critique, and test results instead.
 - If the user asks for current/model-specific best practices, search the web and cite official or primary sources before relying on bundled reference notes.
@@ -81,13 +81,13 @@
 1. **Runs** build's **Setup check**. If it fails, run `/autopilot setup` with the user first. The tracker is whatever `docs/agents/issue-tracker.md` names.
 2. **Runs `/autopilot charter`** and commits the charter through a PR. Draft it from the user's goals, feature list or wayfinder directions. Interview the user only about gaps, offer a recommended answer to each question, and always ask about Autonomy. Show the acceptance list with each Success measure's check so the user can 👍 what done means. Run every check once in the dry run and show the results. With "don't ask", skip the interview, label the assumptions, and still show the dry run. Launch may go ahead before the PR merges when triaged specs are ready. The `run` command builds those specs and holds planning until the charter lands.
 3. **Writes a short prompt file** `./prompts/<slug>.md` covering the mission and why, a one-sentence statement of done (every acceptance check other than `owner` green on the base branch), the authority order (hard stops, then the charter and acceptance list, then repo evidence, then this prompt), the prompt flex block, pointers to the charter, the acceptance list and the parent issue, the run bound, the reporting cadence and any run-specific constraints. Loop and gate rules live in autopilot and the charter; don't restate them.
-4. **Emits the launcher** from autopilot's `/autopilot run` section, with the turn bound and paths filled in. For `<parent issue>`, use the charter's `## Parent` link, which `/autopilot charter` creates before launch. Tell the user to start the session on Fable at high effort; the run turns on autopilot's run guard itself.
+4. **Emits the launcher** from autopilot's `/autopilot run` section, with the paths and approximate turn bound filled in. Size N at about 10 turns per ticket per expected review round, plus 5 per long gate run the agent must wait for, with a minimum of 40 turns. For `<parent issue>`, use the charter's `## Parent` link, which `/autopilot charter` creates before launch. Tell the user to start the session on Fable at high effort; the run turns on autopilot's run guard itself.
 
 Goal and spec: the condition points at `docs/agents/acceptance.json` and the parent issue and asks for surfaced check output and tracker output; it never copies the checks, because the condition stays fixed on resume and a copy would drift. The run may not edit the spec or tickets to finish. A spec that turns out wrong gets parked as a conflict, and that decision goes back to planning.
 
 ## File-backed /goal rule
 
-For Claude Code `/goal`, do not stuff a long prompt into the goal condition. Emit a short measurable `/goal` launcher that tells Claude to read a file, then put the full instructions in that file. The goal condition should include the completion proof and safety-stop behavior because the `/goal` evaluator judges only what Claude surfaces in the conversation.
+For Claude Code `/goal`, do not stuff a long prompt into the goal condition. Emit a short measurable `/goal` launcher that tells Claude to read a file, then put the full instructions in that file. The `/goal` evaluator sees only the conversation. Name the closed scope and use two exits, one for surfaced completion proof and one for an early stop that reports unfinished work and why the run stopped. Apply the approximate bound with `If not done by about <N> turns, stop under (b).` Require both exits to report actions taken against constraints. Keep the prohibitions in the prompt file. See `references/cli-goal-output.md` for the template and checklist.
 
 When using this split form, the user must end up with:
 
diff -ru /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits/references/cli-goal-output.md /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/cli-goal-output.md
--- /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits/references/cli-goal-output.md	2026-12-03 10:53:18
+++ /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/cli-goal-output.md	2026-12-03 10:55:37
@@ -55,18 +55,24 @@
 ## `/goal` launcher template
 
 ```text
-/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means <observable done state>; <verification evidence> has been surfaced in the conversation; <deliverables> exist; <constraints> held. Stop after <N> turns if not done and report status against the definition of done. If a safety-stop action is required, surface the exact plan/diff/command, expected effect, rollback, and remaining safe work, then stop. Start now.
+/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
 ```
 
+Size N at about 10 turns per ticket per expected review round, plus 5 per long gate run the agent must wait for, with a minimum of 40 turns.
+
 Rules:
 
 - Keep the launcher short and measurable.
 - Put the full instruction set in the file, not in the launcher.
 - Include completion proof in the launcher because `/goal` evaluators judge what the agent surfaces in the conversation.
 - Include safety-stop behavior in the launcher.
-- Include a turn or time bound; `/goal` has no built-in cap.
+- The condition has an early-stop branch that passes from any state.
+- No clause can become permanently false (no "never happened", no exact turn count).
+- Constraints are reported in the final message; the prohibition lives in the prompt file.
+- Scope is a closed, named list.
+- The turn bound is sized by the rule above and worded "about N".
 - The 4,000-character limit is a hard limit on the condition, not a guideline.
-- Prefer a stated check with an exit condition (`npm test exits 0`) and the constraint that guards it (`no test file modified`).
+- Prefer a stated check with an exit condition (`npm test exits 0`).
 - Make sure the launcher path exactly matches the save-command path.
 
 ## Full split-output answer shape
@@ -97,4 +103,8 @@
 - [ ] The file contains the full prompt below the divider, not a placeholder.
 - [ ] The launcher includes observable completion evidence.
 - [ ] The launcher includes safety-stop behavior.
-- [ ] The launcher includes a turn/time bound.
+- [ ] The condition has an early-stop branch that passes from any state.
+- [ ] No clause can become permanently false (no "never happened", no exact turn count).
+- [ ] Constraints are reported in the final message; the prohibition lives in the prompt file.
+- [ ] Scope is a closed, named list.
+- [ ] The turn bound is sized by the rule above and worded "about N".
diff -ru /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits/references/examples.md /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/examples.md
--- /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits/references/examples.md	2026-12-03 10:53:18
+++ /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/examples.md	2026-12-03 10:55:37
@@ -90,7 +90,7 @@
 Then run this `/goal`:
 
 ```text
-/goal Read ./prompts/review-goalset.md and execute everything below the divider line as the goal. Completion means the required review artifacts exist and command/test evidence was surfaced in the conversation; safety-stop actions were surfaced, not executed. If a safety-stop action is required, surface the exact plan/diff/command, expected effect, rollback, and remaining safe work, then stop. Start now.
+/goal Read ./prompts/review-goalset.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation gives the paths of the completed review report and goalset and shows the command and test output supporting the review. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with the current state of each unfinished deliverable, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about 40 turns, stop under (b). Start now.
 ```
 ````
 
diff -ru /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits/references/fable-5-agent-guidance.md /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/fable-5-agent-guidance.md
--- /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits/references/fable-5-agent-guidance.md	2026-12-03 10:53:18
+++ /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/fable-5-agent-guidance.md	2026-12-03 10:55:37
@@ -105,13 +105,13 @@
 
 - `/goal` is a session-scoped prompt-based Stop hook. After each turn a small fast model (Haiku by default) reads the condition plus the conversation and returns not-met (its reason steers the next turn), met, or **impossible** (clears the goal as failed).
 - The evaluator **does not call tools**: it judges only what Claude surfaced. The condition must demand surfaced evidence (command + output, file list, artifact paths, checklist status). If completion needs real file/command checks, use a `type: "agent"` Stop hook instead (experimental).
-- Condition hard limit: **4,000 characters**. A good condition has one measurable end state, a stated check (`npm test exits 0`), and the constraints that matter (`no test file modified`).
-- **No built-in cap.** Put a bound in the condition ("…or stop after 40 turns and report status"); Claude reports against it each turn. Headless: `--max-turns` / `--max-budget-usd`.
+- Condition hard limit: **4,000 characters**. A good condition has a completion exit with a stated check (`npm test exits 0`) and an early-stop exit. The final message reports any actions taken against the constraints.
+- **No built-in cap.** Use the early-stop exit for the approximate turn bound ("If not done by about 40 turns, stop under (b)."). See `cli-goal-output.md` for sizing. Headless: `--max-turns` / `--max-budget-usd`.
 - Loop auto-stops after several turns with no tool use (goal stays set). Evaluation is skipped while a subagent/background shell runs; check-ins after 30 min (`CLAUDE_CODE_GOAL_CHECKIN_MINUTES`).
 - An unrecoverable error (e.g. context overflow compaction couldn't clear) clears the goal. On resume the condition carries over but the turn count and timer reset — keep state in files so resume is cheap.
 
 ### File-backed launcher
 
 ```text
-/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means <observable end state>; <check command + output> surfaced in the conversation; <deliverables> exist; <constraints> held. Stop after <N> turns if not done and report status against the definition of done. If a safety-stop action is required, surface the exact plan/diff/command, expected effect, rollback, and remaining safe work, then stop. Start now.
+/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
 ```
diff -ru /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits/references/prompt-patterns.md /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/prompt-patterns.md
--- /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits/references/prompt-patterns.md	2026-12-03 10:53:18
+++ /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/prompt-patterns.md	2026-12-03 10:55:37
@@ -12,7 +12,7 @@
 ## 0. Launch command
 
 ```text
-/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means <observable done state>. <Constraints>. Stop after <N> turns if not done and report status. If a safety-stop action is required, surface the exact plan/diff/command, expected effect, rollback, and remaining safe work, then stop. Start now.
+/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
 ```
 
 Everything below the divider is the actual goal.
@@ -99,7 +99,7 @@
 ## 0. Launch command
 
 ```text
-/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means <observable done state>. Stop after <N> turns if not done and report status. If a safety-stop action is required, surface the exact plan/diff/command, expected effect, rollback, and remaining safe work, then stop. Start now.
+/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
 ```
 
 Everything below the divider is the actual goal.
@@ -115,7 +115,7 @@
 Then run this `/goal`:
 
 ```text
-/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means <observable done state>. Stop after <N> turns if not done and report status. If a safety-stop action is required, surface the exact plan/diff/command, expected effect, rollback, and remaining safe work, then stop. Start now.
+/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
 ```
 ````
 
diff -ru /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits/scripts/make_heredoc.py /Users/jensencarlsen/.claude/skills/fable-prompt-engine/scripts/make_heredoc.py
--- /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits/scripts/make_heredoc.py	2026-12-03 10:53:18
+++ /Users/jensencarlsen/.claude/skills/fable-prompt-engine/scripts/make_heredoc.py	2026-12-03 10:55:37
@@ -34,12 +34,16 @@
 
 
 def build_launcher(dest: str, done_state: str, safety_stop: str, max_turns: int) -> str:
-    # /goal has no built-in cap, so the bound lives in the condition itself
     return (
         f"/goal Read {repo_relative(dest)} and execute everything below the divider line as the goal. "
-        f"Completion means {done_state}. "
-        f"Stop after {max_turns} turns if not done and report status against the definition of done. "
-        f"If a safety-stop action is required, {safety_stop}. Start now."
+        f"Completion means EITHER (a) {done_state.rstrip('.')}. The last message shows a status table for "
+        "the items named in the prompt file, states whether any merge, tag or hard-stop action was taken, "
+        "lists each one with the command and its effect, and reports any other actions taken against a constraint. "
+        "OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, "
+        "or a constraint it broke, and the last message shows the same table with each unfinished item's current state, "
+        "the reason for stopping, and anything that was done against a constraint. "
+        f"If a safety-stop action is required, stop under (b) and {safety_stop}. "
+        f"If not done by about {max_turns} turns, stop under (b). Start now."
     )
 
 
@@ -50,12 +54,12 @@
     parser.add_argument("--launcher", action="store_true", help="also print a matching /goal launcher after the save command")
     parser.add_argument(
         "--done-state",
-        default="the required deliverables exist and verification evidence was surfaced in the conversation",
-        help="observable completion statement for the /goal launcher",
+        default="the conversation shows verification evidence for every deliverable named in the prompt file",
+        help="observable completion statement for the named scope of the /goal launcher",
     )
     parser.add_argument(
         "--safety-stop",
-        default="surface the exact plan/diff/command, expected effect, rollback, and remaining safe work, then stop",
+        default="report the exact plan/diff/command, expected effect, rollback, and remaining safe work",
         help="safety-stop behavior for the /goal launcher",
     )
     parser.add_argument("--max-turns", type=int, default=40, help="turn bound written into the /goal condition")
~~~~~

Output from `make_heredoc.py --launcher --max-turns 60` with three named tickets and two expected review rounds.

~~~~~bash
mkdir -p prompts && cat > prompts/goal-exits-smoke.md <<'FABLE_PROMPT_EOF'
# Launcher smoke test

===================================================================

Resolve GOAL-01, GOAL-02, and GOAL-03. Run the smoke checks for each ticket and run python3 -m pytest -q.
Get approval before merging or tagging.
FABLE_PROMPT_EOF

cat <<'FABLE_GOAL_LAUNCHER_EOF'

Then run this /goal from the repo root:

/goal Read ./prompts/goal-exits-smoke.md and execute everything below the divider line as the goal. Completion means EITHER (a) GOAL-01, GOAL-02, and GOAL-03 are complete and the conversation shows their smoke check results and python3 -m pytest -q exiting 0. The last message shows a status table for the items named in the prompt file, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about 60 turns, stop under (b). Start now.
FABLE_GOAL_LAUNCHER_EOF
~~~~~

The diff below records the review fixes against the backup taken before this pass.

~~~~~diff
diff -ru /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits-fix/references/cli-goal-output.md /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/cli-goal-output.md
--- /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits-fix/references/cli-goal-output.md	2026-12-03 10:58:44
+++ /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/cli-goal-output.md	2026-12-03 11:00:48
@@ -55,7 +55,7 @@
 ## `/goal` launcher template
 
 ```text
-/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
+/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. <parent>'s checklist is updated. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
 ```
 
 Size N at about 10 turns per ticket per expected review round, plus 5 per long gate run the agent must wait for, with a minimum of 40 turns.
@@ -72,7 +72,7 @@
 - Scope is a closed, named list.
 - The turn bound is sized by the rule above and worded "about N".
 - The 4,000-character limit is a hard limit on the condition, not a guideline.
-- Prefer a stated check with an exit condition (`npm test exits 0`).
+- Prefer a stated check with an exit condition (`npm test exits 0`) and the constraint that guards it (`no test file modified`).
 - Make sure the launcher path exactly matches the save-command path.
 
 ## Full split-output answer shape
diff -ru /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits-fix/references/examples.md /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/examples.md
--- /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits-fix/references/examples.md	2026-12-03 10:58:44
+++ /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/examples.md	2026-12-03 11:00:48
@@ -90,7 +90,7 @@
 Then run this `/goal`:
 
 ```text
-/goal Read ./prompts/review-goalset.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation gives the paths of the completed review report and goalset and shows the command and test output supporting the review. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with the current state of each unfinished deliverable, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about 40 turns, stop under (b). Start now.
+/goal Read ./prompts/review-goalset.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation gives the paths of the completed review report and goalset and shows the command and test output supporting the review. The goalset's checklist is updated. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with the current state of each unfinished deliverable, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about 40 turns, stop under (b). Start now.
 ```
 ````
 
diff -ru /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits-fix/references/fable-5-agent-guidance.md /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/fable-5-agent-guidance.md
--- /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits-fix/references/fable-5-agent-guidance.md	2026-12-03 10:58:44
+++ /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/fable-5-agent-guidance.md	2026-12-03 11:00:48
@@ -113,5 +113,5 @@
 ### File-backed launcher
 
 ```text
-/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
+/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. <parent>'s checklist is updated. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
 ```
diff -ru /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits-fix/references/prompt-patterns.md /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/prompt-patterns.md
--- /private/tmp/claude-501/-Users-jensencarlsen-Projects-pocock-orchestration/4e0b4207-8c22-41c0-884e-bbd8ce32f43a/scratchpad/fable-prompt-engine.before-goal-exits-fix/references/prompt-patterns.md	2026-12-03 10:58:44
+++ /Users/jensencarlsen/.claude/skills/fable-prompt-engine/references/prompt-patterns.md	2026-12-03 11:00:48
@@ -12,7 +12,7 @@
 ## 0. Launch command
 
 ```text
-/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
+/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. <parent>'s checklist is updated. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
 ```
 
 Everything below the divider is the actual goal.
@@ -99,7 +99,7 @@
 ## 0. Launch command
 
 ```text
-/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
+/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. <parent>'s checklist is updated. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
 ```
 
 Everything below the divider is the actual goal.
@@ -115,7 +115,7 @@
 Then run this `/goal`:
 
 ```text
-/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
+/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. <parent>'s checklist is updated. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
 ```
 ````
 
~~~~~

### Round 2 launcher verification

The named round 2 backup was unavailable. The diff uses the pre-edit script reconstructed by reversing the two launcher wording edits.

```text
/goal Read /Users/jensencarlsen/Projects/pocock-orchestration/.claude/worktrees/goal-exits-fix2/.launcher-fix2-wlr48ovs/prompt.md and execute everything below the divider line as the goal. Completion means EITHER (a) the artifacts exist. The prompt file's checklist is updated. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about 60 turns, stop under (b). Start now.
```

```diff
--- make_heredoc.py.before-edit
+++ /Users/jensencarlsen/.claude/skills/fable-prompt-engine/scripts/make_heredoc.py
@@ -36,11 +36,11 @@
 def build_launcher(dest: str, done_state: str, safety_stop: str, max_turns: int) -> str:
     return (
         f"/goal Read {repo_relative(dest)} and execute everything below the divider line as the goal. "
-        f"Completion means EITHER (a) {done_state.rstrip('.')}. The last message shows a status table for "
-        "the items named in the prompt file, states whether any merge, tag or hard-stop action was taken, "
+        f"Completion means EITHER (a) {done_state.rstrip('.')}. The prompt file's checklist is updated. "
+        "The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, "
         "lists each one with the command and its effect, and reports any other actions taken against a constraint. "
         "OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, "
-        "or a constraint it broke, and the last message shows the same table with each unfinished item's current state, "
+        "or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, "
         "the reason for stopping, and anything that was done against a constraint. "
         f"If a safety-stop action is required, stop under (b) and {safety_stop}. "
         f"If not done by about {max_turns} turns, stop under (b). Start now."
```
- 2026-12-03: merged in PR #10 (squash f8b7bbd on autopilot/t3-routing-followups) after a clean recheck at ea12eb8.
