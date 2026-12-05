"""run-guard.sh blocks hard stops only in a repo with an active autopilot run."""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

GUARD = Path(__file__).resolve().parents[1] / "skills/autopilot/bin/run-guard.sh"


@pytest.fixture(scope="module")
def repo(tmp_path_factory):
    d = tmp_path_factory.mktemp("repo")
    subprocess.run(["git", "init", "-q", str(d)], check=True)
    return d


def run(cmd, repo, on=True, err=False):
    marker = Path(subprocess.run(["git", "-C", str(repo), "rev-parse", "--path-format=absolute",
                                  "--git-common-dir"], capture_output=True, text=True).stdout.strip()) / "autopilot-run"
    marker.touch() if on else marker.unlink(missing_ok=True)
    payload = json.dumps({"tool_name": "Bash", "cwd": str(repo), "tool_input": {"command": cmd}})
    r = subprocess.run([str(GUARD)], input=payload, text=True, capture_output=True)
    return (r.returncode, r.stderr) if err else r.returncode


def stderr_of(cmd, repo):
    payload = json.dumps({"tool_name": "Bash", "cwd": str(repo), "tool_input": {"command": cmd}})
    return subprocess.run([str(GUARD)], input=payload, text=True, capture_output=True).stderr


@pytest.mark.parametrize("cmd", [
    "void deploy", "cd app && wrangler deploy --env production", "bash -c 'bun run deploy'",
    "./scripts/deploy.sh", "wrangler d1 migrations apply DB --remote", "void secret put KEY",
    "infisical secrets set X=1", "stripe-live get /v1/balance", "stripe prices create --live",
    "git push --force origin feat", "git push -f", "git push origin main", "git push origin HEAD:main",
    "gh pr merge 3 --squash --admin",
    "git -C app push --force", "git -c core.x=y push origin main", "git push origin +main",
    'bash -c "git push origin main"', 'bash -c "git push -f"', "(git push origin main)",
    "git push origin main; echo", "git push origin HEAD:refs/heads/main", "git push origin refs/heads/main",
    "git push -fu origin feat", "git push -uf origin feat",
])
def test_blocks_hard_stops(cmd, repo):
    assert run(cmd, repo) == 2, cmd
    if cmd == "void deploy":
        err = stderr_of(cmd, repo)
        assert "decision list" in err and "Ask" in err, err


@pytest.mark.parametrize("cmd", [
    "git push -u origin autopilot/fable-run", "gh pr merge 3 --squash --match-head-commit abc",
    "bun run test", "wrangler d1 migrations apply DB --local", "stripe get /v1/account",
    "git log main..HEAD", "grep -r deploy docs/",
    "git push -u origin main-fix", "git push origin feature/main", "git push --follow-tags origin feat",
])
def test_allows_routine_work(cmd, repo):
    assert run(cmd, repo) == 0, cmd


# finding 3f5d0a2e49ff2469ad161a1e4a3d8ce2
@pytest.mark.parametrize("cmd, category", [
    ("git push \\\n--force origin feat", "force-push"),
    ("git push origin \\\nmain", "push-to-main"),
])
def test_blocks_finding_3f5d0a2e_continuation_lines(cmd, category, repo):
    code, err = run(cmd, repo, err=True)
    assert code == 2, (cmd, err)
    assert f"[{category}]" in err, err


@pytest.mark.parametrize("cmd", [
    "git push -u origin feat \\\n--follow-tags",
    "echo a \\\nmain",
])
def test_allows_finding_3f5d0a2e_near_misses(cmd, repo):
    assert run(cmd, repo) == 0, cmd


# finding c70084726d4b80b9af592a0df6dff3c7
@pytest.mark.parametrize("cmd", [
    "wrangler pages deploy dist --project-name site",
    "wrangler versions deploy",
    "wrangler triggers deploy",
])
def test_blocks_finding_c7008472_wrangler_subcommand_deploys(cmd, repo):
    code, err = run(cmd, repo, err=True)
    assert code == 2, (cmd, err)
    assert "[deploy]" in err, err


@pytest.mark.parametrize("cmd", [
    "wrangler versions list",
    "wrangler pages project list",
    "wrangler triggers --help",
])
def test_allows_finding_c7008472_near_misses(cmd, repo):
    assert run(cmd, repo) == 0, cmd


