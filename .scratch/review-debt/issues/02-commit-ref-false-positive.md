# 02 — Stop COMMIT_REF marking the wrong ticket LANDED

**What to build:** a commit subject like `Add widget (#412)` no longer marks
issue #412 as LANDED. The `\(#(\d+)\)` branch matches a squash-merge PR number,
and LANDED is the status that tells the user a ticket is finished — so a false
positive says "close this, it's done" about untouched work.

The code already knows the risk and guards only local mode; the same reasoning
applies on GitHub. Decide deliberately whether a bare `(#N)` counts at all, and
collapse the two-group alternation into one capture group while there.

**Blocked by:** 01

**Status:** ready-for-agent

- [ ] A test pins that a squash-merge subject does not mark that issue LANDED
- [ ] A test pins that `(ticket #16)` and `closes #17` still do
- [ ] `COMMIT_REF` has one capture group; `landed_refs` drops the `(a or b)` unpack
- [ ] Reverting the fix makes the new test fail
