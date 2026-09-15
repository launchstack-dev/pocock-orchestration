"""Tests for the frontier computation.

The status precedence and the edge parsing are the whole safety story: a ticket
wrongly called FRONTIER gets driven out of order, unattended. Both regressions
that shipped during development are pinned here — bare local edge numbers, and
native GitHub dependencies read as no edges at all.
"""

from __future__ import annotations

import pytest


def gh(num, *, state="OPEN", body="", labels=("ready-for-agent",), assignees=(),
       held=False):
    return {
        "id": num,
        "title": f"ticket {num}",
        "state": state,
        "body": body,
        "labels": list(labels),
        "assignees": list(assignees),
        "held": held,
    }


class StubDeps:
    """Stands in for the native-dependencies API."""

    def __init__(self, edges=None):
        self.edges = edges or {}
        self.available = True

    def blockers_of(self, num):
        return self.edges.get(num, [])


def statuses(rows):
    return {r["id"]: r["status"] for r in rows}


# --------------------------------------------------------------------------- #
# Edge parsing
# --------------------------------------------------------------------------- #


def test_section_stops_at_next_heading(f):
    body = "## Blocked by\n- #4\n\n## Acceptance\n- #99 not an edge\n"
    assert "#4" in f.section(body, "Blocked by")
    assert "#99" not in f.section(body, "Blocked by")


def test_blockers_of_reads_hash_refs(f):
    assert f.blockers_of("## Blocked by\n- #16 (why)\n- #17\n") == [16, 17]


def test_blockers_of_none_means_no_edges(f):
    assert f.blockers_of("## Blocked by\nNone — can start immediately.\n") == []


def test_blockers_of_absent_section(f):
    assert f.blockers_of("## What to build\nA thing.\n") == []


def test_github_refs_require_a_hash(f):
    """A bare number in a GitHub body is prose, not an edge.

    "80% of requests" must not become a dependency on #80.
    """
    assert f.blockers_of("## Blocked by\n80% of requests\n") == []


def test_local_refs_allow_bare_numbers(f):
    """Local tickets number edges bare: "**Blocked by:** 02, 04"."""
    assert sorted(int(n) for n in f.LOCAL_REF.findall("02, 04")) == [2, 4]


def test_local_refs_ignore_prose_none(f):
    assert f.LOCAL_REF.findall("None — can start immediately.") == []


def test_parents_in_reads_both_shapes(f):
    assert f.parents_in("## Parent\nSpec #15.\n") == {15}
    assert f.parents_in("Body text.\n\nPart of #79\n") == {79}


def test_commit_ref_matches_ticket_forms(f):
    subjects = "guide: things (ticket #16)\nfix: thing, closes #17\n"
    assert {int(a or b) for a, b in f.COMMIT_REF.findall(subjects)} == {16, 17}


# --------------------------------------------------------------------------- #
# Status precedence
# --------------------------------------------------------------------------- #


def test_unblocked_ticket_is_frontier(f):
    issues = {1: gh(1, body="## Blocked by\nNone.\n")}
    assert statuses(f.classify(issues, {1}, local=False)) == {1: "FRONTIER"}


def test_open_blocker_blocks(f):
    issues = {1: gh(1), 2: gh(2, body="## Blocked by\n- #1\n")}
    rows = f.classify(issues, {2}, local=False)
    assert statuses(rows) == {2: "BLOCKED"}
    assert rows[0]["waiting_on"] == ["#1"]


def test_closed_blocker_does_not_block(f):
    issues = {1: gh(1, state="CLOSED"), 2: gh(2, body="## Blocked by\n- #1\n")}
    assert statuses(f.classify(issues, {2}, local=False)) == {2: "FRONTIER"}


def test_unknown_blocker_fails_closed(f):
    """An edge naming an issue we cannot see must not read as satisfied."""
    issues = {2: gh(2, body="## Blocked by\n- #999\n")}
    rows = f.classify(issues, {2}, local=False)
    assert rows[0]["status"] == "BLOCKED"
    assert rows[0]["waiting_on"] == ["#999(UNKNOWN)"]


