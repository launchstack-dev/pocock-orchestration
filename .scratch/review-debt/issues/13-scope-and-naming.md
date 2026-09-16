# 13 — Tidy the seam #04 left

**What to build:** three findings from the #04 review. None is a defect; all
three are the seam not yet settling.

1. **`Scope.as_json` leaks an output format into a domain object.** It returns
   `{self.kind: self.value}`, which exists only because `--scan --json`
   publishes the old selector dict. `Scope.all_open().as_json()` yields
   `{"all-open": None}` — a shape nothing emits and nothing can consume, so it
   is Speculative Generality today and a latent wrong shape if local mode is
   ever wired into `--scan --json`. The string `kind` survives only because
   `as_json` needs it as a key; three small subclasses would delete both it and
   the switch inside `select`. Relatedly, `value: int | str | None` reaches
   `map_children(map_id: int)` unnarrowed, and nothing type-checks that — ruff's
   `ANN` rules are not selected and mypy is not installed.

2. **Four meanings of "frontier" in one file.** `Frontier` the class,
   `frontier` the bucket, `frontier_of` the function, `FRONTIER` the status.
   `Frontier.frontier` is the symptom, and it is a Middle Man used once, in
   `return 0 if found.frontier else 3`. Also `scan_repo` still names its
   accumulator `claimed` — the exact status-name collision that `taken` was
   introduced to avoid — and then passes `taken=claimed`.

3. **Per-scope recomputation.** `open_ids` and `parents` (a regex over every
   issue body) moved inside `frontier_of`, so a `--scan` repo with several
   scopes now derives them once per scope rather than once per repo:
   O(scopes x issues) where it was O(issues). Irrelevant at current sizes;
   `codebase-design` counts performance as interface, so it is worth a decision
   rather than a drift.

4. **Two tracker-kind branches the #05 seam did not absorb.** `run()` picks
   `Scope.all_open()` in an `elif use_local:` — choosing a scope *because* the
   tracker is local is exactly the switch the seam retired elsewhere, and a
   `tracker.default_scope()` would take it. `scan_repo`'s
   `if kind != "GitHub": return` hard-codes GitHub ahead of any adapter, so a
   second non-GitHub tracker cannot be scanned however well it implements the
   interface.

**Blocked by:** None — can start immediately.

**Status:** ready-for-agent

- [ ] The selector's JSON shape is produced where JSON is produced, not by the domain object
- [ ] A scope that cannot be a map cannot reach `map_children`
- [ ] One meaning per name; the accumulator does not reuse a status name
- [ ] `open_ids` and `parents` are derived once per repo, or the per-scope cost is a stated choice
- [ ] Choosing a scope and choosing whether a repo is scannable go through the tracker, not a kind check
