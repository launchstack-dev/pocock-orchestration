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


def degraded_deps():
    """A `Deps` whose endpoint was unavailable, so the graph is partial."""
    deps = StubDeps()
    deps.available = False
    return deps


def degraded_warning(f):
    """The degradation line, from the one place that composes it.

    Every report quotes `GitHubTracker.warning()` — `print_frontier` as
    `# WARNING: …`, `scan_headline` as `— WARNING: …`, and both JSON documents
    under a `warning` key. A test that re-typed the sentence pinned its own
    copy instead, so the wording could drift in the source while the assertion
    kept passing against the string it brought with it. What the sentence
    *says* is pinned once, by
    `test_github_tracker_warns_when_the_dependency_api_is_unavailable`.
    """
    return f.GitHubTracker(degraded_deps()).warning()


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
    local_found = f.frontier_of(issues, f.LocalTracker("feat"), f.AllOpenScope())
    github_found = f.frontier_of(issues, f.GitHubTracker(None), f.AllOpenScope())
    assert statuses(local_found.ordered) == {3: "FRONTIER"}
    assert statuses(github_found.ordered) == {3: "LANDED"}


def test_github_tracker_warns_when_the_dependency_api_is_unavailable(f):
    """The one place the sentence itself is pinned; every report quotes it."""
    assert "issue-dependencies API" in f.GitHubTracker(degraded_deps()).warning()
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
    empty = f.Classified([], excluded=set(), ids=set())
    f.print_frontier("scope", empty, f.GitHubTracker(degraded_deps()),
                     f.Dirt([], []))
    assert f"# WARNING: {degraded_warning(f)}" in capsys.readouterr().out


def test_print_frontier_is_silent_when_a_tracker_read_everything(f, capsys):
    empty = f.Classified([], excluded=set(), ids=set())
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


def test_gh_json_raises_tracker_error_when_the_output_is_not_json(f, monkeypatch):
    """The parse is part of reading the tracker, so its failure is a read failure.

    `gh` exiting 0 with something that is not JSON is the shape that used to
    escape: the parse sat outside the `try`, so a `--scan` across several repos
    died on a `JSONDecodeError` traceback instead of noting the one bad repo.
    """
    def fake_run(cmd, *args, **kwargs):
        return SimpleNamespace(stdout="not json at all\n", stderr="", returncode=0)

    monkeypatch.setattr(f.subprocess, "run", fake_run)
    with pytest.raises(f.TrackerError):
        f.gh_json(["issue", "list"])


def test_gh_json_keeps_the_cause_it_wrapped(f, monkeypatch):
    """`raise ... from err`, so the original failure is still in the traceback."""
    stub_gh_failure(monkeypatch, f)
    with pytest.raises(f.TrackerError) as caught:
        f.gh_json(["issue", "list"])
    assert isinstance(caught.value.__cause__, f.subprocess.CalledProcessError)


def test_gh_json_keeps_the_parse_failure_it_wrapped(f, monkeypatch):
    def fake_run(cmd, *args, **kwargs):
        return SimpleNamespace(stdout="{oops", stderr="", returncode=0)

    monkeypatch.setattr(f.subprocess, "run", fake_run)
    with pytest.raises(f.TrackerError) as caught:
        f.gh_json(["issue", "list"])
    assert isinstance(caught.value.__cause__, ValueError)


def test_gh_json_keeps_the_missing_gh_it_wrapped(f, monkeypatch):
    def fake_run(cmd, *args, **kwargs):
        raise FileNotFoundError(cmd)

    monkeypatch.setattr(f.subprocess, "run", fake_run)
    with pytest.raises(f.TrackerError) as caught:
        f.gh_json(["issue", "list"])
    assert isinstance(caught.value.__cause__, FileNotFoundError)


def test_map_children_falls_back_when_the_answer_is_not_numbers(f, monkeypatch):
    """A list of non-numbers is unreadable too, not a list of children.

    Same recovery as the not-a-list payload: the API could not be *read*, so
    the bodies answer instead. Before, `{int(n) for n in rows}` raised a bare
    `ValueError` out of the middle of a map-mode run.
    """
    stub_gh_output(monkeypatch, f, ["a", "b"])
    issues = {5: gh(5, body="Part of #79\n"), 6: gh(6, body="Part of #80\n")}
    assert f.map_children(79, issues) == {5}


def test_native_dependencies_survive_an_answer_that_is_not_a_list(f, monkeypatch):
    """The third place the same shape occurs, handled the way the other two are.

    `[int(n) for n in json.loads(out or "[]")]` raised a bare `TypeError` on a
    payload that is not iterable, right next to an `except` already treating
    the `ValueError` as "the graph is only partly known". A crash here ends a
    whole `--scan` just as surely as one in `gh_json`.
    """
    def fake_run(cmd, *args, **kwargs):
        return SimpleNamespace(stdout="5", stderr="", returncode=0)

    monkeypatch.setattr(f.subprocess, "run", fake_run)
    deps = f.Deps()
    assert deps.blockers_of(3) == []
    assert deps.available is False


# --------------------------------------------------------------------------- #
# Valid JSON of the wrong shape is a tracker that could not be read
# --------------------------------------------------------------------------- #
#
# Moving the parse inside `gh_json`'s guard fixed unparseable output. A payload
# that parses and is then the wrong shape escaped the same way — as a bare
# `TypeError` / `KeyError` / `AttributeError` out of `load_github` — and ended a
# whole `--scan` just as surely.


def issue_row(**over):
    """A row in the shape `gh issue list --json ...` really emits."""
    row = {"number": 1, "state": "open", "title": "t", "body": "",
           "labels": [], "assignees": []}
    row.update(over)
    return row


def without(key, **over):
    row = issue_row(**over)
    del row[key]
    return row


WRONG_SHAPES = {
    "top-level object": {"message": "Not Found"},
    "row is an int": [1, 2],
    "row is a list": [["number", 1]],
    "row is null": [None],
    "row is an empty object": [{}],
    "number is a string": [issue_row(number="7")],
    "number is null": [issue_row(number=None)],
    "number is a bool": [issue_row(number=True)],
    "state missing": [without("state")],
    "state is null": [issue_row(state=None)],
    "title missing": [without("title")],
    "title is a number": [issue_row(title=5)],
    "body is a number": [issue_row(body=5)],
    "labels is a list of strings": [issue_row(labels=["x"])],
    "labels is a dict": [issue_row(labels={"name": "x"})],
    # A scalar, not a dict: the dict and the bare string are both iterable, so
    # each still lands on the per-entry check even with the is-it-a-list guard
    # gone. An int is the shape where the guard is the only thing standing
    # between the payload and a bare `TypeError`.
    "labels is a number": [issue_row(labels=5)],
    "assignees is a number": [issue_row(assignees=5)],
    "label entry has no name": [issue_row(labels=[{}])],
    "label name is a number": [issue_row(labels=[{"name": 5}])],
    "assignees is a list of strings": [issue_row(assignees=["x"])],
    "assignee entry has no login": [issue_row(assignees=[{}])],
}


@pytest.mark.parametrize("payload", list(WRONG_SHAPES.values()),
                         ids=list(WRONG_SHAPES))
def test_load_github_reports_a_wrong_shaped_payload_as_a_tracker_error(
    f, monkeypatch, payload
):
    stub_gh_output(monkeypatch, f, payload)
    with pytest.raises(f.TrackerError):
        f.load_github()


