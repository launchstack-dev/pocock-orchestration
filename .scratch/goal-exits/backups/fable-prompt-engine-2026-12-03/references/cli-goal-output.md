# CLI Goal Output Rules

Use this reference whenever the prompt package is split into a full prompt file and a short `/goal` launcher.

## Save-first rule

When running inside the target repo with Write access (the normal Claude Code case), WRITE the prompt file directly at the launcher's path using the Write tool, state the saved path in the answer, and provide the `/goal` launcher. Do not make the user paste a heredoc for a file you could have written. If it is ambiguous which repo or path the file belongs in, ask the user before writing.

Emit a paste-ready CLI save command only in the fallback cases: no file-write capability, the package is destined for a different machine/repo, or the user explicitly asks for a shell command.

## Mandatory output for split `/goal` prompts

When generating a file-backed `/goal` prompt, the user must always end up with both pieces:

1. **The prompt file on disk** — written by you (save-first rule) with the path confirmed, or, in fallback cases only, a paste-ready CLI save command that writes it to the repo-relative path used by the launcher.
2. **`/goal` launcher** — the exact command the user should run once the file exists.

Do not provide only a downloadable file, only the long prompt, or only the `/goal` command unless the user explicitly asks for that narrower output. A split `/goal` package is incomplete without the saved file (or save command) and launcher together.

## Default path convention

Prefer:

```text
./prompts/<slug>.md
```

Use the user's requested path if provided. The path in the save command and the path in the `/goal` launcher must match exactly.

## Save command template

Use a quoted heredoc delimiter. Wrap the outer code fence with four backticks if the prompt file itself contains triple backticks.

````markdown
Run this from the repo root to create the prompt file:

```bash
mkdir -p prompts && cat > prompts/<slug>.md <<'<DELIMITER>'
# <Prompt Title>

<full prompt content>
<DELIMITER>
```
````

Rules:

- Include `mkdir -p` for the parent directory.
- Use a delimiter that does not appear in the prompt content.
- Use a quoted heredoc delimiter, e.g. `<<'FABLE_PROMPT_EOF'`, so shell interpolation does not alter prompt text.
- Prefer POSIX-safe commands that work in bash/zsh.
- Do not use sandbox paths in user instructions unless the user is operating inside that sandbox.
- Do not include secrets or row/data values in the embedded prompt.

## `/goal` launcher template

```text
/goal Read ./prompts/<slug>.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation shows <check command and output> verifying <observable done state for each named ticket, checklist item, or deliverable>. <parent>'s checklist is updated. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about <N> turns, stop under (b). Start now.
```

Size N at about 10 turns per ticket per expected review round, plus 5 per long gate run the agent must wait for, with a minimum of 40 turns.

Rules:

- Keep the launcher short and measurable.
- Put the full instruction set in the file, not in the launcher.
- Include completion proof in the launcher because `/goal` evaluators judge what the agent surfaces in the conversation.
- Include safety-stop behavior in the launcher.
- The condition has an early-stop branch that passes from any state.
- No clause can become permanently false (no "never happened", no exact turn count).
- Constraints are reported in the final message; the prohibition lives in the prompt file.
- Scope is a closed, named list.
- The turn bound is sized by the rule above and worded "about N".
- The 4,000-character limit is a hard limit on the condition, not a guideline.
- Prefer a stated check with an exit condition (`npm test exits 0`) and the constraint that guards it (`no test file modified`).
- Make sure the launcher path exactly matches the save-command path.

## Full split-output answer shape

Save-first case (default in Claude Code):

1. Brief rationale, only if useful.
2. Write the file with the Write tool; state `Saved to ./prompts/<slug>.md`.
3. `Run this /goal:` followed by the launcher.
4. Optional short notes on where outputs will be created or how to adjust paths.

Fallback case (no write access / different environment / user asked for shell):

1. Brief rationale, only if useful.
2. `Run this from the repo root to create the prompt file:` followed by the shell command.
3. `Then run this /goal:` followed by the launcher.
4. Optional short notes on where outputs will be created or how to adjust paths.

## Validation checklist

Before finalizing, check:

- [ ] The prompt file was saved with Write (or a CLI save command was emitted, fallback cases only).
- [ ] The output includes the exact `/goal` launcher.
- [ ] The saved/save-command path and launcher path match.
- [ ] The heredoc delimiter is quoted and absent from the content.
- [ ] The launcher is concise enough for `/goal`.
- [ ] The file contains the full prompt below the divider, not a placeholder.
- [ ] The launcher includes observable completion evidence.
- [ ] The launcher includes safety-stop behavior.
- [ ] The condition has an early-stop branch that passes from any state.
- [ ] No clause can become permanently false (no "never happened", no exact turn count).
- [ ] Constraints are reported in the final message; the prohibition lives in the prompt file.
- [ ] Scope is a closed, named list.
- [ ] The turn bound is sized by the rule above and worded "about N".