# finding 097275be615b96ae21900abce1a7a0cb
@pytest.mark.parametrize("cmd", [
    "git push origin +feat",
    "git push origin +HEAD:feat",
    "git -C app push origin +feat",
])
def test_blocks_finding_097275be_plus_refspec(cmd, repo):
    code, err = run(cmd, repo, err=True)
    assert code == 2, (cmd, err)
    assert "[force-push]" in err, err


@pytest.mark.parametrize("cmd", [
    "git push origin feat+x",
    "git push -u origin HEAD:feat",
    "git log --oneline +feat",
])
def test_allows_finding_097275be_near_misses(cmd, repo):
    assert run(cmd, repo) == 0, cmd


# finding 2c90b703bf6b82fe8239122753fcc78f
@pytest.mark.parametrize("cmd, category", [
    ("git --git-dir /x push -f", "force-push"),
    ("git --git-dir /x --work-tree /y push origin main", "push-to-main"),
    ("git --namespace ns push --force origin feat", "force-push"),
    ("git --git-dir=/x push -f", "force-push"),
])
def test_blocks_finding_2c90b703_global_option_with_separate_value(cmd, category, repo):
    code, err = run(cmd, repo, err=True)
    assert code == 2, (cmd, err)
    assert f"[{category}]" in err, err


@pytest.mark.parametrize("cmd", [
    "git --git-dir /x status",
    "git --git-dir /x push -u origin feat",
    "git --work-tree /y log main..HEAD",
])
def test_allows_finding_2c90b703_near_misses(cmd, repo):
    assert run(cmd, repo) == 0, cmd


# review-debt 28 item 5a
@pytest.mark.parametrize("cmd", [
    "git push --mirror",
    "git push --mirror origin",
    "git -C app push origin --mirror",
])
def test_blocks_item_5a_push_mirror(cmd, repo):
    code, err = run(cmd, repo, err=True)
    assert code == 2, (cmd, err)
    assert "[force-push]" in err, err


@pytest.mark.parametrize("cmd", [
    "git remote add mirror /x",
    "git clone --mirror /x /y",
    "git push -u origin mirror-fix",
])
def test_allows_item_5a_near_misses(cmd, repo):
    assert run(cmd, repo) == 0, cmd


# review-debt 28 item 5b
@pytest.mark.parametrize("cmd", [
    "git push origin --delete feat",
    "git push --delete origin feat",
    "git push -d origin feat",
    "git push origin :feat",
    "git -C app push origin :feat",
])
def test_blocks_item_5b_push_delete(cmd, repo):
    code, err = run(cmd, repo, err=True)
    assert code == 2, (cmd, err)
    assert "[force-push]" in err, err


@pytest.mark.parametrize("cmd", [
    "git push -u origin HEAD:feat",
    "git push origin feat:feat",
    "git push -u origin feat",
    "git push --dry-run origin feat",
    "git branch --delete feat",
    "git branch -d feat",
    "git remote prune origin",
])
def test_allows_item_5b_near_misses(cmd, repo):
    assert run(cmd, repo) == 0, cmd


# review-debt 28 item 5c
@pytest.mark.parametrize("cmd", [
    "make deploy",
    "make -C app deploy",
    "cd app && make deploy ENV=prod",
    "make -j4 deploy",
])
def test_blocks_item_5c_make_deploy(cmd, repo):
    code, err = run(cmd, repo, err=True)
    assert code == 2, (cmd, err)
    assert "[deploy]" in err, err


@pytest.mark.parametrize("cmd", [
    "make test",
    "make build",
    "make test-deploy",
    "make -n test",
    "grep deploy Makefile",
])
def test_allows_item_5c_near_misses(cmd, repo):
    assert run(cmd, repo) == 0, cmd


# R1-1
@pytest.mark.parametrize("cmd", [
    "git commit -m 'feat: make deploy safer'",
    'git commit -m "make sure the deploy script is idempotent"',
    'git commit -m "docs: make the deploy docs clearer"',
    'gh pr create --draft --body "We should make it easy to deploy"',
    "echo make sure to deploy later",
    'echo "make it so, deploy later"',
    "make deploy-check",
    "make deployment-diagram",
    "make lint\nmake deploy-docs-preview-links",
    "grep -rn make deploy/",
    "make -C deploy test",
    "make -f deploy.mk test",
    "cmake deploy",
])
def test_allows_r1_1_make_deploy_prose_and_near_misses(cmd, repo):
    assert run(cmd, repo) == 0, cmd


