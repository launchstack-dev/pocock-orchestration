# 10 — Drop QUEUE-MODE's inferred prefactor ordering

**What to build:** QUEUE-MODE stops telling the driver to reorder tickets on its
own judgement. It currently says to drive a prefactor ticket first "even when
the edges do not say so", which contradicts the main skill's "Computed by
`bin/frontier`, never by reading issues and reasoning about order."

If prefactor-first matters, it belongs as a blocking edge on the ticket, which
is a thing to say in the report — not a reordering to perform silently.

**Blocked by:** None — can start immediately.

**Status:** ready-for-agent

- [ ] The inferred-ordering instruction is gone
- [ ] Frontier order is the frontier's to decide
- [ ] A missing prefactor edge is reported as a finding instead
