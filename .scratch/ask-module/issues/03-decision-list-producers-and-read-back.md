# 03: Every decision-list producer uses the one format, and runs read replies each turn

Status: resolved (merged to integration)
Blocked by: 01
Weight: Standard. It changes the run's state reading (Reload state) and one line of run-guard.sh's message, but not its patterns or exit codes.

## Parent

`.scratch/ask-module/spec.md`

## What to build

The decision list is one defined thing that every producer writes to and the run reads back. The owner answers on the parent, and the next turn acts on the answer.

- **Producers post an entry in Ask's format and stop restating it:**
  - returned decisions, with the return label as a follow-up comment on that entry;
  - parked units and parked PRs;
  - reflect/correct proposals;
  - the missing-`acceptance.json` PR;
  - run with no charter yet;
  - hard stops.
- **Run step 1 (Reload state)** reads replies on open entries every turn:
  - an answer settles the entry (`Settled D<n>: …`) and unblocks what waited;
  - ✗ or 👍 on a returned entry moves its redo ticket or closes it. This moves first-turn-only return processing into step 1;
  - an unreadable reply leaves the entry open;
  - entries from before the format are read as free text.
- **Ask gets the read-before-post rule** so entries aren't duplicated after compaction.
- **Consumers draw from the open entries,** grouped human, then hard stop, then returned: run step 5's "waiting on the user", step 6's closing list (owner checks still come from `acceptance.json`), and build's report.
- **`skills/autopilot/bin/run-guard.sh:26`:** the message says to post a hard-stop entry on the decision list (autopilot SKILL.md, Ask) with the exact command and a recommended answer. Coordinate with candidate 3 (`hard-stops`), which also edits this line.

## Acceptance criteria

- [ ] Every "decision list" mention outside Ask either points to Ask or names an entry kind. None defines a location or format.
- [ ] Run step 1 processes replies each turn. The first-turn "process returns" sentence is gone.
- [ ] The closing list and build report are described as the open entries, grouped by kind.
- [ ] run-guard's patterns and exit code are unchanged. `tests/test_run_guard.py` gains one assertion that a blocked command's stderr names the decision list.
- [ ] The PR description shows one sample entry of each kind (human, returned, hard stop) and one settled reply.
- [ ] `python3 -m pytest -q` passes.