def test_a_wrong_shape_message_names_the_field_that_was_wrong(f, monkeypatch):
    """"unexpected gh output" alone leaves the user nothing to act on.

    `--scan` puts this message in the per-repo note, so it is the only thing a
    scan over a dozen repos says about the one it could not read.
    """
    stub_gh_output(monkeypatch, f, [issue_row(number=42, labels=["x"])])
    with pytest.raises(f.TrackerError) as caught:
        f.load_github()
    assert "#42" in str(caught.value)
    assert "labels" in str(caught.value)


def test_load_github_refuses_a_string_issue_number_rather_than_coercing(
    f, monkeypatch
):
    """The deliberate tightening: `"7"` is not read as issue 7.

    `int("7")` would "work", and that is the tolerance worth refusing. Every id
    downstream is an `int` — edges parse to ints, `landed` returns ints, `scan`
    keys its claimed set by them — so a string id keys the issue dict by `"7"`
    and edge `7` finds no blocker. That is the fail-open direction, which is
    the one this repo keeps having to repair.
    """
    stub_gh_output(monkeypatch, f, [issue_row(number="7")])
    with pytest.raises(f.TrackerError) as caught:
        f.load_github()
    assert "number" in str(caught.value)


def test_load_github_still_reads_the_shapes_gh_really_emits(f, monkeypatch):
    """The other half of the check: it must not have tightened too far.

    `gh` prints `null` for an issue with no body and for empty label/assignee
    lists, so all three stay tolerated. Without this the shape check could pass
    every test above by refusing everything.
    """
    stub_gh_output(monkeypatch, f, [
        issue_row(number=7, body=None, labels=None, assignees=None),
        issue_row(number=8, state="CLOSED", body="hi",
                  labels=[{"name": "ready-for-human"}],
                  assignees=[{"login": "someone"}]),
    ])
    issues = f.load_github()
    assert issues[7] == {"id": 7, "title": "t", "state": "OPEN", "body": "",
                         "labels": [], "assignees": [], "held": False}
    assert issues[8]["labels"] == ["ready-for-human"]
    assert issues[8]["assignees"] == ["someone"]
    assert issues[8]["held"] is True


def test_scan_notes_a_wrong_shaped_payload_and_still_reads_the_other_repo(
    f, tmp_path, monkeypatch, capsys
):
    """The whole point of raising `TrackerError` rather than `TypeError`.

    Same recovery the unparseable-output case gets: note the one repo, report
    the rest. Before, `row.get("labels")` holding `["x"]` raised out of
    `scan_repo` and `repo-good` was never read.
    """
    github_repo(tmp_path, "repo-bad")
    github_repo(tmp_path, "repo-good")
    good = [issue_row(number=7, title="a good ticket",
                      labels=[{"name": "ready-for-agent"}])]
    bad = [issue_row(number=7, labels=["ready-for-agent"])]

    def fake_run(cmd, *args, **kwargs):
        if cmd[0] != "gh":
            return SimpleNamespace(stdout="", stderr="", returncode=0)
        if "sub_issues" in " ".join(cmd) or "blocked_by" in " ".join(cmd):
            return SimpleNamespace(stdout="[]", stderr="", returncode=0)
        payload = bad if os.path.basename(f.os.getcwd()) == "repo-bad" else good
        return SimpleNamespace(stdout=json.dumps(payload), stderr="",
                               returncode=0)

    monkeypatch.setattr(f.subprocess, "run", fake_run)
    code = f.scan([str(tmp_path)], "ready-for-agent", False)
    captured = capsys.readouterr()
    assert code == 0, captured.out
    assert "tracker unreadable" in captured.out, captured.out
    assert "labels" in captured.out, captured.out
    assert "a good ticket" in captured.out, captured.out
    assert captured.err == ""

# --------------------------------------------------------------------------- #
# A scan whose dependency graph degraded says so
# --------------------------------------------------------------------------- #
#
# `Deps` fails open on purpose: an unavailable dependencies API latches
# `available = False` for the whole repo and every ticket falls back to text
# `## Blocked by` edges. What makes that acceptable is that it is legible, and
# `--scan` is the mode where it matters most — unattended, many repos, read by
# autopilot's driver. So the warning is carried per repo, beside the repo's own
# dirty-tree note, rather than as a run-level banner: one repo can degrade
# while the others are fine, and a banner would not say which.


def stub_gh_deps(f, monkeypatch, degraded):
    """`gh` answers normally, except in the repos named in `degraded`.

    The dependencies endpoint 404s there, which is what `Deps` latches
    `available = False` on. Keyed by repo directory name because the latch is
    per repo, and telling a degraded repo from a healthy one is the whole
    point — for `--scan`, which visits several, and for a single-scope run,
    which is already inside the one it reads.

    Named for what the argument selects rather than for a state, because
    `degraded=set()` is a case the suite has to cover: a run where nothing
    degraded must say nothing. The old name asserted degradation and so lied
    at exactly that call site.
    """
    rows = [issue_row(number=7, title="a workable ticket",
                      labels=[{"name": "ready-for-agent"}])]

    def fake_run(cmd, *args, **kwargs):
        if cmd[0] != "gh":
            return SimpleNamespace(stdout="", stderr="", returncode=0)
        joined = " ".join(cmd)
        if "blocked_by" in joined:
            if os.path.basename(f.os.getcwd()) in degraded:
                raise f.subprocess.CalledProcessError(
                    1, cmd, output="", stderr="HTTP 404: Not Found")
            return SimpleNamespace(stdout="[]", stderr="", returncode=0)
        if "sub_issues" in joined:
            return SimpleNamespace(stdout="[]", stderr="", returncode=0)
        return SimpleNamespace(stdout=json.dumps(rows), stderr="", returncode=0)

    monkeypatch.setattr(f.subprocess, "run", fake_run)


def repo_sections(out):
    """A scan's text output split into one chunk per repo heading."""
    return {chunk.split()[0]: chunk for chunk in out.split("\n## ")[1:]}


def mixed_scan_roots(tmp_path, f, monkeypatch):
    """One repo whose dependencies API is gone, one whose is fine."""
    github_repo(tmp_path, "repo-degraded")
    github_repo(tmp_path, "repo-healthy")
    stub_gh_deps(f, monkeypatch, {"repo-degraded"})


def test_scan_prints_the_warning_under_the_repo_whose_graph_degraded(
    f, tmp_path, monkeypatch, capsys
):
    """The tracker's own line, quoted here, on the right repo only.

    Asserted against `GitHubTracker.warning()` rather than a copy of the
    sentence, so this and `print_frontier` cannot drift into reporting a
    weaker graph in different words — see `degraded_warning`.

    A scan that reported a weaker graph in the same words as a complete one
    would tell the driver nothing; a scan that warned about every repo would
    be just as useless, because the healthy repos' edges really were read.
    """
    mixed_scan_roots(tmp_path, f, monkeypatch)
    code = f.scan([str(tmp_path)], "ready-for-agent", False)
    out = capsys.readouterr().out
    assert code == f.EXIT_OK, out

    sections = repo_sections(out)
    assert set(sections) == {"repo-degraded", "repo-healthy"}, out
    assert f"WARNING: {degraded_warning(f)}" in sections["repo-degraded"], out
    assert "WARNING" not in sections["repo-healthy"], out
    # The repo is still reported as usual; the warning is added, not swapped in.
    assert "a workable ticket" in sections["repo-degraded"], out


