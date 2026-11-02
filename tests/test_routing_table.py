"""Keep SKILL.md's routing table, gate routes and modes true to each other.

Neither skill pack is pinned: gstack updates itself and `npx skills`
re-installs. Each row of the routing table records the fingerprint of the
`SKILL.md` its behaviour facts were checked against, so an upgrade fails here,
naming the skill, instead of silently changing what a run does.
"""

from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parents[1] / "skills" / "autopilot"
SKILL = (SKILL_DIR / "SKILL.md").read_text()
MODES = {
    name: (SKILL_DIR / name).read_text()
    for name in ("QUEUE-MODE.md", "MAP-MODE.md", "ARCH-MODE.md")
}

# Step 0's resolution order. AUTOPILOT_SKILL_ROOTS (os.pathsep-separated)
# points the test at a fixture instead.
DEFAULT_ROOTS = ("~/.claude/skills", "~/.agents/skills")


def section(text, heading):
    """The body under `heading`, up to the next heading of the same or higher level."""
    level = len(heading) - len(heading.lstrip("#"))
    start = text.index(heading + "\n") + len(heading) + 1
    nxt = re.compile(r"^#{1,%d} " % level, re.M).search(text, start)
    return text[start : nxt.start() if nxt else len(text)]


def table_rows(body):
    """Each row of the first markdown table in `body`, as a dict by header."""
    lines = [ln for ln in body.splitlines() if ln.startswith("|")]
    cells = [[c.strip() for c in ln.strip("|").split("|")] for ln in lines]
    header, rows = cells[0], cells[2:]
    return [dict(zip(header, row, strict=True)) for row in rows]


ROUTES = table_rows(section(SKILL, "### The routing table"))
CHECKED = [r for r in ROUTES if r["Fingerprint"] != "—"]


def unticked(cell):
    return cell.strip("`")


def root_candidates():
    env = os.environ.get("AUTOPILOT_SKILL_ROOTS")
    return env.split(os.pathsep) if env else list(DEFAULT_ROOTS)


def roots():
    paths = (Path(x).expanduser() for x in root_candidates())
    return [p for p in paths if p.is_dir()]


def resolve(name, dirs):
    for d in dirs:
        if (d / name / "SKILL.md").is_file():
            return d / name / "SKILL.md"
    return None


def model_invocation_disabled(skill_md):
    """True when the YAML frontmatter sets `disable-model-invocation: true`."""
    text = skill_md.read_text()
    if not text.startswith("---\n"):
        return False
    front = text[4 : text.index("\n---", 4)]
    m = re.search(r"^disable-model-invocation:\s*(\S+)\s*$", front, re.M)
    return bool(m) and m.group(1).strip("\"'").lower() == "true"


@pytest.fixture(scope="module")
def skill_roots():
    dirs = roots()
    if not dirs:
        pytest.skip(
            f"no skills directory at {', '.join(root_candidates())}: routed "
            "skills unchecked; set AUTOPILOT_SKILL_ROOTS to point at one"
        )
    return dirs


def test_the_table_has_the_jobs_the_spec_names():
    jobs = {r["Job"] for r in ROUTES}
    for job in ("implement", "review", "prove", "security", "research",
                "prototype", "debug", "hand-over"):
        assert job in jobs, f"routing table has no row for the {job!r} job"
    owners = {unticked(r["Owner"]) for r in ROUTES}
    for owner in ("implement", "tdd", "code-review", "verify-<app>", "cso",
                  "research", "prototype", "diagnosing-bugs", "triage",
                  "improve-codebase-architecture", "wizard", "to-spec",
                  "to-tickets"):
        assert owner in owners, f"routing table has no row owned by {owner!r}"
    for r in ROUTES:
        if r["Fingerprint"] == "—":
            assert r["Pack"] == "repo", (
                f"{r['Owner']}: a fingerprint of — exempts only repo-local "
                f"owners, but its Pack is {r['Pack']!r}"
            )
    for r in CHECKED:
        assert re.fullmatch(r"`[0-9a-f]{12}`", r["Fingerprint"]), r["Owner"]
        assert r["Use"] in ("invoke", "read"), r["Owner"]


