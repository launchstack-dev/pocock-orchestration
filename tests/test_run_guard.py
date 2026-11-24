"""run-guard.sh blocks hard stops only inside AUTOPILOT_RUN sessions."""

import json
import os
import subprocess
from pathlib import Path

import pytest

GUARD = Path(__file__).resolve().parents[1] / "skills/autopilot/bin/run-guard.sh"


def run(cmd, on=True):
    env = {**os.environ, "AUTOPILOT_RUN": "1" if on else ""}
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}})
    return subprocess.run([str(GUARD)], input=payload, text=True, env=env, capture_output=True).returncode


@pytest.mark.parametrize("cmd", [
    "void deploy", "cd app && wrangler deploy --env production", "bash -c 'bun run deploy'",
    "./scripts/deploy.sh", "wrangler d1 migrations apply DB --remote", "void secret put KEY",
    "infisical secrets set X=1", "stripe-live get /v1/balance", "stripe prices create --live",
    "git push --force origin feat", "git push -f", "git push origin main", "git push origin HEAD:main",
    "gh pr merge 3 --squash --admin",
])
def test_blocks_hard_stops(cmd):
    assert run(cmd) == 2, cmd


@pytest.mark.parametrize("cmd", [
    "git push -u origin autopilot/fable-run", "gh pr merge 3 --squash --match-head-commit abc",
    "bun run test", "wrangler d1 migrations apply DB --local", "stripe get /v1/account",
    "git log main..HEAD", "grep -r deploy docs/",
])
def test_allows_routine_work(cmd):
    assert run(cmd) == 0, cmd


def test_off_outside_unattended_runs():
    assert run("void deploy", on=False) == 0