def test_scan_json_carries_the_warning_on_the_repo_it_belongs_to(
    f, tmp_path, monkeypatch, capsys
):
    """A driver reads `--scan --json`, so the degradation has to reach it.

    Absent rather than null on a repo that read everything, like `note`: a key
    that is always present with a falsy value invites a consumer to test the
    key instead of the value.
    """
    mixed_scan_roots(tmp_path, f, monkeypatch)
    code = f.scan([str(tmp_path)], "ready-for-agent", True)
    out = capsys.readouterr().out
    assert code == f.EXIT_OK, out

    entries = {os.path.basename(e["repo"]): e for e in json.loads(out)["repos"]}
    assert set(entries) == {"repo-degraded", "repo-healthy"}, out
    assert entries["repo-degraded"]["warning"] == degraded_warning(f), out
    assert "warning" not in entries["repo-healthy"], entries["repo-healthy"]


def test_a_scan_that_read_every_edge_adds_nothing_to_either_report(
    f, tmp_path, monkeypatch, capsys
):
    """Nothing degraded, nothing said — in the text report and the JSON both."""
    github_repo(tmp_path, "repo-healthy")
    stub_gh_deps(f, monkeypatch, set())

    assert f.scan([str(tmp_path)], "ready-for-agent", False) == f.EXIT_OK
    assert "WARNING" not in capsys.readouterr().out

    assert f.scan([str(tmp_path)], "ready-for-agent", True) == f.EXIT_OK
    payload = json.loads(capsys.readouterr().out)
    assert [e for e in payload["repos"] if "warning" in e] == [], payload


# --------------------------------------------------------------------------- #
# A published selector agrees with the scope it describes
# --------------------------------------------------------------------------- #
#
# `--scan --json` publishes a `selector` per scope, and a driver acts on it to
# re-run that scope on its own. It was written as a literal beside the scope it
# described, so the two were kept in agreement by hand and a drift would have
# named the wrong tickets. `published_selector` reads it back off the scope
# instead; these pin that the derivation is the scope's own value, and that the
# published shapes are still the two a consumer already parses.


def scope_from_selector(f, selector):
    """Rebuild a scope from a published selector, as a machine reader would."""
    if set(selector) == {"label"}:
        return f.LabelScope(selector["label"])
    if set(selector) == {"map"}:
        return f.MapScope(selector["map"])
    raise AssertionError(f"no scope for published selector {selector!r}")


def selector_issues(f, monkeypatch):
    """Three scopes covering three different tickets, and the map graph for them.

    The sets have to differ for a round trip to have teeth: if every scope
    covered the same tickets, any selector would round-trip and the test could
    not fail. Ids in the 20s and up so nothing here leans on `hash(int) == int`.
    """
    children = {22: [41], 31: [42]}

    def fake_gh_json(argv):
        map_id = int(argv[1].split("/issues/")[1].split("/")[0])
        return children[map_id]

    monkeypatch.setattr(f, "gh_json", fake_gh_json)
    return {
        22: gh(22, labels=[f.MAP_LABEL]),
        31: gh(31, labels=[f.MAP_LABEL]),
        40: gh(40, labels=["ready-for-agent"]),
        41: gh(41, labels=["other"]),
        42: gh(42, labels=["other"]),
    }


def test_a_scan_scope_publishes_the_selector_its_own_scope_describes(
    f, monkeypatch
):
    """The invariant: selector and scope cover the same tickets, or this fails.

    Round-tripped rather than compared to a literal, so the test pins the
    agreement itself and not a second copy of the answer: each scope's
    published selector is turned back into a scope the way a driver would, and
    has to select exactly what the scope it came from selects.
    """
    issues = selector_issues(f, monkeypatch)
    open_ids = set(issues)
    scan_scopes = f.scopes_in(issues, "ready-for-agent")

    covered = [s.scope.select(issues, open_ids) for s in scan_scopes]
    assert covered == [{40}, {41}, {42}], covered

    for scan_scope, ids in zip(scan_scopes, covered):
        rebuilt = scope_from_selector(f, f.published_selector(scan_scope.scope))
        assert rebuilt.select(issues, open_ids) == ids, scan_scope.title


def test_a_published_selector_carries_the_scope_s_own_value(f):
    """Two of each shape, so a hard-coded value cannot pass.

    `{"label": "ready-for-agent"}` returned for every label scope would
    satisfy a single-case assertion, and `ready-for-agent` is the default
    `--label` — exactly the value a frozen literal would be frozen at.
    """
    assert f.published_selector(f.LabelScope("ready-for-agent")) == {
        "label": "ready-for-agent"
    }
    assert f.published_selector(f.LabelScope("needs-decision")) == {
        "label": "needs-decision"
    }
    assert f.published_selector(f.MapScope(22)) == {"map": 22}
    assert f.published_selector(f.MapScope(31)) == {"map": 31}


def test_a_scan_scope_cannot_be_handed_a_selector_at_all(f):
    """The literal is gone, not merely checked: there is no field to pass it in.

    A `ScanScope` carrying its own selector dict could be built disagreeing
    with the scope beside it, and nothing at that call site would notice.
    """
    with pytest.raises(TypeError):
        f.ScanScope("queue [a]", {"label": "b"}, f.LabelScope("a"))
    assert f.ScanScope("queue [a]", f.LabelScope("a"))._fields == (
        "title", "scope"
    )


def test_an_all_open_scope_has_no_published_selector(f):
    """Local mode's scope is unreachable from `scopes_in`, and stays unshaped.

    `{"all-open": None}` was deleted for being a shape nothing emits and
    nothing can consume. Raising says so, so wiring local mode into
    `--scan --json` has to decide the shape here rather than inherit a wrong
    one silently.
    """
    with pytest.raises(TypeError):
        f.published_selector(f.AllOpenScope())
    assert all(
        not isinstance(s.scope, f.AllOpenScope)
        for s in f.scopes_in({40: gh(40)}, "ready-for-agent")
    )


def scan_repo_with_both_scopes(f, monkeypatch, root):
    """A scanned repo whose report carries one scope of each selector shape."""
    github_repo(root, "repo-both")
    rows = [
        issue_row(number=22, title="a map", labels=[{"name": f.MAP_LABEL}]),
        issue_row(number=40, title="a queue ticket",
                  labels=[{"name": "ready-for-agent"}]),
        issue_row(number=41, title="a child of the map", labels=[]),
    ]

    def fake_run(cmd, *args, **kwargs):
        if cmd[0] != "gh":
            return SimpleNamespace(stdout="", stderr="", returncode=0)
        joined = " ".join(cmd)
        if "blocked_by" in joined:
            return SimpleNamespace(stdout="[]", stderr="", returncode=0)
        if "sub_issues" in joined:
            kids = "[41]" if "/issues/22/sub_issues" in joined else "[]"
            return SimpleNamespace(stdout=kids, stderr="", returncode=0)
        return SimpleNamespace(stdout=json.dumps(rows), stderr="", returncode=0)

    monkeypatch.setattr(f.subprocess, "run", fake_run)