@pytest.mark.parametrize("row", CHECKED, ids=lambda r: unticked(r["Owner"]))
def test_routed_skill_matches_its_row(row, skill_roots):
    name = unticked(row["Owner"])
    path = resolve(name, skill_roots)
    assert path, (
        f"routed skill {name!r} not found in {[str(d) for d in skill_roots]}: "
        "it was removed or renamed — re-route its job in SKILL.md's routing table"
    )
    derived = "read" if model_invocation_disabled(path) else "invoke"
    assert row["Use"] == derived, (
        f"routed skill {name!r}: the table says {row['Use']!r} but its "
        f"frontmatter makes it {derived!r} ({path})"
    )
    actual = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
    assert unticked(row["Fingerprint"]) == actual, (
        f"routed skill {name!r} changed: SKILL.md fingerprint is {actual}, the "
        f"table records {unticked(row['Fingerprint'])} ({path}). Re-read the "
        "skill, re-check its behaviour facts, and update the fingerprint."
    )


def test_step_0_resolves_per_name_in_the_tests_order():
    step0 = section(SKILL, "## Step 0 — Locate the tools")
    code = re.search(r"```bash\n(.*?)```", step0, re.S).group(1)
    loop = re.search(r"for d in ([^;]+);", code).group(1).split()
    assert tuple(loop) == DEFAULT_ROOTS, (
        f"Step 0 resolves {loop}, the test {DEFAULT_ROOTS}"
    )
    assert '"$d/$1/SKILL.md"' in code, "Step 0 must resolve each skill by name"
    for doc, text in {"SKILL.md": SKILL, **MODES}.items():
        assert "$SKILLS" not in text, f"{doc} uses one $SKILLS dir; resolve per name"


def test_frontmatter_parse(tmp_path):
    for body, want in (("disable-model-invocation: true", True),
                       ("disable-model-invocation: false", False),
                       ("name: x", False)):
        p = tmp_path / "SKILL.md"
        p.write_text(f"---\n{body}\n---\n\ndisable-model-invocation: true\n")
        assert model_invocation_disabled(p) is want, body


def test_modes_name_jobs_not_routed_skills():
    owners = {unticked(r["Owner"]) for r in ROUTES}
    for mode, text in MODES.items():
        named = sorted(o for o in owners if f"`{o}`" in text)
        assert not named, f"{mode} names routed skills {named}; name the job"


OUTCOMES = {
    re.sub(r"\*", "", r["Outcome"]).lower()
    for r in table_rows(section(SKILL, "## Outcomes"))
}
ROUTE = re.compile(r"(?:→|routes? to|goes to|to the)\s+\*\*([^*]+)\*\*")
GATE_SECTIONS = {
    "SKILL.md": section(SKILL, "### The gates"),
    **{
        mode: section(MODES[mode], heading)
        for mode, heading in (
            ("QUEUE-MODE.md", "## The gate queue mode contributes"),
            ("MAP-MODE.md", "## The gate map mode contributes"),
            ("ARCH-MODE.md", "## The gate"),
        )
    },
}


# A miss clause runs from the marker to the end of its sentence.
MISS = re.compile(r"\*Miss:\*(.*?)(?:\.(?=\s)|\Z)", re.S)
BOLD = re.compile(r"\*\*([^*]+)\*\*")


# ARCH-MODE routes every gate's miss once, in the section's opening paragraph,
# and bolds emphasis inside its miss clauses; the section-level check covers it.
@pytest.mark.parametrize("doc", [d for d in GATE_SECTIONS if d != "ARCH-MODE.md"])
def test_every_miss_clause_routes_only_to_outcome_rows(doc):
    clauses = MISS.findall(GATE_SECTIONS[doc])
    assert clauses, f"{doc}: no *Miss:* clauses found — the pattern no longer matches"
    for clause in clauses:
        words = BOLD.findall(clause)
        flat = " ".join(clause.split())
        assert words, f"{doc}: a miss clause names no bold route: {flat!r}"
        for w in words:
            assert w.lower() in OUTCOMES, (
                f"{doc}: a miss clause routes to {w!r}, which is not an "
                f"Outcomes row: {flat!r}"
            )


@pytest.mark.parametrize("doc", GATE_SECTIONS)
def test_every_gate_route_names_an_outcome_row(doc):
    routes = ROUTE.findall(GATE_SECTIONS[doc])
    assert routes, f"{doc}: no gate routes found — the pattern no longer matches"
    for target in routes:
        assert target.lower() in OUTCOMES, (
            f"{doc}: a gate routes to {target!r}, which is not an Outcomes row"
        )


# One pattern per escalation trigger family, matched anywhere in a list item.
TRIGGER_WORDS = (
    r"migration|schema",
    r"delet",
    r"auth|login|secret|permission",
    r"payment|billing|money",
    r"deploy|production|release",
)


