#!/usr/bin/env python3
"""Generate a shell heredoc command that writes a file in one shot.

Usage:
    python scripts/make_heredoc.py SOURCE.md prompts/output.md > create_prompt.sh
    python scripts/make_heredoc.py SOURCE.md prompts/output.md --launcher --done-state "the required artifacts exist" > setup_goal_prompt.sh
"""
from __future__ import annotations

import argparse
import os
import shlex
import sys
from pathlib import Path


def choose_delimiter(content: str, base: str = "FABLE_PROMPT_EOF") -> str:
    if base not in content:
        return base
    for idx in range(2, 1000):
        candidate = f"{base}_{idx}"
        if candidate not in content:
            return candidate
    raise RuntimeError("could not find a safe heredoc delimiter")


def repo_relative(path: str) -> str:
    p = path.replace("\\", "/")
    if p.startswith("./"):
        return p
    if p.startswith("/"):
        return p
    return "./" + p


def build_launcher(dest: str, done_state: str, safety_stop: str, max_turns: int) -> str:
    return (
        f"/goal Read {repo_relative(dest)} and execute everything below the divider line as the goal. "
        f"Completion means EITHER (a) {done_state.rstrip('.')}. The prompt file's checklist is updated. "
        "The last message shows a status table for the named items, states whether any merge, tag or hard-stop action was taken, "
        "lists each one with the command and its effect, and reports any other actions taken against a constraint. "
        "OR (b) the run has stopped early for its turn bound, a hard stop it would have had to take, "
        "or a constraint it broke, and the last message shows the same table with each unfinished named item's current state, "
        "the reason for stopping, and anything that was done against a constraint. "
        f"If a safety-stop action is required, stop under (b) and {safety_stop}. "
        f"If not done by about {max_turns} turns, stop under (b). Start now."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="emit a bash command that writes SOURCE to DEST via heredoc")
    parser.add_argument("source", help="source file containing the content to embed")
    parser.add_argument("dest", help="destination path the generated shell command should write")
    parser.add_argument("--launcher", action="store_true", help="also print a matching /goal launcher after the save command")
    parser.add_argument(
        "--done-state",
        default="the conversation shows verification evidence for every deliverable named in the prompt file",
        help="observable completion statement for the named scope of the /goal launcher",
    )
    parser.add_argument(
        "--safety-stop",
        default="report the exact plan/diff/command, expected effect, rollback, and remaining safe work",
        help="safety-stop behavior for the /goal launcher",
    )
    parser.add_argument("--max-turns", type=int, default=40, help="turn bound written into the /goal condition")
    args = parser.parse_args()

    source_path = Path(args.source)
    if not source_path.is_file():
        print(f"error: source file not found: {source_path}", file=sys.stderr)
        return 2

    content = source_path.read_text(encoding="utf-8")
    delimiter = choose_delimiter(content)
    dest = args.dest
    parent = os.path.dirname(dest)

    if parent:
        print(f"mkdir -p {shlex.quote(parent)} && cat > {shlex.quote(dest)} <<'{delimiter}'")
    else:
        print(f"cat > {shlex.quote(dest)} <<'{delimiter}'")
    print(content, end="" if content.endswith("\n") else "\n")
    print(delimiter)

    if args.launcher:
        launcher = build_launcher(dest, args.done_state, args.safety_stop, args.max_turns)
        launcher_delim = choose_delimiter(launcher, base="FABLE_GOAL_LAUNCHER_EOF")
        print()
        print(f"cat <<'{launcher_delim}'")
        print("\nThen run this /goal from the repo root:\n")
        print(launcher)
        print(launcher_delim)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