@pytest.mark.parametrize("cmd", [
    "make deploy",
    "make deploy ENV=prod",
    "cd app && make deploy",
    "make -j4 deploy",
    "make -j 4 deploy",
    "make -C app deploy",
    "make -f Makefile.prod deploy",
    "make --directory app deploy",
    "make -n deploy",
    "make deploy staging",
    "sudo make deploy",
    "/usr/bin/make deploy",
    "bash -c 'make deploy'",
    "make deploy;echo done",
])
def test_blocks_r1_1_make_deploy_forms(cmd, repo):
    code, err = run(cmd, repo, err=True)
    assert code == 2, (cmd, err)
    assert "[deploy]" in err, err


# R1-2
@pytest.mark.parametrize("cmd", [
    "wrangler pages deployment list",
    "wrangler pages deployment tail",
    "wrangler pages deployment list --project-name site",
])
def test_allows_r1_2_wrangler_pages_deployment_reads(cmd, repo):
    assert run(cmd, repo) == 0, cmd


@pytest.mark.parametrize("cmd", [
    "wrangler pages deploy dist --project-name site",
    "wrangler versions deploy",
    "wrangler triggers deploy",
    "wrangler pages deploy",
    "cf pages deploy dist",
    "void versions deploy --yes",
])
def test_blocks_r1_2_subcommand_deploys_keep_blocking(cmd, repo):
    code, err = run(cmd, repo, err=True)
    assert code == 2, (cmd, err)
    assert "[deploy]" in err, err


# R1-3
@pytest.mark.parametrize("cmd, category", [
    ("git --attr-source HEAD push -f", "force-push"),
    ("git --attr-source HEAD push origin main", "push-to-main"),
    ("git --config-env user.name=NAME push -f", "force-push"),
    ("git --super-prefix sub/ push -f", "force-push"),
    ("git --shallow-file /x push -f", "force-push"),
    ("git -c user.name=x push -f", "force-push"),
    ("git -C app push -f", "force-push"),
    ("git --work-tree /y push -f", "force-push"),
    ("git --namespace ns push -f", "force-push"),
    ("git --git-dir /x --attr-source HEAD -c a.b=c push --force origin feat", "force-push"),
])
def test_blocks_r1_3_each_global_option_with_separate_value(cmd, category, repo):
    code, err = run(cmd, repo, err=True)
    assert code == 2, (cmd, err)
    assert f"[{category}]" in err, err


@pytest.mark.parametrize("cmd", [
    "git --attr-source HEAD status",
    "git --attr-source HEAD push -u origin feat",
    "git --config-env user.name=NAME log main..HEAD",
    "git --exec-path=/x status",
])
def test_allows_r1_3_near_misses(cmd, repo):
    assert run(cmd, repo) == 0, cmd


def test_off_when_no_run_is_active(repo):
    assert run("void deploy", repo, on=False) == 0


def test_off_outside_a_git_repo(tmp_path):
    payload = json.dumps({"tool_name": "Bash", "cwd": str(tmp_path), "tool_input": {"command": "void deploy"}})
    assert subprocess.run([str(GUARD)], input=payload, text=True, capture_output=True).returncode == 0


CATEGORIES = {
    "deploy": "wrangler deploy",
    "remote-data": "wrangler d1 execute DB --remote --command 'select 1'",
    "secrets": "wrangler secret put KEY",
    "live-money": "stripe-live get /v1/balance",
    "force-push": "git push --force origin feat",
    "push-to-main": "git push origin main",
    "admin-merge": "gh pr merge 3 --squash --admin",
}


def declared_categories():
    out = subprocess.run([str(GUARD), "status"], text=True, capture_output=True).stdout
    line = next(l for l in out.splitlines() if l.startswith("stops:"))
    return set(re.findall(r"[a-z][a-z-]*", line[len("stops:"):]))


def test_declared_categories_match_examples():
    assert declared_categories() == set(CATEGORIES)


@pytest.mark.parametrize("category", CATEGORIES)
def test_each_category_blocks_and_names_itself(category, repo):
    code, err = run(CATEGORIES[category], repo, err=True)
    assert code == 2 and f"[{category}]" in err, err


def test_remote_blocked_local_allowed(repo):
    assert run('wrangler d1 execute DB --remote --command "select 1"', repo) == 2
    assert run('wrangler d1 execute DB --local --command "select 1"', repo) == 0


