"""bin/acceptance runs the committed acceptance list at a ref in a clean checkout and renders a verdict."""

import ast
import json
import os
import re
import resource
import shlex
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/autopilot/bin/acceptance"
LIST = "docs/agents/acceptance.json"
DONE = re.compile(r"verdict: DONE \(\d+ of \d+ pass, \d+ owner\)")
NOT_DONE = re.compile(r"verdict: NOT DONE \(\d+ of \d+ red: [\w -]+\)")
ERROR = re.compile(r"verdict: ERROR \S.*")


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout


@pytest.fixture
def repo(tmp_path):
    d = tmp_path / "repo"
    d.mkdir()
    git(d, "init", "-q")
    git(d, "config", "user.email", "t@example.com")
    git(d, "config", "user.name", "t")
    (d / "f.txt").write_text("committed\n")
    git(d, "add", "-A")
    git(d, "commit", "-qm", "base")
    return d


def commit_list(repo, checks, setup=None, raw=None, files=None):
    """Write (and commit) the acceptance list plus any extra files; raw replaces the JSON text."""
    body = {"checks": checks} if setup is None else {"setup": setup, "checks": checks}
    path = repo / LIST
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(raw if raw is not None else json.dumps(body))
    for name, text in (files or {}).items():
        (repo / name).write_text(text)
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "charter: list")


def chk(id, check, measure="m", **extra):
    return {"id": id, "measure": measure, "check": check, **extra}


def accept(repo, ref="HEAD"):
    return subprocess.run([str(SCRIPT), ref], cwd=repo, capture_output=True, text=True, timeout=60)


def last(r):
    return r.stdout.rstrip("\n").splitlines()[-1]


def test_pass_fail_and_owner_rows(repo):
    commit_list(repo, [chk("good", "true"), chk("bad", "echo boom; exit 1"),
                       chk("real-printer", "owner", measure="Receipts print on the shop's Epson")])
    r = accept(repo)
    assert r.returncode == 1, r.stderr
    assert re.search(r"(?m)^good\s+0\s+pass\b", r.stdout)
    assert re.search(r"(?m)^bad\s+1\s+FAIL\b", r.stdout)
    assert re.search(r"(?m)^real-printer\s+Receipts print on the shop's Epson", r.stdout)
    assert last(r).startswith("verdict: NOT DONE") and "bad" in last(r)
    assert NOT_DONE.fullmatch(last(r)) and "(1 of 2 red: bad)" in last(r)
    assert "boom" in r.stdout, "red check's output tail is shown"


def test_all_non_owner_pass_is_done(repo):
    commit_list(repo, [chk("a", "true"), chk("b", "test -e f.txt"), chk("o", "owner")])
    r = accept(repo)
    assert r.returncode == 0, r.stdout + r.stderr
    assert last(r).startswith("verdict: DONE")
    assert last(r) == "verdict: DONE (2 of 2 pass, 1 owner)"


def test_output_header_and_list_line(repo):
    commit_list(repo, [chk("a", "true")])
    sha = git(repo, "rev-parse", "HEAD").strip()
    lines = accept(repo).stdout.splitlines()
    m = re.fullmatch(r"acceptance ([0-9a-f]{7,40}) \(HEAD\)", lines[0])
    assert m and sha.startswith(m.group(1)), lines[0]
    assert re.fullmatch(rf'list: {re.escape(LIST)} @ [0-9a-f]{{7,40}} "charter: list"', lines[1]), lines[1]


def test_clean_checkout_ignores_uncommitted_work(repo):
    commit_list(repo, [chk("clean", "test ! -e dirty.txt && grep -qx committed f.txt")])
    (repo / "dirty.txt").write_text("x")
    (repo / "f.txt").write_text("edited\n")
    r = accept(repo)
    assert r.returncode == 0, r.stdout + r.stderr