def test_scan_json_publishes_both_selector_shapes_under_the_selector_key(
    f, tmp_path, monkeypatch, capsys
):
    """The machine contract, end to end: the key, and the two shapes in it.

    There is no version marker on this document, so a driver parsing
    `{"label": …}` / `{"map": …}` has no way to notice a change. Asserted
    through `scan` rather than against `published_selector` so a report that
    dropped or renamed the key fails here too.
    """
    scan_repo_with_both_scopes(f, monkeypatch, tmp_path)
    assert f.scan([str(tmp_path)], "ready-for-agent", True) == f.EXIT_OK
    out = capsys.readouterr().out

    scopes = json.loads(out)["repos"][0]["scopes"]
    assert [s["selector"] for s in scopes] == [
        {"label": "ready-for-agent"},
        {"map": 22},
    ], out
    # And each one alongside the heading of the scope it belongs to.
    assert [s["scope"] for s in scopes] == [
        "queue [ready-for-agent]",
        "map #22 — a map",
    ], out


# --------------------------------------------------------------------------- #
# The single-scope `--json` document says it too
# --------------------------------------------------------------------------- #
#
# `--json` exists for a machine reader, and autopilot's own driver is one. A
# degraded graph reads blocking edges as absent, which fails open — so the
# document that a driver acts on is the last place the degradation may be
# missing. It is carried under the same `warning` key, present only when there
# is one, that `--scan --json` puts on a repo entry: two documents, one rule.


def single_scope_args(**over):
    """The parsed arguments of one single-scope GitHub run.

    `allow_dirty` because the tree is whatever the stub says it is, and the
    dirty gate is not what these tests are about.
    """
    parsed = dict(scan=False, roots=None, label="ready-for-agent", map=None,
                  local=None, as_json=True, allow_dirty=True)
    parsed.update(over)
    return SimpleNamespace(**parsed)


def run_in(f, monkeypatch, tmp_path, name, degraded, **over):
    """One single-scope run inside a repo directory `gh` is stubbed for."""
    repo = github_repo(tmp_path, name)
    stub_gh_deps(f, monkeypatch, degraded)
    monkeypatch.chdir(repo)
    return f.run(single_scope_args(**over))


def test_single_scope_json_carries_the_degradation_warning(
    f, tmp_path, monkeypatch, capsys
):
    """The gap #15 left: the text path warned and the machine path did not."""
    code = run_in(f, monkeypatch, tmp_path, "repo-degraded", {"repo-degraded"})
    out = capsys.readouterr().out
    assert code == f.EXIT_OK, out

    payload = json.loads(out)
    assert payload["warning"] == degraded_warning(f), payload
    # Added, not swapped in: the frontier is still reported as usual.
    assert [row["id"] for row in payload["frontier"]] == [7], payload


def test_single_scope_json_says_nothing_when_every_edge_was_read(
    f, tmp_path, monkeypatch, capsys
):
    """Absent rather than null, so a consumer tests the key and is right."""
    code = run_in(f, monkeypatch, tmp_path, "repo-healthy", set())
    out = capsys.readouterr().out
    assert code == f.EXIT_OK, out
    assert "warning" not in json.loads(out), out


def test_single_scope_json_warns_in_the_words_the_text_report_uses(
    f, tmp_path, monkeypatch, capsys
):
    """One warning, two renderings — neither may say a weaker thing."""
    run_in(f, monkeypatch, tmp_path, "repo-degraded", {"repo-degraded"})
    payload = json.loads(capsys.readouterr().out)

    run_in(f, monkeypatch, tmp_path, "repo-degraded-text", {"repo-degraded-text"},
           as_json=False)
    assert f"# WARNING: {payload['warning']}" in capsys.readouterr().out


def test_both_json_documents_carry_the_warning_the_same_way(
    f, tmp_path, monkeypatch, capsys
):
    """A driver reads both; one rule has to serve both.

    The key is spelled the same, holds the same sentence, and is present only
    when there is something to say — so a consumer needs `"warning" in doc`
    and nothing else, whichever document it was handed.
    """
    scan_root = tmp_path / "scan"
    github_repo(scan_root, "repo-degraded")
    github_repo(scan_root, "repo-healthy")
    stub_gh_deps(f, monkeypatch, {"repo-degraded"})
    assert f.scan([str(scan_root)], "ready-for-agent", True) == f.EXIT_OK
    entries = {os.path.basename(e["repo"]): e
               for e in json.loads(capsys.readouterr().out)["repos"]}

    single = tmp_path / "single"
    run_in(f, monkeypatch, single, "repo-degraded", {"repo-degraded"})
    degraded = json.loads(capsys.readouterr().out)
    run_in(f, monkeypatch, single, "repo-healthy", set())
    healthy = json.loads(capsys.readouterr().out)

    assert degraded["warning"] == entries["repo-degraded"]["warning"]
    assert "warning" not in healthy and "warning" not in entries["repo-healthy"]


# --------------------------------------------------------------------------- #
# A local ticket file that cannot be read as text
# --------------------------------------------------------------------------- #


def test_load_local_fails_the_tracker_on_an_undecodable_file(
    f, tmp_path, monkeypatch
):
    """Same class as the wrong-shaped payload, on the other tracker.

    It fails the whole tracker rather than skipping the file, and the skip is
    the fail-open move: the ticket vanishes as a *blocker* too, so everything
    it was blocking finds no such id and reports FRONTIER.
    """
    issues = tmp_path / ".scratch" / "feat" / "issues"
    issues.mkdir(parents=True)
    (issues / "01-a.md").write_text("# 01 — A\n\n**Status:** ready-for-agent\n")
    (issues / "02-b.md").write_bytes(b"# 02 \xff\xfe\n\n**Status:** resolved\n")
    monkeypatch.chdir(tmp_path)
    with pytest.raises(f.TrackerError) as caught:
        f.load_local("feat")
    assert "02-b.md" in str(caught.value)


def test_an_undecodable_ticket_file_keeps_the_unreadable_cause(
    f, tmp_path, monkeypatch
):
    issues = tmp_path / ".scratch" / "feat" / "issues"
    issues.mkdir(parents=True)
    (issues / "01-a.md").write_bytes(b"\xff\xfe")
    monkeypatch.chdir(tmp_path)
    with pytest.raises(f.TrackerError) as caught:
        f.load_local("feat")
    assert isinstance(caught.value.__cause__, UnicodeDecodeError)


def test_an_undecodable_ticket_file_exits_4_without_a_traceback(tmp_path):
    """The exit-code contract: unreadable tracker is 4, not an uncaught 1.

    Before, `UnicodeDecodeError` came straight out of `load_local` and the
    process exited 1 with a traceback on stderr.
    """
    local_tracker(tmp_path, "feat",
                  {"01-a.md": "# 01 — A\n\n**Status:** ready-for-agent\n"})
    (tmp_path / ".scratch" / "feat" / "issues" / "02-b.md").write_bytes(
        b"# 02 \xff\xfe\n"
    )
    done = run_frontier(tmp_path, "--local", "feat", "--allow-dirty")
    assert done.returncode == 4, (done.stdout, done.stderr)
    assert "Traceback" not in done.stderr, done.stderr
    assert done.stderr.startswith("frontier: "), done.stderr
    assert "02-b.md" in done.stderr, done.stderr


