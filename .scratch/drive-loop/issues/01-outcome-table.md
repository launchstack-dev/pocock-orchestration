# 01 — One outcome table: every ending has a tracker write and a bucket

**What to build:** a single outcome table in the skill that every other
document points at. Each outcome (advance, repair, park, decide, go-ahead, halt,
skip) states its GitHub write, its local write, its report bucket, and whether
it ends the ticket, the run, or nothing.

## Parent

`.scratch/drive-loop/spec.md`

## Notes for the implementer

- The circuit breakers say "Halt the run and report when any trips", yet two of
  the five do not halt (two attempts → "park it and move on"; claimed out from
  under you → take the next). Split them into **per-ticket rules** and **run
  halts**, each pointing at an outcome row.
- The escalation list exists in four versions: the skill (seven classes), the
  README (fewer), map mode ("deploys, spends, or touches production") and the
  arch-mode spec (six). Keep **one**, in the skill. Every other place points at
  it. Arch mode already does ("That list governs"), so use it as the model. The
  map's own `## Notes` stays binding.
- Queue mode calls a park a Decide ("Two shapes are **Decide** … Park it as
  `ready-for-human`"). Decide is a batched question with no tracker write. Park
  writes `ready-for-human`. Pick the right one for each shape.
- The status **LANDED** keeps its name, because `bin/frontier` emits it and its
  JSON is frozen. The report bucket for work closed this run becomes **Closed**.
- The local close write is `Status: resolved`. That gap is why arch-mode #1 sat
  claimed for six weeks after landing. Every row that ends a ticket also removes
  the `autopilot` label or the `(autopilot)` marker.
- Go-ahead gains its after-yes row: an explicit per-item yes moves the ticket
  into Drive. The security gate that rides on it is ticket 05; name the row
  here, and leave the gate to 05.
- Do not touch the Drive steps' gate logic; that is ticket 02. This ticket gives
  02's misses somewhere to route.

**Blocked by:** None — can start immediately.

**Status:** ready-for-agent

- [ ] One outcome table exists, with GitHub write, local write, report bucket and what it ends for every outcome
- [ ] Breakers are split into per-ticket rules and run halts; every run halt actually halts
- [ ] Exactly one escalation list exists; the README, queue, map and arch modes point at it rather than restating it
- [ ] Queue mode's Decide/Park wording matches the table
- [ ] The report's buckets are the table's buckets, and "Landed" as a bucket is renamed "Closed"
- [ ] Go-ahead has an after-yes row
- [ ] Full suite green (prose change; nothing in `bin/frontier` changes)
