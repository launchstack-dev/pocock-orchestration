# 02 — Wire `--arch` into the skill and the README

**What to build:** the entry point. `SKILL.md` and `README.md` learn that arch
mode exists, where it sits, and how it is invoked.

## Parent

`.scratch/arch-mode/spec.md`

## What to build

- **`SKILL.md` Step 1 — Survey.** Arch mode is an alternative survey, not a
  route. With `--arch`, the survey is the architecture review rather than
  `$FRONTIER --scan`. Add the branch and link `ARCH-MODE.md`.
- **`SKILL.md` Step 2 — Route.** The route table lists two scopes. Add a line
  saying arch mode's output *enters* that table as a `ready-for-agent` queue once
  `to-tickets` has run, rather than being a third row. The distinction is the
  one thing a reader will get wrong.
- **`SKILL.md` frontmatter.** `argument-hint` currently reads "repo or map to
  drive, or nothing to survey everything". It needs to admit `--arch`.
- **`README.md`.** The `## What it does` block shows three invocations; add
  `/autopilot --arch <repo>` with a one-line gloss. Add a short subsection under
  it — not a rewrite — stating the gate exists and that a new seam never
  auto-approves. The README is human-facing and should carry the headline claim,
  not the full six.
- **`README.md` `## Layout`.** The tree lists three files under
  `skills/autopilot/`. Add `ARCH-MODE.md`.

## Notes for the implementer

The repo's `CLAUDE.md` records that every regression found here has been
**fail-open** — a blocked or claimed ticket reported as workable. The doc
equivalent is a sentence that reads as permission where the spec meant
restriction. When you write the README's gate sentence, read it back asking
whether an agent could take it as licence.

**Blocked by:** 01

**Status:** resolved

- [x] `--arch` appears in the frontmatter `argument-hint`
- [x] Step 1 branches to `ARCH-MODE.md` for `--arch`
- [x] Step 2 says arch mode's output enters the route table, and is not a row in it
- [x] `README.md` shows the invocation, the headline gate claim, and the file in
      the layout tree
- [x] No claim in either file contradicts `ARCH-MODE.md`; quote-check the gate
      wording across all three

## Comments

autopilot verdicts (2026-11-02). This is the first live ticket under drive-loop's loop:
- **Frontier:** pass. `FRONTIER #2` in `--local arch-mode`, budget 0 + 5 ≤ 15.
- **Suite:** pass, against uncommitted work, so it is not reusable on resume. 209 passed and ruff is clean; the driver re-ran both.
- **Prove:** `skipped: no verification skill`.
- **Acceptance boxes:** pass. All 5 are ticked. The layout part of box 4 was already met before this ticket (`README.md:200`), which the implementer reported as a conflict.
- **Review:** miss against `7dbd87d`. One hard finding (H1): with `--arch` live, it reaches `to-spec`/`to-tickets`, which have no routing rows and would quiz the user, so an unattended run stalls or auto-answers. Smells S2 (arch-run budget), S4/S6 (README and Step 2 restate the gate) and S7 (a resumed `--arch` can create duplicate tickets) are carried to ticket 03.
- **Repair:** used. `repair: spent`. It added the spec and tickets rows (with fingerprints and the owner set). Its own suite was red because QUEUE-MODE named `to-tickets`, outside its files; the driver changed those two phrases to the **tickets** job.
- **Repair re-check:** pass. Suite 211 passed, ruff clean, H1 traced at `SKILL.md:102-103`. The repair showed the failing-once result (`no row owned by 'to-tickets'`). No scrap evidence in the repaired diff.