def test_scan_notes_a_repo_whose_output_is_malformed_and_reads_the_rest(
    f, tmp_path, monkeypatch, capsys
):
    """One repo answering with garbage must not end the scan.

    The reproduction the ticket names: `gh` exits 0 with non-JSON in one repo.
    Before the parse moved inside the guard this raised out of `scan_repo`, so
    the repos after it were never read at all.
    """
    github_repo(tmp_path, "repo-bad")
    github_repo(tmp_path, "repo-good")

    def fake_run(cmd, *args, **kwargs):
        if cmd[0] != "gh":
            return SimpleNamespace(stdout="", stderr="", returncode=0)
        bad = os.path.basename(f.os.getcwd()) == "repo-bad"
        return SimpleNamespace(
            stdout="not json at all\n" if bad else "[]",
            stderr="", returncode=0,
        )

    monkeypatch.setattr(f.subprocess, "run", fake_run)
    code = f.scan([str(tmp_path)], "ready-for-agent", False)
    captured = capsys.readouterr()
    assert code == 3, captured.out
    assert "tracker unreadable" in captured.out, captured.out
    assert "repo-good" in captured.out, captured.out
    assert captured.err == ""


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


def test_an_empty_tracker_is_a_notice_on_stdout_not_an_error(tmp_path):
    """Exit 3 is a normal answer, so it does not speak in `die()`'s voice.

    This path used to go through `die()`: `frontier: tracker holds no issues`
    on stderr with the error prefix, while the nothing-workable path a few
    lines later said the same thing on stdout with no prefix at all.
    """
    local_tracker(tmp_path, "feat", {})
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 3, (done.stdout, done.stderr)
    assert done.stderr == "", done.stderr
    assert "tracker holds no issues" in done.stdout, done.stdout
    assert "frontier:" not in done.stdout, done.stdout


def test_both_ways_of_having_nothing_workable_speak_alike(tmp_path):
    """The two exit-3 paths agree: same code, same stream, no error prefix."""
    empty = tmp_path / "empty"
    local_tracker(empty, "feat", {})
    nothing = tmp_path / "nothing"
    local_tracker(nothing, "feat", {"01-a.md": "# 01 — A\n\n**Status:** resolved\n"})

    runs = [run_frontier(empty, "--local", "feat"),
            run_frontier(nothing, "--local", "feat")]
    for done in runs:
        assert done.returncode == 3, (done.stdout, done.stderr)
        assert done.stderr == "", done.stderr
        assert done.stdout.strip(), "exit 3 must still say something on stdout"


def test_a_tracker_with_nothing_workable_says_so_rather_than_trailing_off(tmp_path):
    """The tally line said a bare `# ` when every bucket was empty.

    `print_scan` already had the words for this case, so the two reports now
    use the same ones.
    """
    local_tracker(tmp_path, "feat", {"01-a.md": "# 01 — A\n\n**Status:** resolved\n"})
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 3, (done.stdout, done.stderr)
    assert "nothing open" in done.stdout, done.stdout


def test_an_empty_tracker_still_answers_in_json_when_json_was_asked_for(tmp_path):
    """A notice on stdout must not be the one thing `--json` cannot parse."""
    local_tracker(tmp_path, "feat", {})
    done = run_frontier(tmp_path, "--local", "feat", "--json")
    assert done.returncode == 3, (done.stdout, done.stderr)
    assert done.stderr == "", done.stderr
    assert json.loads(done.stdout)["workable"] == 0, done.stdout


def test_a_scan_with_no_configured_repos_is_a_notice_too(f, tmp_path, capsys):
    """`scan`'s empty case took `die()` as well; it is the same outcome."""
    (tmp_path / "empty-root").mkdir()
    code = f.scan([str(tmp_path / "empty-root")], "ready-for-agent", False)
    captured = capsys.readouterr()
    assert code == f.EXIT_EMPTY
    assert captured.err == ""
    assert "no configured repos" in captured.out, captured.out


def test_a_scan_with_no_configured_repos_answers_in_json_too(f, tmp_path, capsys):
    (tmp_path / "empty-root").mkdir()
    code = f.scan([str(tmp_path / "empty-root")], "ready-for-agent", True)
    captured = capsys.readouterr()
    assert code == f.EXIT_EMPTY
    assert json.loads(captured.out)["workable"] == 0, captured.out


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
        ordering_issues(), OrderingTracker(ORDERING_LANDED), f.AllOpenScope()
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
    """`Classified` re-sorts, but this is `classify`'s own half of the contract."""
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


def commit_all(root, message="x"):
    """Commit whatever is in `root`, so a later edit reads as a delta."""
    for cmd in (
        ["git", "add", "-A"],
        ["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm",
         message],
    ):
        subprocess.run(cmd, cwd=str(root), check=True, capture_output=True)


TICKET = (
    "# 01 — A\n\n**Status:** ready-for-agent\n\n"
    "**Blocked by:** None\n\nThe body a human writes.\n\n"
    "## Acceptance criteria\n\n- The gate blocks a body edit.\n"
)

# What a claim appends, per `SKILL.md` Step 3: the note and, when the ticket
# has none yet, the `## Comments` heading it goes under.
CLAIM_NOTE = (
    "\n## Comments\n\n> *This was generated by AI during triage.*\n\n"
    "Claimed by autopilot at HEAD on branch `autopilot/feat`.\n"
)


def committed_ticket(root, feature="feat"):
    """A git repo whose tracker is committed, returning the ticket file.

    The carve-out is about *deltas*, so the tracker has to have a committed
    state to be a delta from. The older fixtures leave it untracked, which is
    now its own case (`test_an_untracked_ticket_file_blocks`).
    """
    local_tracker(
        git_repo(root), feature,
        # Two tickets, so claiming the first still leaves a frontier and the
        # exit code reports the gate rather than an emptied queue.
        {"01-a.md": TICKET, "02-b.md": TICKET.replace("01 — A", "02 — B")},
    )
    commit_all(root)
    return root / ".scratch" / feature / "issues" / "01-a.md"


def claim(body):
    """The whole of what a claim writes: the state line and the note."""
    return body.replace(
        "**Status:** ready-for-agent", "**Status:** claimed (autopilot)"
    ) + CLAIM_NOTE


def claimed_ticket(root, feature="feat"):
    """A committed tracker with one ticket claimed — autopilot's own dirt.

    This is what the gate must wave through, and the whole of what it may: the
    `Status:` line and the appended note, in a file git already knows.
    """
    ticket = committed_ticket(root, feature)
    ticket.write_text(claim(TICKET))
    return root


def test_a_status_only_ticket_edit_does_not_block(tmp_path):
    """Half of a claim: the state line moved, nothing else touched."""
    ticket = committed_ticket(tmp_path)
    ticket.write_text(
        TICKET.replace("**Status:** ready-for-agent",
                       "**Status:** claimed (autopilot)")
    )
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 0, (done.returncode, done.stdout, done.stderr)


def test_a_comments_append_alone_does_not_block(tmp_path):
    """The other half: a note appended under `## Comments`, no state change.

    `issue-tracker.md`: "Comments and conversation history append to the
    bottom of the file under a `## Comments` heading."
    """
    ticket = committed_ticket(tmp_path)
    ticket.write_text(TICKET + CLAIM_NOTE)
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 0, (done.returncode, done.stdout, done.stderr)


def test_a_whole_claim_does_not_block(tmp_path):
    """The defect: a real claim writes both halves, and blocked its own run.

    `SKILL.md` Step 3 requires the comment as well as the state line — it
    carries the mandated triage disclaimer — so a rule exempting only the
    state line left every post-claim run needing `--allow-dirty`.
    """
    ticket = committed_ticket(tmp_path)
    ticket.write_text(claim(TICKET))
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 0, (done.returncode, done.stdout, done.stderr)