def test_older_ref_sees_its_own_list_and_files(repo):
    commit_list(repo, [chk("old", "test -e old.txt")], files={"old.txt": "o"})
    git(repo, "rm", "-q", "old.txt")
    commit_list(repo, [chk("new", "test ! -e old.txt")])
    assert accept(repo, "HEAD~1").returncode == 0
    r = accept(repo, "HEAD")
    assert r.returncode == 0 and re.search(r"(?m)^new\s+0\s+pass", r.stdout)


def test_worktree_removed_after_a_run(repo):
    commit_list(repo, [chk("a", "true")])
    accept(repo)
    listed = [ln for ln in git(repo, "worktree", "list").splitlines() if ln.strip()]
    assert len(listed) == 1 and "acceptance-" not in listed[0], listed
    assert not list((repo / ".claude/worktrees").glob("acceptance-*"))


def test_untracked_output_keeps_the_checkout_and_names_it(repo):
    commit_list(repo, [chk("writes", "echo x > stray.txt")])
    r = accept(repo)
    kept = None
    try:
        assert r.returncode == 0, "exit code reflects the checks only"
        assert last(r).startswith("verdict: DONE")
        m = re.search(r"\S*/\.claude/worktrees/acceptance-[^\s:'\"]+", r.stderr)
        assert m, r.stderr
        kept = Path(m.group(0))
        assert (kept / "stray.txt").exists()
        assert len(git(repo, "worktree", "list").strip().splitlines()) == 2
    finally:
        if kept is None:
            found = list((repo / ".claude/worktrees").glob("acceptance-*"))
            kept = found[0] if found else None
        if kept is not None:
            (kept / "stray.txt").unlink(missing_ok=True)
            git(repo, "worktree", "remove", str(kept))
            git(repo, "worktree", "prune")


def test_setup_runs_before_checks(repo):
    commit_list(repo, [chk("needs-setup", "test -e made.txt")], setup="touch made.txt")
    r = accept(repo)
    assert r.returncode == 0, r.stdout + r.stderr
    assert re.search(r"(?m)^needs-setup\s+0\s+pass", r.stdout)


def test_failing_setup_is_an_error_with_no_check_rows(repo):
    commit_list(repo, [chk("never-run", "true")], setup="exit 3")
    r = accept(repo)
    assert r.returncode == 2
    assert ERROR.fullmatch(last(r)), last(r)
    assert "checks not run" in r.stdout
    assert "never-run" not in r.stdout


def test_timeout_is_reported_and_bounded(repo):
    commit_list(repo, [chk("slow", "sleep 30", timeout=1)])
    t = time.monotonic()
    r = accept(repo)
    assert time.monotonic() - t < 10
    assert r.returncode == 1
    assert re.search(r"(?m)^slow\s+124\s+TIMEOUT\b", r.stdout), r.stdout
    assert NOT_DONE.fullmatch(last(r))


def test_background_stragglers_neither_hang_nor_survive(repo, tmp_path):
    pidfile = tmp_path / "straggler.pid"
    commit_list(repo, [chk("bg", f"sleep 30 & echo $! > {pidfile}; echo up")])
    t = time.monotonic()
    r = accept(repo)
    assert time.monotonic() - t < 10, "a backgrounded child must not hang the runner"
    assert r.returncode == 0, r.stdout + r.stderr
    pid = int(pidfile.read_text())
    for _ in range(20):
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            break
        time.sleep(0.1)
    else:
        os.kill(pid, 9)  # do not leak it from the test
        pytest.fail(f"straggler {pid} survived the run")


@pytest.mark.parametrize("case", ["bad-ref", "no-list", "bad-json", "duplicate-id", "only-owner"])
def test_errors_exit_2_with_a_reason(repo, case):
    ref = "HEAD"
    if case == "bad-ref":
        ref = "no-such-ref"
    elif case == "bad-json":
        commit_list(repo, [], raw="{not json")
    elif case == "duplicate-id":
        commit_list(repo, [chk("a", "true"), chk("a", "true")])
    elif case == "only-owner":
        commit_list(repo, [chk("o", "owner")])
    r = accept(repo, ref)
    assert r.returncode == 2, r.stdout + r.stderr
    assert ERROR.fullmatch(last(r)), last(r)