def lists(text):
    """Each run of consecutive list items (with continuation lines), joined."""
    runs, cur = [], []
    for ln in text.splitlines():
        item = re.match(r"\s*(?:[-*]|\d+\.)\s", ln)
        if item or (cur and ln.startswith(" ") and ln.strip()):
            cur.append(ln)
        elif cur:
            runs.append("\n".join(cur))
            cur = []
    return runs + (["\n".join(cur)] if cur else [])


def restates_escalation(text):
    return any(
        sum(bool(re.search(w, run, re.I)) for w in TRIGGER_WORDS) >= 3
        for run in lists(text)
    )


def test_escalation_detector_fires_on_the_list_itself():
    escalation = section(SKILL, "## Escalation triggers")
    for w in TRIGGER_WORDS:
        assert re.search(w, escalation, re.I), f"no trigger matches {w!r}"
    assert restates_escalation(escalation)


@pytest.mark.parametrize("mode", MODES)
def test_no_mode_restates_the_escalation_list(mode):
    assert not restates_escalation(MODES[mode]), (
        f"{mode} carries its own escalation list; point at SKILL.md's instead"
    )


# Each numbered gate in The gates, by its bold name.
GATES = {
    m.group(1): " ".join(m.group(2).split())
    for m in re.finditer(r"^\d+\. \*\*([^*]+?)\.\*\*(.*?)(?=^\d+\. |\Z)",
                         GATE_SECTIONS["SKILL.md"], re.M | re.S)
}


def routes_in(text, word):
    """The bold routes of each sentence in `text` that mentions `word`."""
    flat = " ".join(text.split())
    return [ROUTE.findall(s) for s in re.split(r"(?<=\.)\s+", flat)
            if word in s.lower()]


def test_gated_jobs_have_a_gate_and_a_routing_row():
    rows = {r["Job"]: r for r in ROUTES}
    for job in ("prove", "review", "security"):
        assert job in rows, f"routing table has no {job!r} row"
        assert job.capitalize() in GATES, f"The gates has no {job} gate"
    verdict = re.search(r"`skipped: [^`]+`", rows["prove"]["Driver's adaptation"])
    assert verdict and verdict.group(0) in GATES["Prove"], (
        "the Prove gate must carry the prove row's skip verdict"
    )


def test_scrap_routes_to_decide_in_the_gate_and_the_breakers():
    breakers = section(SKILL, "## Circuit breakers").split("**Run halts**")[0]
    for where, text in (("Review gate", GATES["Review"]), ("breakers", breakers)):
        hits = [r for rs in routes_in(text, "scrap") for r in rs]
        assert hits and {h.lower() for h in hits} == {"decide"}, (
            f"{where}: the scrap rule routes to {hits}, not only to decide"
        )


def test_prove_routes_an_agent_need_to_decide_and_any_other_failure_to_repair():
    (miss,) = MISS.findall(GATES["Prove"])
    flat = " ".join(miss.split())
    assert re.search(
        r"needs agents the prove brief does not allow.*?→ \*\*decide\*\*", flat
    ), flat
    assert re.search(r"[Aa]ny other failure.*?→ \*\*repair\*\*", flat), flat


def test_security_is_bound_to_after_yes_and_never_repaired():
    gate = GATES["Security"]
    assert "**go-ahead, after yes**" in gate, "Security must run only after a yes"
    assert "claim comment (local: `## Comments`) quotes a yes" in gate, (
        "Security's condition must be the quoted yes, which a resumed run can read"
    )
    resuming = " ".join(section(SKILL, "## Resuming").split())
    assert re.search(r"quoted yes.*\*\*Security\*\* runs", resuming), (
        "Resuming must check for the quoted yes and run Security on it"
    )
    (miss,) = MISS.findall(gate)
    assert [w.lower() for w in BOLD.findall(miss)] == ["decide"], (
        f"a Security miss must route to decide alone: {miss!r}"
    )


HELD_BRANCH = ("git branch autopilot/held/<n> HEAD",
               "git reset --keep <pre-ticket commit>",
               "`ready-for-human` on GitHub", "`Status: ready-for-human` locally")


def test_decide_after_the_commit_takes_the_commit_off_the_branch():
    outcomes = section(SKILL, "## Outcomes")
    (row,) = [r for r in table_rows(outcomes) if r["Outcome"] == "**decide**"]
    for col in ("GitHub write", "Local write"):
        assert "After it: the held-branch hold below" in row[col], (col, row[col])
    bullets = " ".join(outcomes.split())
    assert "**Decide writes no hold** — before the ticket's commit." in bullets
    hold = re.search(
        r"\*\*The one exception is the held-branch hold\*\*(.*?)(?= - \*\*)", bullets
    )
    assert hold, "Outcomes must name the held-branch hold as decide's one exception"
    for step in HELD_BRANCH + ("autopilot/held/<n>", "**Decide**"):
        assert step in hold.group(1), f"the held-branch hold omits {step!r}"


