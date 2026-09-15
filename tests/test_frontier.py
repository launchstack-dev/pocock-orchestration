"""Tests for the frontier computation.

The status precedence and the edge parsing are the whole safety story: a ticket
wrongly called FRONTIER gets driven out of order, unattended. Both regressions
that shipped during development are pinned here — bare local edge numbers, and
native GitHub dependencies read as no edges at all.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

FRONTIER = Path(__file__).resolve().parents[1] / "skills/autopilot/bin/frontier"


def run_frontier(cwd, *args):
    """Run the script as a process, so exit codes are the real contract."""
    return subprocess.run(
        [sys.executable, str(FRONTIER), *args],
        cwd=str(cwd), capture_output=True, text=True,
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
    landed = f.landed_refs(known_issues=set(issues))
    assert landed == set()
    rows = f.classify(issues, {13}, local=False, landed=landed,
                      deps=StubDeps())
    assert statuses(rows) == {13: "FRONTIER"}


def test_bare_reference_to_a_known_issue_marks_it_landed(f, monkeypatch):
    """End to end the other way: the #13 case reports LANDED, not FRONTIER."""
    stub_git_log(monkeypatch, f, "research: verify four adoptions (#13)\n")
    issues = {13: gh(13, body="## Blocked by\nNone.\n")}
    landed = f.landed_refs(known_issues=set(issues))
    rows = f.classify(issues, {13}, local=False, landed=landed,
                      deps=StubDeps())
    assert statuses(rows) == {13: "LANDED"}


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
        ordering_issues(), f.Scope.all_open(), local=True, landed=ORDERING_LANDED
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
    rows = f.classify(issues, set(issues), local=True, landed=ORDERING_LANDED)
    ids = [row["id"] for row in rows]
    assert ids == sorted(ids), ids
