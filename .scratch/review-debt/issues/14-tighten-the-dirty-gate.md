# 14 — Tighten the dirty gate

**What to build:** four findings from the #07 review. The gate works; these are
about it being exactly right rather than roughly right.

1. **The `.scratch/` carve-out is wider than the problem it solves.** Exempting
   the whole tracker directory was needed because claiming a ticket writes to
   it — but the tracker is also where a human's in-flight work can live. Someone
   hand-editing a ticket, or `/to-tickets` writing a batch, dirties only
   `.scratch/` and the gate stays silent. Narrower options exist: exempt only
   `Status:`-line deltas (`git diff -U0` over the tracker), or only the specific
   file the run is about to claim. Note the second is not available to
   `frontier` alone — it does not know what the driver will claim — so the
   `Status:`-delta rule is the one this ticket can implement.

2. **Porcelain parsing is ad-hoc.** `line[3:].split(" -> ")[-1].strip().strip('"')`
   is applied to every line regardless of status letter and does not unescape:
   a path with a non-ASCII character comes back as `caf\303\251.py`. Verified
   benign today — spaces, `.scratchpad`, `my.scratch`, nested paths, untracked
   `.scratch/` and a sub-directory cwd all classify correctly, and the escape
   leak errs toward refusing — but `--porcelain -z` or `--porcelain=v2` is exact
   rather than lucky.

3. **Magic-number asymmetry.** `EXIT_DIRTY = 5` is named and documented while
   its siblings stay literals: `die("tracker holds no issues", 3)` and
   `def die(msg, code: int = 4)`. Name all three or none.

4. **The skill docs understate the behaviour.** `README.md` and `SKILL.md` say a
   repo with a dirty tree is "skipped with the reason reported", which is true
   of `--scan` but not of single-scope modes, which now refuse outright with a
   distinct exit code. The docs also do not mention `--allow-dirty` or exit 5.

5. **README's exit-code table is stale.** It lists only `0`/`3`/`4`, omitting
   `5` (dirty tree) and `2` (usage error, added by #12 for an empty `--local` or
   `--roots`). The module docstring is accurate and complete; README is the
   user-facing contract and now disagrees with it.

**Blocked by:** None — can start immediately.

**Status:** ready-for-agent

- [ ] Tracker dirt is exempt only where it is genuinely bookkeeping, and a test pins a human's ticket edit still blocking
- [ ] Porcelain output is parsed exactly, including escaped and renamed paths, with tests
- [ ] Exit codes are named consistently
- [ ] README.md and SKILL.md describe the refusal, `--allow-dirty`, and the full exit-code set including 2 and 5
