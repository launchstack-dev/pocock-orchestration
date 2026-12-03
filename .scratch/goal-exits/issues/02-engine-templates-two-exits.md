# 02: fable-prompt-engine's launcher templates get the same two exits

Status: needs-info
Blocked by: 01, and the owner's yes to edit the global ~/.claude/skills/fable-prompt-engine (back up first; not under git, so record the diff in this ticket's Comments)
Weight: Lite. Same wording as ticket 01 in the engine's references, examples, SKILL.md lines and make_heredoc.py.

**What to build:** spec section 5 plus the engine files listed under "Files to change": cli-goal-output.md template, Rules and checklist; examples.md; prompt-patterns.md and fable-5-agent-guidance.md launchers (they carry the same "Stop after <N> turns" ending); SKILL.md launcher lines; make_heredoc.py `--launcher` output (run it once and paste the output).

- [ ] `grep -rn "Stop after" ~/.claude/skills/fable-prompt-engine` returns nothing.
- [ ] make_heredoc.py --launcher output matches the new template.
- [ ] A fresh reviewer confirms no remaining clause in either skill can become permanently false (spec acceptance 4).
