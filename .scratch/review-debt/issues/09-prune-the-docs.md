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

Two more, found by the #08 review:

6. **A positional pointer that this very pass will break.** `MAP-MODE.md` says
   "opening with the disclaimer from [SKILL.md](SKILL.md) Step 3". Naming a step
   number goes stale the moment this pruning renumbers anything; name the
   concept instead. The chain also points at autopilot's *copy* rather than
   `triage/SKILL.md`, its authority, so the two can drift apart silently.
7. **A pointer importing rules that fight its own demand.** The park says "The
   park comment is an agent brief (`$SKILLS/triage/AGENT-BRIEF.md`) carrying the
   evidence". But `AGENT-BRIEF.md` is specified for a ticket moving to
   `ready-for-agent` — the opposite of a park — and its durability rules say not
   to reference file paths or line numbers, which fights "carrying the
   evidence". `triage/SKILL.md` supplies the missing qualifier: the park uses
   the "**same structure as** an agent brief". Restore *structure*.

Also consider whether the every-comment disclaimer rule belongs inside Step 3
item 1 ("Claim, with your name on it") at all. It is Step-3-wide reference
sitting in one step's imperative, four items away from the park that most needs
it; the paragraph after item 5 is the slot for a step-wide rule.

**Blocked by:** 08

**Status:** ready-for-agent

- [ ] The description is a human-facing one-liner
- [ ] `--help` output is documented in one place
- [ ] Each duplicated meaning has one home, with the others pointing at it
- [ ] Each prohibition either states the positive target or is cut
- [ ] Every remaining line changes behaviour versus the default
- [ ] Pointers name concepts, not step numbers, and point at authorities not copies
- [ ] The park points at the agent brief's *structure*, per the triage skill's wording