def test_a_second_comment_under_an_existing_heading_does_not_block(tmp_path):
    """The heading is usually already there; appending under it still counts."""
    ticket = committed_ticket(tmp_path)
    ticket.write_text(TICKET + CLAIM_NOTE)
    commit_all(tmp_path, "claim")
    ticket.write_text(TICKET + CLAIM_NOTE + "\nAnd a follow-up note.\n")
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 0, (done.returncode, done.stdout, done.stderr)


def test_a_claim_carrying_a_body_edit_blocks(tmp_path):
    """The subtle one: legitimate bookkeeping does not launder a body edit.

    The rule is per changed line, not per file, so the body line fails on its
    own however much bookkeeping surrounds it.
    """
    ticket = committed_ticket(tmp_path)
    ticket.write_text(
        claim(TICKET).replace("The body a human writes.", "Rewritten by hand.")
    )
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_an_edit_to_blocked_by_blocks(tmp_path):
    """Edges are the work: rewiring them mid-run is exactly what to notice."""
    ticket = committed_ticket(tmp_path)
    ticket.write_text(TICKET.replace("**Blocked by:** None", "**Blocked by:** 02"))
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_an_edit_to_an_acceptance_criterion_blocks(tmp_path):
    """A section that is neither `Status:` nor `## Comments` is the work."""
    ticket = committed_ticket(tmp_path)
    ticket.write_text(
        TICKET.replace("- The gate blocks a body edit.", "- Something else.")
    )
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_a_body_line_added_above_the_comments_heading_blocks(tmp_path):
    """Position decides, not proximity: the surface starts at the heading."""
    ticket = committed_ticket(tmp_path)
    ticket.write_text(
        (TICKET + CLAIM_NOTE).replace(
            "\n## Comments", "\nOne more body paragraph.\n\n## Comments"
        )
    )
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


# A ticket of the genre this repo is full of: one that *documents* the tracker
# convention, quoting both bookkeeping surfaces inside a fenced block. Neither
# quotation is a surface, and reading them as one exempts the whole body below.
FENCED_TICKET = (
    "# 01 — A\n\n**Status:** ready-for-agent\n\n"
    "**Blocked by:** None\n\nThe convention this ticket is about:\n\n"
    "```markdown\n**Status:** ready-for-agent\n\n## Comments\n\n"
    "> a note\n```\n\n"
    "## Acceptance criteria\n\n- The gate blocks a body edit.\n"
)


def test_a_body_bullet_beginning_status_blocks(tmp_path):
    """`* Status: ...` is a list bullet in the body, not a state line.

    The emphasis markers of a real `**Status:**` sit against the word. Letting
    whitespace between them let a human open any body line with that bullet
    and have the whole edit read as bookkeeping.
    """
    ticket = committed_ticket(tmp_path)
    # A pure addition of exactly that one line: with nothing removed and no
    # blank line alongside, the bullet is the whole delta and has to carry the
    # exemption on its own.
    ticket.write_text(TICKET + "* Status: sneaky body line\n")
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_the_real_emphasis_forms_of_the_status_line_still_count(tmp_path):
    """Narrowing the bullet out must not narrow the tracker's own forms out."""
    forms = ("**Status:** claimed", "__Status:__ claimed", "Status: claimed")
    for index, written in enumerate(forms):
        root = tmp_path / f"repo{index}"
        root.mkdir()
        ticket = committed_ticket(root)
        ticket.write_text(TICKET.replace("**Status:** ready-for-agent", written))
        done = run_frontier(root, "--local", "feat")
        assert done.returncode == 0, (written, done.stdout, done.stderr)


def test_an_indented_status_line_blocks(tmp_path):
    """Four spaces of indent is a code block, and never the state line."""
    ticket = committed_ticket(tmp_path)
    ticket.write_text(TICKET + "    Status: indented\n")
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_a_fenced_comments_heading_does_not_exempt_the_body_below_it(tmp_path):
    """The heading match is fence-aware: a quoted `## Comments` is prose.

    Without this, a ticket documenting the convention exempted every addition
    after the fenced heading — a new acceptance criterion included.
    """
    ticket = committed_ticket(tmp_path)
    ticket.write_text(FENCED_TICKET)
    commit_all(tmp_path, "documented")
    ticket.write_text(FENCED_TICKET + "- And a criterion nobody agreed to.\n")
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_a_tilde_fenced_comments_heading_is_no_heading_either(tmp_path):
    """`~~~` opens a block just as `` ``` `` does."""
    ticket = committed_ticket(tmp_path)
    fenced = FENCED_TICKET.replace("```markdown", "~~~markdown").replace(
        "> a note\n```", "> a note\n~~~"
    )
    ticket.write_text(fenced)
    commit_all(tmp_path, "documented")
    ticket.write_text(fenced + "- And a criterion nobody agreed to.\n")
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_an_indented_comments_heading_is_not_a_heading(tmp_path):
    """The other way to quote a heading: four spaces, no fence.

    Handled by the indent the pattern itself allows rather than by a
    block-level parse — an ATX heading may be indented three spaces, a code
    block starts at four, and no real `## Comments` is indented at all.
    """
    ticket = committed_ticket(tmp_path)
    indented = TICKET + "\n    ## Comments\n"
    ticket.write_text(indented)
    commit_all(tmp_path, "indented")
    ticket.write_text(indented + "Smuggled under the false heading.\n")
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_an_unclosed_fence_runs_to_the_end_of_the_file(tmp_path):
    """Everything under a fence nobody closed is code, so no heading is real."""
    ticket = committed_ticket(tmp_path)
    unclosed = TICKET + "\n```markdown\n## Comments\n"
    ticket.write_text(unclosed)
    commit_all(tmp_path, "unclosed")
    ticket.write_text(unclosed + "\nA line smuggled under the false heading.\n")
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_editing_a_fenced_status_line_blocks(tmp_path):
    """Both sides match `Status:`, and neither is the tracker's state line."""
    ticket = committed_ticket(tmp_path)
    ticket.write_text(FENCED_TICKET)
    commit_all(tmp_path, "documented")
    ticket.write_text(
        FENCED_TICKET.replace(
            "```markdown\n**Status:** ready-for-agent",
            "```markdown\n**Status:** blocked",
        )
    )
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_deleting_a_fenced_status_line_blocks(tmp_path):
    """A removal is located on the *old* side, so that side needs its fences.

    The pure-deletion case is the one that pins it: an edit changes both sides
    and the new-side check alone would catch it.
    """
    ticket = committed_ticket(tmp_path)
    ticket.write_text(FENCED_TICKET)
    commit_all(tmp_path, "documented")
    ticket.write_text(
        FENCED_TICKET.replace("```markdown\n**Status:** ready-for-agent\n",
                              "```markdown\n")
    )
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_a_real_claim_on_a_ticket_that_documents_the_convention(tmp_path):
    """The narrowing must not cost the case the carve-out exists for.

    The fenced quotations are ignored; the state line above them and the
    `## Comments` heading appended below them are the real surfaces.
    """
    ticket = committed_ticket(tmp_path)
    ticket.write_text(FENCED_TICKET)
    commit_all(tmp_path, "documented")
    # Only the *first* state line — the real one, above the fenced quotation.
    ticket.write_text(
        FENCED_TICKET.replace(
            "**Status:** ready-for-agent", "**Status:** claimed (autopilot)", 1
        ) + CLAIM_NOTE
    )
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 0, (done.returncode, done.stdout, done.stderr)