README = (SKILL_DIR.parents[1] / "README.md").read_text()


def flat_section(text, heading):
    return " ".join(section(text, heading).split())


def test_the_cycle_rule_is_stated_once_and_pointed_at_everywhere():
    gates = GATE_SECTIONS["SKILL.md"]
    rule = re.search(r"\*\*The cycle rule\*\*(.*?)\n\n", gates, re.S)
    assert rule, "The gates no longer opens with the cycle rule"
    flat = " ".join(rule.group(1).split())
    for clause in ("a **fresh Review**",
                   "every hard finding an earlier miss listed and no review "
                   "has yet confirmed fixed",
                   "strictly fewer", "comes back",
                   "still compared with its own last miss",
                   "fixed and fails again counts as recurring",
                   "share a failure scenario; the file is supporting detail",
                   "→ **park**, the findings history",
                   "The cap is **5 cycles** per ticket",
                   "`/autopilot --cycles N` (N ≥ 1)",
                   "a miss once the cap is spent → **park**",
                   "carries the cycle number", "continues the count"):
        assert clause in flat, f"the cycle rule omits {clause!r}"
    frontmatter = SKILL[4 : SKILL.index("\n---", 4)]
    hint = re.search(r"^argument-hint:.*$", frontmatter, re.M)
    assert hint, "the frontmatter has no argument-hint line"
    assert "--cycles N" in hint.group(0), "argument-hint must show --cycles N"
    assert "--cycles N" in README, "the README must show --cycles N"
    survey = flat_section(SKILL, "## Step 1 — Survey")
    assert re.search(r"anything other than an integer ≥ 1 after `--cycles` stops "
                     r"the run before the first claim and reports the flag",
                     survey, re.I), "Step 1 must reject a bad --cycles value"
    breakers = flat_section(SKILL, "## Circuit breakers")
    assert "reaches its cycle cap** → **park**" in breakers, breakers
    resuming = flat_section(SKILL, "## Resuming")
    assert "cycle count" in resuming and "history" in resuming, resuming
    record = " ".join(gates[gates.index("**Record each verdict"):].split())
    for clause in ("`cycle: k/N`", "append-only list of misses", "never stale",
                   "whole-body PATCH", "full history each time"):
        assert clause in record, f"the verdict record omits {clause!r}"
    others = {"SKILL.md": SKILL.replace(rule.group(0), ""), "README.md": README,
              **MODES}
    for doc, text in others.items():
        flat = " ".join(text.split())
        for old_term in ("ceiling", "Repair re-check", "repair: spent",
                         "attempt rule", "within the budget"):
            assert old_term not in flat, (
                f"{doc} still carries the old budget: {old_term!r}"
            )
        # "the budget line" is the brief line's name and stays.
        assert not re.search(r"\bbudget\b(?! line)", flat, re.I), (
            f"{doc} still names the deleted budget"
        )
        assert not re.search(r"base of \d", flat), (
            f"{doc} still names the old budget's base"
        )
        assert not re.search(r"\d+ cycles|strictly fewer", flat), (
            f"{doc} restates the cycle rule; point at The gates instead"
        )


def test_the_delegation_section_is_renamed_and_every_pointer_follows():
    assert "\n## Delegation\n" in SKILL, "SKILL.md has no ## Delegation section"
    for doc, text in {"SKILL.md": SKILL, "README.md": README, **MODES}.items():
        assert not re.search(r"delegation[ -]budget", text, re.I), (
            f"{doc} still points at the old delegation budget heading"
        )


def test_every_brief_keeps_the_brief_line():
    assert "Perform this work directly. Do not spawn additional agents" in SKILL


def test_the_reviewer_brief_rechecks_findings_and_forbids_moving_head():
    brief = " ".join(SKILL[SKILL.index("**The reviewer brief** adds:"):
                          SKILL.index("**The security brief** adds:")].split())
    for clause in ("every hard finding an earlier miss listed and no review "
                   "has yet confirmed fixed",
                   "confirm each is fixed; an unfixed one is a hard finding and "
                   "counts as recurring",
                   "edit nothing and run no git command that moves HEAD in the "
                   "repo; experiments go in scratch copies only"):
        assert clause in brief, f"the reviewer brief omits {clause!r}"