def test_script_is_small_executable_and_stdlib_only():
    text = SCRIPT.read_text()
    assert len(text.splitlines()) <= 80
    assert text.startswith("#!/usr/bin/env python3")
    assert os.access(SCRIPT, os.X_OK)
    mods = set()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            mods |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            mods.add(node.module.split(".")[0])
    assert mods <= set(sys.stdlib_module_names), mods - set(sys.stdlib_module_names)


def test_script_never_deletes_files_or_forces_a_worktree_removal():
    # Spec decision A4 (.scratch/acceptance-runner/spec.md), kept by the owner: "Removal is `git worktree remove
    # <path>` without `--force` in a `finally`. ... If git refuses ..., the checkout is kept and stderr names the
    # path, the refusal, and the fix ... The runner never deletes files itself." os.rmdir of the runner's own empty
    # mkdtemp directory deletes no file, so it is allowed.
    text = SCRIPT.read_text()
    tree = ast.parse(text)
    assert "shutil" not in {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    assert "shutil" not in {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    deleters = {"rmtree", "unlink", "remove", "removedirs", "removeall"}
    called = {n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
              for n in ast.walk(tree) if isinstance(n, ast.Call)}
    assert not called & deleters, called & deleters
    strings = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    assert not strings & {"--force", "-f", "-ff"}, strings & {"--force", "-f", "-ff"}


def gone(pid, wait=3.0):
    deadline = time.monotonic() + wait
    while True:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        if time.monotonic() >= deadline:
            return False
        time.sleep(0.1)


def worktrees(repo):
    return [x for x in git(repo, "worktree", "list").splitlines() if "acceptance-" in x]


def test_terminating_the_runner_stops_its_check_and_removes_the_checkout(repo, tmp_path):
    # adhd P1: a caller's tool timeout sends SIGTERM; the check and checkout must not outlive the runner.
    pidfile = tmp_path / "pid"
    commit_list(repo, [chk("slow", f"sleep 30 & echo $! > {pidfile}; wait")])
    proc = subprocess.Popen([str(SCRIPT), "HEAD"], cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    deadline = time.monotonic() + 10
    while not (pidfile.exists() and pidfile.read_text().strip()) and time.monotonic() < deadline:
        time.sleep(0.1)
    pid = int(pidfile.read_text())
    proc.terminate()
    out, _ = proc.communicate(timeout=15)
    try:
        assert proc.returncode == 2 and ERROR.search(out.rstrip("\n").splitlines()[-1]), out
        assert gone(pid), "the check's sleep outlived the runner"
        assert worktrees(repo) == []
    finally:
        if not gone(pid, 0):
            os.kill(pid, 9)


def test_a_straggler_that_ignores_sigterm_is_killed_after_a_green_check(repo, tmp_path):
    # adhd P2: the success path escalates to SIGKILL too.
    pidfile = tmp_path / "pid"
    commit_list(repo, [chk("up", f"(trap '' TERM; sleep 30) & echo $! > {pidfile}; echo up")])
    r = accept(repo)
    pid = int(pidfile.read_text())
    try:
        assert r.returncode == 0, r.stdout + r.stderr
        assert gone(pid), "a TERM-ignoring child outlived its green check"
    finally:
        if not gone(pid, 0):
            os.kill(pid, 9)


def test_a_failure_inside_a_pipeline_is_red(repo):
    # adhd P7: without pipefail, `false | tee log` reads as green.
    commit_list(repo, [chk("piped", "false | cat")])
    r = accept(repo)
    assert r.returncode == 1 and NOT_DONE.search(last(r)), r.stdout


def test_an_id_with_a_space_is_invalid(repo):
    # The verdict's red list is space-separated, so an id with a space would garble it.
    commit_list(repo, [chk("two words", "true")])
    r = accept(repo)
    assert r.returncode == 2 and ERROR.search(last(r)), r.stdout


@pytest.mark.parametrize("timeout", [10**400, 1e300, 86401], ids=["huge-int", "huge-float", "over-a-day"])
def test_a_timeout_beyond_a_day_is_invalid(repo, timeout):
    # /cso 3e65…: a huge timeout raised OverflowError (exit 1, no verdict) or hung the run.
    commit_list(repo, [], raw='{"checks": [{"id": "a", "measure": "m", "check": "true", "timeout": %s}]}' % timeout)
    r = accept(repo)
    assert r.returncode == 2 and ERROR.search(last(r)), r.stdout + r.stderr


def test_the_list_header_is_found_from_a_subdirectory(repo):
    # Review r1 #3: A11's last list edit must show even when called from below the repo root.
    commit_list(repo, [chk("a", "true")])
    sub = repo / "docs"
    r = subprocess.run([str(SCRIPT), "HEAD"], cwd=sub, capture_output=True, text=True, timeout=60)
    assert re.search(r"^list: docs/agents/acceptance.json @ [0-9a-f]{7,} \"charter: list\"$", r.stdout, re.M), r.stdout


def test_an_invalid_check_is_named_in_the_error(repo):
    # Review r1 #4: one generic error hid which check was wrong.
    commit_list(repo, [chk("fine", "true"), chk("two words", "true")])
    r = accept(repo)
    assert r.returncode == 2 and ERROR.search(last(r)) and "two words" in last(r), last(r)


def test_a_bare_array_list_is_named_in_the_error(repo):
    commit_list(repo, [], raw='[{"id": "a", "measure": "m", "check": "true"}]')
    r = accept(repo)
    assert r.returncode == 2 and "checks" in last(r), last(r)


def test_a_tracked_edit_keeps_the_checkout_with_a_fix_that_fits(repo):
    # Review r1 #1: an edited tracked file (a rewritten lockfile) also blocks removal; the hint must cover it.
    commit_list(repo, [chk("edits", "echo more >> f.txt")])
    r = accept(repo)
    kept = [x.split()[0] for x in worktrees(repo)]
    try:
        assert r.returncode == 0 and len(kept) == 1 and kept[0] in r.stderr, r.stderr
        assert "tracked" in r.stderr and "frozen" in r.stderr, r.stderr
    finally:
        for path in kept:
            git(Path(path), "checkout", "--", "f.txt")
            git(repo, "worktree", "remove", path)


@pytest.mark.parametrize("entry", ["null", "0", '""', "{}", "[]"])
def test_a_falsy_check_entry_is_an_error_not_a_crash(repo, entry):
    # Recheck r2: next(..., None) treated a null entry as "no bad check" and crashed with exit 1 (read as NOT DONE).
    commit_list(repo, [], raw='{"checks": [%s, {"id": "a", "measure": "m", "check": "true"}]}' % entry)
    r = accept(repo)
    assert r.returncode == 2 and ERROR.search(last(r)), r.stdout + r.stderr


def test_a_check_that_floods_its_output_is_cut_off_and_its_tail_is_shown(repo):
    # Spec 02: output is bounded with RLIMIT_FSIZE (1 GiB) and a tail read of the last ~64 KB. The flood is
    # sparse (lseek a MiB at a time into the runner's output file) so it is fast and writes no real data;
    # it stops by itself at 1.5 GiB, so a runner with no limit reads it as green rather than running away.
    flood = ("import os; os.write(1, b'FIRST\\n')\n"
             "for n in range(1, 1537):\n"
             "    os.lseek(1, n << 20, 0); os.write(1, ''.join(f'line {n}.{k}\\n' for k in range(200)).encode())\n")
    commit_list(repo, [chk("flood", "python3 -c " + shlex.quote(flood))])
    r = accept(repo)
    assert r.returncode == 1 and NOT_DONE.fullmatch(last(r)), r.stdout[-500:] + r.stderr
    assert "line 1023.199" in r.stdout, "the tail just before the cut-off is shown"
    assert "FIRST" not in r.stdout and "line 1024." not in r.stdout
    assert worktrees(repo) == []


def test_a_second_signal_during_the_grace_period_still_kills_the_check(repo, tmp_path):
    # Spec 02 / review-debt 26 (cso b2f857f3): a second signal while the runner waits out its 5 s grace
    # period must not skip the SIGKILL. The check and its sleep ignore TERM, so only SIGKILL ends them.
    pidfile = tmp_path / "pid"
    commit_list(repo, [chk("stubborn", f"trap '' TERM; sleep 30 & echo $$ $! > {pidfile}; wait")])
    proc = subprocess.Popen([str(SCRIPT), "HEAD"], cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    pids = []
    try:
        deadline = time.monotonic() + 10
        while not (pidfile.exists() and len(pidfile.read_text().split()) == 2) and time.monotonic() < deadline:
            time.sleep(0.1)
        pids = [int(p) for p in pidfile.read_text().split()]
        proc.send_signal(signal.SIGTERM)
        time.sleep(1)
        proc.send_signal(signal.SIGTERM)
        proc.communicate(timeout=4)
        assert all(gone(p) for p in pids), "a TERM-ignoring check survived the second signal"
        assert list((repo / ".claude/worktrees").glob("acceptance-*")) == []
    finally:
        for p in pids:
            if not gone(p, 0):
                os.kill(p, 9)
        if proc.poll() is None:
            proc.kill()
            proc.communicate()


def test_a_failed_worktree_add_leaves_nothing_behind_and_says_so(repo):
    # Spec 02 / review-debt 26 (cso 23be232c): a failed `git worktree add` left the empty mkdtemp directory
    # and a misleading "Kept" message. A file where git wants its worktrees/ directory makes the add fail.
    commit_list(repo, [chk("a", "true")])
    (repo / ".git/worktrees").write_text("not a directory\n")
    r = accept(repo)
    left = list((repo / ".claude/worktrees").glob("acceptance-*"))
    assert left == [], f"the failed add left {left}"
    assert "Kept" not in r.stdout + r.stderr, r.stderr
    assert r.returncode == 2 and ERROR.search(last(r)) and "worktree add" in last(r), r.stdout + r.stderr
    assert "nothing kept" in last(r), last(r)


def test_the_checkout_lands_in_the_submodules_own_worktrees_dir(repo, tmp_path):
    # Spec 02 / review-debt 26 (cso e74376d1): from a submodule the checkout root landed under .git/modules/.
    commit_list(repo, [chk("where", "pwd -P; exit 1")])
    outer = tmp_path / "outer"
    outer.mkdir()
    git(outer, "init", "-q")
    git(outer, "config", "user.email", "t@example.com")
    git(outer, "config", "user.name", "t")
    (outer / "g.txt").write_text("outer\n")
    git(outer, "add", "-A")
    git(outer, "commit", "-qm", "outer")
    git(outer, "-c", "protocol.file.allow=always", "submodule", "add", "-q", str(repo), "sub")
    git(outer, "commit", "-qm", "add sub")
    sub = outer / "sub"
    r = accept(sub)
    m = re.search(r"--- where \(exit 1, last 20 lines\)\n(\S+)", r.stdout)
    assert m, r.stdout + r.stderr
    checkout = Path(m.group(1))
    assert ".git/modules" not in str(checkout), checkout
    assert checkout.parent == (sub / ".claude/worktrees").resolve() and checkout.name.startswith("acceptance-"), checkout


def hook(repo, name, body):
    path = repo / ".git/hooks" / name
    path.write_text("#!/bin/sh\n" + body)
    path.chmod(0o755)


def test_a_worktree_add_that_fails_after_populating_is_cleaned_up_with_gits_reason(repo):
    # Spec 02: "A failed `git worktree add` leaves nothing behind." Here a post-checkout hook exits 1, so the add
    # fails after git created and registered the worktree; git's reason is what the verdict shows.
    commit_list(repo, [chk("a", "true")])
    hook(repo, "post-checkout", 'echo "hook refused" >&2; exit 1\n')
    r = accept(repo)
    assert r.returncode == 2 and ERROR.search(last(r)) and "hook refused" in last(r), r.stdout + r.stderr
    assert list((repo / ".claude/worktrees").glob("acceptance-*")) == []
    assert len(git(repo, "worktree", "list").strip().splitlines()) == 1
    assert "Kept" not in r.stdout + r.stderr, r.stderr


def test_a_signal_during_worktree_add_leaves_nothing_behind(repo, tmp_path):
    # Spec 02: "A failed `git worktree add` leaves nothing behind." An interrupted add counts: TERM while a slow
    # post-checkout hook runs (git has unlocked the worktree by then) must still remove the registered checkout.
    pidfile = tmp_path / "hook.pid"
    commit_list(repo, [chk("a", "true")])
    hook(repo, "post-checkout", f"echo $$ > {pidfile}\nexec sleep 8\n")
    proc = subprocess.Popen([str(SCRIPT), "HEAD"], cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    pid = None
    try:
        deadline = time.monotonic() + 10
        while not (pidfile.exists() and pidfile.read_text().strip()) and time.monotonic() < deadline:
            time.sleep(0.05)
        pid = int(pidfile.read_text())
        proc.send_signal(signal.SIGTERM)
        out, _ = proc.communicate(timeout=15)
        assert proc.returncode == 2 and ERROR.search(out.rstrip("\n").splitlines()[-1]), out
        assert list((repo / ".claude/worktrees").glob("acceptance-*")) == []
        assert len(git(repo, "worktree", "list").strip().splitlines()) == 1
    finally:
        if pid is not None and not gone(pid, 0):
            os.kill(pid, 9)
        if proc.poll() is None:
            proc.kill()
            proc.communicate()


def test_a_failed_add_that_git_cleans_up_itself_reports_gits_reason(repo):
    # Spec 02: "A failed `git worktree add` leaves nothing behind." When git removes the directory itself (here a
    # missing blob), the verdict still carries git's reason, not a FileNotFoundError from the runner's own cleanup.
    commit_list(repo, [chk("a", "true")], files={"payload.txt": "unique payload 7f3a91\n"})
    blob = git(repo, "rev-parse", "HEAD:payload.txt").strip()
    (repo / ".git/objects" / blob[:2] / blob[2:]).unlink()
    r = accept(repo)
    assert r.returncode == 2 and ERROR.search(last(r)), r.stdout + r.stderr
    assert "Errno" not in last(r) and "payload.txt" in last(r), last(r)
    assert list((repo / ".claude/worktrees").glob("acceptance-*")) == []
    assert len(git(repo, "worktree", "list").strip().splitlines()) == 1


def test_a_hard_file_size_limit_below_the_cap_does_not_crash_the_runner(repo):
    # Spec 02: "Output is bounded with `RLIMIT_FSIZE`" and "The interface stays the same: arguments, exit codes and
    # the verdict line." A caller whose hard limit is below the 1 GiB cap must still get a normal DONE.
    commit_list(repo, [chk("a", "true")])
    limit = 64 << 20
    r = subprocess.run([str(SCRIPT), "HEAD"], cwd=repo, capture_output=True, text=True, timeout=60,
                       preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (limit, limit)))
    assert r.returncode == 0 and DONE.fullmatch(last(r)), r.stdout + r.stderr


def test_a_bare_repo_runs_the_list(repo, tmp_path):
    # Spec 02: "The interface stays the same: arguments, exit codes and the verdict line." A bare repo has no work
    # tree, so the checkout-root fix for submodules must not break the run the base runner handled.
    commit_list(repo, [chk("a", "true")])
    bare = tmp_path / "bare.git"
    subprocess.run(["git", "clone", "-q", "--bare", str(repo), str(bare)], check=True)
    r = accept(bare)
    assert r.returncode == 0 and DONE.fullmatch(last(r)), r.stdout + r.stderr
    assert worktrees(bare) == [] and list(tmp_path.glob("**/acceptance-*")) == []


def test_the_checkout_from_a_linked_worktree_lands_in_the_main_checkouts_worktrees_dir(repo, tmp_path):
    # Spec 02: "The checkout root is correct in a submodule." Only the submodule and bare cases change the root;
    # a linked worktree keeps the main checkout's.
    commit_list(repo, [chk("where", "pwd -P; exit 1")])
    linked = tmp_path / "linked"
    git(repo, "worktree", "add", "-q", "-b", "other", str(linked))
    r = accept(linked)
    m = re.search(r"--- where \(exit 1, last 20 lines\)\n(\S+)", r.stdout)
    assert m, r.stdout + r.stderr
    checkout = Path(m.group(1))
    assert checkout.parent == (repo / ".claude/worktrees").resolve() and checkout.name.startswith("acceptance-"), checkout


def test_the_output_tail_is_read_from_the_end_not_the_whole_file(repo):
    # Spec 02: "Output is bounded with `RLIMIT_FSIZE` and a tail read of the last ~64 KB." Without the seek, a
    # newline-free multi-GB output is read into memory as one line.
    commit_list(repo, [chk("long", "python3 -c \"import sys; sys.stdout.write('x' * 3_000_000 + 'END')\"; exit 1")])
    r = accept(repo)
    assert r.returncode == 1 and NOT_DONE.fullmatch(last(r)), r.stdout[-300:] + r.stderr
    assert "xxxEND" in r.stdout and len(r.stdout) < 200_000, len(r.stdout)


def test_an_interrupted_add_that_git_refuses_to_remove_is_kept_and_named(repo, tmp_path):
    # Spec decision A4: "If git refuses ..., the checkout is kept and stderr names the path, the refusal, and the
    # fix ... The exit code is unchanged. The runner never deletes files itself." A smudge filter blocks the add
    # with the worktree registered and locked ("initializing"), so plain `git worktree remove` refuses.
    pidfile = tmp_path / "filter.pid"
    commit_list(repo, [chk("a", "true")], files={".gitattributes": "a.txt filter=slow\n", "a.txt": "content\n"})
    git(repo, "config", "filter.slow.clean", "cat")
    git(repo, "config", "filter.slow.smudge", f"echo $$ > {pidfile}; exec sleep 8")
    proc = subprocess.Popen([str(SCRIPT), "HEAD"], cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    pid = None
    try:
        deadline = time.monotonic() + 10
        while not (pidfile.exists() and pidfile.read_text().strip()) and time.monotonic() < deadline:
            time.sleep(0.05)
        pid = int(pidfile.read_text())
        proc.send_signal(signal.SIGTERM)
        out, err = proc.communicate(timeout=15)
        left = list((repo / ".claude/worktrees").glob("acceptance-*"))
        assert proc.returncode == 2 and out.rstrip("\n").splitlines()[-1] == "verdict: ERROR interrupted", out + err
        assert len(left) == 1, f"the refused checkout must be kept, found {left}"
        assert "Kept " in err and left[0].name in err and "locked" in err, err
        assert "nothing kept" not in out + err, out + err
    finally:
        if pid is not None and not gone(pid, 0):
            os.kill(pid, 9)
        if proc.poll() is None:
            proc.kill()
            proc.communicate()
