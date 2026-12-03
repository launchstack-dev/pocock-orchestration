"""run-guard.sh blocks hard stops only in a repo with an active autopilot run."""

import json
import subprocess
from pathlib import Path

import pytest

GUARD = Path(__file__).resolve().parents[1] / "skills/autopilot/bin/run-guard.sh"


@pytest.fixture(scope="module")
def repo(tmp_path_factory):
    d = tmp_path_factory.mktemp("repo")
    subprocess.run(["git", "init", "-q", str(d)], check=True)
    return d


def run(cmd, repo, on=True):
    marker = Path(subprocess.run(["git", "-C", str(repo), "rev-parse", "--path-format=absolute",
                                  "--git-common-dir"], capture_output=True, text=True).stdout.strip()) / "autopilot-run"
    marker.touch() if on else marker.unlink(missing_ok=True)
    payload = json.dumps({"tool_name": "Bash", "cwd": str(repo), "tool_input": {"command": cmd}})
    return subprocess.run([str(GUARD)], input=payload, text=True, capture_output=True).returncode


def stderr_of(cmd, repo):
    payload = json.dumps({"tool_name": "Bash", "cwd": str(repo), "tool_input": {"command": cmd}})
    return subprocess.run([str(GUARD)], input=payload, text=True, capture_output=True).stderr


@pytest.mark.parametrize("cmd", [
    "void deploy", "cd app && wrangler deploy --env production", "bash -c 'bun run deploy'",
    "./scripts/deploy.sh", "wrangler d1 migrations apply DB --remote", "void secret put KEY",
    "infisical secrets set X=1", "stripe-live get /v1/balance", "stripe prices create --live",
    "git push --force origin feat", "git push -f", "git push origin main", "git push origin HEAD:main",
    "gh pr merge 3 --squash --admin",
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
])
def test_allows_routine_work(cmd, repo):
    assert run(cmd, repo) == 0, cmd


def test_off_when_no_run_is_active(repo):
    assert run("void deploy", repo, on=False) == 0


def test_off_outside_a_git_repo(tmp_path):
    payload = json.dumps({"tool_name": "Bash", "cwd": str(tmp_path), "tool_input": {"command": "void deploy"}})
    assert subprocess.run([str(GUARD)], input=payload, text=True, capture_output=True).returncode == 0