def test_assignee_means_claimed(f):
    issues = {1: gh(1, assignees=("someone",))}
    rows = f.classify(issues, {1}, local=False)
    assert rows[0]["status"] == "CLAIMED"
    assert "someone" in rows[0]["note"]


def test_landed_outranks_claimed_and_blocked(f):
    """Precedence: work that already exists is reported before anything else."""
    issues = {
        1: gh(1),
        2: gh(2, body="## Blocked by\n- #1\n", assignees=("someone",)),
    }
    rows = f.classify(issues, {2}, local=False, landed={2})
    assert rows[0]["status"] == "LANDED"


def test_claimed_outranks_blocked(f):
    issues = {1: gh(1), 2: gh(2, body="## Blocked by\n- #1\n", assignees=("x",))}
    assert statuses(f.classify(issues, {2}, local=False)) == {2: "CLAIMED"}


@pytest.mark.parametrize(
    "landed,assignees,body,expected",
    [
        ({2}, ("x",), "## Blocked by\n- #1\n", "LANDED"),
        (set(), ("x",), "## Blocked by\n- #1\n", "CLAIMED"),
        (set(), (), "## Blocked by\n- #1\n", "BLOCKED"),
        (set(), (), "## Blocked by\nNone.\n", "FRONTIER"),
    ],
)
def test_full_precedence_ladder(f, landed, assignees, body, expected):
    issues = {1: gh(1), 2: gh(2, body=body, assignees=assignees)}
    rows = f.classify(issues, {2}, local=False, landed=landed)
    assert rows[0]["status"] == expected


# --------------------------------------------------------------------------- #
# Native dependencies — the fail-open regression
# --------------------------------------------------------------------------- #


def test_native_dependency_blocks_without_a_text_section(f):
    """The shipped bug: no `## Blocked by` section, so the graph evaporated.

    yard-crm #91 was natively blocked by #90 and reported FRONTIER.
    """
    issues = {90: gh(90, body="## Question\nDeploy.\n"),
              91: gh(91, body="## Question\nBuild.\n")}
    rows = f.classify(issues, {91}, local=False, deps=StubDeps({91: [90]}))
    assert rows[0]["status"] == "BLOCKED"
    assert rows[0]["waiting_on"] == ["#90"]


def test_native_dependency_clears_when_blocker_closes(f):
    issues = {90: gh(90, state="CLOSED"), 91: gh(91)}
    rows = f.classify(issues, {91}, local=False, deps=StubDeps({91: [90]}))
    assert rows[0]["status"] == "FRONTIER"


def test_text_and_native_edges_are_unioned(f):
    """Either source alone fails open, so both are read."""
    issues = {1: gh(1), 2: gh(2, state="CLOSED"),
              3: gh(3, body="## Blocked by\n- #2\n")}
    rows = f.classify(issues, {3}, local=False, deps=StubDeps({3: [1]}))
    assert rows[0]["status"] == "BLOCKED"
    assert rows[0]["waiting_on"] == ["#1"]


def test_no_deps_object_still_reads_text_edges(f):
    issues = {1: gh(1), 2: gh(2, body="## Blocked by\n- #1\n")}
    assert statuses(f.classify(issues, {2}, local=False)) == {2: "BLOCKED"}


# --------------------------------------------------------------------------- #
# Local tracker
# --------------------------------------------------------------------------- #


def local(num, *, status="ready-for-agent", edges=(), assignees=None, held=None):
    base, holder = status, ""
    if "(" in status:
        base = status.split("(")[0].strip()
        holder = status.split("(")[1].rstrip(")").strip()
    return {
        "id": num,
        "title": f"local {num}",
        "state": "CLOSED" if base in {"resolved", "done"} else "OPEN",
        "status": base,
        "body": "",
        "labels": [base],
        "edges": list(edges),
        "path": f".scratch/x/issues/0{num}.md",
        "assignees": (
            assignees
            if assignees is not None
            else ([holder or "someone"] if base in {"claimed", "in-progress"} else [])
        ),
        "held": held if held is not None else base in {"ready-for-human", "wontfix"},
    }


