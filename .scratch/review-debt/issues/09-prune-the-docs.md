# 09 — Prune the skill docs against writing-for-agents

**What to build:** the four markdown files obey the standard they are written
to. Five findings, all from `writing-for-agents`:

1. **Frontmatter** — a user-invoked skill's description is human-facing with
   trigger lists stripped (`SKILL-MECHANICS.md`). `autopilot` sets
   `disable-model-invocation: true` yet ships a model-facing trigger list that
   nothing can fire on.
2. **Caching the environment** — `--help` is restated in four places. "Leave the
   one-file, one-command lookups to the environment, where they cannot go stale."
3. **Duplication** — the lane table, the primitives list and the
   Decisions-so-far rationale each exist verbatim in two files. An edit to the
   lanes is a three-file edit.
4. **Negation** — four unpaired prohibitions. Prompt the positive.
5. **No-op** — the *Resuming* section's closing lines restate what Step 4
   already demands.

**Blocked by:** 08

**Status:** ready-for-agent

- [ ] The description is a human-facing one-liner
- [ ] `--help` output is documented in one place
- [ ] Each duplicated meaning has one home, with the others pointing at it
- [ ] Each prohibition either states the positive target or is cut
- [ ] Every remaining line changes behaviour versus the default
