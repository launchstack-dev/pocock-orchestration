# 24: Ask-module loose ends from PR #11's review

Status: needs-triage
Blocked by: None
Source: PR #11 independent review, "Deferred (review-debt)", 2026-12-03.

## Items

- SKILL.md `## Roles` **TDD worker**: a builder disputing a TDD test goes "to the arbiter" with no options or evidence named — a seventh caller the spec, ADR-0003 ("six callers") and GLOSSARY don't list. ➡️ Name it in the callers (uphold the test or the builder; evidence: the test, the builder's report, the spec line) and say "seven" in ADR-0003.
- T3.md intro: "Ask only about missing or unavailable routes" is a question outside Ask, with no unattended tier. ➡️ Make it an `ask:` (setup is attended, so behaviour is unchanged).
- T3.md delegate-brief sentence: the brief contents don't list "attended or unattended", though Ask requires every brief to say it. ➡️ Add it to the list.
- README `--auto-grill` bullet says only a new seam goes to the owner; D2's no-charter policy also sends deleted owner-facing commands or flags and ADR/CLAUDE.md contradictions. ➡️ One clause.

## Comments