def test_local_edges_come_from_the_parsed_list(f):
    issues = {2: local(2), 3: local(3, edges=[2])}
    assert statuses(f.classify(issues, {3}, local=True)) == {3: "BLOCKED"}


def test_local_resolved_blocker_unblocks(f):
    issues = {2: local(2, status="resolved"), 3: local(3, edges=[2])}
    assert statuses(f.classify(issues, {3}, local=True)) == {3: "FRONTIER"}


# --- Spec 5: local `Status: claimed` was ignored -------------------------- #


def test_local_status_claimed_is_a_claim(f):
    """The shipped bug: CLAIMED came from assignees, which local tickets lack.

    issue-tracker-local.md: "Claim: set `Status: claimed` and save before any
    work." A claimed local ticket reported FRONTIER and would be driven.
    """
    issues = {1: local(1, status="claimed")}
    assert statuses(f.classify(issues, {1}, local=True)) == {1: "CLAIMED"}


def test_local_ready_for_human_is_held(f):
    """Autopilot writes this itself when parking; picking it up would loop."""
    issues = {1: local(1, status="ready-for-human")}
    rows = f.classify(issues, {1}, local=True)
    assert rows[0]["status"] == "HELD"


def test_split_status_separates_state_from_holder(f):
    assert f.split_status("claimed (autopilot)") == ("claimed", "autopilot")
    assert f.split_status("ready-for-agent") == ("ready-for-agent", "")


def test_local_loader_reads_claim_and_hold(f, tmp_path, monkeypatch):
    """End to end through the file format, not just the dicts."""
    d = tmp_path / ".scratch" / "feat" / "issues"
    d.mkdir(parents=True)
    (d / "01-a.md").write_text("# 01 — A\n\n**Status:** claimed (autopilot)\n")
    (d / "02-b.md").write_text("# 02 — B\n\n**Status:** ready-for-human\n")
    (d / "03-c.md").write_text("# 03 — C\n\n**Status:** ready-for-agent\n")
    monkeypatch.chdir(tmp_path)
    issues = f.load_local("feat")
    rows = f.classify(issues, {1, 2, 3}, local=True)
    assert statuses(rows) == {1: "CLAIMED", 2: "HELD", 3: "FRONTIER"}
    assert rows[0]["mine"] is True


# --- Spec 8: autopilot's claim was indistinguishable from the user's ------ #


def test_held_label_outranks_a_clear_frontier(f):
    issues = {1: gh(1, labels=("ready-for-human",), held=True)}
    assert statuses(f.classify(issues, {1}, local=False)) == {1: "HELD"}


def test_own_claim_is_marked_resumable(f):
    """Same assignee as the user, so the label is what distinguishes it."""
    issues = {1: gh(1, labels=("ready-for-agent", "autopilot"),
                    assignees=("launchstack-dev",))}
    rows = f.classify(issues, {1}, local=False)
    assert rows[0]["status"] == "CLAIMED"
    assert rows[0]["mine"] is True
    assert "resumable" in rows[0]["note"]


def test_unmarked_claim_is_not_mine(f):
    """A human's claim uses the very same account — it must not look resumable."""
    issues = {1: gh(1, assignees=("launchstack-dev",))}
    rows = f.classify(issues, {1}, local=False)
    assert rows[0]["status"] == "CLAIMED"
    assert rows[0]["mine"] is False
    assert "resumable" not in rows[0]["note"]


def test_held_outranks_claimed(f):
    issues = {1: gh(1, labels=("ready-for-human", "autopilot"),
                    assignees=("x",), held=True)}
    assert f.classify(issues, {1}, local=False)[0]["status"] == "HELD"


def test_landed_outranks_held(f):
    issues = {1: gh(1, labels=("ready-for-human",), held=True)}
    assert f.classify(issues, {1}, local=False, landed={1})[0]["status"] == "LANDED"


# --------------------------------------------------------------------------- #
# Type labelling
# --------------------------------------------------------------------------- #


def test_wayfinder_type_is_surfaced(f):
    issues = {1: gh(1, labels=("wayfinder:prototype", "bug"))}
    assert f.classify(issues, {1}, local=False)[0]["type"] == "wayfinder:prototype"