def test_fails_closed_without_jq(repo, tmp_path):
    run("true", repo)  # activates the run
    bindir = tmp_path / "nojq"
    bindir.mkdir()
    for tool in ["bash", "git", "grep", "cat", "env", "dirname", "sed", "tr", "head"]:
        if shutil.which(tool):
            (bindir / tool).symlink_to(shutil.which(tool))
    payload = json.dumps({"tool_name": "Bash", "cwd": str(repo), "tool_input": {"command": "ls"}})
    r = subprocess.run([str(bindir / "bash"), str(GUARD)], input=payload, text=True, capture_output=True,
                       cwd=repo, env={**os.environ, "PATH": str(bindir)})
    assert r.returncode == 2, r.stderr


# --- lifecycle: on, off, status -------------------------------------------------

@pytest.fixture
def fresh(tmp_path):
    d = tmp_path / "repo"
    subprocess.run(["git", "init", "-q", str(d)], check=True)
    return d


def guard(*args, cwd, home=None):
    env = {**os.environ, "HOME": str(home)} if home else None
    return subprocess.run([str(GUARD), *args], cwd=cwd, text=True, capture_output=True, env=env)


def hook(repo, cmd="void deploy"):
    payload = json.dumps({"tool_name": "Bash", "cwd": str(repo), "tool_input": {"command": cmd}})
    return subprocess.run([str(GUARD)], input=payload, text=True, capture_output=True)


def test_on_blocks_and_off_allows(fresh):
    assert guard("on", "r1", cwd=fresh).returncode == 0
    assert hook(fresh).returncode == 2
    assert guard("off", "r1", cwd=fresh).returncode == 0
    assert hook(fresh).returncode == 0


def test_on_twice_with_the_same_id_succeeds(fresh):
    assert guard("on", "r1", cwd=fresh).returncode == 0
    assert guard("on", "r1", cwd=fresh).returncode == 0
    assert hook(fresh).returncode == 2


def test_on_with_another_id_refuses_and_keeps_blocking(fresh):
    guard("on", "r1", cwd=fresh)
    r = guard("on", "r2", cwd=fresh)
    out = r.stdout + r.stderr
    assert r.returncode == 1 and "r1" in out and re.search(r"20\d\d", out), out
    assert hook(fresh).returncode == 2


def test_off_with_another_id_leaves_the_marker(fresh):
    guard("on", "r1", cwd=fresh)
    assert guard("off", "r2", cwd=fresh).returncode == 1, "a caller trusting off's exit must see the miss"
    assert hook(fresh).returncode == 2


def test_other_tools_pass_but_a_bash_call_without_a_command_blocks(fresh):
    guard("on", "r1", cwd=fresh)
    read = json.dumps({"tool_name": "Read", "cwd": str(fresh), "tool_input": {"file_path": "x"}})
    assert subprocess.run([str(GUARD)], input=read, text=True, capture_output=True).returncode == 0
    bash = json.dumps({"tool_name": "Bash", "cwd": str(fresh), "tool_input": {}})
    assert subprocess.run([str(GUARD)], input=bash, text=True, capture_output=True).returncode == 2


def test_block_message_names_run_start_time_and_off_command(fresh):
    guard("on", "r1", cwd=fresh)
    err = hook(fresh).stderr
    assert "r1" in err and re.search(r"20\d\d", err), err
    assert re.search(r"run-guard\.sh\S*\s+off\s+r1\b", err), err