def test_a_comment_deleted_from_the_history_blocks(tmp_path):
    """Comments *append*; removing one is rewriting history, not bookkeeping."""
    ticket = committed_ticket(tmp_path)
    ticket.write_text(TICKET + CLAIM_NOTE)
    commit_all(tmp_path, "claim")
    ticket.write_text(TICKET + CLAIM_NOTE.replace(
        "Claimed by autopilot at HEAD on branch `autopilot/feat`.\n", ""
    ))
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_a_substantive_ticket_edit_blocks(tmp_path):
    """A human mid-edit in a ticket body is work in flight, same as source."""
    ticket = committed_ticket(tmp_path)
    ticket.write_text(
        TICKET.replace("The body a human writes.", "Rewritten by hand.")
    )
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_a_status_edit_carrying_a_body_edit_blocks(tmp_path):
    """The whole delta must be bookkeeping — one stowaway line is enough."""
    ticket = committed_ticket(tmp_path)
    ticket.write_text(
        TICKET
        .replace("**Status:** ready-for-agent", "**Status:** claimed (autopilot)")
        .replace("The body a human writes.", "Rewritten by hand.")
    )
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_a_mode_change_on_a_ticket_is_not_bookkeeping(tmp_path):
    """A delta of no lines at all is not a `Status:` delta either.

    `git diff` reports a chmod as a header and zero changed lines, which reads
    as "nothing that is not a Status line" unless emptiness is ruled out.
    """
    ticket = committed_ticket(tmp_path)
    subprocess.run(
        ["git", "update-index", "--chmod=+x", str(ticket.relative_to(tmp_path))],
        cwd=str(tmp_path), check=True, capture_output=True,
    )
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_an_untracked_ticket_file_blocks(tmp_path):
    """`/to-tickets` writing a batch is new work, never autopilot's claim.

    A file git has never seen has no delta to be `Status:`-only, and claiming
    never creates one — so untracked tracker dirt is a human's, and blocks.
    """
    committed_ticket(tmp_path)
    (tmp_path / ".scratch" / "feat" / "issues" / "03-c.md").write_text(TICKET)
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_a_clean_tree_runs(tmp_path):
    """Nothing uncommitted anywhere: the gate stays out of the way."""
    committed_ticket(tmp_path)
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 0, (done.returncode, done.stdout, done.stderr)
    assert "working tree:" not in done.stdout, done.stdout


def test_a_dirty_tree_refuses_with_its_own_exit_code(tmp_path):
    """Not 3: there *is* work here, it is just not ours to take."""
    ready_ticket(git_repo(tmp_path))
    (tmp_path / "half_written.py").write_text("def unfinished(\n")
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_the_refusal_names_the_count_of_uncommitted_changes(tmp_path):
    committed_ticket(tmp_path)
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


def test_only_tracker_paths_are_even_considered_bookkeeping(f, monkeypatch):
    """The prefix is checked before the delta, so a lookalike never asks git."""
    def explode(path):
        raise AssertionError(f"consulted the delta of {path!r}")

    monkeypatch.setattr(f, "bookkeeping_delta", explode)
    for path in ("skills/autopilot/bin/frontier", "scratch_pad.py"):
        # Not `.scratch/`-prefixed, however much the second reads like it.
        assert not f.is_bookkeeping(f.Change(" M", path)), path


def test_an_untracked_tracker_path_is_not_bookkeeping(f, monkeypatch):
    """`??` has no delta to inspect, so the delta is never asked for."""
    def explode(path):
        raise AssertionError(f"consulted the delta of {path!r}")

    monkeypatch.setattr(f, "bookkeeping_delta", explode)
    assert not f.is_bookkeeping(f.Change("??", ".scratch/feat/issues/99-new.md"))


