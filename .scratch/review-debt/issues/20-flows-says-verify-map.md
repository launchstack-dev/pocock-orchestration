# 20: flows says "the `verify-*` map"

Status: needs-triage
Blocked by: None (can start immediately)
Weight: Lite. One line and one test path.

**What to build:** `skills/flows/SKILL.md:63` says "the `verify-*` map", but GLOSSARY says to avoid "verify map". Change it to "in the verify skill or a `/qa` run", and add `skills/flows/SKILL.md` to the files `test_no_proof_or_verify_map_in_skill_files` scans (and make the ban match "`verify-*` map").

- [ ] flows uses "verify skill"; the ban test scans flows and catches the old wording.
- [ ] `python3 -m pytest -q` green.

## Comments

- 2026-12-03: filed from the PR #8 arbiter ruling (deferred: outside that PR's diff).
