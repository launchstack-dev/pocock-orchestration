# 05 — A tracker seam, so `local` stops being a flag argument

**What to build:** GitHub and local-markdown become two trackers behind one
small interface — an `edges_of(ticket)` and whatever else the frontier needs —
so the `local` boolean disappears from `classify()`'s signature.

The same switch on tracker kind is written in three places today: choosing the
loader, choosing how edges are read, and choosing whether commit-derived LANDED
applies. One seam retires all three.

Use `/codebase-design` for the vocabulary before choosing where the seam goes.

**Blocked by:** 04

**Status:** ready-for-agent

- [ ] `classify()` no longer takes `local`
- [ ] Each tracker owns how its edges and claims are read
- [ ] The two regex grammars stay separate — bare numbers are edges locally and prose on GitHub
- [ ] Tests cover both trackers through the seam
