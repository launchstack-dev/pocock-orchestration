"""Tests for the frontier computation.

The status precedence and the edge parsing are the whole safety story: a ticket
wrongly called FRONTIER gets driven out of order, unattended. Both regressions
that shipped during development are pinned here — bare local edge numbers, and
native GitHub dependencies read as no edges at all.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

FRONTIER = Path(__file__).resolve().parents[1] / "skills/autopilot/bin/frontier"


def run_frontier(cwd, *args, env=None):
    """Run the script as a process, so exit codes are the real contract."""
    return subprocess.run(
        [sys.executable, str(FRONTIER), *args],
        cwd=str(cwd), capture_output=True, text=True,
        env={**os.environ, **env} if env else None,
    )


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


def github(f, deps, *, landed=()):
    """A `GitHubTracker` over `deps`, with its commit-log reading pinned.

    `deps` is positional and never defaulted, here as in the adapter itself:
    `None` means text `## Blocked by` edges only, which is a weaker graph, and
    a test that reads one should say so.

    `classify` asks the tracker for its LANDED set rather than taking one as a
    parameter, so a classification test that left the tracker to read the real
    commit log would be reading *this* repo's history — a subject here saying
    "closes #13" would quietly turn a FRONTIER case LANDED, and the suite would
    depend on what has been committed lately. The tests below are about edges
    and precedence, so the log is answered from `landed`; the tests that are
    about the log itself stub `git log` and use the adapter unpinned.
    """
    tracker = f.GitHubTracker(deps)
    pinned = set(landed)
    tracker.landed = lambda issues: pinned
    return tracker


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


def stub_git_log(monkeypatch, f, subjects):
    """Make `landed_refs` read `subjects` instead of the real git log.

    The fake pins the command shape it is standing in for. Without that, the
    subjects handed back stop being evidence about anything: reading whole
    commit bodies (`%B`) or dropping the limit would still pass every test
    below while changing what `landed_refs` actually sees in a real repo.
    """
    def fake_run(argv, **kwargs):
        assert argv[:2] == ["git", "log"]
        assert "--pretty=%s" in argv, "subjects only — a body may quote a ref"
        assert any(re.fullmatch(r"-\d+", arg) for arg in argv), "bounded history"
        return SimpleNamespace(stdout=subjects, returncode=0)
    monkeypatch.setattr(f.subprocess, "run", fake_run)


def test_landed_refs_reads_keyword_forms(f, monkeypatch):
    """The keyword forms are how a commit deliberately names its ticket."""
    stub_git_log(monkeypatch, f, (
        "guide: things (ticket #16)\n"
        "fix: thing, closes #17\n"
        "tracker: thing, fixes #18\n"
        "tracker: thing, resolves #19\n"
    ))
    assert f.landed_refs() == {16, 17, 18, 19}


def test_landed_refs_keyword_needs_no_corroboration(f, monkeypatch):
    """A keyword is a deliberate signal, so it counts on its own.

    resume-maker's `#16`-`#19` are real issues, but the point is that the
    keyword is trusted whatever the tracker holds: an issue closed and pruned,
    or a commit landed before the issue list was fetched, still reads as landed.
    """
    stub_git_log(monkeypatch, f, "fix: thing, closes #17\n")
    assert f.landed_refs(known_issues={3, 4, 5}) == {17}


def test_landed_refs_bare_candidate_counts_when_it_is_a_known_issue(f,
                                                                   monkeypatch):
    """resume-maker `98aa929`: a keyword-free subject naming a real issue.

    "research: verify four best-practices adoptions at their primary sources
    (#13)" — #13 is a genuine issue, closed, titled that same work. Dropping
    bare candidates outright missed it, which leaves a landed ticket reporting
    FRONTIER for autopilot to drive a second time.
    """
    stub_git_log(monkeypatch, f, "research: verify four adoptions (#13)\n")
    assert f.landed_refs(known_issues=set(range(3, 25))) == {13}


def test_landed_refs_bare_candidate_is_ignored_when_not_an_issue(f, monkeypatch):
    """resume-maker `00d1a84`: `(#2)` is a merged PR, not an issue.

    Issues and pull requests draw from one number sequence, so a number is one
    or the other and never both — and the loaded tracker holds issues only.
    #2 is absent from resume-maker's issue set, so the candidate was a PR.
    """
    stub_git_log(monkeypatch, f, "feat: executive resume positioning (#2)\n")
    assert f.landed_refs(known_issues=set(range(3, 25))) == set()


def test_landed_refs_ignores_bare_candidates_with_no_issue_set(f, monkeypatch):
    """With nothing to corroborate against, a bare candidate is not evidence."""
    stub_git_log(monkeypatch, f, "Add widget (#412)\n")
    assert f.landed_refs() == set()


def test_squash_merge_pr_number_does_not_mark_a_ticket_landed(f, monkeypatch):
    """End to end: a squash-merge PR number marks nothing in the tracker.

    A false LANDED says "close this, it's done" about work nobody has started.
    The tracker here holds issue #13 and no issue #2, which is exactly
    resume-maker: `00d1a84 feat: executive resume positioning… (#2)` is a
    merged PR, so #2 corroborates against nothing and #13 stays workable.
    """
    stub_git_log(monkeypatch, f, "feat: executive resume positioning (#2)\n")
    issues = {13: gh(13, body="## Blocked by\nNone.\n")}
    assert f.landed_refs(known_issues=set(issues)) == set()
    rows = f.classify(issues, {13}, f.GitHubTracker(StubDeps()))
    assert statuses(rows) == {13: "FRONTIER"}


def test_bare_reference_to_a_known_issue_marks_it_landed(f, monkeypatch):
    """End to end the other way: the #13 case reports LANDED, not FRONTIER."""
    stub_git_log(monkeypatch, f, "research: verify four adoptions (#13)\n")
    issues = {13: gh(13, body="## Blocked by\nNone.\n")}
    rows = f.classify(issues, {13}, f.GitHubTracker(StubDeps()))
    assert statuses(rows) == {13: "LANDED"}


# --------------------------------------------------------------------------- #
# Status precedence
# --------------------------------------------------------------------------- #


def test_unblocked_ticket_is_frontier(f):
    issues = {1: gh(1, body="## Blocked by\nNone.\n")}
    assert statuses(f.classify(issues, {1}, github(f, None))) == {1: "FRONTIER"}


def test_open_blocker_blocks(f):
    issues = {1: gh(1), 2: gh(2, body="## Blocked by\n- #1\n")}
    rows = f.classify(issues, {2}, github(f, None))
    assert statuses(rows) == {2: "BLOCKED"}
    assert rows[0]["waiting_on"] == ["#1"]


def test_closed_blocker_does_not_block(f):
    issues = {1: gh(1, state="CLOSED"), 2: gh(2, body="## Blocked by\n- #1\n")}
    assert statuses(f.classify(issues, {2}, github(f, None))) == {2: "FRONTIER"}


def test_unknown_blocker_fails_closed(f):
    """An edge naming an issue we cannot see must not read as satisfied."""
    issues = {2: gh(2, body="## Blocked by\n- #999\n")}
    rows = f.classify(issues, {2}, github(f, None))
    assert rows[0]["status"] == "BLOCKED"
    assert rows[0]["waiting_on"] == ["#999(UNKNOWN)"]


def test_assignee_means_claimed(f):
    issues = {1: gh(1, assignees=("someone",))}
    rows = f.classify(issues, {1}, github(f, None))
    assert rows[0]["status"] == "CLAIMED"
    assert "someone" in rows[0]["note"]


def test_landed_outranks_claimed_and_blocked(f):
    """Precedence: work that already exists is reported before anything else."""
    issues = {
        1: gh(1),
        2: gh(2, body="## Blocked by\n- #1\n", assignees=("someone",)),
    }
    rows = f.classify(issues, {2}, github(f, None, landed={2}))
    assert rows[0]["status"] == "LANDED"


def test_claimed_outranks_blocked(f):
    issues = {1: gh(1), 2: gh(2, body="## Blocked by\n- #1\n", assignees=("x",))}
    assert statuses(f.classify(issues, {2}, github(f, None))) == {2: "CLAIMED"}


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
    rows = f.classify(issues, {2}, github(f, None, landed=landed))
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
    rows = f.classify(issues, {91}, github(f, StubDeps({91: [90]})))
    assert rows[0]["status"] == "BLOCKED"
    assert rows[0]["waiting_on"] == ["#90"]


def test_native_dependency_clears_when_blocker_closes(f):
    issues = {90: gh(90, state="CLOSED"), 91: gh(91)}
    rows = f.classify(issues, {91}, github(f, StubDeps({91: [90]})))
    assert rows[0]["status"] == "FRONTIER"


def test_text_and_native_edges_are_unioned(f):
    """Either source alone fails open, so both are read."""
    issues = {1: gh(1), 2: gh(2, state="CLOSED"),
              3: gh(3, body="## Blocked by\n- #2\n")}
    rows = f.classify(issues, {3}, github(f, StubDeps({3: [1]})))
    assert rows[0]["status"] == "BLOCKED"
    assert rows[0]["waiting_on"] == ["#1"]


def test_no_deps_object_still_reads_text_edges(f):
    issues = {1: gh(1), 2: gh(2, body="## Blocked by\n- #1\n")}
    assert statuses(f.classify(issues, {2}, github(f, None))) == {2: "BLOCKED"}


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
    assert statuses(f.classify(issues, {3}, f.LocalTracker("feat"))) == {3: "BLOCKED"}


def test_local_resolved_blocker_unblocks(f):
    issues = {2: local(2, status="resolved"), 3: local(3, edges=[2])}
    assert statuses(f.classify(issues, {3}, f.LocalTracker("feat"))) == {3: "FRONTIER"}


# --- Spec 5: local `Status: claimed` was ignored -------------------------- #


def test_local_status_claimed_is_a_claim(f):
    """The shipped bug: CLAIMED came from assignees, which local tickets lack.

    issue-tracker-local.md: "Claim: set `Status: claimed` and save before any
    work." A claimed local ticket reported FRONTIER and would be driven.
    """
    issues = {1: local(1, status="claimed")}
    assert statuses(f.classify(issues, {1}, f.LocalTracker("feat"))) == {1: "CLAIMED"}


def test_local_ready_for_human_is_held(f):
    """Autopilot writes this itself when parking; picking it up would loop."""
    issues = {1: local(1, status="ready-for-human")}
    rows = f.classify(issues, {1}, f.LocalTracker("feat"))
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
    rows = f.classify(issues, {1, 2, 3}, f.LocalTracker("feat"))
    assert statuses(rows) == {1: "CLAIMED", 2: "HELD", 3: "FRONTIER"}
    assert rows[0]["mine"] is True


# --- Spec 8: autopilot's claim was indistinguishable from the user's ------ #


def test_held_label_outranks_a_clear_frontier(f):
    issues = {1: gh(1, labels=("ready-for-human",), held=True)}
    assert statuses(f.classify(issues, {1}, github(f, None))) == {1: "HELD"}


def test_own_claim_is_marked_resumable(f):
    """Same assignee as the user, so the label is what distinguishes it."""
    issues = {1: gh(1, labels=("ready-for-agent", "autopilot"),
                    assignees=("launchstack-dev",))}
    rows = f.classify(issues, {1}, github(f, None))
    assert rows[0]["status"] == "CLAIMED"
    assert rows[0]["mine"] is True
    assert "resumable" in rows[0]["note"]


def test_unmarked_claim_is_not_mine(f):
    """A human's claim uses the very same account — it must not look resumable."""
    issues = {1: gh(1, assignees=("launchstack-dev",))}
    rows = f.classify(issues, {1}, github(f, None))
    assert rows[0]["status"] == "CLAIMED"
    assert rows[0]["mine"] is False
    assert "resumable" not in rows[0]["note"]


def test_held_outranks_claimed(f):
    issues = {1: gh(1, labels=("ready-for-human", "autopilot"),
                    assignees=("x",), held=True)}
    assert f.classify(issues, {1}, github(f, None))[0]["status"] == "HELD"


def test_landed_outranks_held(f):
    issues = {1: gh(1, labels=("ready-for-human",), held=True)}
    rows = f.classify(issues, {1}, github(f, None, landed={1}))
    assert rows[0]["status"] == "LANDED"


# --------------------------------------------------------------------------- #
# The tracker seam
# --------------------------------------------------------------------------- #
#
# GitHub and local markdown are two adapters at one seam, so `classify` no
# longer asks which tracker it is on. These pin what each adapter answers, and
# above all that the two edge grammars stay apart: a bare number is an edge
# locally and prose on GitHub.


def test_github_tracker_unions_text_and_native_edges(f):
    """Either source alone fails open, so the adapter reads both."""
    tracker = f.GitHubTracker(StubDeps({3: [1]}))
    assert tracker.edges_of(gh(3, body="## Blocked by\n- #2\n")) == [1, 2]


def test_github_tracker_without_a_deps_object_reads_text_edges_only(f):
    assert f.GitHubTracker(None).edges_of(gh(3, body="## Blocked by\n- #2\n")) == [2]


def test_github_tracker_does_not_read_bare_numbers_as_edges(f):
    """The local grammar over a GitHub body makes "80%" an edge on #80."""
    ticket = gh(3, body="## Blocked by\n80% of requests\n")
    assert f.GitHubTracker(StubDeps()).edges_of(ticket) == []


def test_local_tracker_reads_the_bare_numbered_edges(f):
    assert f.LocalTracker("feat").edges_of(local(3, edges=[2, 4])) == [2, 4]


def test_local_tracker_reads_bare_edges_through_its_own_loader(f, tmp_path,
                                                               monkeypatch):
    """End to end through the file format: "**Blocked by:** 02" is an edge."""
    d = tmp_path / ".scratch" / "feat" / "issues"
    d.mkdir(parents=True)
    (d / "02-a.md").write_text("# 02 — A\n\n**Status:** ready-for-agent\n")
    (d / "03-b.md").write_text("# 03 — B\n\n**Blocked by:** 02\n")
    monkeypatch.chdir(tmp_path)
    tracker = f.LocalTracker("feat")
    issues = tracker.load()
    assert tracker.edges_of(issues[3]) == [2]
    assert statuses(f.classify(issues, {3}, tracker)) == {3: "BLOCKED"}


def test_each_tracker_reads_one_ticket_its_own_way(f):
    """One ticket carrying both declarations; the seam decides which is read.

    A GitHub ticket declares edges in its body, a local one in `edges`. Hand
    the same dict to both adapters and they disagree — which is the whole
    reason the two grammars are not unified.
    """
    both = dict(local(3, edges=[1]), body="## Blocked by\n- #2\n")
    issues = {1: gh(1), 2: gh(2), 3: both}
    assert f.LocalTracker("feat").edges_of(both) == [1]
    assert f.GitHubTracker(None).edges_of(both) == [2]
    assert f.classify(issues, {3}, f.LocalTracker("feat"))[0]["waiting_on"] == [
        "#1"
    ]
    assert f.classify(issues, {3}, github(f, None))[0]["waiting_on"] == ["#2"]


def test_github_tracker_landed_reads_the_commit_log(f, monkeypatch):
    stub_git_log(monkeypatch, f, "fix: thing, closes #17\n")
    assert f.GitHubTracker(None).landed({17: gh(17)}) == {17}


def test_github_tracker_will_not_be_built_without_saying_which_graph(f):
    """The unsafe construction must not be the short one.

    `GitHubTracker()` read text edges only — the fail-open shape that reported
    a natively-blocked ticket FRONTIER — and it was fewer characters than the
    safe form. Opting out of the native graph is now written at the call site.
    """
    with pytest.raises(TypeError):
        f.GitHubTracker()


def test_github_tracker_reads_the_commit_log_once(f, monkeypatch):
    """`scan` computes a frontier per scope in one repo; the log does not move."""
    reads = []

    def counting_run(argv, **kwargs):
        reads.append(argv)
        return SimpleNamespace(stdout="fix: thing, closes #17\n", returncode=0)

    monkeypatch.setattr(f.subprocess, "run", counting_run)
    tracker = f.GitHubTracker(None)
    issues = {17: gh(17)}
    assert tracker.landed(issues) == tracker.landed(issues) == {17}
    assert len(reads) == 1, reads


def test_github_tracker_answers_each_issue_set_for_itself(f, monkeypatch):
    """The cache is keyed on the argument, so it cannot outlive its question.

    `issues` is what corroborates a bare "(#N)" candidate, so two issue sets
    are two questions. A cache that only asked "have I answered once" gave the
    second caller the first caller's set — safe at today's two call sites and
    a trap at the third.
    """
    stub_git_log(monkeypatch, f, "feat: a thing (#17)\nfix: another (#18)\n")
    tracker = f.GitHubTracker(None)
    assert tracker.landed({17: gh(17)}) == {17}
    assert tracker.landed({18: gh(18)}) == {18}
    assert tracker.landed({17: gh(17), 18: gh(18)}) == {17, 18}


def test_local_tracker_ignores_commits_naming_its_numbers(f, monkeypatch):
    """Local ids are their own sequence: "#3" in a subject is a GitHub number."""
    stub_git_log(monkeypatch, f, "fix: thing, closes #3\n")
    assert f.LocalTracker("feat").landed({3: local(3)}) == set()


def test_classify_cannot_be_told_a_landed_its_tracker_denies(f, monkeypatch):
    """`classify` asks the tracker; it no longer takes a contradicting set.

    A `landed` parameter alongside a `tracker` let a caller assert something
    the tracker would never answer — a LANDED id under `LocalTracker`, which
    reports none by design — and nothing could say which of the two was meant.
    """
    stub_git_log(monkeypatch, f, "fix: thing, closes #3\n")
    issues = {3: local(3)}
    assert statuses(f.classify(issues, {3}, f.LocalTracker("feat"))) == {
        3: "FRONTIER"
    }
    with pytest.raises(TypeError):
        f.classify(issues, {3}, f.LocalTracker("feat"), landed={3})


def test_frontier_of_takes_landed_from_the_tracker(f, monkeypatch):
    """The third switch: whether commit-derived LANDED applies at all."""
    stub_git_log(monkeypatch, f, "fix: thing, closes #3\n")
    issues = {3: local(3)}
    local_found = f.frontier_of(issues, f.LocalTracker("feat"), f.Scope.all_open())
    github_found = f.frontier_of(issues, f.GitHubTracker(None), f.Scope.all_open())
    assert statuses(local_found.ordered) == {3: "FRONTIER"}
    assert statuses(github_found.ordered) == {3: "LANDED"}


def test_github_tracker_warns_when_the_dependency_api_is_unavailable(f):
    deps = StubDeps()
    deps.available = False
    assert "issue-dependencies API" in f.GitHubTracker(deps).warning()
    assert f.GitHubTracker(StubDeps()).warning() is None
    assert f.GitHubTracker(None).warning() is None


def test_local_tracker_has_nothing_to_warn_about(f):
    assert f.LocalTracker("feat").warning() is None


def test_github_tracker_loads_through_gh(f, monkeypatch):
    monkeypatch.setattr(f, "gh_json", lambda args: [
        {"number": 7, "state": "open", "title": "t", "body": "",
         "labels": [], "assignees": []},
    ])
    assert f.GitHubTracker(None).load()[7]["state"] == "OPEN"


def test_local_tracker_load_reports_a_missing_feature_directory(f, tmp_path,
                                                                monkeypatch):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(f.TrackerError):
        f.LocalTracker("no-such-feature").load()


def test_print_frontier_warns_when_the_dependency_graph_is_partial(f, capsys):
    """The one place a tracker's warning reaches the user, word for word.

    A partial graph reads edges as absent, which fails open — so the line has
    to say so rather than the report looking like a complete one.
    """
    deps = StubDeps()
    deps.available = False
    empty = f.Frontier([], excluded=set(), ids=set())
    f.print_frontier("scope", empty, f.GitHubTracker(deps), f.Dirt([], []))
    assert (
        "# WARNING: the issue-dependencies API is unavailable here, so only "
        "text `## Blocked by` edges were read — the graph may be incomplete"
    ) in capsys.readouterr().out


def test_print_frontier_is_silent_when_a_tracker_read_everything(f, capsys):
    empty = f.Frontier([], excluded=set(), ids=set())
    f.print_frontier("scope", empty, f.LocalTracker("feat"), f.Dirt([], []))
    assert "WARNING" not in capsys.readouterr().out


# --------------------------------------------------------------------------- #
# Type labelling
# --------------------------------------------------------------------------- #


def test_wayfinder_type_is_surfaced(f):
    issues = {1: gh(1, labels=("wayfinder:prototype", "bug"))}
    rows = f.classify(issues, {1}, github(f, None))
    assert rows[0]["type"] == "wayfinder:prototype"


# --------------------------------------------------------------------------- #
# Tracker failure is an error the caller handles, not an exit
# --------------------------------------------------------------------------- #
#
# Both recoveries below used to `except SystemExit`, which meant `die()` had
# already printed `frontier: ...` to stderr before the program carried on: the
# user saw an error the program went on to treat as handled. They also swallowed
# any SystemExit, including one raised for an unrelated reason deeper down.


def stub_gh_failure(monkeypatch, f, stderr="not a git repository"):
    """Make every `gh` call fail the way an unreadable tracker does."""

    def fake_run(cmd, *args, **kwargs):
        raise f.subprocess.CalledProcessError(1, cmd, output="", stderr=stderr)

    monkeypatch.setattr(f.subprocess, "run", fake_run)


def stub_gh_output(monkeypatch, f, payload):
    """Make every `gh` call succeed, returning `payload` as JSON."""

    def fake_run(cmd, *args, **kwargs):
        return SimpleNamespace(stdout=json.dumps(payload), stderr="", returncode=0)

    monkeypatch.setattr(f.subprocess, "run", fake_run)


def github_repo(root, name="repo-a"):
    """A directory `discover` recognises as a GitHub-tracker repo."""
    repo = root / name
    (repo / ".git").mkdir(parents=True)
    config = repo / "docs" / "agents"
    config.mkdir(parents=True)
    (config / "issue-tracker.md").write_text("# Issue tracker: GitHub\n")
    return repo


def test_gh_json_raises_tracker_error_and_prints_nothing(f, monkeypatch, capsys):
    stub_gh_failure(monkeypatch, f)
    with pytest.raises(f.TrackerError):
        f.gh_json(["issue", "list"])
    assert capsys.readouterr().err == ""


def test_missing_gh_raises_tracker_error(f, monkeypatch):
    def fake_run(cmd, *args, **kwargs):
        raise FileNotFoundError(cmd)

    monkeypatch.setattr(f.subprocess, "run", fake_run)
    with pytest.raises(f.TrackerError):
        f.gh_json(["issue", "list"])


def test_load_local_missing_tracker_raises_tracker_error(f, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(f.TrackerError):
        f.load_local("no-such-feature")


def test_map_children_falls_back_to_body_inference(f, monkeypatch, capsys):
    """The legitimate recovery: no sub-issue API, so infer from `Part of #N`."""
    stub_gh_failure(monkeypatch, f)
    issues = {5: gh(5, body="Part of #79\n"), 6: gh(6, body="Part of #80\n")}
    assert f.map_children(79, issues) == {5}
    assert capsys.readouterr().err == ""


def test_map_children_authoritative_empty_infers_nothing(f, monkeypatch):
    """A map the API says has no children is childless, not unread.

    The fail-open shape: with `if not kids:` an empty *answer* is
    indistinguishable from a failed call, so a genuinely childless map
    collects every ticket whose body happens to say `Part of #79` — tickets
    the map's own sub-issue list does not claim.
    """
    stub_gh_output(monkeypatch, f, [])
    issues = {5: gh(5, body="Part of #79\n"), 6: gh(6, body="Part of #80\n")}
    assert f.map_children(79, issues) == set()


def test_map_children_uses_the_api_answer_when_it_has_one(f, monkeypatch):
    """The non-empty case still comes from the API, not from bodies."""
    stub_gh_output(monkeypatch, f, [6])
    issues = {5: gh(5, body="Part of #79\n"), 6: gh(6, body="Part of #80\n")}
    assert f.map_children(79, issues) == {6}


def test_map_children_falls_back_when_the_api_answer_is_unreadable(f, monkeypatch):
    """A payload that is not a list is a failure, not an empty answer."""
    stub_gh_output(monkeypatch, f, {"message": "Not Found"})
    issues = {5: gh(5, body="Part of #79\n"), 6: gh(6, body="Part of #80\n")}
    assert f.map_children(79, issues) == {5}


def test_scan_notes_an_unreadable_repo_with_no_stray_error_line(
    f, tmp_path, monkeypatch, capsys
):
    github_repo(tmp_path)
    stub_gh_failure(monkeypatch, f)
    code = f.scan([str(tmp_path)], "ready-for-agent", False)
    captured = capsys.readouterr()
    assert code == 3
    assert "tracker unreadable" in captured.out
    assert captured.err == ""


def test_scan_leaves_the_working_directory_where_it_found_it(
    f, tmp_path, monkeypatch
):
    github_repo(tmp_path)
    stub_gh_failure(monkeypatch, f)
    monkeypatch.chdir(tmp_path)
    f.scan([str(tmp_path)], "ready-for-agent", True)
    assert f.os.getcwd() == f.os.path.realpath(str(tmp_path))


# --- Exit codes: 0 workable, 3 nothing workable, 4 tracker unreadable ----- #


def local_tracker(root, feature, files):
    issues = root / ".scratch" / feature / "issues"
    issues.mkdir(parents=True)
    for name, text in files.items():
        (issues / name).write_text(text)
    return root


def test_exit_0_when_the_frontier_is_non_empty(tmp_path):
    local_tracker(
        tmp_path, "feat", {"01-a.md": "# 01 — A\n\n**Status:** ready-for-agent\n"}
    )
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 0, done.stderr


def test_exit_3_when_nothing_is_workable(tmp_path):
    local_tracker(tmp_path, "feat", {"01-a.md": "# 01 — A\n\n**Status:** resolved\n"})
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 3, done.stderr


def test_exit_4_and_one_error_line_when_the_tracker_is_unreadable(tmp_path):
    done = run_frontier(tmp_path, "--local", "no-such-feature")
    assert done.returncode == 4
    assert done.stderr.splitlines() == [
        "frontier: no local tracker at .scratch/no-such-feature/issues"
    ]


def test_map_zero_selects_map_mode(tmp_path):
    """`--map 0` is an argument that was *given*, not one that is truthy.

    Issue #0 cannot exist on GitHub, so this pins the dispatch rule rather
    than a live queue: with a truthiness test the run silently reports the
    local queue instead of the map, and ticket 02 — no parent at all — shows
    up as workable.
    """
    local_tracker(
        tmp_path,
        "feat",
        {
            "01-a.md": "# 01 — A\n\n**Status:** ready-for-agent\n\nPart of #0\n",
            "02-b.md": "# 02 — B\n\n**Status:** ready-for-agent\n",
        },
    )
    done = run_frontier(tmp_path, "--local", "feat", "--map", "0")
    assert done.stdout.splitlines()[0] == "# scope: map #0", done.stdout
    listed = re.findall(r"^FRONTIER\s+#(\d+)", done.stdout, re.MULTILINE)
    assert listed == ["1"], done.stdout


# --- Empty option values are usage errors (exit 2), never a mode switch --- #
#
# `--local ""` and `--roots ""` are presence-versus-truth the other way round
# from `--map 0`: the value was given but is empty, and a truthiness test reads
# that as "not given" and silently picks the *other* mode. `--local ""` is the
# fail-open one — it reads GitHub, a different tracker entirely. argparse
# rejects both at parse time, so they exit 2 with a usage line on stderr.


def homeless(tmp_path):
    """Env that keeps a default-roots scan away from the real ~/Projects.

    `DEFAULT_ROOTS` is `~/Projects`, so a test that asserts `--roots ""` no
    longer falls back to it has to be able to tell a fallback apart from a
    refusal without walking the developer's actual checkouts.
    """
    return {"HOME": str(tmp_path)}


def test_empty_local_is_a_usage_error_not_github_mode(tmp_path):
    """The fail-open case: the user asked for the local tracker.

    Reading GitHub instead reports a frontier from the wrong place — and in a
    repo that has a remote it does so without an error.
    """
    local_tracker(
        tmp_path, "feat", {"01-a.md": "# 01 — A\n\n**Status:** ready-for-agent\n"}
    )
    done = run_frontier(tmp_path, "--local", "", env=homeless(tmp_path))
    assert done.returncode == 2, done.stdout + done.stderr
    assert "--local" in done.stderr


def test_empty_roots_is_a_usage_error_not_the_default_scan(tmp_path):
    done = run_frontier(tmp_path, "--scan", "--roots", "", env=homeless(tmp_path))
    assert done.returncode == 2, done.stdout + done.stderr
    assert "--roots" in done.stderr


@pytest.mark.parametrize("value", [",,", " ", "  ,  "])
def test_roots_that_split_into_empty_entries_are_refused(tmp_path, value):
    """Splitting is where `--roots ",,"` stops looking empty and starts
    looking like a list of directories named "".
    """
    done = run_frontier(tmp_path, "--scan", "--roots", value, env=homeless(tmp_path))
    assert done.returncode == 2, done.stdout + done.stderr
    assert "--roots" in done.stderr


def test_an_empty_entry_among_valid_roots_is_refused(tmp_path):
    """Not dropped: an empty entry is a silent no-op.

    `discover` guards every root with `os.path.isdir`, and `""` is not a
    directory, so the entry scans nothing. `--roots "$A,$B"` with `$B` unset
    would cover one root while the user asked for two and report the shortfall
    nowhere. Refusing is the only way the malformed input is visible.
    """
    done = run_frontier(
        tmp_path, "--scan", "--roots", f"{tmp_path},", env=homeless(tmp_path)
    )
    assert done.returncode == 2, done.stdout + done.stderr
    assert "--roots" in done.stderr


def test_roots_with_real_directories_still_scans_them(tmp_path):
    """The refusals above must not have made every `--roots` value a failure."""
    (tmp_path / "empty-root").mkdir()
    done = run_frontier(
        tmp_path, "--scan", "--roots", str(tmp_path / "empty-root"),
        env=homeless(tmp_path),
    )
    assert done.returncode == 3, done.stdout + done.stderr


def test_scan_roots_expands_a_leading_tilde(f, tmp_path, monkeypatch):
    """`~` expansion is `scan_roots`' job since #12, and nothing re-does it.

    It used to live in `run`; moving it here left the behaviour untested, and
    an unexpanded root fails the same silent way an empty one does — `discover`
    guards on `os.path.isdir`, a literal `"~/Projects"` is not a directory, so
    the root scans nothing and says nothing. Asserted against `scan_roots`
    directly because that is where the expansion is, and with `HOME` pointed at
    `tmp_path` because `expanduser` reads it on POSIX — the real home's shape
    is then irrelevant.
    """
    monkeypatch.setenv("HOME", str(tmp_path))
    assert f.scan_roots("~/Projects") == [str(tmp_path / "Projects")]
    assert f.scan_roots(f"~/a,{tmp_path}") == [
        str(tmp_path / "a"), str(tmp_path)
    ]


# --------------------------------------------------------------------------- #
# Row ordering: status, then id
# --------------------------------------------------------------------------- #
#
# Ticket #4 replaced an explicit `sorted(rows, key=lambda r: (order[r["status"]],
# r["id"]))` with bucket iteration. `BUCKETS` still states the status half, but
# the id half became implicit, resting on `classify` iterating `sorted(...)`, and
# nothing pinned it. These tests pin both halves.
#
# The ids are 22-32, not 1-11, and are scrambled in the input dict. Both matter:
# out-of-order insertion catches a fall back to dict order, and this particular
# run of ids iterates out of order as a `set` (a small-int set of 1-11 happens to
# come out ascending), so it also catches a fall back to candidate-set order.

ORDERING_LANDED = {23, 29}


class OrderingTracker:
    """A third adapter at the tracker seam, so ordering varies only the ids.

    Neither real tracker can fill all five buckets on its own — the local one
    never reports LANDED — and an ordering test that also shelled out to `git
    log` would be pinning two things at once. This one answers from its
    arguments: edges as the local files declare them, LANDED as given.

    It is what `classify` is handed, rather than a `landed=` argument beside a
    tracker that denies it: the fixture states the whole situation in one
    object, and there is no second place for it to disagree with itself.
    """

    def __init__(self, landed):
        self._landed = set(landed)

    def load(self):
        raise AssertionError("the ordering tests hand their issues in directly")

    def edges_of(self, ticket):
        return ticket["edges"]

    def landed(self, issues):
        return self._landed

    def warning(self):
        return None


def ordering_issues():
    """Two tickets per bucket, inserted in a scrambled id order.

    #22 is the open blocker that puts #27 and #32 in BLOCKED; it is frontier
    itself, so the frontier bucket holds three.
    """
    rows = [
        local(30, status="claimed (someone)"),
        local(24),
        local(32, edges=[22]),
        local(26, status="ready-for-human"),
        local(23),
        local(29),
        local(31, status="ready-for-human"),
        local(27, edges=[22]),
        local(25, status="claimed (someone)"),
        local(28),
        local(22),
    ]
    return {row["id"]: row for row in rows}


def ordering_frontier(f):
    return f.frontier_of(
        ordering_issues(), OrderingTracker(ORDERING_LANDED), f.Scope.all_open()
    )


def test_ordered_groups_rows_by_bucket_order(f):
    """FRONTIER, then LANDED, CLAIMED, HELD, BLOCKED — the `BUCKETS` order."""
    found = ordering_frontier(f)
    assert [row["status"] for row in found.ordered] == [
        "FRONTIER", "FRONTIER", "FRONTIER",
        "LANDED", "LANDED",
        "CLAIMED", "CLAIMED",
        "HELD", "HELD",
        "BLOCKED", "BLOCKED",
    ]


def test_ordered_is_ascending_by_id_within_a_bucket(f):
    found = ordering_frontier(f)
    assert [row["id"] for row in found.ordered] == [
        22, 24, 28,   # frontier
        23, 29,       # landed
        25, 30,       # claimed
        26, 31,       # held
        27, 32,       # blocked
    ]
    for bucket in f.BUCKETS:
        ids = [row["id"] for row in found.buckets[bucket]]
        assert ids == sorted(ids), bucket


def test_classify_returns_rows_ascending_by_id(f):
    """`Frontier` re-sorts, but this is `classify`'s own half of the contract."""
    issues = ordering_issues()
    rows = f.classify(issues, set(issues), OrderingTracker(ORDERING_LANDED))
    ids = [row["id"] for row in rows]
    assert ids == sorted(ids), ids


# --------------------------------------------------------------------------- #
# The dirty-tree gate (#07)
# --------------------------------------------------------------------------- #
#
# A dirty tree means a session is mid-ticket in that repo, so driving into it
# races a human. `--scan` already skips such a repo; these pin the same guard
# on the single-scope modes, at the subprocess seam because the contract being
# added is an exit code.
#
# Every fixture here git-inits `tmp_path`: the other exit-code tests run in a
# directory that is no repo at all, which is exactly the case the gate must not
# fire on, and they keep covering it.


def git_repo(root):
    subprocess.run(
        ["git", "init", "-q", str(root)], check=True, capture_output=True
    )
    return root


def ready_ticket(root, feature="feat"):
    return local_tracker(
        root, feature, {"01-a.md": "# 01 — A\n\n**Status:** ready-for-agent\n"}
    )


def test_a_dirty_tree_refuses_with_its_own_exit_code(tmp_path):
    """Not 3: there *is* work here, it is just not ours to take."""
    ready_ticket(git_repo(tmp_path))
    (tmp_path / "half_written.py").write_text("def unfinished(\n")
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_the_refusal_names_the_count_of_uncommitted_changes(tmp_path):
    ready_ticket(git_repo(tmp_path))
    for name in ("a.py", "b.py", "c.py"):
        (tmp_path / name).write_text("x = 1\n")
    done = run_frontier(tmp_path, "--local", "feat")
    assert "3 uncommitted change(s)" in done.stderr, done.stderr


def test_allow_dirty_downgrades_the_refusal_to_the_warning_it_printed_before(
    tmp_path,
):
    ready_ticket(git_repo(tmp_path))
    (tmp_path / "half_written.py").write_text("def unfinished(\n")
    done = run_frontier(tmp_path, "--local", "feat", "--allow-dirty")
    assert done.returncode == 0, (done.returncode, done.stderr)
    assert "work looks in flight here" in done.stdout, done.stdout


def test_dirt_confined_to_the_tracker_does_not_refuse(tmp_path):
    """Claiming a ticket dirties `.scratch/`, so that cannot be a refusal.

    Autopilot writes `Status: claimed` into the tracker and then wants the
    next ticket; a gate that counted its own bookkeeping would refuse every
    run after the first.
    """
    ready_ticket(git_repo(tmp_path))
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 0, (done.returncode, done.stderr)


def test_scan_still_skips_a_dirty_repo_rather_than_refusing(tmp_path):
    """`--scan` is over many repos, so one in flight is a skip, not a stop."""
    root = tmp_path / "root"
    repo = root / "repo-a"
    (repo / "docs" / "agents").mkdir(parents=True)
    (repo / "docs" / "agents" / "issue-tracker.md").write_text(
        "# Issue tracker: Local Markdown\n"
    )
    git_repo(repo)
    (repo / "half_written.py").write_text("def unfinished(\n")
    done = run_frontier(repo, "--scan", "--roots", str(root))
    assert done.returncode == 3, (done.returncode, done.stdout, done.stderr)
    assert "repo-a" in done.stdout, done.stdout


def test_dirt_outside_the_tracker_drops_tracker_paths_only(f):
    paths = [
        ".scratch/review-debt/issues/07-x.md",
        ".scratch/",
        "skills/autopilot/bin/frontier",
        "scratch_pad.py",
    ]
    assert f.dirt_outside_tracker(paths) == [
        "skills/autopilot/bin/frontier",
        # Not `.scratch/`-prefixed, however much it reads like it.
        "scratch_pad.py",
    ]


def test_dirty_paths_reports_a_rename_by_its_new_name(f, tmp_path, monkeypatch):
    """Porcelain writes a rename as "orig -> new"; the arrow is not a path."""
    git_repo(tmp_path)
    (tmp_path / "old.py").write_text("x = 1\n")
    for cmd in (
        ["git", "add", "-A"],
        ["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "x"],
        ["git", "mv", "old.py", "new.py"],
    ):
        subprocess.run(cmd, cwd=str(tmp_path), check=True, capture_output=True)
    monkeypatch.chdir(tmp_path)
    assert f.dirty_paths() == ["new.py"]


def test_dirty_paths_is_empty_where_there_is_no_git_repo_at_all(
    f, tmp_path, monkeypatch
):
    """The gate must not fire outside a repo, and git failing looks the same."""
    monkeypatch.chdir(tmp_path)
    assert f.dirty_paths() == []


# --------------------------------------------------------------------------- #
# One run, one definition of dirt
# --------------------------------------------------------------------------- #
#
# The gate and the report used to read the tree separately: the gate filtered
# `.scratch/` out, the report did not. So a tree dirty only in the tracker —
# which is exactly what claiming a ticket leaves behind — produced a run that
# exited 0 having declared the tree clean, and printed "work looks in flight
# here" underneath it. Autopilot's own skill tells the driver to skip a repo
# whose tree is dirty, so the two answers landed in the same consumer.
#
# These pin that the exit code and the printed figures agree, that the
# bookkeeping half is still reported but labelled as not blocking, and that
# `--json`'s fields mean what the text says.


def test_tracker_only_dirt_does_not_report_work_in_flight(tmp_path):
    """The run that exits 0 must not also say a session is mid-ticket here."""
    ready_ticket(git_repo(tmp_path))
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 0, (done.returncode, done.stdout, done.stderr)
    assert "work looks in flight" not in done.stdout, done.stdout


def test_tracker_only_dirt_is_still_reported_as_bookkeeping(tmp_path):
    """Nothing is hidden — the bookkeeping is named as what it is."""
    ready_ticket(git_repo(tmp_path))
    done = run_frontier(tmp_path, "--local", "feat")
    assert "1 uncommitted change(s) in .scratch/ ticket bookkeeping" in done.stdout
    assert "does not block a run" in done.stdout, done.stdout


def test_source_dirt_is_labelled_as_source_and_blocks(tmp_path):
    ready_ticket(git_repo(tmp_path))
    (tmp_path / "half_written.py").write_text("def unfinished(\n")
    blocked = run_frontier(tmp_path, "--local", "feat")
    assert blocked.returncode == 5, (blocked.returncode, blocked.stderr)
    assert "1 uncommitted change(s) in source" in blocked.stderr, blocked.stderr

    forced = run_frontier(tmp_path, "--local", "feat", "--allow-dirty")
    assert forced.returncode == 0, (forced.returncode, forced.stderr)
    assert "1 uncommitted change(s) in source" in forced.stdout, forced.stdout
    assert "work looks in flight here" in forced.stdout, forced.stdout
    # Both halves, each saying which it is, in the same footer.
    assert "1 uncommitted change(s) in .scratch/ ticket bookkeeping" in forced.stdout


def test_json_dirty_files_is_the_source_count_and_agrees_with_the_text(tmp_path):
    """`dirty_files` is the figure the gate refuses on, nothing wider."""
    ready_ticket(git_repo(tmp_path))
    for name in ("a.py", "b.py"):
        (tmp_path / name).write_text("x = 1\n")
    done = run_frontier(tmp_path, "--local", "feat", "--allow-dirty", "--json")
    assert done.returncode == 0, (done.returncode, done.stderr)
    payload = json.loads(done.stdout)
    assert payload["dirty_files"] == 2, payload
    assert payload["dirty_tracker_files"] == 1, payload

    text = run_frontier(tmp_path, "--local", "feat", "--allow-dirty")
    assert (
        f"{payload['dirty_files']} uncommitted change(s) in source" in text.stdout
    ), text.stdout
    assert (
        f"{payload['dirty_tracker_files']} uncommitted change(s) in "
        f".scratch/ ticket bookkeeping" in text.stdout
    ), text.stdout


def test_json_dirty_files_is_zero_when_only_the_tracker_is_dirty(tmp_path):
    """The exit code says clean, so the field a consumer gates on must too."""
    ready_ticket(git_repo(tmp_path))
    done = run_frontier(tmp_path, "--local", "feat", "--json")
    assert done.returncode == 0, (done.returncode, done.stderr)
    payload = json.loads(done.stdout)
    assert payload["dirty_files"] == 0, payload
    assert payload["dirty_tracker_files"] == 1, payload


def git_shim(root):
    """A `git` on PATH that logs its arguments and delegates to the real one."""
    real = shutil.which("git")
    assert real, "no git on PATH"
    bin_dir = root / "shim-bin"
    bin_dir.mkdir()
    log = root / "git-calls.log"
    shim = bin_dir / "git"
    shim.write_text(
        "#!/bin/sh\n"
        f'printf "%s\\n" "$*" >> "{log}"\n'
        f'exec "{real}" "$@"\n'
    )
    shim.chmod(0o755)
    return bin_dir, log


def test_git_status_is_consulted_once_per_run(tmp_path):
    """Two readings of the tree are how the two answers diverged in the first
    place; one reading is also one subprocess."""
    repo = tmp_path / "repo"
    repo.mkdir()
    ready_ticket(git_repo(repo))
    (repo / "half_written.py").write_text("def unfinished(\n")
    bin_dir, log = git_shim(tmp_path)
    env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"}
    done = subprocess.run(
        [sys.executable, str(FRONTIER), "--local", "feat", "--allow-dirty"],
        cwd=str(repo), capture_output=True, text=True, env=env,
    )
    assert done.returncode == 0, (done.returncode, done.stderr)
    calls = [line for line in log.read_text().splitlines() if line.strip()]
    statuses = [line for line in calls if "status --porcelain" in line]
    assert statuses == ["status --porcelain"], calls
