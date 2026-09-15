# 04 — One frontier computation, called from both entry points

**What to build:** `scan()` and `main()` stop duplicating the frontier
computation. Extract one function that takes the issues and a selector and
returns the classified rows; `scan()` becomes a loop over repos plus rendering.

The duplicated hunk is the `open_ids` / `parents` derivation and the
status-bucket split, currently written twice. `scan()` is also doing five
unrelated jobs, which is why it trips `C901 16 > 10`.

**Blocked by:** 01, 03

**Status:** ready-for-agent

- [ ] One function computes the frontier; both entry points call it
- [ ] `ruff check` reports no `C901` for `scan`
- [ ] The bucket split (frontier/landed/claimed/held/blocked) exists once
- [ ] All four modes produce byte-identical output to before the change
