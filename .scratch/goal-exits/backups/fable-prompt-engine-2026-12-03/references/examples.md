# Examples

## Example 1: review and goalset a repo

User intent: "review this project and set goals for what we need next."

Prompt architecture:

- file-backed `/goal`
- calibration artifact first
- repo evidence beats prompt assumptions
- no broad source edits
- artifacts under `runs/<date>-review-goalset/`
- red-team and self-grade

Key sections:

```markdown
# mission
review the project from the current repo state, abstract what the system is, and goalset what needs to happen next.

# prompt calibration
this prompt is a strong starting hypothesis, not an infallible description. the repo, tests, docs, and tool outputs outrank this prompt for current state.

# safety-stop
halt before deploys, production data mutation, committing/pushing, public publishing, spending money, or credential changes.

# definition of done
a future builder can open recap.md, understand current state, and know the next work sequence without asking the owner for clarification.
```

## Example 2: finish an existing app

Use a build-run prompt with:

- audit before edits
- define first real user and core flow
- gap map ranked by distance to first user
- only build critical path
- run tests and visual verification
- red-team security/UX/data risks
- package with quickstart and screenshots

## Example 3: research-heavy product idea

Use a research+build prompt with:

- current-source research required
- competing hypotheses
- citations for claims
- no invented quotes/stats
- wedge selection
- smallest usable slice
- assumption/validation split in recap

## Example 4: prompt review

Use a direct response:

1. Extract the implicit IntentSpec.
2. Identify contradictions, missing stop conditions, weak verification, over-prescription, stale facts, and autonomy blockers.
3. Rewrite into either a direct prompt or file-backed prompt.
4. Include a short explanation of what changed and why.

## Example 5: Claude Code skill or subagent

If the user asks for reusable behavior inside Claude Code:

- create `.claude/skills/<name>/SKILL.md` for recurring instructions/checklists/workflows;
- create `.claude/agents/<name>.md` for isolated specialist work with scoped tools;
- include clear frontmatter descriptions because Claude uses descriptions to invoke them;
- keep broad always-on rules in `CLAUDE.md`, and conditional procedures in skills.


## Example 6: split `/goal` output

When the prompt is too long for a `/goal` condition, output both pieces:

````markdown
Run this from the repo root to create the prompt file:

```bash
mkdir -p prompts && cat > prompts/review-goalset.md <<'FABLE_PROMPT_EOF'
# Review + Goalset Prompt

<full file-backed prompt>
FABLE_PROMPT_EOF
```

Then run this `/goal`:

```text
/goal Read ./prompts/review-goalset.md and execute everything below the divider line as the goal. Completion means EITHER (a) the conversation gives the paths of the completed review report and goalset and shows the command and test output supporting the review. The goalset's checklist is updated. The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, lists each one with the command and its effect, and reports any other actions taken against a constraint. OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, or a constraint it broke, and the last message shows the same table with the current state of each unfinished deliverable, the reason for stopping, and anything that was done against a constraint. If a safety-stop action is required, stop under (b) and report the exact plan/diff/command, expected effect, rollback, and remaining safe work. If not done by about 40 turns, stop under (b). Start now.
```
````

Do not give only the `/goal` launcher. The user needs the file-save command too.