def test_dirty_changes_reports_a_rename_by_its_new_name(f, tmp_path, monkeypatch):
    """Porcelain spends a second field on the original; it is not a path."""
    git_repo(tmp_path)
    (tmp_path / "old.py").write_text("x = 1\n")
    for cmd in (
        ["git", "add", "-A"],
        ["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "x"],
        ["git", "mv", "old.py", "new.py"],
    ):
        subprocess.run(cmd, cwd=str(tmp_path), check=True, capture_output=True)
    monkeypatch.chdir(tmp_path)
    assert [c.path for c in f.dirty_changes()] == ["new.py"]


def test_a_renamed_from_path_is_never_read_as_a_record(f, tmp_path, monkeypatch):
    """The original path is a payload field, not a record to parse.

    `ab cd.py` has a space where a record carries its status separator, so a
    parser that walks every field reads it as status `ab` on path `cd.py` —
    a path that does not exist, in a tracker prefix it might well match.
    """
    git_repo(tmp_path)
    (tmp_path / "ab cd.py").write_text("x = 1\n")
    commit_all(tmp_path)
    subprocess.run(
        ["git", "mv", "ab cd.py", "new.py"],
        cwd=str(tmp_path), check=True, capture_output=True,
    )
    monkeypatch.chdir(tmp_path)
    assert [c.path for c in f.dirty_changes()] == ["new.py"]


def test_dirty_changes_does_not_mangle_a_non_ascii_path(f, tmp_path, monkeypatch):
    """The default porcelain format C-quotes it to `"caf\\303\\251.py"`."""
    git_repo(tmp_path)
    (tmp_path / "café.py").write_text("x = 1\n")
    monkeypatch.chdir(tmp_path)
    assert [c.path for c in f.dirty_changes()] == ["café.py"]


def test_dirty_changes_keeps_a_path_with_spaces_whole(f, tmp_path, monkeypatch):
    """The path is the whole field, so nothing has to be split back together."""
    git_repo(tmp_path)
    (tmp_path / "a file with spaces.py").write_text("x = 1\n")
    monkeypatch.chdir(tmp_path)
    assert [c.path for c in f.dirty_changes()] == ["a file with spaces.py"]


def test_dirty_changes_reports_an_untracked_directory_with_its_slash(
    f, tmp_path, monkeypatch
):
    """Porcelain collapses an untracked tree to one entry ending in `/`.

    The trailing slash is what makes `.scratch/` match `TRACKER_PREFIX`, so
    stripping it would silently widen or narrow the carve-out.
    """
    git_repo(tmp_path)
    (tmp_path / "newdir").mkdir()
    (tmp_path / "newdir" / "a.py").write_text("x = 1\n")
    monkeypatch.chdir(tmp_path)
    assert [c.path for c in f.dirty_changes()] == ["newdir/"]
    assert [c.status for c in f.dirty_changes()] == ["??"]


def test_a_non_ascii_source_path_still_blocks(tmp_path):
    """The escape leak erred toward refusing; the fix must not reverse that."""
    committed_ticket(tmp_path)
    (tmp_path / "café.py").write_text("def unfinished(\n")
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


def test_a_renamed_ticket_file_is_not_bookkeeping(tmp_path):
    """A rename is not a `Status:` delta, whatever the two halves contain."""
    committed_ticket(tmp_path)
    issues = tmp_path / ".scratch" / "feat" / "issues"
    subprocess.run(
        ["git", "mv", "01-a.md", "01-renamed.md"],
        cwd=str(issues), check=True, capture_output=True,
    )
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 5, (done.returncode, done.stdout, done.stderr)


# --------------------------------------------------------------------------- #
# The exit codes are the contract
# --------------------------------------------------------------------------- #
#
# A driver reads `$?`, not stdout, so every code the module docstring and the
# README promise is pinned here — including 2, which argparse chooses rather
# than this module, and which is therefore the one that could drift silently.


def test_every_documented_exit_code_is_named(f):
    assert (f.EXIT_OK, f.EXIT_USAGE, f.EXIT_EMPTY, f.EXIT_TRACKER, f.EXIT_DIRTY) == (
        0, 2, 3, 4, 5,
    )


def test_an_empty_local_name_exits_with_the_usage_code(f, tmp_path):
    done = run_frontier(tmp_path, "--local", "")
    assert done.returncode == f.EXIT_USAGE, (done.returncode, done.stderr)


def test_dirty_changes_is_empty_where_there_is_no_git_repo_at_all(
    f, tmp_path, monkeypatch
):
    """The gate must not fire outside a repo, and git failing looks the same."""
    monkeypatch.chdir(tmp_path)
    assert f.dirty_changes() == []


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
    claimed_ticket(tmp_path)
    done = run_frontier(tmp_path, "--local", "feat")
    assert done.returncode == 0, (done.returncode, done.stdout, done.stderr)
    assert "work looks in flight" not in done.stdout, done.stdout


def test_tracker_only_dirt_is_still_reported_as_bookkeeping(tmp_path):
    """Nothing is hidden — the bookkeeping is named as what it is."""
    claimed_ticket(tmp_path)
    done = run_frontier(tmp_path, "--local", "feat")
    assert "1 uncommitted change(s) in .scratch/ ticket bookkeeping" in done.stdout
    assert "does not block a run" in done.stdout, done.stdout


def test_source_dirt_is_labelled_as_source_and_blocks(tmp_path):
    claimed_ticket(tmp_path)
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
    claimed_ticket(tmp_path)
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
    claimed_ticket(tmp_path)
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


def test_the_tree_is_read_once_and_each_tracker_change_inspected_once(tmp_path):
    """One `git status` for the run, and one delta reading per dirty ticket.

    Two readings of the tree are how the two answers diverged in the first
    place, so the status call is pinned at exactly one. It is *not* one
    subprocess: a dirty tracker file is then asked for its own delta, which is
    per-path and cannot be folded in. The fixture is a real claim in a
    committed tracker so that path actually runs — with the ticket left
    untracked, `bookkeeping_delta` never fires and the extra calls the shim
    would have logged are the ones this test exists to describe.
    """
    repo = tmp_path / "repo"
    repo.mkdir()
    claimed_ticket(repo)
    (repo / "half_written.py").write_text("def unfinished(\n")
    bin_dir, log = git_shim(tmp_path)
    env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"}
    done = subprocess.run(
        [sys.executable, str(FRONTIER), "--local", "feat", "--allow-dirty"],
        cwd=str(repo), capture_output=True, text=True, env=env,
    )
    assert done.returncode == 0, (done.returncode, done.stderr)
    calls = [line for line in log.read_text().splitlines() if line.strip()]
    ticket = ".scratch/feat/issues/01-a.md"
    assert [c for c in calls if "status --porcelain" in c] == [
        "status --porcelain -z"
    ], calls
    assert [c for c in calls if c.startswith("diff ")] == [
        f"diff -U0 HEAD -- {ticket}"
    ], calls
    assert [c for c in calls if c.startswith("show ")] == [
        f"show HEAD:{ticket}"
    ], calls


# --------------------------------------------------------------------------- #
# `--help` is the lookup, so it has to answer
# --------------------------------------------------------------------------- #
#
# The docs used to restate the flags because `--help` printed bare names, so
# the one-command lookup `writing-for-agents` points at did not answer and the
# prose had to. These pin that it answers: every flag documented, the exit-code
# set present, and the two facts nobody can guess — that `--local` takes a
# feature directory under `.scratch/`, and that `--allow-dirty` asserts the
# dirt is the caller's own — said out loud.


def test_no_flag_reaches_the_cli_without_a_help_string(f):
    """A new flag cannot arrive bare.

    Asked of the parser's own actions rather than of a list written here: a
    list would have to be edited alongside the flag it is meant to police,
    which is exactly the step that gets missed.
    """
    parser = f.build_parser()
    bare = [a.option_strings for a in parser._actions if not a.help]
    assert bare == [], bare


def test_the_docstring_keeps_no_flag_list_of_its_own(f):
    """`--help` is the only flag list, so nothing can drift out of step.

    The module docstring used to open with a `Usage:` block naming every flag,
    sitting a few hundred lines above the `help=` strings that say the same
    thing — two copies in one file with nothing pinning them together. The
    docstring is still the source of truth for the exit codes (`--help` parses
    them back out of it), but the flags are the parser's alone. A returning
    `Usage:` block is the cache coming back.
    """
    assert "Usage:" not in (f.__doc__ or "")


def test_help_names_every_exit_code_the_docstring_documents(f):
    """The epilog is the docstring's exit-code set, not a retyping of it."""
    text = f.build_parser().format_help()
    for code in (f.EXIT_OK, f.EXIT_USAGE, f.EXIT_EMPTY, f.EXIT_TRACKER,
                 f.EXIT_DIRTY):
        assert re.search(rf"^\s+{code}\s+\S", text, re.MULTILINE), text


def test_help_states_what_local_takes_and_what_allow_dirty_asserts(f):
    """The two non-obvious flags, the ones #09 found only the prose held."""
    entries = help_entries(f.build_parser().format_help())
    assert ".scratch/" in entries["--local"], entries["--local"]
    assert "your" in entries["--allow-dirty"], entries["--allow-dirty"]


def help_entries(text):
    """Map each flag to the help text `--help` prints beside it.

    Read from the rendered output, not the parser, because a help string that
    argparse never shows the reader is not documentation. An entry starts at
    column 2 with a dash; argparse wraps the rest at the help column, so any
    more-indented line that follows belongs to the entry above it.
    """
    entries, current = {}, None
    for line in text.splitlines():
        if re.match(r"^ {2}-", line):
            parts = re.split(r" {2,}", line[2:], maxsplit=1)
            current = re.findall(r"--?[\w-]+", parts[0])
            for flag in current:
                entries[flag] = parts[1].strip() if len(parts) > 1 else ""
        elif current and re.match(r"^ {3,}\S", line):
            for flag in current:
                entries[flag] = (entries[flag] + " " + line.strip()).strip()
        elif not line.strip():
            current = None
    return entries


def test_the_rendered_help_shows_a_description_for_every_flag(f):
    """The same guarantee as the parser test, at the seam a reader uses."""
    parser = f.build_parser()
    entries = help_entries(parser.format_help())
    flags = [a.option_strings[0] for a in parser._actions if a.option_strings]
    assert [flag for flag in flags if not entries.get(flag)] == [], entries


def test_a_docstringless_module_still_has_a_help_text(f):
    """`python -OO` strips `__doc__`, and `--help` must not crash on it.

    The epilog is derived from the docstring, so its absence has to be a
    quieter help text rather than a traceback on the one command a caller
    reaches for when nothing else is working.
    """
    assert f.exit_code_help("") == ""
    assert f.exit_code_help("no codes named here.") == ""
