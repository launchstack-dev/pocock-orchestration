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


@pytest.mark.parametrize("cmd", [
    "void deploy", "cd app && wrangler deploy --env production", "bash -c 'bun run deploy'",
    "./scripts/deploy.sh", "wrangler d1 migrations apply DB --remote", "void secret put KEY",
    "infisical secrets set X=1", "stripe-live get /v1/balance", "stripe prices create --live",
    "git push --force origin feat", "git push -f", "git push origin main", "git push origin HEAD:main",
    "gh pr merge 3 --squash --admin",
])
def test_blocks_hard_stops(cmd, repo):
    assert run(cmd, repo) == 2, cmd


@pytest.mark.parametrize("cmd", [
    "git push -u origin autopilot/fable-run", "gh pr merge 3 --squash --match-head-commit abc",
    "bun run test", "wrangler d1 migrations apply DB --local", "stripe get /v1/account",
    "git log main..HEAD", "grep -r deploy docs/",
])
def test_allows_routine_work(cmd, repo):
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