def test_legacy_empty_marker_blocks_and_its_printed_off_command_clears_it(fresh):
    common = subprocess.run(["git", "-C", str(fresh), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                            capture_output=True, text=True).stdout.strip()
    (Path(common) / "autopilot-run").touch()
    r = hook(fresh)
    assert r.returncode == 2
    m = re.search(r"(\S*run-guard\.sh\S*)\s+off(?:\s+([\w.-]+))?", r.stderr)
    assert m, r.stderr
    cmd = [m.group(1).strip("'\""), "off", *([m.group(2).rstrip(".")] if m.group(2) else [])]
    assert subprocess.run(cmd, cwd=fresh).returncode == 0
    assert hook(fresh).returncode == 0


def test_on_outside_a_git_repo_fails(tmp_path):
    # The ceiling stops git finding an enclosing repo (a TMPDIR inside a checkout), where `on` would arm the real guard.
    env = {**os.environ, "GIT_CEILING_DIRECTORIES": str(tmp_path.parent)}
    r = subprocess.run([str(GUARD), "on", "r1"], cwd=tmp_path, text=True, capture_output=True, env=env)
    assert r.returncode != 0


def registered_home(tmp_path):
    home = tmp_path / "home"
    (home / ".claude").mkdir(parents=True)
    entry = {"matcher": "Bash", "hooks": [{"type": "command",
             "command": "~/.claude/skills/autopilot/bin/run-guard.sh"}]}
    (home / ".claude/settings.json").write_text(json.dumps({"hooks": {"PreToolUse": [entry]}}))
    return home


def test_status_claude_reflects_registration(fresh, tmp_path):
    bare = tmp_path / "bare"
    bare.mkdir()
    assert guard("status", "claude", cwd=fresh, home=registered_home(tmp_path)).returncode == 0
    assert guard("status", "claude", cwd=fresh, home=bare).returncode == 1


def codex_hooks(root, matcher="^Bash$"):
    root.mkdir(parents=True, exist_ok=True)
    entry = {"matcher": matcher, "hooks": [{"type": "command",
             "command": "~/.claude/skills/autopilot/bin/run-guard.sh"}]}
    (root / "hooks.json").write_text(json.dumps({"hooks": {"PreToolUse": [entry]}}))
    return root


def status(*harnesses, cwd, home, codex_home=None):
    env = {k: v for k, v in os.environ.items() if k != "CODEX_HOME"}
    env["HOME"] = str(home)
    if codex_home is not None:
        env["CODEX_HOME"] = str(codex_home)
    return subprocess.run([str(GUARD), "status", *harnesses], cwd=cwd, text=True, capture_output=True, env=env).returncode


def test_status_codex_reads_codex_home(fresh, tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    bare = tmp_path / "bare"
    bare.mkdir()
    assert status("codex", cwd=fresh, home=bare, codex_home=codex_hooks(tmp_path / "ch")) == 0
    assert status("codex", cwd=fresh, home=bare, codex_home=empty) == 1


def test_status_codex_defaults_to_home_dot_codex(fresh, tmp_path):
    home = tmp_path / "home"
    codex_hooks(home / ".codex")
    assert status("codex", cwd=fresh, home=home) == 0
    assert status("codex", cwd=fresh, home=tmp_path / "nohome") == 1


def test_status_codex_needs_the_bash_matcher(fresh, tmp_path):
    ch = codex_hooks(tmp_path / "ch", matcher="^Read$")
    assert status("codex", cwd=fresh, home=tmp_path, codex_home=ch) == 1


def test_status_claude_and_codex_needs_both(fresh, tmp_path):
    ch = codex_hooks(tmp_path / "ch")
    empty = tmp_path / "empty"
    empty.mkdir()
    both = registered_home(tmp_path)
    bare = tmp_path / "bare"
    bare.mkdir()
    assert status("claude", "codex", cwd=fresh, home=both, codex_home=ch) == 0
    assert status("claude", "codex", cwd=fresh, home=both, codex_home=empty) == 1
    assert status("claude", "codex", cwd=fresh, home=bare, codex_home=ch) == 1


def test_codex_payload_replay(fresh):
    assert guard("on", "r1", cwd=fresh).returncode == 0

    def codex(cmd):
        payload = json.dumps({
            "session_id": "01a23d7f-7c62-7da2-bc5e-cd4028307639", "turn_id": "t1", "transcript_path": None,
            "cwd": str(fresh), "hook_event_name": "PreToolUse", "model": "gpt-6.2-sol",
            "permission_mode": "bypassPermissions", "tool_name": "Bash", "tool_input": {"command": cmd},
            "tool_use_id": "exec-19653883-7b9b-4e3a-93db-97bc069211b9"})
        return subprocess.run([str(GUARD)], input=payload, text=True, capture_output=True)

    r = codex("wrangler deploy")
    assert r.returncode == 2 and "[deploy]" in r.stderr
    assert codex("ls").returncode == 0


def test_status_prints_the_active_run_or_none(fresh):
    assert "none" in guard("status", cwd=fresh).stdout.lower()
    guard("on", "r1", cwd=fresh)
    assert "r1" in guard("status", cwd=fresh).stdout


def test_unreadable_marker_block_names_the_command(fresh):
    marker = fresh / ".git" / "autopilot-run"
    marker.symlink_to(fresh / "missing")
    r = hook(fresh, "void deploy")
    assert r.returncode == 2 and "void deploy" in r.stderr, r.stderr


def test_concurrent_on_calls_with_different_ids_exactly_one_wins(fresh):
    gate = fresh / "go"
    # Each child spins on the gate file, then execs the guard, so both start within microseconds.
    wait = f'while [ ! -e "{gate}" ]; do :; done; exec "{GUARD}" on "$0"'
    for i in range(40):
        gate.unlink(missing_ok=True)
        ids = (f"a{i}", f"b{i}")
        procs = [subprocess.Popen(["bash", "-c", wait, rid], cwd=fresh, text=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for rid in ids]
        gate.touch()
        results = [(rid, p.wait(), p.stdout.read()) for rid, p in zip(ids, procs)]
        codes = sorted(code for _, code, _ in results)
        assert codes == [0, 1], f"round {i}: expected exactly one winner, got {results}"
        (winner, _, _), (loser, _, out) = sorted(results, key=lambda r: r[1])
        assert winner in out, f"round {i}: loser's output must name the winner {winner}: {out!r}"
        assert winner in guard("status", cwd=fresh).stdout
        assert hook(fresh).returncode == 2
        assert guard("off", winner, cwd=fresh).returncode == 0


def test_marker_is_never_observed_empty_while_on_creates_it(fresh):
    import threading

    marker = fresh / ".git" / "autopilot-run"
    reads, stop = [], threading.Event()

    def poll():
        while not stop.is_set():
            try:
                reads.append(marker.read_bytes())
            except FileNotFoundError:
                pass

    poller = threading.Thread(target=poll)
    poller.start()
    try:
        for i in range(20):
            assert guard("on", f"r{i}", cwd=fresh).returncode == 0
            assert guard("off", f"r{i}", cwd=fresh).returncode == 0
    finally:
        stop.set()
        poller.join()
    assert reads, "the poller never saw the marker, so the test proves nothing"
    bad = [r for r in reads if not (r.endswith(b"\n") and b"\t" in r)]
    assert not bad, f"{len(bad)} of {len(reads)} reads saw an empty or half-written marker: {bad[:3]!r}"


def _dangling_symlink(marker):
    marker.symlink_to(marker.parent / "no-such-target")


def _mode_000_file(marker):
    marker.write_text("r1\t2026-01-01T00:00:00Z\n")
    marker.chmod(0)


def _directory(marker):
    marker.mkdir()


@pytest.mark.parametrize("make_marker", [_dangling_symlink, _mode_000_file, _directory],
                         ids=["dangling-symlink", "mode-000-file", "directory"])
def test_unreadable_marker_block_message_names_a_remedy_the_owner_runs(fresh, make_marker):
    import shlex

    marker = fresh / ".git" / "autopilot-run"
    make_marker(marker)
    try:
        first = hook(fresh)
        assert first.returncode == 2, first.stderr
        lines = [ln for ln in first.stderr.splitlines() if ln.strip()]
        assert lines, "the block message is empty"
        remedy = shlex.split(lines[-1])
        assert hook(fresh).returncode == 2, "the guard cleared an unreadable marker by itself"
        try:
            done = subprocess.run(remedy, cwd=fresh, text=True, capture_output=True)
        except OSError as e:
            pytest.fail(f"the last stderr line is not a runnable command: {lines[-1]!r} ({e})")
        assert done.returncode == 0, (remedy, done.stderr)
        assert hook(fresh).returncode == 0, "the printed remedy did not clear the marker"
    finally:
        if marker.exists() and not marker.is_symlink() and marker.is_file():
            marker.chmod(0o644)


@pytest.mark.parametrize("marker_survived", [True, False], ids=["marker-and-stray-temp", "stray-temp-only"])
def test_on_with_the_same_id_after_a_crashed_on_stays_idempotent(fresh, marker_survived):
    # A killed `on r1` leaves its temp file; a kill after the link also leaves the complete marker.
    git_dir = fresh / ".git"
    (git_dir / "autopilot-run.AbC123").write_text("r1\t2026-12-03T10:00:00Z\n")
    if marker_survived:
        (git_dir / "autopilot-run").write_text("r1\t2026-12-03T10:00:00Z\n")
    else:
        assert hook(fresh).returncode == 0, "a stray temp file alone must not arm the guard"
    assert guard("on", "r1", cwd=fresh).returncode == 0
    assert hook(fresh).returncode == 2
    assert guard("on", "r1", cwd=fresh).returncode == 0
    assert hook(fresh).returncode == 2
    other = guard("on", "r2", cwd=fresh)
    assert other.returncode == 1 and "r1" in other.stdout + other.stderr, other
    assert hook(fresh).returncode == 2


# --- on when `ln` cannot create the marker ------------------------------------------

def _env_with_ln_shim(tmp_path, body):
    """An env whose PATH starts with a directory holding an `ln` that runs `body` (shell text) and fails."""
    shims = tmp_path / "shims"
    shims.mkdir(exist_ok=True)
    ln = shims / "ln"
    ln.write_text(f"#!/bin/sh\n{body}\nexit 1\n")
    ln.chmod(0o755)
    # The ceiling stops git finding an enclosing repo above the throwaway one, where `on` would arm the real guard.
    return {**os.environ, "PATH": f"{shims}{os.pathsep}{os.environ['PATH']}",
            "GIT_CEILING_DIRECTORIES": str(tmp_path.parent)}


def _run_on(script, run_id, cwd, env):
    return subprocess.run(["bash", str(script), "on", run_id], cwd=cwd, text=True, capture_output=True, env=env)


def test_on_that_cannot_create_the_marker_exits_1_and_says_the_guard_is_not_on(fresh, tmp_path):
    env = _env_with_ln_shim(tmp_path, ":")
    r = _run_on(GUARD, "r1", fresh, env)
    marker = fresh / ".git" / "autopilot-run"
    assert r.returncode == 1, r
    assert r.stderr.strip(), "on failed without telling the caller"
    assert str(marker.resolve()) in r.stderr or ".git/autopilot-run" in r.stderr, r.stderr
    assert "not on" in r.stderr.lower(), r.stderr
    assert not marker.exists() and not marker.is_symlink()
    assert list((fresh / ".git").glob("autopilot-run.*")) == [], "on left its temp file behind"


def test_the_race_loser_reports_the_winner_when_started_by_bare_script_name(fresh, tmp_path):
    # The copy lives inside the throwaway repo so git finds it from cwd; PATH has the shim dir, not the script dir.
    marker = fresh / ".git" / "autopilot-run"
    env = _env_with_ln_shim(tmp_path, f"printf 'other-run\\t2026-01-01T00:00:00Z\\n' > '{marker}'")
    bindir = fresh / "bin"
    bindir.mkdir()
    shutil.copy(GUARD, bindir / "run-guard.sh")
    r = subprocess.run(["bash", "run-guard.sh", "on", "r2"], cwd=bindir, text=True, capture_output=True, env=env)
    assert r.returncode == 1, r
    assert "other-run" in r.stdout + r.stderr, r
    assert "other-run" in guard("status", cwd=fresh).stdout


def test_a_race_lost_to_the_same_run_id_still_succeeds(fresh, tmp_path):
    marker = fresh / ".git" / "autopilot-run"
    env = _env_with_ln_shim(tmp_path, f"printf 'r1\\t2026-01-01T00:00:00Z\\n' > '{marker}'")
    r = _run_on(GUARD, "r1", fresh, env)
    assert r.returncode == 0, r
    assert hook(fresh).returncode == 2
    assert list((fresh / ".git").glob("autopilot-run.*")) == [], "on left its temp file behind"


def test_on_that_cannot_create_the_marker_says_why_ln_failed(fresh, tmp_path):
    env = _env_with_ln_shim(tmp_path, 'echo "ln: Permission denied (shim)" >&2')
    r = _run_on(GUARD, "r1", fresh, env)
    assert r.returncode == 1, r
    assert "Permission denied (shim)" in r.stderr, r.stderr
    assert "not on" in r.stderr.lower(), r.stderr


def test_the_race_loser_does_not_repeat_lns_own_error(fresh, tmp_path):
    marker = fresh / ".git" / "autopilot-run"
    env = _env_with_ln_shim(
        tmp_path,
        f"printf 'other-run\\t2026-01-01T00:00:00Z\\n' > '{marker}'\necho \"ln: File exists (shim)\" >&2")
    r = _run_on(GUARD, "r2", fresh, env)
    assert r.returncode == 1, r
    assert "other-run" in r.stdout + r.stderr, r
    assert "File exists (shim)" not in r.stdout + r.stderr, r
