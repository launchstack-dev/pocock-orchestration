"""Every skill SKILL.md sequences still exists after a pack upgrade."""

import glob
import os
import re
import subprocess
from pathlib import Path
from typing import Final

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "autopilot" / "SKILL.md"
T3_GUIDE = SKILL.with_name("T3.md")
README = ROOT / "README.md"
FLOWS = ROOT / "skills" / "flows" / "SKILL.md"
CLAUDE = ROOT / "CLAUDE.md"
HOME = Path.home()
ROOTS = [HOME / ".claude/skills", HOME / ".agents/skills"]
# The installed plugin, not the marketplace clone (Cursor-flavoured source).
PSTACK = sorted(glob.glob(str(HOME / ".claude/plugins/cache/*/pstack/*/skills")))
ALL_ROOTS = [*ROOTS, *PSTACK]

GSTACK = ["plan-design-review", "plan-eng-review", "design-consultation",
          "design-shotgun", "design-review", "land-and-deploy", "canary",
          "qa-only", "build-check"]
POCOCK = ["setup-matt-pocock-skills", "grill-with-docs", "prototype",
          "codebase-design", "to-spec", "to-tickets", "implement-spec", "tdd",
          "code-review", "triage", "wayfinder", "grilling", "diagnosing-bugs",
          "improve-codebase-architecture"]
OURS = ["flows"]  # this repo's own skills, symlinked into ~/.claude/skills
PSTACK_SKILLS = ["create-verification-skill", "maintain-verification-skill",
                 "blast-radius", "interrogate", "show-me-your-work", "ketchup",
                 "reflect", "correct", "architect", "setup-pstack", "arena"]

# The one citation regex: owner's **Step**, `pack`'s **Step**, or the **Step** step.
STEP_CITATION: Final = re.compile(
    r"(?:\b(?P<owner>setup|charter|plan|build|harden|run|launch|architecture|triage)"
    r"|`(?P<pack>[\w-]+)`)'s \*\*(?P<external>[^*\n]+)\*\*"
    r"|\bthe \*\*(?P<local>[^*\n]+)\*\* step\b"
)
# A step cited by number ("step 3", "steps 7"), which the suite bans.
BARE_STEP: Final = re.compile(r"\bsteps? \d")


def found(name, roots):
    return next(
        (p for r in roots if (p := Path(r) / name / "SKILL.md").is_file()), None
    )


def test_skill_md_names_every_routed_skill():
    text = SKILL.read_text()
    for name in GSTACK + POCOCK + PSTACK_SKILLS + OURS:
        named = re.search(rf"\b{re.escape(name)}\b", text)
        assert named, f"SKILL.md never names {name}"


@pytest.mark.parametrize("name", GSTACK + POCOCK + OURS)
def test_gstack_and_pocock_skills_installed(name):
    if not any(r.is_dir() for r in ROOTS):
        pytest.skip("no skills directory on this machine")
    assert found(name, ROOTS), f"{name} is missing: an upgrade removed or renamed it"


@pytest.mark.parametrize("name", PSTACK_SKILLS)
def test_pstack_skills_installed(name):
    if os.environ.get("AUTOPILOT_REQUIRE_PSTACK") != "1" and not PSTACK:
        pytest.skip("pstack not installed: /plugin install pstack@cursor-plugins")
    assert found(name, PSTACK), f"pstack {name} is missing from {PSTACK}"


def step(section: str, name: str) -> int:
    """Offset of the step named `name` in `section`, or -1 if it has none.

    Resolves a citation only against the text it is given; it does not locate an uninstalled pack's skill."""
    name_pattern = re.escape(name)
    match = re.search(
        rf"^[ \t]*(?:\d+\. )?\*\*{name_pattern}(?=[.,:]|\*\*)"
        rf"|^#{{1,6}} (?:\d+\. )?{name_pattern}(?: \(optional\))?[ \t]*$",
        section,
        re.MULTILINE,
    )
    return match.start() if match else -1


def test_build_checks_run_before_build_in_order() -> None:
    build = section("build")
    names = ("Setup check", "Verify-skill check", "Ticket-graph check", "Build")
    setup, verify, graph, start = (step(build, name) for name in names)

    assert 0 <= setup < verify < graph < start, f"Expected step order: {names}"


THRESHOLDS = ("3 or more days", "10 or more commits")


def test_verify_section_holds_the_staleness_rule_once() -> None:
    verify = section("verify")
    text = SKILL.read_text()
    for threshold in THRESHOLDS:
        assert threshold in verify, f"verify must state the staleness rule: {threshold}"
        assert text.count(threshold) == 1, f"{threshold!r} must appear only in verify"


def test_build_leaves_the_verify_lifecycle_to_verify() -> None:
    build = section("build")
    check = build[step(build, "Verify-skill check") : step(build, "Ticket-graph check")]
    assert "/autopilot verify" in check, "build's Verify-skill check must call /autopilot verify"


def test_verify_section_owns_creation_commit_and_regression_rules() -> None:
    verify = section("verify")
    for name in ("/pstack:create-verification-skill", "/pstack:maintain-verification-skill"):
        assert name in verify, f"verify must name {name}"
    assert "caller" in verify and "draft PR" in verify, "verify must state the commit rule"
    assert "regression" in verify and "never patched" in verify, "regressions are reported, not patched"


def readme_row(name: str) -> str:
    return next(x for x in README.read_text().splitlines() if x.startswith(f"| `{name} "))


def test_readme_carries_the_flow_diagrams_verbatim() -> None:
    """The GitHub front page shows every flow; the copies can't drift from docs/how-it-works.md."""
    docs = (ROOT / "docs" / "how-it-works.md").read_text()
    readme = (ROOT / "README.md").read_text()
    for heading in ("### Inside one build", "### Unattended: launch and run", "### The lifecycle", "### Architecture review → autopilot"):
        body = docs.split(heading, 1)[1]
        block = re.search(r"```mermaid\n.*?```", body, re.S)
        assert block, f"no diagram under {heading}"
        assert block.group(0) in readme, f"README must carry the {heading[4:]} diagram verbatim"


def test_readme_says_build_calls_verify() -> None:
    build, verify = readme_row("build"), readme_row("verify")
    assert "verify" in build.replace("`verify-<app>`", ""), "README build row must name verify"
    assert "build" in verify and "--prove" in verify, "README verify row must say build calls it with --prove"
    proof = README.read_text().split("## Proof")[1].split("\n## ")[0]
    assert "build" in proof and "/autopilot verify" in proof, "Proof section must say build calls /autopilot verify"


def test_readme_staleness_rule_appears_once_in_the_verify_part() -> None:
    text = README.read_text()
    days = re.findall(r"3\+ days|3 or more days", text)
    commits = re.findall(r"10\+ commits|10 or more commits", text)
    assert len(days) == 1 and len(commits) == 1, "README must state the staleness rule exactly once"
    proof = text.split("## Proof")[1].split("\n## ")[0]
    assert re.search(r"3\+ days|3 or more days", proof) and re.search(r"10\+ commits|10 or more commits", proof), "both thresholds must sit in README's Proof section"
    assert not re.search(r"3\+ days|10\+ commits|or more", readme_row("build")), "build row must not hold the rule"


def test_readme_leaves_the_verify_skill_to_verify() -> None:
    text = README.read_text()
    owned = ("proof map", "verify map", "maintain-verification", "create-verification")
    harden_line = next(x for x in text.splitlines() if x.lstrip().startswith("/autopilot harden"))
    for where, line in (("quick-start harden line", harden_line), ("harden row", next(x for x in text.splitlines() if x.startswith("| `harden`")))):
        assert not any(t in line.lower() for t in owned), f"{where} must not claim harden refreshes the verify skill"


def test_readme_setup_row_routes_through_verify_with_prove() -> None:
    setup = readme_row("setup")
    assert "verify" in setup.replace("`verify-<app>`", "") and "--prove" in setup, "setup row must say it routes through verify with --prove"
    assert not re.search(r"\bbuilds?\b", setup), "setup row must not say setup builds the verify skill itself"


def test_readme_names_the_verification_skills_only_in_proof() -> None:
    text = README.read_text()
    head, _, rest = text.partition("## Proof")
    outside = head + rest.partition("\n## ")[2]
    for name in ("create-verification-skill", "maintain-verification-skill"):
        assert name not in outside, f"README must name {name} only in the Proof section"


def test_routing_names_one_owner_per_job():
    text = SKILL.read_text()
    setup = text.split("## `/autopilot setup`")[1].split("## `/autopilot plan`")[0]
    block = setup.split("```markdown")[1].split("```")[0]
    assert block.lstrip().startswith("## Skill routing"), "gstack must see its heading"
    assert "<!-- autopilot" in block
    for gone in ("/review", "/investigate", "/spec", "/verify"):
        line = next(x for x in block.splitlines() if x.startswith("- Not used"))
        assert gone in line, f"{gone} must be marked not used"


def section(name: str) -> str:
    text = SKILL.read_text()
    heading = re.search(rf"(?m)^## `/autopilot {re.escape(name)}(?=[ `])", text)
    assert heading is not None, f"Missing autopilot section: {name}"
    return text[heading.end():].split("\n## ", 1)[0]


def check_citations(source: Path, text: str) -> int:
    """Resolve every STEP_CITATION in `text` to a real step; return how many it found.

    A `pack`'s **Step** citation is counted but not resolved when that pack isn't installed."""
    count = 0
    for body in re.split(r"(?m)(?=^## )", text):
        for citation in STEP_CITATION.finditer(body):
            count += 1
            owner, pack = citation["owner"], citation["pack"]
            target = body
            if owner is not None:
                target = section(owner)
            elif pack is not None:
                installed = found(pack, ALL_ROOTS)
                if installed is None:
                    continue
                target = installed.read_text()

            name = citation["external"] or citation["local"]
            assert step(target, name) >= 0, (
                f"{source}: unresolved step citation {citation[0]}. "
                "Cite steps by their declared names."
            )
    return count


def test_named_step_citations_resolve() -> None:
    sources = [SKILL, T3_GUIDE, README]
    front_door = found("fable-prompt-engine", ALL_ROOTS)
    if front_door is not None:
        sources.append(front_door)

    count = sum(check_citations(source, source.read_text()) for source in sources)

    assert count >= 10, f"Expected at least 10 named step citations, found {count}"


def test_engine_hands_off_to_launch() -> None:
    # run-launch spec check 5 (replaces named-steps 05's front-door test: the front door is gone).
    engine = found("fable-prompt-engine", ALL_ROOTS)
    if engine is None:
        pytest.skip("fable-prompt-engine not installed")
    text = engine.read_text()
    assert "/autopilot launch" in text
    assert "## Autopilot front door" not in text
    assert "follow ~/.claude/skills/autopilot/SKILL.md" not in text.lower()


def steering_lines() -> list[str]:
    block = SKILL.read_text().split("**Steering the lead**", 1)[1].split("\n\n", 1)[0]
    return re.findall(r'"([^"]+)"', block)


def test_steering_lines_match_the_engine_guidance(guidance: Path | None = None) -> None:
    # run-launch spec check 6: run's Steering the lead quotes the engine's Fable guidance verbatim.
    if guidance is None:
        guidance = HOME / ".claude/skills/fable-prompt-engine/references/fable-5-agent-guidance.md"
    if not guidance.is_file():
        pytest.skip("fable-prompt-engine not installed")
    text = guidance.read_text()
    lines = steering_lines()
    assert lines, "Steering the lead quotes no lines"
    for line in lines:
        assert line in text, f"steering line not in the guidance: {line[:60]}"


def test_steering_check_catches_a_changed_word(tmp_path: Path) -> None:
    src = HOME / ".claude/skills/fable-prompt-engine/references/fable-5-agent-guidance.md"
    if not src.is_file():
        pytest.skip("fable-prompt-engine not installed")
    first = steering_lines()[0]
    copy = tmp_path / "guidance.md"
    copy.write_text(src.read_text().replace(first, first.replace("stopping", "pausing", 1)))
    with pytest.raises(AssertionError):
        test_steering_lines_match_the_engine_guidance(copy)


def test_harden_steps_have_names() -> None:
    harden = section("harden")
    assert step(harden, "Reflect and correct") >= 0, "Harden must name its Reflect and correct step"
    assert step(harden, "Verify map") < 0, "Harden must not have a Verify map step; verify owns it"


def test_only_verify_names_the_pstack_verification_skills() -> None:
    text = SKILL.read_text()
    outside = text.replace(section("verify"), "")
    for name in ("create-verification-skill", "maintain-verification-skill"):
        assert name not in outside, f"{name} must appear only in the verify section"


def test_setup_calls_verify_for_the_verify_skill() -> None:
    setup = section("setup")
    verify_step = setup[step(setup, "Verify skill") : step(setup, "Commit and push")]
    assert "/autopilot verify" in verify_step, "setup's Verify skill step must call /autopilot verify"


def test_harden_and_run_leave_the_verify_map_to_verify() -> None:
    for name in ("harden", "run"):
        body = section(name)
        assert "verify map" not in body.lower(), f"{name} must not mention the verify map"


def test_no_bare_step_numbers() -> None:
    matches = [
        f"{source.name}:{number}: {line.strip()}"
        for source in (SKILL, T3_GUIDE, README)
        for number, line in enumerate(source.read_text().splitlines(), 1)
        if BARE_STEP.search(line)
    ]
    assert not matches, "Cite steps by name:\n" + "\n".join(matches)


def test_number_ban_flags_singular_and_plural_citations() -> None:
    text = "Read step 6 of run, then repeat steps 7–10."
    assert BARE_STEP.findall(text) == ["step 6", "steps 7"]


def test_claude_documents_named_step_rule() -> None:
    working = CLAUDE.read_text().partition("## Working in this repo\n")[2].split("\n## ", 1)[0]
    for rule in re.split(r"(?m)^- ", working):
        if (
            any(
                citation["owner"] == "build" and citation["external"] == "Prove"
                for citation in STEP_CITATION.finditer(rule)
            )
            and re.search(r"\b(?:suite|tests?|pytest)\b", rule)
            and re.search(r"\bname\b", rule)
            and re.search(r"\bnumber\b", rule)
        ):
            break
    else:
        pytest.fail("CLAUDE.md must explain the enforced name-over-number rule using build's **Prove**")


def test_citation_resolver_flags_a_dangling_build_step() -> None:
    with pytest.raises(AssertionError, match=r"fixture\.md: .*build's \*\*Nope\*\*"):
        check_citations(Path("fixture.md"), "Go to build's **Nope**.")


def test_citation_resolves_a_heading_with_an_optional_qualifier() -> None:
    text = (
        "## Set up\n### 7. Offer a verification skill (optional)\n"
        "Skip the **Offer a verification skill** step.\n"
    )

    assert check_citations(Path("fixture.md"), text) == 1


def test_every_subcommand_has_a_section_and_a_help_row() -> None:
    hint = re.search(r'(?m)^argument-hint: "(.*)"$', SKILL.read_text())
    assert hint is not None, "SKILL.md has no argument-hint"
    commands = [name.strip() for name in hint.group(1).split("  ")[0].split("|")]
    rows = [r.split("|")[-2] for r in section("help").splitlines() if r.startswith("| ")]
    for cmd in commands:
        section(cmd)
        if cmd != "help":
            assert any(f"`/autopilot {cmd}`" in cell for cell in rows), f"help table has no row for {cmd}"


def test_help_table_defers_to_the_routing_block() -> None:
    text = SKILL.read_text()
    routing = text.split("## Skill routing\n", 1)[1].split("```", 1)[0]
    lines = [x for x in routing.splitlines() if x.startswith("- ") and not x.startswith("- Not used")]
    owned = {t.lstrip("/") for x in lines for t in re.findall(r"/?[\w:-]+", x)}
    rows = [r.split("|")[-2] for r in section("help").splitlines() if r.startswith("| ")]
    for cell in rows:
        if "`/autopilot " in cell:
            continue
        skills = {t.lstrip("/") for t in re.findall(r"`(/?[\w:-]+)`", cell)}
        assert not skills & owned, f"help row answers with a routed skill: {cell.strip()}"


def named_pack_skills(text: str) -> set[str]:
    return set(
        re.findall(r"/pstack:([\w-]+)", text)
        + re.findall(r"Pocock `([\w-]+)`", text)
        + re.findall(r"gstack `/([\w-]+)`", text)
    )


def test_every_named_pack_skill_gets_the_installed_check() -> None:
    checked = set(GSTACK + POCOCK + PSTACK_SKILLS + OURS)
    unchecked = named_pack_skills(SKILL.read_text()) - checked
    assert not unchecked, f"SKILL.md names skills no installed check covers: {sorted(unchecked)}"


def test_pack_name_scan_finds_all_three_forms() -> None:
    text = "run Pocock `a-b`, /pstack:c-d and gstack `/e-f`"
    assert named_pack_skills(text) == {"a-b", "c-d", "e-f"}


def test_setup_installs_packs_first_with_one_approval():
    setup = section("setup")
    assert 0 <= step(setup, "Packs") < step(setup, "Pocock")
    for site in ("If any are missing", "Run guard, once per machine"):
        line = next(x for x in setup.splitlines() if site in x)
        assert re.search(r"\bask:.*\(recommended:", line), f"setup's {site} question must be an ask"


def test_verify_subcommand_creates_or_refreshes():
    verify = section("verify")
    assert "create-verification-skill" in verify
    assert "maintain-verification-skill" in verify


def test_routing_separates_ship_from_deploy():
    setup = SKILL.read_text().split("## `/autopilot setup`")[1]
    block = setup.split("```markdown")[1].split("```")[0]
    ship = next(x for x in block.splitlines() if x.startswith("- Ship"))
    deploy = next(x for x in block.splitlines() if x.startswith("- Deploy"))
    assert "/ship" in ship and "never merges" in ship
    assert "/land-and-deploy" in deploy and "/ship" not in deploy


def test_setup_check_catches_legacy_glossary_name():
    build = section("build")
    setup_check = build[step(build, "Setup check") : step(build, "Verify-skill check")]
    assert "CONTEXT.md" in setup_check and "GLOSSARY.md" in setup_check


def test_build_checks_ticket_graph():
    build = section("build")
    graph = build[step(build, "Ticket-graph check") : step(build, "Build")]
    assert "Blocked by:" in graph and "/autopilot triage" in graph


def test_prove_is_off_unless_flagged():
    build = section("build")
    verify_check = build[step(build, "Verify-skill check") : step(build, "Ticket-graph check")]
    prove = build[step(build, "Prove") : step(build, "Independent review")]
    assert "--prove" in verify_check and "--prove" in prove
    assert "--prove" not in build[step(build, "Build") : step(build, "Prove")]


def test_independent_review_names_the_selected_review_role() -> None:
    build = section("build")
    text = build[step(build, "Independent review") : step(build, "Security")]
    assert "independent code review" in text and "heavy-review" in text
    assert "pr review route" not in text.lower()
    assert "claude -p --model" in text


def test_arena_is_human_only_and_not_in_build():
    text = SKILL.read_text()
    assert "/pstack:arena" in text.split("## `/autopilot help")[0]
    assert "arena" not in section("build").lower()


MODEL_NAME = re.compile(r"(?i)\b(opus|sonnet|haiku)\b|\bfable\b(?!-prompt)|\bgpt-|\bclaude-[a-z0-9]")
T3 = ROOT / "skills" / "autopilot" / "T3.md"


def outside_model_regions(text: str) -> str:
    """Drop the regions the spec lets name a model: frontmatter, `## Roles`,
    setup's seed bullet, and the routes plain-language example."""
    text = re.sub(r"(?s)\A---\n.*?\n---\n", "", text)
    text = text.replace("on Fable at high effort", "")
    text = re.sub(r"(?ms)^- \*\*Routes, once per machine.*?(?=^- |^\d+\. |^#|\Z)", "", text)
    return "\n".join(x for x in text.splitlines() if "plain-language" not in x)


def test_roles_replace_the_models_table() -> None:
    text = SKILL.read_text()
    assert re.search(r"(?m)^## Roles$", text)
    assert not re.search(r"(?m)^## Models\b", text)


def test_no_model_names_outside_the_allowed_regions() -> None:
    hits = [x for x in outside_model_regions(SKILL.read_text()).splitlines() if MODEL_NAME.search(x)]
    assert not hits, f"SKILL.md names a model outside the allowed regions: {hits}"
    hits = [x for x in T3.read_text().splitlines() if MODEL_NAME.search(x)]
    assert not hits, f"T3.md names a model: {hits}"


def test_roles_keep_escalation_and_run_overrides() -> None:
    for token in ("escalation route", "--builder", "--judge"):
        assert token in roles_text(), token


def test_qa_routed_by_hand_and_waves_avoid_file_collisions():
    text = SKILL.read_text()
    routing = text.split("## Skill routing\n", 1)[1].split("```", 1)[0]
    assert "/qa-only" in routing
    assert "/qa-only" not in section("build")
    assert "Collisions" in section("build")


def test_triage_routes_ready_issues_to_a_build_order():
    t = section("triage")
    assert "Pocock `triage`" in t and "ready-for-agent" in t
    assert "to-spec" in t and "to-tickets" in t, "related issues get edges"
    assert "/autopilot build #<n>" in t and "/autopilot plan" in t


def test_triage_groups_by_dependency_and_shows_waves_before_approval():
    group = step_text(section("triage"), "Group the `ready-for-agent` issues")
    assert "never by theme" in group, "groups follow dependencies and shared files, not topics"
    assert "same files" in group and "one group" in group, "dependent or file-sharing issues form one group"
    assert "independent" in group, "separate groups must be independent"
    assert "waves" in group and "before you approve" in group, "triage shows the waves before approval"
    end = step_text(section("triage"), "End")
    assert "never a dependency" in end, "the command list is not an ordering mechanism"


def test_unattended_run_has_charter_bound_and_tracker_evidence():
    text = SKILL.read_text()
    assert text.find("## `/autopilot charter`") < text.find("## `/autopilot plan`"), "charter before plan"
    run = text.split("## `/autopilot run`")[1].split("\n## ")[0]
    launch = section("launch")
    assert "charter.md" in run + launch, "run needs a charter"
    assert "about <N> turns" in launch, "the launch condition carries the turn bound"
    assert "tracker query" in launch, "the /goal evaluator must see tracker output"


def run_launcher() -> str:
    return next(line for line in section("launch").splitlines() if line.startswith("/goal "))


def test_run_launcher_has_two_exits() -> None:
    goal = run_launcher()
    assert "EITHER" in goal and "OR" in goal, "completion is an either/or"
    _, _, rest = goal.partition("EITHER")
    either, _, or_ = rest.partition("OR")
    assert "(a)" in either and "(b)" in or_, "branch (a) done, branch (b) early stop"


def test_run_launcher_has_no_clause_that_can_turn_permanently_false() -> None:
    goal = run_launcher()
    assert "No hard-stop action executed" not in goal
    assert "Stop after <N> turns" not in goal


def test_run_launcher_reports_merges_tags_and_hard_stops() -> None:
    a = run_launcher().partition("EITHER")[2].partition("OR")[0]
    assert "merge, tag or hard-stop" in a and "command" in a, "branch (a) reports actions with command and effect"


def test_run_launcher_turn_bound_sits_under_the_early_stop_branch() -> None:
    goal = run_launcher()
    assert "about <N> turns" in goal.partition("OR")[2], "bound is 'about <N> turns' under (b)"


def test_run_launcher_scope_is_closed() -> None:
    goal = run_launcher()
    assert "no takeable unit" not in goal and "nothing left to take" not in goal


def run_turn_steps() -> str:
    run = SKILL.read_text().split("## `/autopilot run`")[1].split("\n## ")[0]
    return run.split("**Each turn:**")[1].split("**Steering the lead**")[0]


def test_run_keeps_a_turn_tally_that_stops_dispatch_at_n_minus_3() -> None:
    report = next(l for l in run_turn_steps().splitlines() if l.startswith("5. **Report"))
    assert "turn tally" in report, "the tally sits in the wave-report step"
    assert "check-ins" in report, "the tally counts background-task notices and check-ins"
    # decision-criteria 03: the bound moved to Stop; Report keeps only the tally.
    stop = next(l for l in run_turn_steps().splitlines() if l.startswith("6. **Stop"))
    assert "N minus 3" in stop, "Stop applies the bound at N minus 3"
    assert "**Brief**" in stop, "Stop names the condition's home so 'about N' and (b) resolve"
    assert "N minus 3" not in report, "Report no longer states the bound"


def test_run_launcher_branch_a_updates_the_parent_checklist() -> None:
    a = run_launcher().partition("EITHER")[2].partition("OR (b)")[0]
    assert "checklist is updated" in a


def test_run_launcher_names_its_scope_by_checklist_not_in_scope_spec() -> None:
    goal = run_launcher()
    assert "in-scope spec" not in goal and "checklist" in goal


def test_run_launcher_has_no_curly_apostrophe() -> None:
    assert "\u2019" not in run_launcher()


def test_turn_sizing_rule_is_stated_once() -> None:
    text = SKILL.read_text()
    assert text.count("10 turns per ticket") == 1, "one sizing rule in SKILL.md"
    assert text.count("minimum 40") == 1


def test_run_stop_reports_no_takeable_unit_as_an_early_stop() -> None:
    stop = next(l for l in run_turn_steps().splitlines() if l.startswith("6. **Stop**"))
    assert "(b)" in stop, "no unit takeable is an early stop under (b), not completion"


def test_plan_maps_flows_before_grilling():
    plan = section("plan").split("### `plan --auto`")[0]
    assert 0 <= step(plan, "Flows") < step(plan, "Decide"), "flows must come before grilling"


def test_plan_auto_never_waits_for_the_user():
    auto = SKILL.read_text().split("### `plan --auto`")[1].split("\n## ")[0]
    for skill in ("grill-with-docs", "/plan-eng-review", "codebase-design", "to-spec", "to-tickets", "/plan-design-review"):
        assert skill in auto, f"--auto must say who answers {skill}'s questions"
    assert "Ask" in auto, "--auto must point to Ask for who answers"


def test_plan_auto_commits_its_files_on_the_integration_branch():
    auto = SKILL.read_text().split("### `plan --auto`")[1].split("\n## ")[0]
    assert "plan/<spec-slug>" in auto and "integration branch" in auto


def test_run_is_done_when_the_acceptance_checks_pass():
    text = SKILL.read_text()
    charter = text.split("## `/autopilot charter`")[1].split("\n## `/autopilot plan`")[0]
    assert "acceptance.json" in charter and '"check": "owner"' in charter
    assert "stop before build: off" in charter and "- returned:" in charter
    assert "bin/acceptance" in charter
    run = text.split("## `/autopilot run`")[1].split("\n## ")[0]
    assert "acceptance check" in run and "closing list" in run
    assert "bin/acceptance" in run and "bin/acceptance" in run_launcher(), "launcher asks for the runner's verdict"
    assert "every acceptance check" not in run, "the run explains how to run the checks once"
    assert "Unattended run" in (SKILL.parent / "T3.md").read_text()


def test_dry_run_and_t3_use_the_acceptance_runner() -> None:
    text = SKILL.read_text()
    t3 = T3_GUIDE.read_text()
    for name, body in (("SKILL.md", text), ("T3.md", t3)):
        for stale in ("every acceptance check", "clean checkout of the base branch"):
            assert stale not in body, f"{name} re-explains how to run the checks: '{stale}'"
    charter = text.split("## `/autopilot charter`")[1].split("\n## `/autopilot plan`")[0]
    assert re.search(r"bin/acceptance <charter[- ]branch>", step_text(charter, "Dry run")), "dry run runs the runner on the charter branch"
    run = text.split("## `/autopilot run`")[1].split("\n## ")[0]
    missing = next(x for x in run.splitlines() if "**Charter without `acceptance.json`**" in x)
    assert "bin/acceptance" in missing and "exit" in missing, "the missing-list trigger is the runner's exit 2"
    unattended = t3.split("## Unattended run", 1)[1].split("\n## ", 1)[0]
    assert unattended.count("bin/acceptance") == 1, "T3's Unattended run names the runner once"


def test_ticket_weight_has_one_definition_and_no_effort_flag() -> None:
    text = SKILL.read_text()
    t3 = T3_GUIDE.read_text()
    for name, body in (("SKILL.md", text), ("T3.md", t3), ("README.md", README.read_text())):
        assert "--effort" not in body, f"{name} still documents --effort"
        assert "effort table" not in body, f"{name} still mentions the effort table"
    weight = re.search(r"(?m)^## Ticket weight\n(.*?)(?=\n## |\Z)", text, re.DOTALL)
    assert weight is not None, "SKILL.md has no ## Ticket weight section"
    for level in ("Lite", "Standard", "Heavy"):
        assert level in weight.group(1), f"## Ticket weight never defines {level}"
    plan = section("plan")
    spec_slice = plan[step(plan, "Spec and slice"):].split("\n### ", 1)[0]
    assert "Ticket weight" in spec_slice and "Heavy means" not in spec_slice
    weighting = next(p for p in t3.split("\n") if p.startswith("Record Lite, Standard or Heavy"))
    assert "## Ticket weight" in weighting and "Lite is a bounded change" not in weighting


def test_skill_flags_match_readme_options() -> None:
    hint = re.search(r'(?m)^argument-hint: "(.*)"$', SKILL.read_text())
    assert hint is not None, "SKILL.md has no argument-hint"
    options = README.read_text().split("Options for the commands above\n", 1)[1]
    options = options.split("\n\n", 1)[0]
    skill_flags = set(re.findall(r"--[a-z-]+", hint.group(1)))
    readme_flags = set(re.findall(r"(?m)^- `(--[a-z-]+)", options))
    assert skill_flags == readme_flags, (
        f"only in SKILL.md: {sorted(skill_flags - readme_flags)}; "
        f"only in README.md: {sorted(readme_flags - skill_flags)}"
    )


SKIP_RULE = "pstack isn't installed"


def test_pstack_is_optional_with_one_skip_rule() -> None:
    text = SKILL.read_text()
    assert text.count(SKIP_RULE) == 1, "the pstack skip rule must be stated exactly once"
    top = text.split("\n## `/autopilot help", 1)[0]
    assert SKIP_RULE in top, "the skip rule belongs before ## /autopilot help"
    rule = next(p for p in top.split("\n\n") if SKIP_RULE in p)
    assert "skip" in rule and "report" in rule
    assert "ketchup" in rule, "the rule must cover the build report when ketchup is skipped"
    assert "red flags" in rule, "the rule must cover plan's Architecture design red flags"


def test_ticket_weight_names_the_independent_review_for_lite_and_standard() -> None:
    weight = re.search(r"(?m)^## Ticket weight\n(.*?)(?=\n## |\Z)", SKILL.read_text(), re.DOTALL)
    assert weight is not None
    sentence = next(x for x in re.split(r"(?<=\.) ", weight.group(1)) if "Lite and Standard" in x)
    assert "**Independent review**" in sentence


def _prose_html_comments(text: str) -> list[str]:
    prose = re.sub(r"(?ms)^```.*?^```", "", text)
    return re.findall(r"<!--(?! autopilot)", prose)


def test_html_comment_check_ignores_fenced_blocks() -> None:
    assert not _prose_html_comments("```markdown\n<!-- placeholder -->\n```\n")
    assert _prose_html_comments("text <!-- stray -->\n```\nx\n```\n")


def test_skill_has_no_html_comments_but_the_routing_marker() -> None:
    comments = _prose_html_comments(SKILL.read_text())
    assert not comments, f"{len(comments)} HTML comments besides the routing marker"


def test_setup_offers_pstack_as_optional() -> None:
    text = SKILL.read_text()
    setup = text.split("## `/autopilot setup`", 1)[1].split("\n## ", 1)[0]
    pstack_lines = [l for l in setup.split("\n") if "pstack" in l.lower() and "optional" in l.lower()]
    assert pstack_lines, "setup's pack check must offer pstack as optional"


def test_prove_needs_pstack_is_stated_in_the_skip_rule() -> None:
    text = SKILL.read_text()
    skip_rule = next(p for p in text.split("\n\n") if "pstack isn't installed" in p)
    assert "--prove" in skip_rule


def test_skip_rule_exception_names_every_pstack_only_path() -> None:
    skip_rule = next(p for p in SKILL.read_text().split("\n\n") if SKIP_RULE in p).lower()
    exception = next(x for x in re.split(r"(?<=\.) ", skip_rule) if "the exception" in x)
    for path in ("--prove", "/autopilot verify", "/autopilot harden"):
        assert path in exception, f"the skip rule's exception must name {path}"
    assert "need pstack" in exception, "the skip rule's exception must say these paths need pstack"


def test_skip_rule_exception_scopes_drop_the_flag_to_prove() -> None:
    skip_rule = next(p for p in SKILL.read_text().split("\n\n") if SKIP_RULE in p).lower()
    exception = next(x for x in re.split(r"(?<=\.) ", skip_rule) if "the exception" in x)
    assert "for `--prove`, drop the flag" in exception, "only --prove has a flag: say 'for `--prove`, drop the flag'"


def test_run_pick_skips_the_harden_bullet_without_pstack() -> None:
    pick = step_text(section("run"), "Pick the next unit from the state")
    bullet = next((b for b in pick.split("\n   - ") if "reflect and correct" in b), "")
    assert bullet, "Pick must keep its harden bullet"
    for word in ("without pstack", "skip", "note"):
        assert word in bullet, f"Pick's harden bullet must say what a run without pstack does: missing {word!r}"


def test_how_it_works_pstack_row_agrees_with_the_skip_rules_exception() -> None:
    docs = (ROOT / "docs" / "how-it-works.md").read_text()
    row = next(x for x in docs.splitlines() if x.startswith("| [pstack]")).lower()
    for path in ("--prove", "verify", "harden"):
        assert path in row, f"how-it-works' pstack row must name {path} as needing pstack"
    assert "stop" in row, "how-it-works' pstack row must say those paths stop without pstack"


def test_readme_setup_row_says_the_prove_verify_run_needs_pstack() -> None:
    assert re.search(r"needs? pstack", readme_row("setup").lower()), "README's setup row must say the --prove verify run needs pstack"


def test_each_pstack_only_path_cites_the_skip_rules_exception() -> None:
    setup = section("setup")
    paths = {
        "setup's Verify skill": step_text(setup, "Verify skill"),
        "/autopilot verify": section("verify").lower(),
        "/autopilot harden": section("harden").lower(),
    }
    missing = [where for where, text in paths.items() if "skip rule's exception" not in text]
    assert not missing, f"these pstack-only paths must point at the skip rule's exception: {missing}"


def test_readme_says_the_pstack_only_paths_need_pstack() -> None:
    text = README.read_text()
    prove_flag = next(x for x in text.splitlines() if x.startswith("- `--prove`"))
    harden = next(x for x in text.splitlines() if x.startswith("| `harden`"))
    for where, line in (("--prove flag", prove_flag), ("verify row", readme_row("verify")), ("harden row", harden)):
        assert re.search(r"needs? pstack", line.lower()), f"README's {where} must say it needs pstack"


def test_verify_skill_check_names_blast_radius() -> None:
    build = section("build")
    verify_check = build[step(build, "Verify-skill check") : step(build, "Ticket-graph check")]
    assert "blast-radius" in verify_check


def test_own_rules_are_all_declared() -> None:
    text = SKILL.read_text()
    weight = text.split("## Ticket weight")[1].split("\n## ")[0]
    assert "Autopilot's own" in weight


def test_skip_rule_says_it_is_autopilots_own() -> None:
    skip_rule = next(p for p in SKILL.read_text().split("\n\n") if "pstack isn't installed" in p)
    assert "autopilot's own" in skip_rule.lower()


def test_own_rules_list_names_weight_and_skip_rule() -> None:
    text = SKILL.read_text()
    intro = next(p for p in text.split("\n\n") if p.startswith("A thin sequencer"))
    claude = CLAUDE.read_text().split("- Add a rule to `SKILL.md`")[1].split("\n- ")[0]
    for name in ("ticket weight", "pstack skip rule"):
        assert name in intro.lower(), f"SKILL.md intro must name {name}"
        assert name in claude.lower(), f"CLAUDE.md must name {name}"


def test_readme_marks_pstack_optional() -> None:
    readme = README.read_text()
    row = next(l for l in readme.splitlines() if l.startswith("| pstack"))
    assert "optional" in row.split("|")[1].lower()
    # selector fixture: matches the labelled row, and the bare one fails the check
    labelled = "| pstack (optional) | x |"
    assert labelled.startswith("| pstack") and "optional" in labelled.split("|")[1]
    assert "optional" not in "| pstack | x |".split("|")[1]


def test_readme_setup_sentence_names_pstack_optional() -> None:
    readme = README.read_text()
    sentence = next(p for p in readme.split("\n\n") if p.startswith("For Claude, run `/autopilot setup`"))
    assert "optional" in sentence.lower()


def glossary_entry(term: str) -> str:
    text = (ROOT / "GLOSSARY.md").read_text()
    return text.split(f"**{term}**")[1].split("\n**")[0]


def test_glossary_defines_verify_skill_with_owner_and_reader() -> None:
    entry = glossary_entry("Verify skill")
    assert "/autopilot verify" in entry, "Verify skill entry must name /autopilot verify as owner"
    assert "Prove" in entry, "Verify skill entry must name Prove as its reader"


def test_glossary_defines_stale_with_thresholds() -> None:
    entry = glossary_entry("Stale")
    for threshold in THRESHOLDS:
        assert threshold in entry, f"Stale entry must state {threshold}"


def test_adr_0002_records_the_verify_skill_decision() -> None:
    files = glob.glob(str(ROOT / "docs/adr/0002-*.md"))
    assert len(files) == 1, f"expected exactly one docs/adr/0002-*.md, found {files}"
    text = Path(files[0]).read_text()
    for token in ("/autopilot verify", "harden", "--prove", "refresh"):
        assert token in text, f"ADR-0002 must mention {token}"


def test_no_proof_or_verify_map_in_skill_files() -> None:
    for path in (SKILL, T3_GUIDE, README, FLOWS):
        text = path.read_text().lower()
        for term in ("proof map", "verify map", "`verify-*` map"):
            assert term not in text, f"{path.relative_to(ROOT)} must not use {term!r}; say 'verify skill'"
    assert "verify skill" in FLOWS.read_text().lower(), "flows must say 'verify skill'"


def test_verify_section_states_trigger_scope_and_staleness_measure() -> None:
    verify = section("verify")
    for token in ("missing or stale", "local dev", "git log", "git rev-list"):
        assert token in verify, f"verify section must state: {token}"


def test_glossary_stale_covers_never_committed_and_base() -> None:
    entry = glossary_entry("Stale").lower()
    for token in ("never", "base"):
        assert token in entry, f"Stale entry must cover: {token}"


def test_verify_section_states_the_lifecycle() -> None:
    verify = section("verify")
    for token in ("check each one", "never been committed", "stops before any work", "goes on", "Autopilot's own"):
        assert token in verify, f"/autopilot verify must say {token!r}"
    assert re.search(r"git log[^`]*%c[rdt]", verify), "/autopilot verify must give the git log command for the commit's age"


def verify_bullet(name: str) -> str:
    verify = section("verify")
    return verify[verify.index(f"- **{name}.**"):].split("\n", 1)[0].lower()


def test_setup_runs_verify_only_with_prove() -> None:
    setup = section("setup")
    assert "only with `--prove`" in step_text(setup, "Verify skill"), "setup's Verify skill step must run verify only with --prove"


def test_direct_verify_refreshes_regardless_of_age() -> None:
    refresh = verify_bullet("Refresh")
    assert "when called directly" in refresh and "regardless of age" in refresh, "a direct /autopilot verify must refresh each skill regardless of age"


def test_build_lands_the_verify_commit_on_the_integration_branch_before_any_ticket() -> None:
    check = step_text(section("build"), "Verify-skill check")
    assert "integration branch" in check and "verify commit lands before any ticket lands" in check, "build must land the verify commit on the integration branch before any ticket"


def test_verify_commit_goes_in_the_setup_commit() -> None:
    commit = verify_bullet("Commit")
    assert "`chore: autopilot setup` commit when called from setup" in commit, "verify's Commit rule must put its changes in the setup commit"
    assert "same `chore: autopilot setup` commit" in step_text(section("setup"), "Verify skill"), "setup's Verify skill step must say the same commit"


def test_build_report_lists_ended_blocked() -> None:
    build = section("build")
    report = build.split("**Report** with `/pstack:ketchup`", 1)[1]
    assert "ended blocked" in report, "build's Report list must include runs that ended blocked"


def test_build_prove_step_does_not_run_harden() -> None:
    build = section("build")
    prove = build[step(build, "Prove"):step(build, "Independent review")]
    assert prove.strip() and "harden" not in prove, "build's Prove step must not mention harden"


def test_plan_commit_bullet_does_not_name_the_verify_skill() -> None:
    plan = SKILL.read_text().split("### `plan --auto`", 1)[1].split("\n## ", 1)[0]
    bullet = next(x for x in plan.splitlines() if x.startswith("- **Commit the plan's files.**"))
    assert "verify skill" not in bullet, "plan's commit bullet must not mention the verify skill"


def test_own_rules_lists_name_the_staleness_rule() -> None:
    opening = SKILL.read_text().split("# Autopilot", 1)[1].split("\n\n", 2)[1]
    assert "staleness rule" in opening, "SKILL.md's own-rules paragraph must name the staleness rule"
    bullet = CLAUDE.read_text().split("- Add a rule to `SKILL.md` only when", 1)[1].split("\n- ", 1)[0]
    assert "staleness rule" in bullet, "CLAUDE.md's own-rules bullet must name the staleness rule"


def test_every_role_has_a_seed_row() -> None:
    text = SKILL.read_text()
    roles = roles_text()
    # Bold paragraph labels ("**Review.**") end in a period; role names do not.
    named = {r.lower() for r in re.findall(r"\*\*([^*]+)\*\*", roles) if not r.endswith(".")}
    # The orchestrator is the session itself, so it has no seed route.
    named.discard("orchestrator")
    floor = {"builder", "fixer", "tdd worker", "arbiter", "independent code review", "heavy-review", "planner"}
    assert floor <= named, f"## Roles lost: {floor - named}"
    covered = set(seed_rows())
    inherits = {m.lower() for m in re.findall(r"inherits? \*\*([^*]+)\*\*", roles)}
    missing = named - covered - inherits
    assert not missing, f"roles with no seed row: {sorted(missing)}"


# Key tokens from .scratch/role-policy/spec.md "Glossary and ADR proposals".
GLOSSARY_TOKENS = {
    "Role": "planner",
    "Attempt": "expected red test",
    "Escalation route": "third attempt",
    "Availability fallback": "quota",
}


@pytest.mark.parametrize("term,token", GLOSSARY_TOKENS.items())
def test_glossary_defines_role_policy_terms(term: str, token: str) -> None:
    assert f"**{term}**" in (ROOT / "GLOSSARY.md").read_text(), f"GLOSSARY.md must define {term}"
    assert token in glossary_entry(term), f"{term} entry must say '{token}'"


def test_adr_0001_names_routes_file_as_only_model_table() -> None:
    text = next((ROOT / "docs" / "adr").glob("0001-*.md")).read_text()
    assert "only model table" in text, "ADR-0001 must say the routes file is the only model table"
    assert "routes.md" in text, "ADR-0001 must name routes.md"


def test_routes_section_validates_without_t3_and_shows_claude_target() -> None:
    body = section("routes")
    assert "Agent" in body, "routes must validate against the models the Agent tool accepts"
    assert "Claude" in body, "routes must show the Claude-resolved target"


# role-policy 02: each neutral rule lives once, in SKILL.md `## Roles`.
def test_t3_guide_cites_roles_instead_of_restating_them() -> None:
    text = T3_GUIDE.read_text()
    assert "## Roles" in text, "T3.md must cite SKILL.md `## Roles`"
    for stale in ("machine defaults", "role-specific overrides", "Round three", "round two"):
        assert stale not in text, f"T3.md restates a neutral rule: '{stale}'"
    for kept in ("orchestrator_capabilities", "delegate_task", "clientRequestId", "wait timeout",
                 "Route editor", "Stage routes", "t3_worktree_list"):
        assert kept in text, f"T3.md lost its T3 mechanics token '{kept}'"


def test_t3_guide_has_no_closing_check_routing_line() -> None:
    assert "Dispatch the closing check" not in T3_GUIDE.read_text(), "run's Stop owns the closing check route"


def test_readme_does_not_restate_roles() -> None:
    text = README.read_text()
    for gone in ("## Models", "## The rules autopilot adds", "5 fixer"):
        assert gone not in text, f"README must not contain '{gone}'"
    for flag in ("--builder", "--judge"):
        bullet = next(x for x in text.splitlines() if x.startswith(f"- `{flag} "))
        assert "run override" in bullet and "/autopilot routes" in bullet, f"README {flag} bullet must say 'run override' and point to /autopilot routes"
    outside = re.sub(r"(?ms)^\| Pack \|.*?\n\n", "", text)
    hits = re.findall(r"(?i)\b(opus|sonnet|haiku)\b", outside)
    assert not hits, f"README names model aliases outside the pack-install table: {sorted(set(hits))}"


def step_text(sec: str, name: str) -> str:
    start = step(sec, name)
    assert start >= 0, f"missing step {name}"
    rest = sec[start + 1:]
    nxt = re.search(r"(?m)^(?:\d+\. )?\*\*", rest)
    return sec[start:start + 1 + (nxt.start() if nxt else len(rest))].lower()


def review_kinds(text: str) -> set[str]:
    text = text.lower()
    kinds = set()
    if re.search(r"every ticket review|ticket reviews?\b|per-ticket review", text):
        kinds.add("ticket")
    if "pr review" in text:
        kinds.add("pr")
    return kinds


def merge_gate_text() -> str:
    gate = section("build").split("**The merge gate**", 1)[1].split("**Hard stops.**", 1)[0]
    return gate.lower()


def test_build_step_places_the_ticket_review_before_the_merger() -> None:
    text = step_text(section("build"), "Build")
    assert "each ticket" in text or "per-ticket" in text, "Build must say the review is per ticket"
    assert "before" in text and "merger" in text, "Build must put the ticket review before the merger"
    assert "independent code review" in text, "Build must name the independent code review route"
    assert "fixer" in text and "attempt" in text, "Build must send a non-clean ticket review to a fixer under the attempt rule"


def test_independent_review_and_merge_gate_consume_every_review() -> None:
    review = step_text(section("build"), "Independent review")
    for where, text in (("Independent review", review), ("merge gate", merge_gate_text())):
        assert "every ticket review" in text, f"{where} must consume every ticket review clean"
        assert "pr review" in text, f"{where} must consume the PR review clean"


def test_t3_guide_and_build_agree_on_which_reviews_the_gate_needs() -> None:
    gate = review_kinds(merge_gate_text())
    assert gate == {"ticket", "pr"}, f"build's merge gate needs {gate}"
    review = review_kinds(step_text(section("build"), "Independent review"))
    assert review == gate, f"Independent review {review} vs merge gate {gate}"
    t3 = T3_GUIDE.read_text()
    assert "SKILL.md#roles" in t3, "T3.md must reference ## Roles for review duties"
    dispatch = next(p for p in t3.split("\n\n") if "delegate_task" in p and "reviewer" in p)
    assert review_kinds(dispatch) == gate, f"T3.md review dispatch {review_kinds(dispatch)} vs merge gate {gate}"


def test_t3_guide_does_not_restate_the_recheck_route_rule() -> None:
    assert "Re-evaluate the route on every recheck" not in T3_GUIDE.read_text(), "T3.md restates ## Roles Review"


def test_review_kinds_flags_a_dropped_ticket_review() -> None:
    assert review_kinds("every ticket review and the PR review") == {"ticket", "pr"}
    assert review_kinds("the PR review is clean") == {"pr"}


# role-policy 05: the TDD worker is its own role, stated once in `## Roles`.
def roles_text() -> str:
    return re.search(r"(?ms)^## Roles\n(.*?)(?=^## |\Z)", SKILL.read_text()).group(1)


def seed_rows() -> dict[str, list[str]]:
    seed = re.search(r"(?ms)Routes, once per machine.*?\n\n  \| Role.*?\n((?:  \|[^\n]*\n)+)", SKILL.read_text()).group(1)
    rows = [[c.strip().lower() for c in r.strip().strip("|").split("|")] for r in seed.splitlines()[1:]]
    return {role.strip(): cells for cells in rows for role in cells[0].split(",")}


def test_roles_states_the_tdd_worker_handoff_once() -> None:
    roles = roles_text()
    assert "**TDD worker**" in roles, "## Roles must name the TDD worker"
    assert "ADR-0001" in roles, "## Roles must cite ADR-0001 for the split"
    assert "one failing test" in roles or "one test" in roles, "## Roles must say the TDD worker writes one failing test per behaviour"
    assert "builder" in roles.split("**TDD worker**", 1)[1], "## Roles must say the builder then makes it pass"


def test_builder_may_not_edit_the_tdd_workers_tests() -> None:
    roles = roles_text()
    assert "may not edit" in roles, "## Roles must say the builder may not edit the TDD worker's tests"
    assert "arbiter" in roles.split("may not edit", 1)[1], "a disagreement must go to the arbiter"
    review = step_text(section("build"), "Independent review")
    assert "unchanged" in review or "unchanged" in roles, "the independent review must check the builder's diff leaves the tests unchanged"


def test_tdd_exemption_covers_only_tickets_that_add_no_code() -> None:
    roles = roles_text().lower()
    exempt = next((s for s in re.split(r"(?<=[.])\s+", roles) if "adds no code" in s), "")
    assert "skips the tdd worker" in exempt, "## Roles: a ticket that adds no code skips the TDD worker"
    assert "only a ticket that adds no code skips the tdd worker" in exempt, "## Roles: the exemption covers only tickets that add no code"
    assert "acceptance command" in roles and "base" in roles.split("acceptance command", 1)[1].split(".", 1)[0], (
        "## Roles: the exempt ticket's red-first evidence is its acceptance command failing at the base")


def test_build_report_says_when_the_tdd_exemption_was_used() -> None:
    report = section("build").split("**Report** with `/pstack:ketchup`", 1)[1].lower()
    bullet = next((b for b in report.split("\n- ") if "tdd worker" in b), "")
    assert "adds no code" in bullet, "build's Report must name each ticket that skipped the TDD worker because it adds no code"


def test_review_checks_an_exempt_tickets_diff_adds_no_code() -> None:
    review = roles_text().split("**Review.**", 1)[1].split("\n\n", 1)[0].lower()
    assert "adds no code" in review, "## Roles Review: on a TDD-exempt ticket the reviewer checks the diff adds no code"


def test_claude_adapter_runs_the_tdd_worker_as_its_own_native_subagent() -> None:
    native = re.search(r"\*\*Claude native\.\*\*[^\n]*", roles_text()).group(0)
    assert "TDD worker" in native, "Claude native must cover the TDD worker"
    assert "fresh native subagent" in native, "the TDD worker runs as a fresh native subagent"


def test_seed_tdd_worker_defaults_to_another_harness_than_the_builder() -> None:
    rows = seed_rows()
    builder, tdd = rows["builder"], rows["tdd worker"]
    assert tdd[1].split()[0] != builder[1].split()[0], "TDD worker must default to a different harness from the builder"
    assert tdd[1].split()[0] == "claude" or builder[1].split()[0] != "codex", "with a Codex builder the TDD worker target is a Claude model"
    assert builder[1] in tdd[2], "the builder's route is the TDD worker's availability fallback"


def test_setup_shows_the_tdd_default_and_never_edits_existing_routes() -> None:
    bullet = re.search(r"(?ms)^- \*\*Routes, once per machine\.\*\*.*?(?=^1\. )", SKILL.read_text()).group(0)
    assert re.search(r"(?i)ask(s|ing)? the owner", bullet), "setup must ask the owner before writing the seed"
    assert re.search(r"(?i)never edit", bullet), "setup must never edit an existing routes file"


def test_the_builder_tdd_worker_handoff_lives_only_in_roles() -> None:
    t3 = T3_GUIDE.read_text()
    outside = SKILL.read_text().replace(roles_text(), "")
    for phrase in ("one failing test", "expected failure", "writes one test", "delegates tests"):
        assert phrase not in t3, f"T3.md restates the TDD handoff: '{phrase}'"
        assert phrase not in outside, f"SKILL.md restates the TDD handoff outside ## Roles: '{phrase}'"


def roles_sentence(token: str) -> str:
    return next(x for x in re.split(r"(?<=[.])\s+", roles_text()) if token in x)


def test_own_rules_lists_name_the_role_policy() -> None:
    opening = SKILL.read_text().split("# Autopilot", 1)[1].split("\n\n", 2)[1]
    assert "role policy" in opening, "SKILL.md's own-rules paragraph must name the role policy"
    bullet = CLAUDE.read_text().split("- Add a rule to `SKILL.md` only when", 1)[1].split("\n- ", 1)[0]
    assert "role policy" in bullet, "CLAUDE.md's own-rules bullet must name the role policy"


def test_roles_build_report_names_the_route_of_each_attempt() -> None:
    assert re.search(r"report[^.]*each attempt|each attempt[^.]*report", roles_text()), "## Roles: the build report names the route that ran each attempt"


def test_roles_review_route_is_rechosen_on_every_recheck() -> None:
    assert "recheck" in roles_text(), "## Roles: the review route is re-chosen on every recheck"


def test_judge_flag_covers_heavy_review() -> None:
    assert "heavy-review" in roles_sentence("--judge"), "## Roles: --judge must cover heavy-review"


def test_roles_count_ticket_and_pr_fixers_and_name_the_no_escalation_case() -> None:
    roles = roles_text()
    assert re.search(r"ticket[^.]*attempt[^.]*fixer|fixer[^.]*ticket[^.]*attempt", roles), "ticket-review fixers count toward the ticket's attempts"
    assert "five-fixer" in roles or "fixer cap" in roles, "PR fixers count toward the arbiter's five-fixer cap"
    assert "no escalation route" in roles, "## Roles: say what attempt 3 does with no escalation route"
    sentence = roles_sentence("no escalation route")
    assert "same route" in sentence, "## Roles: with no escalation route attempt 3 uses the same route (a fallback is not an attempt)"
    assert "next target" not in sentence, "## Roles: no 'next target' escalation; attempt 3 uses the same route"


def test_t3_recorded_weight_links_to_roles_instead_of_described_above() -> None:
    line = next(x for x in (ROOT / "skills/autopilot/T3.md").read_text().splitlines() if "recorded weight" in x)
    assert "SKILL.md#roles" in line, "T3.md recorded-weight line must link SKILL.md#roles"
    assert "described above" not in line, "T3.md recorded-weight line must not say 'described above'"


def test_adr_0001_says_one_independent_review() -> None:
    text = next((ROOT / "docs" / "adr").glob("0001-*.md")).read_text()
    assert "one independent review" in text, "ADR-0001 must say 'one independent review'"


def test_readme_auto_grill_keeps_arbiter_signoff_and_new_seam() -> None:
    bullet = next(x for x in README.read_text().splitlines() if x.startswith("- `--auto-grill`"))
    assert "arbiter" in bullet and "seam" in bullet, "README --auto-grill: the arbiter signs off drafted answers; a new seam goes to the owner"


ENGINE_DIR = HOME / ".claude/skills/fable-prompt-engine"
GOAL_TEMPLATE_DOCS = ["cli-goal-output", "prompt-patterns", "fable-5-agent-guidance", "examples"]


def engine_dir() -> Path:
    if not (ENGINE_DIR / "SKILL.md").is_file():
        pytest.skip("fable-prompt-engine not installed")
    return ENGINE_DIR


def test_engine_has_no_stop_after_clause() -> None:
    hits = [p.name for p in engine_dir().rglob("*") if p.is_file() and p.suffix in {".md", ".py"}
            and "Stop after" in p.read_text()]
    assert not hits, f"'Stop after' still in {hits}"


@pytest.mark.parametrize("doc", GOAL_TEMPLATE_DOCS)
def test_engine_goal_templates_have_two_exits(doc: str) -> None:
    text = (engine_dir() / "references" / f"{doc}.md").read_text()
    goals = [l.strip() for l in text.splitlines() if l.strip().startswith("/goal ")]
    assert goals, f"{doc}.md has no /goal template line"
    for g in goals:
        assert "EITHER" in g and "OR" in g, f"{doc}.md: template lacks EITHER/OR: {g[:80]}"
        assert re.search(r"about (<[^>]+>|\d+) turns", g), f"{doc}.md: template lacks 'about <N> turns': {g[:80]}"


@pytest.mark.parametrize("token", ["early-stop branch", "permanently false", "closed, named list", "about N"])
def test_engine_checklist_has_the_goal_exit_rules(token: str) -> None:
    text = (engine_dir() / "references" / "cli-goal-output.md").read_text()
    checklist = text[text.index("- [ ]"):]
    assert token in checklist, f"checklist lacks {token!r}"


def test_make_heredoc_launcher_has_two_exits(tmp_path: Path) -> None:
    import subprocess
    script = engine_dir() / "scripts" / "make_heredoc.py"
    src, out = tmp_path / "src.md", tmp_path / "out.md"
    src.write_text("body\n")
    res = subprocess.run(["python3", "-I", str(script), str(src), str(out), "--launcher",
                          "--done-state", "x", "--max-turns", "60"],
                         capture_output=True, text=True, check=True)
    assert "EITHER" in res.stdout and "about 60 turns" in res.stdout
    assert "Stop after" not in res.stdout
    assert "(a) x. The prompt file's checklist is updated. The last message shows a status table for the named items," in res.stdout
    assert "each unfinished named item's current state" in res.stdout


@pytest.mark.parametrize("doc", GOAL_TEMPLATE_DOCS)
def test_engine_goal_templates_branch_a_updates_the_checklist(doc: str) -> None:
    text = (engine_dir() / "references" / f"{doc}.md").read_text()
    goals = [l.strip() for l in text.splitlines() if l.strip().startswith("/goal ")]
    assert goals, f"{doc}.md has no /goal template line"
    for g in goals:
        a = g.partition("EITHER")[2].partition("OR (b)")[0]
        assert "checklist is updated" in a, f"{doc}.md: branch (a) lacks 'checklist is updated': {g[:80]}"


def test_engine_keeps_the_constraint_that_guards_rule() -> None:
    text = (engine_dir() / "references" / "cli-goal-output.md").read_text()
    assert "the constraint that guards it" in text and "no test file modified" in text


def ask_section() -> str:
    text = SKILL.read_text()
    heading = re.search(r"(?m)^## Ask$", text)
    assert heading is not None, "Missing ## Ask section"
    assert heading.start() < text.index("\n## Roles"), "Ask must come before Roles"
    return text[heading.end():].split("\n## ", 1)[0]


TIERS: Final = ("agent", "panel", "returned", "debate", "human")
# The order Ask matches charter lines in, with the arrows adjacent: a swap of two tiers must not match.
TIER_ORDER: Final = re.compile(r"human\s*→\s*debate\s*→\s*returned\s*→\s*panel\s*→\s*agent")


def plan_auto_section() -> str:
    body = section("plan")
    return body[body.index("### `plan --auto`"):]


def test_ask_section_sits_before_roles() -> None:
    ask_section()


def test_decision_list_entry_template_is_defined_once_in_ask() -> None:
    entry = re.compile(r"(?m)^\*\*D<n> ·")
    assert len(entry.findall(SKILL.read_text())) == 1
    assert len(entry.findall(ask_section())) == 1


def test_tier_semantics_are_defined_in_ask_and_plan_auto_points_there() -> None:
    ask, plan_auto = ask_section(), plan_auto_section()
    for tier in TIERS:
        assert f"**{tier}:**" in ask, f"Ask must define the {tier} tier"
        assert f"**{tier}:**" not in plan_auto, f"plan --auto restates the {tier} tier"
    assert "red team" in ask and "red team" not in plan_auto
    assert "Ask" in plan_auto


def test_ask_states_tier_selection_order_and_the_defaults() -> None:
    ask = ask_section()
    assert TIER_ORDER.search(ask), "Ask must give the tier order human → debate → returned → panel → agent"
    assert re.search(r"no line matches[^.]*`agent`", ask)
    assert re.search(r"setup, triage,? (?:or |and )?charter[^.]*`human`", ask)


def build_ask_sites() -> dict[str, str]:
    build = section("build")
    graph = build[step(build, "Ticket-graph check"):step(build, "Build")]
    return {
        "Setup check": step_text(build, "Setup check"),
        "untriaged work": graph[graph.index("untriaged"):graph.index("Check the edges")],
        "missing edges": graph[graph.index("If edges are missing"):],
    }


def test_missing_setup_asks_then_runs_it() -> None:
    setup_check = build_ask_sites()["Setup check"]
    assert re.search(r"\bask:.*\(recommended:", setup_check)
    assert "/autopilot setup" in setup_check


def test_ask_user_question_lives_only_in_ask() -> None:
    text = SKILL.read_text()
    outside = text.replace(ask_section(), "")
    assert "AskUserQuestion" in ask_section()
    assert "AskUserQuestion" not in outside, "every question site must go through Ask"


def test_plan_auto_does_not_restate_tier_mechanics() -> None:
    plan_auto = plan_auto_section()
    for tier in TIERS:
        assert f"**{tier}:**" not in plan_auto
    for mechanic in ("red team", "red-team", "redo ticket", "runner-up", "decision list entry"):
        assert mechanic not in plan_auto, f"plan --auto restates Ask's mechanics: {mechanic}"


def test_ask_states_gstack_spawned_rule_and_recheck() -> None:
    ask = ask_section()
    assert "GSTACK_SESSION_KIND=spawned" in ask
    assert re.search(r"pending[^.]*ask", ask) and re.search(r"re-ask[^.]*auto-pick", ask)


def test_ask_states_the_auto_grill_no_charter_policy() -> None:
    ask = ask_section()
    assert "--auto-grill" in ask
    policy = next((x for x in ask.splitlines() if "no charter" in x and "arbiter" in x), "")
    for case in ("new seam", "ADR", "CLAUDE.md"):
        assert case in policy, f"--auto-grill no-charter policy must name: {case}"
    assert re.search(r"(?:delet|remov)\w*[^.]*(?:command|flag)", policy)
    assert "human" in policy and "arbiter" in policy


def test_flows_points_to_ask_for_unattended_questions() -> None:
    flows = FLOWS.read_text()
    assert "Ask" in flows and "autopilot" in flows
    for tier in TIERS:
        assert f"**{tier}:**" not in flows


def test_t3_returns_asks_and_records_open_entries_without_restating_tiers() -> None:
    t3 = T3_GUIDE.read_text()
    assert re.search(r"(?i)\basks?\b[^.]*return|return[^.]*\basks?\b", t3)
    assert "human-tier" in t3 or "human tier" in t3
    assert "entry" in t3.lower()
    for tier in TIERS:
        assert f"**{tier}:**" not in t3


def test_every_ask_call_site_carries_a_recommended_answer() -> None:
    for line in SKILL.read_text().splitlines():
        if re.search(r"\bask:", line):
            assert "(recommended:" in line, f"ask without a recommended answer: {line.strip()[:80]}"


def test_build_has_three_ask_call_sites_by_step_name() -> None:
    for name, text in build_ask_sites().items():
        assert re.search(r"\bask:", text), f"build's {name} must be an ask"


def test_verify_skill_check_refreshes_without_asking() -> None:
    # verify-lifecycle (PR #8) made a stale verify skill refresh without a question,
    # superseding the ask-module spec's stale-map ask.
    assert not re.search(r"\bask:", step_text(section("build"), "Verify-skill check"))


def test_run_leaves_build_questions_to_ask() -> None:
    run = section("run")
    questions = step_text(run, "No questions mid-run")
    assert "setup, untriaged work, missing edges" not in questions
    assert "ask" in questions
    assert "The run never asks with AskUserQuestion" not in run


def test_run_unit_briefs_say_unattended() -> None:
    delegate = step_text(section("run"), "Delegate one unit per fresh subagent")
    assert "unattended" in delegate, "run's unit briefs must say unattended"


# --- ask-module 03: the decision list is one defined thing, written by producers, read back by run ---

KIND = re.compile(r"\bhuman\b|\breturned\b|hard[- ]stop", re.I)
POINTS_TO_ASK = re.compile(r"\]\(#ask\)|\bAsk\b")
DEFINES = re.compile(r"status comment|lives? (in|on)|one comment per|\bformat\b|D<n>", re.I)


def decision_list_sentences() -> list[str]:
    outside = SKILL.read_text().replace(ask_section(), "")
    sentences = re.split(r"(?<=[.!?])\s+|\n", outside)
    return [s for s in sentences if re.search(r"decision list", s, re.I)]


def test_decision_list_is_defined_only_in_ask() -> None:
    # Per sentence mentioning "decision list" outside Ask: it must point at Ask or name an
    # entry kind (so it says what goes on the list, not what the list is), and must not
    # carry a location or format word. Sentence-level keeps neighbouring prose from masking a bad mention.
    sentences = decision_list_sentences()
    assert sentences, "expected producers to mention the decision list"
    for s in sentences:
        assert POINTS_TO_ASK.search(s) or KIND.search(s), f"names neither Ask nor a kind: {s}"
        assert not DEFINES.search(s), f"defines location or format outside Ask: {s}"


def test_reload_state_reads_replies_on_open_entries_every_turn() -> None:
    text = step_text(section("run"), "Reload state")
    assert re.search(r"repl(y|ies)", text) and re.search(r"open (decision|entr)", text)
    assert "settled d" in text, "an answer settles the entry with `Settled D<n>`"
    assert "✗" in text and "👍" in text and "redo" in text, "✗/👍 on a returned entry moves or closes its redo ticket"
    assert re.search(r"unreadable|can't (be )?read|cannot (be )?read", text) and "open" in text
    assert "free text" in text, "pre-format entries are read as free text"


def test_first_turn_no_longer_processes_returns() -> None:
    text = step_text(section("run"), "First turn")
    assert "process returns" not in text and "marked ✗" not in text


def kinds_in_order(text: str) -> bool:
    pos = [re.search(p, text) for p in (r"\bhuman\b", r"hard[- ]stop", r"\breturn")]
    return all(pos) and pos[0].start() < pos[1].start() < pos[2].start()


def test_closing_list_and_build_report_are_the_open_entries_by_kind() -> None:
    stop = step_text(section("run"), "Stop")
    closing = stop[stop.index("closing list"):]
    assert re.search(r"open entr", closing) and kinds_in_order(closing)
    assert "owner" in closing and "acceptance" in stop, "owner checks still come from acceptance.json"
    report = step_text(section("build"), "Report")
    assert re.search(r"open entr", report) and kinds_in_order(report)


ARBITER_BOLD = re.compile(r"\*\*(?:The arbiter|Arbiter)\*\*")


def arbiter_definition() -> str:
    paragraph = next((p for p in ask_section().split("\n\n") if ARBITER_BOLD.search(p)), None)
    assert paragraph is not None, "Ask must hold the arbiter's bold definition"
    return paragraph.lower()


def test_arbiter_is_defined_once_in_ask_with_its_interface() -> None:
    assert len(ARBITER_BOLD.findall(SKILL.read_text())) == 1, "the arbiter's bold definition appears once, in Ask"
    definition = arbiter_definition()
    for part in ("question", "options", "recommended", "evidence", "reasoning", "reason", "confidence", "high", "low", "human"):
        assert part in definition, f"the arbiter's interface must mention {part}"
    assert re.search(r"hard[- ]to[- ]reverse", definition), "low confidence on a hard-to-reverse decision becomes a human ask"


def test_build_plan_and_run_name_the_arbiter_at_their_call_sites() -> None:
    for name in ("build", "plan", "run"):
        assert "arbiter" in section(name).lower(), f"{name} must name the arbiter at its call site"
    build = section("build").lower()
    for word in ("continue", "park", "scrap", "scrap rule"):
        assert word in build, f"build's arbiter keeps {word}"
    assert re.search(r"\b5\b\**\s+fixer", build), "build keeps the 5-fixer cap"


def test_t3_disputed_findings_go_to_the_arbiter_with_uphold_or_dismiss() -> None:
    lines = [l.lower() for l in T3_GUIDE.read_text().splitlines() if "disputed" in l.lower()]
    assert lines, "T3.md must say what happens to a disputed finding"
    assert any("arbiter" in l and "uphold" in l and "dismiss" in l for l in lines), "T3.md's disputed-finding line names the arbiter with uphold and dismiss"


def test_glossary_matches_the_arbiter_interface_and_defines_ask_terms() -> None:
    entry = glossary_entry("Arbiter").lower()
    assert "confidence" in entry and "caller" in entry, "the Arbiter entry states confidence and its callers"
    text = (ROOT / "GLOSSARY.md").read_text()
    for term in ("Ask", "Attended", "Unattended", "Autonomy tier", "Decision list"):
        assert re.search(rf"\*\*[^*\n]*{term}[^*\n]*\*\*", text), f"GLOSSARY.md must define {term}"


def test_adr_records_the_arbiter_as_one_interface() -> None:
    adrs = sorted((ROOT / "docs" / "adr").glob("0003-*.md"))
    assert adrs, "docs/adr/0003-*.md must exist"
    body = adrs[0].read_text().lower()
    assert "arbiter" in body and "one interface" in body, "ADR-0003 says the arbiter is one interface"
    assert "reopen" in body and "route" in body, "ADR-0003 says when to reopen it"
    assert re.search(r"all seven callers", body), "ADR-0003 says the one arbiter route covers all seven callers (the debate is the seventh)"
    assert "six callers" not in body, "ADR-0003 no longer says six callers"


# ask-module 05 (D1): Ask replaces the separate arbiter and charter-and-panel entries.
def test_own_rules_lists_name_ask_in_place_of_arbiter_and_panel() -> None:
    intro = next(p for p in SKILL.read_text().split("\n\n") if p.startswith("A thin sequencer"))
    bullet = CLAUDE.read_text().split("- Add a rule to `SKILL.md` only when", 1)[1].split("\n- ", 1)[0]
    assert "**Ask**" in intro, "SKILL.md's own-rules list must name **Ask**"
    assert "no pack decides who answers" in intro, "SKILL.md must say why Ask is autopilot's own"
    assert "Ask" in bullet, "CLAUDE.md's own-rules list must name Ask"
    for text, where in ((intro, "SKILL.md"), (bullet, "CLAUDE.md")):
        assert "the **arbiter**, " not in text and "the arbiter (build fix loop" not in text, f"{where} still lists the arbiter separately"
        assert "**charter** and **panel**" not in text and "the charter and panel (" not in text, f"{where} still lists charter and panel separately"


def prose_sentences(text: str) -> list[str]:
    """Lowercased sentences of a text with its whitespace normalised."""
    return re.split(r"(?<=[.!?])\s+", " ".join(text.lower().split()))


def test_with_no_charter_the_size_alone_selects_the_tier_with_the_default_gate_list() -> None:
    sentences = prose_sentences(ask_section())
    rule = re.compile(
        r"with no charter, outside `--auto-grill`, no line matches, so the size alone selects the tier, "
        r"and the gated row above is the default gate list\."
    )
    assert any(rule.fullmatch(s) for s in sentences), (
        "Ask must say, in one sentence: with no charter, outside `--auto-grill`, no line matches, so the size alone selects the tier, "
        "and the Gated row above is the default gate list"
    )
    stale = [s for s in sentences if re.search(r"every unattended question[^.]*`human`", s) or "tier stays `human`" in s]
    assert not stale, f"Ask must not say that with no charter every unattended question is `human`: {stale[0]}"


def test_no_live_text_sends_every_no_charter_question_to_the_owner() -> None:
    old_rule = re.compile(
        r"no charter[^.]*(?:every|each) (?:unattended )?(?:question|decision)[^.]*(?:`human`|waits on you|human entry)"
        r"|human entry[^.]*for each decision"
        r"|no charter[^.]*waits on you[^.]*every unattended question"
    )
    for path in (SKILL, T3_GUIDE, README, ROOT / "GLOSSARY.md", FLOWS, *sorted((ROOT / "docs").glob("*.md"))):
        hit = next((s for s in prose_sentences(path.read_text()) if old_rule.search(s)), None)
        assert hit is None, f"{path.name} still sends every no-charter question to the owner; the size alone selects the tier: {hit}"


def test_plan_approvals_follow_their_sizes_with_no_charter_too() -> None:
    paragraph = next((p for p in ask_section().split("\n\n") if p.startswith("**Plan approvals.**")), None)
    assert paragraph is not None, "Ask must hold the paragraph '**Plan approvals.**'"
    rule = re.compile(r"with no charter they follow their sizes too: there are no pins, so the size alone answers\.")
    assert any(
        rule.fullmatch(s) for s in prose_sentences(paragraph)
    ), "**Plan approvals** must say: with no charter they follow their sizes too: there are no pins, so the size alone answers."


def test_with_no_charter_the_default_escalate_line_applies_at_every_caller() -> None:
    sentences = prose_sentences(arbiter_definition())
    rule = re.compile(r"with no charter, the charter template's default `escalate` line applies, so the same ruling is a human ask\.")
    assert any(
        rule.fullmatch(s) for s in sentences
    ), "the arbiter paragraph must say: with no charter, the charter template's default `escalate` line applies, so the same ruling is a human ask."
    assert any(
        re.search(r"`escalate` rule turns a low-confidence ruling on a hard[- ]to[- ]reverse decision into a human ask", s) for s in sentences
    ), "the arbiter paragraph must keep: the charter's `escalate` rule turns a low-confidence ruling on a hard-to-reverse decision into a human ask"


def test_no_live_text_says_no_ruling_escalates_with_no_charter() -> None:
    old_rule = re.compile(r"no charter[^.]*(?:no `escalate` line|no ruling escalates|(?:never|not) escalates?|nothing escalates)")
    for path in (SKILL, T3_GUIDE, README, ROOT / "GLOSSARY.md", FLOWS, *sorted((ROOT / "docs").glob("*.md"))):
        hit = next((s for s in prose_sentences(path.read_text()) if old_rule.search(s) or "no ruling escalates" in s), None)
        assert hit is None, f"{path.name} still says no ruling escalates with no charter; the default `escalate` line applies: {hit}"


def test_sizing_runs_first_for_every_unattended_ask_except_a_pending_gstack_gate_item() -> None:
    rule = re.compile(r"sizing runs first, for every unattended ask except a pending gstack gate item\.")
    hits = [s for s in re.split(r"(?<=[.!?])\s+|\n", sizing_text().lower()) if rule.fullmatch(" ".join(s.split()))]
    assert len(hits) == 1, (
        "the Sizing block must say, in exactly one sentence: sizing runs first, for every unattended ask except a pending gstack gate item "
        f"(found {len(hits)})"
    )


def test_each_pending_gstack_gate_item_is_a_human_ask_with_or_without_a_charter_and_is_never_sized() -> None:
    sentences = prose_sentences(ask_section())
    rule = re.compile(
        r"turn each pending item into a `human` ask, with or without a charter and whatever the charter's autonomy lines say; it is never sized\."
    )
    hits = [s for s in sentences if rule.fullmatch(s)]
    assert len(hits) == 1, (
        "Ask must say, in exactly one sentence: turn each pending item into a `human` ask, with or without a charter "
        f"and whatever the charter's autonomy lines say; it is never sized (found {len(hits)})"
    )
    sized = [
        s for s in sentences
        if "pending" in s and re.search(r"\b(?:is|are) (?:sized|an? `?(?:agent|panel|debate)`? ask)\b", s)
    ]
    assert not sized, f"Ask must not say a pending gate item is sized or is an agent, panel or debate ask: {sized[0]}"


def test_only_gstacks_auto_picks_are_re_asked_and_sized() -> None:
    rule = re.compile(
        r"each auto-pick on a topic the charter puts above `agent` is re-asked, sized like any other ask; with no charter, the auto-picks stand\."
    )
    hits = [s for s in prose_sentences(ask_section()) if rule.fullmatch(s)]
    assert len(hits) == 1, (
        "Ask must say, in exactly one sentence: each auto-pick on a topic the charter puts above `agent` is re-asked, "
        f"sized like any other ask; with no charter, the auto-picks stand (found {len(hits)})"
    )


def test_an_entry_reporting_a_hard_stop_parked_work_or_a_pending_gstack_gate_item_carries_size_n_a() -> None:
    prose = re.sub(r"```.*?```", "", ask_section().lower(), flags=re.S)
    sentences = re.split(r"(?<=[.!?])\s+|\n", prose)
    rule = re.compile(
        r"an entry that reports a hard stop, parked work or a pending gstack gate item carries no decision to size, "
        r"so its line reads `size: n/a \(<reason>\)`\."
    )
    hits = [s for s in sentences if rule.fullmatch(" ".join(s.split()))]
    assert len(hits) == 1, (
        "Ask must say, in exactly one sentence: an entry that reports a hard stop, parked work or a pending gstack gate item "
        f"carries no decision to size, so its line reads `size: n/a (<reason>)` (found {len(hits)})"
    )


def test_the_panels_red_team_names_the_charter_criterion_at_risk_only_when_there_is_a_charter() -> None:
    sentences = bullet_sentences("panel")
    assert any(
        re.search(r"a concrete way the recommendation fails, and, when there is a charter, the charter criterion at risk", s, re.I)
        for s in sentences
    ), "the panel bullet must say the red team gives a concrete way the recommendation fails, and, when there is a charter, the charter criterion at risk"
    bare = [s for s in sentences if "charter criterion at risk" in s.lower() and "when there is a charter" not in s.lower()]
    assert not bare, f"the charter criterion at risk is named only when there is a charter: {bare[0]}"


# --- decision-sizing 01: a sizer sizes every unattended ask, and the size selects the tier ---

SIZES: Final = ("Gated", "Large", "Medium", "Small")


def sizing_rows() -> dict[str, str]:
    """Row line (lowercased) of each size in Ask's **Sizing** table."""
    ask = ask_section()
    assert ask.count("**Sizing**") == 1, "Ask must open a **Sizing** block (once, inside Ask)"
    assert SKILL.read_text().count("**Sizing**") == 1, "the **Sizing** label belongs to Ask only"
    block = ask[ask.index("**Sizing**"):]
    rows = {}
    for size in SIZES:
        row = next((l for l in block.splitlines() if l.startswith(f"| **{size}** |")), None)
        assert row is not None, f"Ask's Sizing table needs a row starting '| **{size}** |'"
        rows[size] = row.lower()
    return rows


def sizer_paragraph() -> str:
    paragraph = next((p for p in ask_section().split("\n\n") if p.startswith("**The sizer**")), None)
    assert paragraph is not None, "Ask must hold a paragraph starting '**The sizer**'"
    return paragraph.lower()


SIZE_TESTS: Final = {
    "Gated": ("money movement", "live data", "a deploy", "secrets", r"\bauth\b", "a public contract used outside the repo"),
    "Large": ("persisted data shape", "a seam another region builds on", r"three or more tickets or later decisions depend on it"),
    "Medium": ("one named seam", r"one ticket.s redo"),
    "Small": ("naming", "file layout", "a library already in the stack"),
}


def test_ask_defines_the_four_sizes_with_their_tests() -> None:
    rows = sizing_rows()
    for size, items in SIZE_TESTS.items():
        cells = rows[size].split("|")
        assert len(cells) >= 5, f"{size} row needs Size, Test and Tier columns: {rows[size]}"
        test_column = cells[2]
        for item in items:
            assert re.search(item, test_column), f"{size}'s Test column must name: {item}"
    assert re.search(
        r"sits behind one named seam, and a wrong answer costs one ticket.s redo", rows["Medium"].split("|")[2]
    ), "Medium's Test must need both: behind one named seam AND a wrong answer costing one ticket's redo (not 'or')"
    assert "adds or changes a seam another region builds on" in rows["Large"].split("|")[2], (
        "Large's Test must name a seam another region builds on being added or changed"
    )


def sizing_text() -> str:
    """The Sizing block: from its label to the sizer paragraph, or to the end of Ask if that is absent."""
    ask = ask_section()
    block = ask[ask.index("**Sizing**"):]
    return block.split("**The sizer**", 1)[0]


def test_size_selects_the_tier_and_large_selects_the_debate_tier() -> None:
    rows = sizing_rows()
    for size, tier in (("Gated", "human"), ("Large", "debate"), ("Medium", "panel"), ("Small", "agent")):
        assert re.findall(r"`(\w+)`", rows[size].split("|")[3]) == [tier], (
            f"{size}'s Tier column must hold exactly one backticked tier, `{tier}`"
        )
    prose = [
        s for s in re.split(r"(?<=[.!?])\s+|\n", sizing_text().lower())
        if not s.lstrip().startswith("|")
    ]
    waiting = [s for s in prose if "large" in s and ("`human`" in s or "until ticket" in s)]
    assert not waiting, f"the Sizing block must not say Large waits for the owner or for a ticket: {waiting}"
    assert "never go to the owner by default" in ask_section().lower(), "**Plan approvals** keeps: never go to the owner by default"
    live = {
        "Ask": ask_section(),
        "GLOSSARY.md": (ROOT / "GLOSSARY.md").read_text(),
        "README.md": README.read_text(),
        "docs/how-it-works.md": (ROOT / "docs" / "how-it-works.md").read_text(),
    }
    for name, text in live.items():
        assert not re.search(r"\bticket 0\d\b", text.lower()), f"{name} names a ticket number as a dependency"


def test_sizing_runs_first_for_every_unattended_ask() -> None:
    first = [
        s for s in re.split(r"(?<=[.!?])\s+|\n", sizing_text())
        if re.search(r"[Ss]izing runs first", s) and "every unattended ask" in s
    ]
    assert first, "the Sizing block must say 'sizing runs first' for 'every unattended ask'"
    ask = ask_section()
    for marker in ("- **agent:**", "match the question against the charter"):
        assert marker in ask, f"Ask must still hold its tier-selection text: {marker}"
        assert ask.index("**Sizing**") < ask.index(marker), f"the Sizing block must come before: {marker}"


def test_sizer_is_a_fresh_delegate_on_the_arbiter_route_as_a_second_role() -> None:
    sizer = sizer_paragraph()
    assert SKILL.read_text().count("**The sizer**") == 1, "the sizer's bold definition appears once, in Ask"
    for phrase in ("fresh delegate", "arbiter route", "own brief", "second role"):
        assert phrase in sizer, f"the sizer paragraph must say: {phrase}"
    assert re.search(
        r"interface[^.]*unchanged|not a change to the arbiter.s interface|does not change the arbiter.s interface", sizer
    ), "the sizer paragraph must say the arbiter's interface is unchanged"
    assert "**the arbiter**" not in sizer and "**arbiter**" not in sizer, "the sizer paragraph must not define the arbiter"
    assert len(ARBITER_BOLD.findall(SKILL.read_text())) == 1, "the arbiter's bold definition stays single"


def test_sizer_gets_the_evidence_never_the_askers_reasoning_and_returns_size_clause_citation() -> None:
    sizer = sizer_paragraph()
    for phrase in ("the question", "the options", "tickets and decisions that cite the question", "one size", "clause that fired", "file, ticket or decision"):
        assert phrase in sizer, f"the sizer paragraph must say: {phrase}"
    assert re.search(r"never receives[^.]*reasoning", sizer), "the sizer never receives the asker's reasoning"
    assert re.search(r"never receives[^.]*(recommended|suggested) size", sizer), "the sizer never receives the asker's recommended size"


def test_where_two_clauses_fire_the_larger_size_wins() -> None:
    ties = [
        s for s in re.split(r"(?<=[.!?])\s+|\n", sizer_paragraph())
        if "two clauses fire" in s and "larger size wins" in s
    ]
    assert ties, "the sizer paragraph must say: where two clauses fire, the larger size wins"


def test_a_question_no_clause_can_be_checked_for_is_unsizable_and_treated_as_large() -> None:
    unsizable = [
        s for s in re.split(r"(?<=[.!?])\s+|\n", sizer_paragraph())
        if "no clause can be checked" in s and "`unsizable`" in s and "treated as large" in s
    ]
    assert unsizable, "the sizer paragraph must say: if no clause can be checked it returns `unsizable`, treated as Large"


def test_a_charter_line_is_a_pin_and_the_stricter_of_line_and_size_wins() -> None:
    ask = ask_section().lower()
    sentences = re.split(r"(?<=[.!?])\s+|\n", ask)
    assert any("by topic" in s and "line" in s for s in sentences), "Ask must say a charter Autonomy line matches by topic"
    at = next(
        (i for i, s in enumerate(sentences) if "stricter of" in s and re.search(r"line.s tier", s) and re.search(r"size.s tier", s)),
        None,
    )
    assert at is not None, "Ask must say the effective tier is the stricter of the line's tier and the size's tier"
    assert any(TIER_ORDER.search(s) for s in sentences[max(at - 1, 0):at + 2]), (
        "the order human → debate → returned → panel → agent must sit with the stricter-of sentence"
    )
    assert re.search(r"\bpins?\b", ask), "Ask must describe the charter line as a pin"


def test_auto_grill_is_sized_and_recorded_but_keeps_its_own_rules() -> None:
    ask = ask_section().lower()
    sentences = re.split(r"(?<=[.!?])\s+|\n", ask)
    keeps = re.compile(r"own rules|does not change who answers|doesn.t change who answers")
    assert any(
        "--auto-grill" in s and "siz" in " ".join(sentences[i:i + 2]) and keeps.search(" ".join(sentences[i:i + 2]))
        for i, s in enumerate(sentences)
    ), "Ask must say --auto-grill is sized and its size recorded, but the size does not change who answers (its own rules stand)"
    limited = [s for s in sentences if "--auto-grill" in s and re.search(r"does(?: not|n.t) change who answers", s)]
    assert limited and all("outside `plan --auto`" in s for s in limited), (
        "the --auto-grill 'does not change who answers' sentence must say 'outside `plan --auto`', where it would contradict 'The size selects the tier'"
    )
    policy = next((p for p in ask.split("\n\n") if "--auto-grill" in p and "arbiter approves" in p), None)
    assert policy is not None, "Ask must keep the --auto-grill policy paragraph (the arbiter approves)"
    assert "new seam always goes to the human" in policy, "the --auto-grill paragraph keeps: a new seam always goes to the human"


SIZE_LINE: Final = "`size: <size> (<clause>; <citation>)`"
RECORD_PLACES: Final = (r"\badr\b", r"\bglossary\b", r"\bbuild report\b", r"\bentry\b|\bdecision list\b")


def test_ask_adds_the_size_line_wherever_it_records_an_answer() -> None:
    prose = re.sub(r"```.*?```", "", ask_section().lower(), flags=re.S)
    sentences = re.split(r"(?<=[.!?])\s+|\n", prose)
    lines = [s for s in sentences if SIZE_LINE in s and "record" in s]
    assert lines, f"Ask must have a sentence with {SIZE_LINE} and 'record' outside the entry template"
    placed = [p for p in RECORD_PLACES if any(re.search(p, s) for s in lines)]
    assert len(placed) >= 3, f"the size-line sentence must name at least three places an answer is recorded (ADR, glossary, build report, entry); found {len(placed)}"


def test_the_decision_list_entry_template_carries_the_size_line() -> None:
    template = next((b for b in re.findall(r"```[^\n]*\n(.*?)```", ask_section(), flags=re.S) if "**D<n> ·" in b), None)
    assert template is not None, "Ask must hold the decision-list entry template in a fenced block"
    lines = template.splitlines()
    first = next(i for i, l in enumerate(lines) if l.startswith("**D<n> ·"))
    reply = next(i for i, l in enumerate(lines) if l.startswith("Reply 👍"))
    size = [i for i, l in enumerate(lines) if l.startswith("size: <size> (<clause>; <citation>)")]
    assert size, "the entry template needs its own line starting 'size: <size> (<clause>; <citation>)'"
    assert first < size[0] < reply, "the size line sits after the **D<n> · line and before the Reply 👍 line"
    recommended = next(i for i, l in enumerate(lines) if l.startswith("➡️"))
    debated = [i for i, l in enumerate(lines) if l.startswith("<!-- debated")]
    assert debated, "the entry template needs a comment line starting '<!-- debated'"
    assert recommended < debated[0] < size[0], "the '<!-- debated' line sits after the ➡️ recommendation line and before the size line"
    note = lines[debated[0]].lower()
    assert note.rstrip().endswith("-->"), "the '<!-- debated' line must close its comment"
    assert re.search(r"\bsurviving objection\b[^.]*\bquoted\b[^.]*\bevery dismissed objection\b[^.]*\breason\b", note), (
        "the '<!-- debated' line must say the surviving objection is quoted and every dismissed objection listed with its reason"
    )


def test_the_seam_check_takes_the_size_of_its_seams() -> None:
    sentences = re.split(r"(?<=[.!?])\s+|\n", ask_section().lower())
    needed = ("seam check", "size of its seams")
    assert any(
        all(n in s for n in needed)
        and re.search(r"new seam another region builds on[^,.]*? is large", s)
        and re.search(r"existing seam is small", s)
        for s in sentences
    ), (
        "Ask must say, in one sentence, the seam check takes the size of its seams: a new seam another region builds on is Large, an existing seam is Small"
    )
    assert any("sized like any other ask" in s and "owner by default" in s for s in sentences), (
        "Ask must say plan approvals are sized like any other ask and never go to the owner by default"
    )


def test_a_new_seam_under_plan_auto_is_sized_like_any_other_question() -> None:
    assert re.search(r"`plan --auto` overrides this in \[Ask\]", section("plan")), (
        "plan's **Decide** step must still say `plan --auto` overrides the new-seam rule in Ask"
    )
    sentences = re.split(r"(?<=[.!?])\s+|\n", ask_section().lower())
    stale = [s for s in sentences if "new seam" in s and ("if no line matches" in s or "`panel`" in s)]
    assert not stale, f"Ask still says a new seam follows its charter line or defaults to `panel`: {stale[0][:90]}"
    tier = [s for s in sentences if "`plan --auto`" in s and "new seam" in s and "stricter" in s and "size" in s]
    assert tier, "Ask must say that under `plan --auto` a new seam is sized like any other question: the stricter of its size and its matching charter line answers"
    large = [
        s for s in sentences
        if re.search(r"new seam another region builds on[^,.]*? is large", s) and "seam check" not in s
    ]
    assert large, "Ask must say, outside the seam-check sentence, that a new seam another region builds on is Large"


def test_with_no_matching_line_the_agent_tier_is_used_and_the_size_decides_alone() -> None:
    sentences = re.split(r"(?<=[.!?])\s+|\n", ask_section().lower())
    assert any(
        "if no line matches" in s and "use `agent`" in s and "the size decides alone" in s for s in sentences
    ), "Ask must say: if no line matches, use `agent`, so the size decides alone"


def test_the_slicing_approval_is_medium_by_rule_and_the_dependents_clause_does_not_fire() -> None:
    sentences = re.split(r"(?<=[.!?])\s+|\n", ask_section().lower())
    assert any(all(n in s for n in ("slicing approval", "medium", "by rule")) for s in sentences), (
        "Ask must say the slicing approval is Medium by rule"
    )
    assert any(all(n in s for n in ("red-team", "granularity", "blocking edges", "published")) for s in sentences), (
        "Ask must say the panel red-teams the granularity and the blocking edges, and the tickets are published on its answer"
    )
    assert any(
        "dependents clause" in s and "does not fire" in s and ("tickets a slicing produces" in s or "tickets that rely on" in s)
        for s in sentences
    ), "Ask must say the dependents clause counts tickets that rely on a decision, not the tickets a slicing produces, so it does not fire for the slicing approval"


def test_plan_auto_says_ask_sizes_its_asks_and_does_not_restate_the_sizes() -> None:
    plan_auto = plan_auto_section().lower()
    sentences = re.split(r"(?<=[.!?])\s+|\n", plan_auto)
    assert any(
        "seam check" in s and "slicing approval" in s and "[ask](#ask)" in s and re.search(r"\bsiz(?:es|ed|ing)\b", s)
        for s in sentences
    ), "plan --auto must say its seam check and slicing approval go through [Ask](#ask), which sizes them"
    for mechanic in ("**sizing**", "| **gated**", "the sizer", "unsizable", "larger size wins"):
        assert mechanic not in plan_auto, f"plan --auto restates Ask's sizing mechanics: {mechanic}"


def defined_entry(term: str) -> str:
    assert f"**{term}**" in (ROOT / "GLOSSARY.md").read_text(), f"GLOSSARY.md must define {term}"
    return glossary_entry(term).lower()


def test_glossary_defines_decision_size_sizer_and_gate() -> None:
    size = defined_entry("Decision size")
    for name in ("gated", "large", "medium", "small"):
        assert name in size, f"Decision size must name {name}"
    assert "wrong answer" in size, "Decision size is by what a wrong answer costs"
    assert re.search(r"selects? the tier", size), "Decision size says the size selects the tier"
    sizer = defined_entry("Sizer")
    assert "arbiter" in sizer and "route" in sizer, "Sizer is on the arbiter's route"
    assert "second role" in sizer, "Sizer is a second role"
    assert re.search(r"never receives[^.]*reasoning|without the asker.s reasoning", sizer), "Sizer never receives the asker's reasoning"
    gate = defined_entry("Gate")
    for phrase in ("money movement", "live data", "a deploy", "secrets", "auth", "a public contract used outside the repo"):
        assert phrase in gate, f"Gate must name {phrase}"
    assert "gated" in gate, "a gate makes the decision Gated"


def test_glossary_ask_and_autonomy_tier_say_the_size_selects_the_tier_first() -> None:
    ask = defined_entry("Ask")
    assert "size" in ask and "autonomy tier" in ask, "Ask's entry names the decision's size and the charter's Autonomy tier"
    assert ask.index("size") < ask.index("autonomy tier"), "Ask's entry puts the size before the Autonomy tier"
    assert re.search(r"size first|sizing runs first|sized first", ask), "Ask's entry must say the size comes first"
    tier = defined_entry("Autonomy tier")
    assert "size" in tier and "stricter" in tier, "Autonomy tier says the size's tier can be stricter than the line's"
    assert re.search(r"\bpins?\b", tier), "Autonomy tier says a charter line pins a topic's tier"
    for name in ("agent", "panel", "returned", "human"):
        assert f"`{name}`" in tier, f"Autonomy tier still lists `{name}`"
    assert re.search(r"`agent`,\s*`panel`,\s*`returned`,\s*`debate`,?\s*(?:or\s*)?`human`", tier), (
        "Autonomy tier lists `agent`, `panel`, `returned`, `debate` and `human`, in that order"
    )


def test_own_rules_lists_and_roles_name_the_sizer() -> None:
    text = SKILL.read_text()
    intro = next(p for p in text.split("\n\n") if p.startswith("A thin sequencer")).lower()
    bullet = CLAUDE.read_text().split("- Add a rule to `SKILL.md` only when", 1)[1].split("\n- ", 1)[0].lower()
    for where, own_rules in (("SKILL.md's own-rules list", intro), ("CLAUDE.md's own-rules list", bullet)):
        assert "the sizer" in own_rules or "decision size" in own_rules, f"{where} must name the sizer or decision size under Ask"
    roles = text.split("\n## Roles", 1)[1].split("\n## ", 1)[0]
    sentences = re.split(r"(?<=[.!?])\s+|\n", roles.lower())
    assert any("arbiter" in s and "sizer" in s for s in sentences), "## Roles must say the arbiter route also serves the sizer"


def test_sizing_says_it_is_autopilots_own_because_no_pack_sizes_a_decision() -> None:
    sentences = re.split(r"(?<=[.!?])\s+|\n", sizing_text().lower())
    assert any(
        "no pack sizes a decision" in s and re.search(r"autopilot.s own", s) for s in sentences
    ), "the Sizing block must say it is autopilot's own because no pack sizes a decision"


def test_how_it_works_ask_section_says_a_sizer_sizes_each_decision_first() -> None:
    docs = (ROOT / "docs" / "how-it-works.md").read_text()
    heading = "### Who answers a question when you're away (Ask)"
    assert heading in docs, f"docs/how-it-works.md must keep the section {heading}"
    body = re.split(r"\n#{2,3} ", docs.split(heading, 1)[1], maxsplit=1)[0].lower()
    for word in ("sizer", "gated", "large", "medium", "small", "stricter", "pin"):
        assert word in body, f"the Ask section of how-it-works must mention: {word}"
    for tier in TIERS:
        assert re.search(rf"(?m)^\| {tier} \|", body), f"the Ask section keeps its tier table row for {tier}"
    rows = re.findall(rf"(?m)^\| ({'|'.join(TIERS)}) \|", body)
    assert rows == ["agent", "panel", "returned", "debate", "human"], (
        f"the Ask section's tier table rows must run agent, panel, returned, debate, human; found {rows}"
    )
    debate_row = next(l for l in body.splitlines() if l.startswith("| debate |"))
    who = debate_row.split("|")[2]
    assert "cynic" in who, f"the debate row's 'Who decides' cell must mention the cynics: {debate_row}"
    assert re.search(r"\b(?:no|without) consensus\b", who) and re.search(r"\byou\b", who), (
        f"the debate row must say that with no consensus the question reaches you: {debate_row}"
    )
    for mechanic in ("unsizable", "larger size wins", "second role"):
        assert mechanic not in body, f"how-it-works restates Ask's sizer mechanics: {mechanic}"


def test_how_it_works_ask_section_says_gated_always_waits_large_waits_only_without_consensus_and_with_no_charter_the_size_alone_decides() -> None:
    body = ask_docs_body()
    sentences = re.split(r"(?<=[.!?])\s+", " ".join(body.split("\n\n", 2)[1].split()))
    all_sentences = [s for p in body.split("\n\n") for s in re.split(r"(?<=[.!?])\s+", " ".join(p.split()))]
    stale = [s for s in all_sentences if "for now" in s or "like gated" in s]
    assert not stale, f"the interim 'for now Large waits on you, like Gated' must go: {stale[0][:90]}"
    assert any(re.search(r"\bgated\b[^.]*\balways\b[^.]*\bwaits?\b", s) for s in sentences), (
        "the intro must say Gated always waits on you"
    )
    large = [s for s in sentences if re.search(r"\blarge\b[^.]*\bdebated\b[^.]*\bwithout consensus\b", s)]
    assert large, "the intro must say Large is debated and waits only when the debate ends without consensus"
    assert "only" in large[0] and not re.search(r"\bwaits? on you\b", large[0].split("only", 1)[0]), (
        f"Large waits only when the debate ends without consensus, not always like Gated: {large[0]}"
    )
    assert "with a charter" not in large[0], f"Large waits only without consensus with or without a charter: {large[0]}"
    rule = re.compile(r"with no charter nothing is pinned, so the size alone decides and the kinds listed above are the default gate list\.")
    assert any(
        rule.fullmatch(s) for s in sentences
    ), "the intro must say: with no charter nothing is pinned, so the size alone decides and the kinds listed above are the default gate list."
    waiting = [s for s in all_sentences if re.search(r"\bwith no charter\b[^.]*\bwaits on you\b", s)]
    assert not waiting, f"with no charter the size alone decides; nothing waits on you by default: {waiting[0]}"
    assert not re.search(r"\bticket \d", body), "the Ask section must not name a ticket number"
    assert_says(
        ask_docs_raw(),
        lambda s: s.startswith("A Gated decision"),
        "A Gated decision always waits on you, with a recommendation the panel prepared or, after a re-size, the answer as built.",
        "how-it-works must say a Gated decision always waits on you, with a recommendation the panel prepared or, after a re-size, the answer as built",
    )


def ask_docs_raw() -> str:
    """The how-it-works Ask section with its original case (ask_docs_body lowercases)."""
    docs = (ROOT / "docs" / "how-it-works.md").read_text()
    heading = "### Who answers a question when you're away (Ask)"
    assert heading in docs, f"docs/how-it-works.md must keep the section {heading}"
    return re.split(r"\n#{2,3} ", docs.split(heading, 1)[1], maxsplit=1)[0]


def assert_says(text: str, locator, target: str, message: str) -> None:
    """Exactly one sentence of `text` matches `locator`, and that whole sentence is `target` (case kept)."""
    sentences = re.split(r"(?<=[.!?])\s+", " ".join(text.split()))
    hits = [s for s in sentences if locator(s)]
    assert len(hits) == 1, f"{message}: expected one matching sentence, found {len(hits)}"
    assert re.fullmatch(re.escape(target), hits[0]), f"{message}: found {hits[0]!r}"


def ask_docs_body() -> str:
    docs = (ROOT / "docs" / "how-it-works.md").read_text()
    heading = "### Who answers a question when you're away (Ask)"
    assert heading in docs, f"docs/how-it-works.md must keep the section {heading}"
    return re.split(r"\n#{2,3} ", docs.split(heading, 1)[1], maxsplit=1)[0].lower()


def test_how_it_works_human_tier_row_names_secrets_and_auth() -> None:
    row = next((l for l in ask_docs_body().splitlines() if l.startswith("| human |")), None)
    assert row is not None, "the Ask section keeps its tier table row for human"
    for word in ("secrets", "auth"):
        assert re.search(rf"\b{word}\b", row), f"the human row must name {word} among what waits on you: {row}"


def test_how_it_works_panel_row_says_a_medium_decision_whose_arbiter_upholds_an_objection_is_built_as_returned() -> None:
    row = next((l for l in ask_docs_body().splitlines() if l.startswith("| panel |")), None)
    assert row is not None, "the Ask section keeps its tier table row for panel"
    assert re.search(r"\bmedium\b.*\bupholds an objection\b.*\bbuilt as `returned`", row), (
        f"the panel row must say a Medium decision whose arbiter upholds an objection is built as `returned`: {row}"
    )


def test_how_it_works_debate_row_says_up_to_three_rounds_and_with_no_consensus_it_reaches_you() -> None:
    row = next((l for l in ask_docs_body().splitlines() if l.startswith("| debate |")), None)
    assert row is not None, "the Ask section keeps its tier table row for debate"
    assert re.search(r"\bup to three rounds\b", row), f"the debate row must say up to three rounds: {row}"
    assert re.search(r"\bwith no consensus it reaches you\b", row), f"the debate row must say with no consensus it reaches you: {row}"


def test_how_it_works_plan_row_says_ask_decides_by_size_and_tiers() -> None:
    docs = (ROOT / "docs" / "how-it-works.md").read_text()
    row = next((l for l in docs.splitlines() if l.startswith("| Plan a feature into tickets |")), None)
    assert row is not None, "docs/how-it-works.md must keep the row 'Plan a feature into tickets'"
    headless = row.lower().split("|")[3]
    assert re.search(r"size[^|]*charter.s tiers", headless), "the headless column must say Ask decides by each decision's size and the charter's tiers"


def test_plan_auto_ux_bullet_treats_the_shotgun_pick_as_a_pin_the_size_can_only_raise() -> None:
    sentences = re.split(r"(?<=[.!?])\s+|\n", plan_auto_section().lower())
    pick = [s for s in sentences if "/design-shotgun" in s and "link every variant" in s]
    assert pick, "plan --auto's UX bullet must keep: treat the /design-shotgun pick ... and link every variant"
    assert any(re.search(r"\bpin\b", s) and re.search(r"never lower", s) for s in pick), (
        "the /design-shotgun pick must be a `panel` pin whose size can raise the tier, never lower it"
    )


def test_an_empty_human_list_pins_no_topic_but_a_gated_size_still_goes_to_the_owner() -> None:
    # section("charter") stops at the template's own `## ` lines, so read the paragraph by its opening phrase.
    paragraph = next((p for p in SKILL.read_text().split("\n\n") if p.startswith("The Autonomy lines above are the default")), None)
    assert paragraph is not None, "the charter section must keep the paragraph 'The Autonomy lines above are the default'"
    text = paragraph.lower()
    assert "means agents make every planning call" not in text, "an empty `human` list no longer means agents make every call: a Gated size still goes to the owner"
    for word in ("empty", "human", "gated", "[ask](#ask)"):
        assert word in text, f"the charter's default-lines paragraph must mention: {word}"
    assert re.search(r"\bpins?\b", text), "the paragraph must say an empty `human` list pins no topic"
    assert_says(
        paragraph,
        lambda s: s.startswith("An empty `human` list"),
        "An empty `human` list pins no topic to the owner, but a Gated size still sends the question there, except under `--auto-grill` outside `plan --auto` ([Ask](#ask)).",
        "the charter paragraph must say an empty `human` list pins no topic to the owner, a Gated size still sends the question there, except under `--auto-grill` outside `plan --auto`",
    )


def test_entries_that_report_no_decision_carry_size_n_a() -> None:
    prose = re.sub(r"```.*?```", "", ask_section().lower(), flags=re.S)
    sentences = re.split(r"(?<=[.!?])\s+|\n", prose)
    assert any(
        "size: n/a" in s and re.search(r"hard[- ]stop", s) and ("parked" in s or "no decision" in s) for s in sentences
    ), "Ask must say a hard-stop or parked-work entry has no decision to size and its size line reads `size: n/a (<reason>)`"


# --- decision-sizing 02: a Large decision gets a debate ---


def tier_bullet(name: str) -> str:
    """The whole Ask bullet starting `- **{name}:**`, up to the next bullet or blank line (lowercased)."""
    lines = ask_section().splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith(f"- **{name}:**")), None)
    assert start is not None, f"Ask must hold a bullet starting '- **{name}:**'"
    end = next((i for i in range(start + 1, len(lines)) if not lines[i].strip() or lines[i].startswith("- **")), len(lines))
    return "\n".join(lines[start:end]).lower()


def test_ask_has_one_debate_bullet_between_returned_and_human_and_it_is_the_tier_large_selects() -> None:
    ask = ask_section()
    assert len(re.findall(r"(?m)^- \*\*debate:\*\*", ask)) == 1, "Ask must hold exactly one '- **debate:**' bullet"
    bullets = re.findall(r"(?m)^- \*\*(agent|panel|returned|debate|human):\*\*", ask)
    assert bullets == ["agent", "panel", "returned", "debate", "human"], (
        f"Ask's tier bullets must run agent, panel, returned, debate, human; found {bullets}"
    )
    sentences = re.split(r"(?<=[.!?])\s+|\n", tier_bullet("debate"))
    selected = [
        s for s in sentences
        if re.search(r"\blarge\b", s) and re.search(r"\b(?:selects?|selected|gets?|goes|uses?|takes?)\b", s)
        and not re.search(r"\b(?:gated|medium|small)\b", s)
    ]
    assert selected, "the debate bullet must say it is the tier a Large decision selects"


def debate_sentences() -> list[str]:
    """The debate bullet as sentences (a bullet wrapped over several lines is one run of text)."""
    return re.split(r"(?<=[.!?])\s+", " ".join(tier_bullet("debate").split()))


def test_a_debate_round_is_two_fresh_cynics_on_heavy_review_plus_the_arbiter_who_get_the_evidence_not_the_askers_reasoning() -> None:
    sentences = debate_sentences()
    shape = [
        s for s in sentences
        if re.search(r"\bone round\b|\ba round\b", s) and re.search(r"\btwo fresh red teams?\b|\btwo fresh cynics?\b", s)
    ]
    assert shape, "the debate bullet must say one round is two fresh red teams (or cynics)"
    s = shape[0]
    assert "heavy-review" in s and "planner" not in s, "the two red teams run on the heavy-review route, not the planner route"
    assert re.search(r"\bcynic", s), "each red team is briefed as a cynic"
    assert re.search(r"\b(?:plus|and) the arbiter\b", s), "a round is the two red teams plus the arbiter"

    receives = [s for s in sentences if re.search(r"\bboth (?:get|receive|are given)\b", s)]
    assert receives, "the debate bullet must say what both red teams get"
    assert re.search(
        r"\bcharter when there is one\b[^.]*\bquestion\b[^.]*\boptions\b[^.]*\brecommended\b[^.]*\bevidence\b", receives[0]
    ), "both get the charter when there is one, the question, the options with the recommended one marked, and the evidence"

    withheld = [s for s in sentences if re.search(r"\b(?:never|not|neither)\b[^.]*\basker.s reasoning\b", s)]
    assert withheld, "the debate bullet must say the cynics never get the asker's reasoning"


def test_one_of_the_two_cynics_is_also_briefed_to_name_the_option_missing_from_the_list() -> None:
    named = [
        s for s in debate_sentences()
        if re.search(r"\balso briefed\b", s) and re.search(r"\bname\b", s) and re.search(r"\bmissing\b", s)
    ]
    assert named, "the debate bullet must say one cynic is also briefed to name the option missing from the list"
    s = named[0]
    assert re.match(r"one\b(?: of (?:the|them)\b[^,.]*?)? (?:is )?also briefed\b", s), (
        f"it must be ONE cynic that is also briefed (the sentence must open 'One ... also briefed'): {s}"
    )
    assert not re.search(r"\b(?:both|each|every|all)\b", s), f"it must be one cynic, not both or each: {s}"
    assert re.search(r"\bname the option (?:that is )?missing from the list\b", s), (
        f"the cynic names the option missing from the list: {s}"
    )


def test_the_debate_cynics_report_only_answer_changing_objections_and_the_arbiter_rules_each_upheld_or_dismissed() -> None:
    sentences = debate_sentences()
    reports = [s for s in sentences if re.search(r"\b(?:each|both|every)\b[^.]*?\breports? only objections that would change the answer\b", s)]
    assert reports, "the debate bullet must say each cynic reports only objections that would change the answer"
    assert not re.search(r"\b(?:not|never)\b[^.]*\bchange the answer\b|\bwould not\b", reports[0]), f"polarity flipped: {reports[0]}"

    rules = [
        s for s in sentences
        if re.search(r"\barbiter\b[^.]*\brules each objection\b[^.]*\bupheld\b[^.]*\bdismissed\b[^.]*\bone-line reason\b", s)
    ]
    assert rules, "the debate bullet must say the arbiter rules each objection upheld or dismissed with a one-line reason"

    assert any(
        re.search(r"\bobjection raised by the proposer.s own side is not counted\b", s) for s in sentences
    ), "an objection raised by the proposer's own side is not counted"
    assert any(re.search(r"\bthe asker never dismisses\b", s) for s in sentences), "the asker never dismisses"


def test_the_debate_is_one_more_caller_of_the_arbiter_which_stays_defined_once() -> None:
    bullet = " ".join(tier_bullet("debate").split())
    assert not re.search(ARBITER_BOLD.pattern, bullet, re.I), "the debate bullet must not define the arbiter"
    assert len(ARBITER_BOLD.findall(SKILL.read_text())) == 1, "the arbiter's bold definition stays single"
    unchanged = [
        s for s in debate_sentences()
        if "arbiter" in s and re.search(r"\binterface\b[^.]*\bunchanged\b", s)
    ]
    assert unchanged, "the debate bullet must say the arbiter's interface is unchanged (the debate is one more caller of it)"
    assert not re.search(r"\b(?:not|never)\b[^.]*\bunchanged\b", unchanged[0]), f"polarity flipped: {unchanged[0]}"


def test_debate_consensus_is_a_round_with_no_upheld_objection_and_an_upheld_one_starts_the_next_round() -> None:
    sentences = debate_sentences()
    assert any(
        re.search(r"\bconsensus is a round in which no objection is upheld\b", s) for s in sentences
    ), "the debate bullet must say: consensus is a round in which no objection is upheld"

    nxt = [
        s for s in sentences
        if re.search(
            r"\bupheld objection\b[^.]*\brevises\b[^.]*\bnext round\b[^.]*\bfresh cynics\b"
            r"[^.]*\bwho (?:get|receive)\b[^.]*\brevised recommendation\b[^.]*\band the upheld objections\b",
            s,
        )
    ]
    assert nxt, (
        "the debate bullet must say an upheld objection revises the recommendation and starts the next round "
        "with fresh cynics, who get the revised recommendation and the upheld objections"
    )
    assert not re.search(r"\b(?:original|first|no upheld)\b", nxt[0]), f"the next round gets the revised recommendation and the upheld objections: {nxt[0]}"

    goes_on = [
        s for s in sentences
        if re.search(r"\bconsensus\b[^.]*\baccepted\b[^.]*\b(?:plan goes on|built)\b", s)
    ]
    assert goes_on, "the debate bullet must say that with consensus the recommendation is accepted and the plan goes on (or it is built)"
    assert not re.search(r"\bowner decides\b|\bwaits? for the owner\b|\bgoes? to the owner\b", goes_on[0]), (
        f"consensus must not wait for the owner: {goes_on[0]}"
    )


def test_debate_after_the_third_round_without_consensus_follows_the_human_tier_and_costs_at_most_nine_delegates() -> None:
    sentences = debate_sentences()
    limit = [
        s for s in sentences
        if re.search(
            r"\bafter the third round without consensus\b[^.]*\bthe question follows the `human` tier\b",
            s,
        )
    ]
    assert limit, "the debate bullet must say: after the third round without consensus the question follows the `human` tier"
    assert not re.search(r"`(?:returned|panel|agent|debate)`", limit[0]), f"the limit follows `human`, no other tier: {limit[0]}"

    cost = [s for s in sentences if re.search(r"\bat most nine delegates\b[^.]*\bper large decision\b", s)]
    assert cost, "the debate bullet must say the cost: at most nine delegates per Large decision"


def bullet_sentences(name: str) -> list[str]:
    """A tier bullet as sentences, with the bold markers removed so '**red team**' reads 'red team'."""
    return re.split(r"(?<=[.!?])\s+", " ".join(tier_bullet(name).replace("**", "").split()))


def test_a_gated_questions_entry_carries_a_recommendation_the_panel_prepared_without_restating_the_panel() -> None:
    sentences = bullet_sentences("human")
    prepared = [
        s for s in sentences
        if re.search(r"\bgated\b[^.]*\bentry\b[^.]*\brecommendation\b[^.]*\bpanel\b[^.]*\bprepared\b", s)
    ]
    assert prepared, "the human bullet must say a Gated question's entry carries a recommendation the panel prepared"
    assert not re.search(r"\b(?:no|not|without) (?:a )?recommendation\b|\bnot\b", prepared[0]), f"polarity flipped: {prepared[0]}"
    assert "planner route" not in " ".join(sentences), "the human bullet points at the panel; it does not restate how the panel works"


def test_the_panels_red_team_is_fresh_on_the_planner_route_and_gets_the_charter_when_there_is_one() -> None:
    sentences = bullet_sentences("panel")
    gets = [
        s for s in sentences
        if re.search(
            r"\bfresh red team\b[^.]*\bplanner route\b[^.]*\bgets the charter when there is one\b[^.]*\bthe question\b"
            r"[^.]*\bthe recommended answer\b[^.]*\bnot the planner.s reasoning\b",
            s,
        )
    ]
    assert gets, (
        "the panel bullet must say a fresh red team on the planner route gets the charter when there is one, "
        "the question and the recommended answer, not the planner's reasoning"
    )


def test_the_panel_arbiter_uses_the_charter_only_when_there_is_one() -> None:
    rule = re.compile(
        r"\bthe arbiter uses the charter when there is one, the question and the objections to choose the recommended answer or the red team's alternative\.",
        re.I,
    )
    assert any(
        rule.search(s) for s in bullet_sentences("panel")
    ), "the panel bullet must say the arbiter uses the charter when there is one, the question and the objections to choose the recommended answer or the red team's alternative"


def test_the_glossary_says_a_gate_is_the_default_gate_list_with_no_charter() -> None:
    gate = prose_sentences(defined_entry("Gate"))
    assert any(
        re.fullmatch(r"with no charter, these are the default gate list\.", s) for s in gate
    ), "Gate's entry must say: with no charter, these are the default gate list."
    ask = " ".join(defined_entry("Ask").lower().split())
    assert "with no charter, the size alone answers it. every ask carries a recommended answer." in ask, (
        "Ask's entry must say: with no charter, the size alone answers it. Every ask carries a recommended answer."
    )
    assert ask.count("no charter") == 1, "Ask's entry says 'no charter' once"


def test_glossary_defines_debate_and_the_arbiter_entry_names_it_as_a_caller() -> None:
    debate = " ".join(defined_entry("Debate").split())
    sentences = re.split(r"(?<=[.!?])\s+", debate)
    assert any(
        re.search(r"\blarge\b", s) and re.search(r"\bselects?\b", s) and not re.search(r"\b(?:gated|medium|small)\b", s) for s in sentences
    ), "Debate's entry must say a Large decision selects it"
    assert any(
        re.search(r"\bround\b[^.]*\btwo fresh (?:cynics|red teams)\b[^.]*\bplus the arbiter\b", s) for s in sentences
    ), "Debate's entry must say a round is two fresh cynics (red teams briefed as cynics) plus the arbiter"
    assert any(
        re.search(r"\bconsensus is a round (?:in which no objection is upheld|with no upheld objection)\b", s) for s in sentences
    ), "Debate's entry must say consensus is a round with no upheld objection"
    assert any(
        re.search(r"\bat most three rounds\b[^.]*\bfollows the `?human`? tier\b", s) for s in sentences
    ), "Debate's entry must say at most three rounds, after which the question follows the human tier"
    assert not re.search(r"\bticket 0\d\b", debate), "Debate's entry must not name a ticket number"
    arbiter = " ".join(defined_entry("Arbiter").split())
    assert any(
        re.search(r"\bcallers\b[^.]*\bdebate\b", s) for s in re.split(r"(?<=[.!?])\s+", arbiter)
    ), "the Arbiter entry's callers list must name the debate"
    assert "confidence" in arbiter and "caller" in arbiter, "the Arbiter entry keeps its interface and callers"


def charter_autonomy_lines() -> list[str]:
    """The `## Autonomy` lines of the charter template: the fenced markdown block that starts '# Charter'."""
    template = next((b for b in re.findall(r"```markdown\n(.*?)```", SKILL.read_text(), flags=re.S) if b.startswith("# Charter")), None)
    assert template is not None, "the charter section must hold its template in a ```markdown block starting '# Charter'"
    block = template.split("## Autonomy\n", 1)[1]
    return [l for l in block.split("\n## ", 1)[0].splitlines() if l.startswith("- ")]


def test_the_charter_template_has_an_empty_debate_line_between_returned_and_human_and_keeps_its_other_defaults() -> None:
    lines = charter_autonomy_lines()
    names = [re.match(r"- (\w+):", l).group(1) for l in lines if re.match(r"- (\w+):", l)]
    tiers = [n for n in names if n in ("agent", "panel", "returned", "debate", "human")]
    assert tiers == ["agent", "panel", "returned", "debate", "human"], (
        f"the charter's Autonomy lines must run agent, panel, returned, debate, human; found {tiers}"
    )
    debate = next(l for l in lines if l.startswith("- debate:"))
    assert not debate[len("- debate:"):].split("<!--", 1)[0].strip(), f"the debate line's default is empty, no topic list: {debate}"
    assert "<!--" in debate and "sizing decides" in debate.lower(), f"the debate line must say in a comment that sizing decides: {debate}"
    human = next(l for l in lines if l.startswith("- human:"))
    assert human == (
        "- human: only what building can't undo: anything live (real customers, real money, production data, a deploy), "
        "secrets, auth, and a data model or public contract already used outside this repo"
    ), f"the human line's default must name secrets and auth beside the live and public-contract kinds: {human}"
    assert re.search(r"\bsecrets\b", human) and re.search(r"\bauth\b", human), "the human line must name secrets and auth"
    assert next(l for l in lines if l.startswith("- agent:")) == "- agent: naming, file layout, a library already in the stack"
    assert next(l for l in lines if l.startswith("- panel:")) == "- panel: new seams, data model, core UX flow, ticket slicing"
    assert next(l for l in lines if l.startswith("- returned:")).startswith("- returned: pricing, paid vendors, copy customers will read")


def test_an_empty_debate_line_pins_no_topic_and_sizing_decides() -> None:
    paragraph = next((p for p in SKILL.read_text().split("\n\n") if p.startswith("The Autonomy lines above are the default")), None)
    assert paragraph is not None, "the charter section must keep the paragraph 'The Autonomy lines above are the default'"
    sentences = re.split(r"(?<=[.!?])\s+", " ".join(paragraph.lower().split()))
    assert any(
        re.search(r"\bempty `debate` line pins no topic\b[^.]*\bsizing decides\b", s) for s in sentences
    ), "the paragraph must say an empty `debate` line pins no topic and sizing decides"


def test_a_medium_panel_with_an_upheld_objection_has_no_consensus_and_is_built_as_returned() -> None:
    sentences = bullet_sentences("panel")
    built = [
        s for s in sentences
        if re.search(r"\bmedium\b[^.]*\bno consensus\b[^.]*\bbuilt as `returned`", s) and re.search(r"\bupholds?\b|\bupheld\b", s)
    ]
    assert built, (
        "the panel bullet must say that for a Medium decision a panel in which the arbiter upholds an objection "
        "has no consensus and the answer is built as `returned`"
    )
    assert not re.search(r"\bowner\b|`human`|\bhuman\b", built[0]), f"a Medium panel without consensus is built, it does not wait for the owner: {built[0]}"
    other = [
        s for s in sentences
        if re.search(r"\bany other size\b[^.]*\bpanel.s answer stands\b|\bpanel.s answer stands\b[^.]*\bany other size\b", s)
    ]
    assert other, "the panel bullet must say the panel's answer for any other size stands"


def test_the_returned_tier_keeps_its_meaning() -> None:
    returned = " ".join(tier_bullet("returned").replace("**", "").split())
    for rule in (
        r"\bthe panel answers\b",
        r"\bthe plan goes on\b",
        r"\brecord the answer as an adr marked `\(returned\)`",
        r"\bfile the runner-up as a `needs-info` redo ticket\b",
        r"\bpost a returned entry\b",
    ):
        assert re.search(rule, returned), f"the returned bullet must keep: {rule}"


def test_roles_says_a_panels_red_team_inherits_planner_and_a_debates_cynic_runs_on_heavy_review() -> None:
    sentences = re.split(r"(?<=[.!?])\s+", " ".join(roles_text().lower().split()))
    both = [
        s for s in sentences
        if re.search(
            r"\bpanel\b[^.]*\bred team\b[^.]*\binherits?\b[^.]*\*\*planner\*\*[^.]*\bdebate\b[^.]*\bcynic\b[^.]*\*\*heavy-review\*\*", s
        )
    ]
    assert both, "## Roles must say a panel's red team inherits **planner** and a debate's cynic runs on **heavy-review**"
    unqualified = [
        s for s in sentences
        if re.search(r"\bred team\b[^.]*\binherits?\b[^.]*\*\*planner\*\*", s) and not re.search(r"\bpanel\b[^.]*\bred team\b", s)
    ]
    assert not unqualified, f"a red team inherits **planner** only as a panel's red team: {unqualified[0][:90]}"


def t3_stage_rows() -> dict[str, list[str]]:
    """Each row of T3.md's `| Stage | Inherits | Work |` table: stage cell -> [stage, inherits, work], lowercased."""
    text = T3_GUIDE.read_text()
    assert "| Stage | Inherits | Work |" in text, "T3.md must keep its Stage routes table"
    table = text.split("| Stage | Inherits | Work |", 1)[1].split("\n\n", 1)[0]
    rows = [[c.strip().lower() for c in r.strip().strip("|").split("|")] for r in table.splitlines()[2:]]
    return {r[0]: r for r in rows}


def test_t3_stage_table_gives_the_panel_the_red_team_and_the_debate_the_heavy_review_route() -> None:
    rows = t3_stage_rows()
    red = next((r for k, r in rows.items() if "`red-team`" in k), None)
    assert red is not None, "T3.md's Stage table needs a row naming `red-team`"
    assert red[1] == "planner", f"the red-team stage inherits planner: {red}"
    assert "a panel" in red[2], f"the red-team row's Work cell must say it serves a panel: {red[2]}"
    heavy = next((r for k, r in rows.items() if "`heavy-review`" in k), None)
    assert heavy is not None, "T3.md's Stage table needs a row naming `heavy-review`"
    assert heavy[1] == "independent code review", f"the heavy-review stage inherits independent code review: {heavy}"
    assert "a debate" in heavy[2] and "cynic" in heavy[2], f"the heavy-review row's Work cell must name a debate's cynics: {heavy[2]}"
    others = [k for k, r in rows.items() if "cynic" in " ".join(r) and "`heavy-review`" not in k]
    assert not others, f"only the heavy-review row mentions cynics: {others}"


def test_plan_auto_names_the_debate_beside_the_panel_without_restating_the_debate() -> None:
    plan_auto = plan_auto_section().lower()
    sentences = re.split(r"(?<=[.!?])\s+", " ".join(plan_auto.split()))
    opening = [
        s for s in sentences
        if re.search(r"\bcharter\b[^.]*\bstandard\b[^.]*\bpanel\b[^.]*\bdebate\b[^.]*\bside of the grilling\b", s) and re.search(r"\blarge\b", s)
    ]
    assert opening, (
        "plan --auto must say the charter is the standard and the panel, or for a Large decision the debate, "
        "is the user's side of the grilling"
    )
    assert "**debate:**" not in plan_auto, "plan --auto must not define the debate tier; Ask does"
    for mechanic in (r"\bred.team\b", r"\bcynics?\b", r"\bconsensus\b", r"\bupheld\b", r"\bthree rounds\b", r"\bnext round\b", r"\bone round\b"):
        assert not re.search(mechanic, plan_auto), f"plan --auto restates the debate's mechanics: {mechanic}"


def test_the_arbiters_ruling_on_a_large_or_medium_decision_lists_the_decisions_it_constrains_and_each_is_sized_with_that_counted() -> None:
    sentences = re.split(r"(?<=[.!?])\s+|\n", arbiter_definition())
    lists = [
        s for s in sentences
        if re.search(r"\bruling on a large or medium decision\b[^.]*\blists\b[^.]*\bother decisions\b[^.]*\bconstrains\b", s)
    ]
    assert lists, (
        "the arbiter paragraph must say its ruling on a Large or Medium decision lists the other decisions its answer constrains"
    )
    sized = [s for s in sentences if re.search(r"\beach listed decision is sized with that dependency counted\b", s)]
    assert sized, "the arbiter paragraph must say each listed decision is sized with that dependency counted"
    assert "constrain" not in tier_bullet("debate"), "the constrained-decisions rule is stated once, in the arbiter paragraph, not the debate bullet"
    assert len(ARBITER_BOLD.findall(SKILL.read_text())) == 1, "the arbiter's bold definition stays single"


def test_the_record_of_a_debated_decision_lists_every_dismissed_objection_with_its_reason() -> None:
    record = next((p for p in ask_section().split("\n\n") if SIZE_LINE in p), None)
    assert record is not None, f"Ask must hold a record paragraph containing {SIZE_LINE}"
    sentences = re.split(r"(?<=[.!?])\s+|\n", record.lower())
    debated = [
        s for s in sentences
        if re.search(r"\brecord of a debated decision\b[^.]*\blists every dismissed objection\b[^.]*\bwith its reason\b", s)
    ]
    assert debated, (
        "the record paragraph must say: the record of a debated decision lists every dismissed objection with its reason"
    )
    assert "every dismissed objection" not in tier_bullet("debate"), (
        "the dismissed-objection rule belongs in the record paragraph, so it covers every place an answer is recorded, not the debate bullet"
    )


def test_debate_entry_for_the_unresolved_question_quotes_the_surviving_objection() -> None:
    quotes = [
        s for s in debate_sentences()
        if re.search(r"\bentry\b[^.]*\bquotes?\b[^.]*\bsurviving objection\b", s)
    ]
    assert quotes, "the debate bullet must say the decision-list entry quotes the surviving objection"
    assert not re.search(r"\b(?:not|never|does not|doesn.t)\b[^.]*\bquotes?\b", quotes[0]), f"polarity flipped: {quotes[0]}"


def test_the_debate_bullet_says_the_surviving_objection_once() -> None:
    count = " ".join(tier_bullet("debate").split()).count("surviving objection")
    assert count == 1, f"the debate bullet must name the surviving objection once, in the decision-list entry sentence; found {count}"


RULING_SHAPE = "returns one option, a one-line reason, and high or low confidence"


def test_the_debate_has_one_arbiter_delegate_per_round_ruling_objections_one_at_a_time_and_each_ruling_has_the_arbiters_shape() -> None:
    sentences = debate_sentences()
    assert any(re.search(r"\bone arbiter delegate per round rules the objections one at a time\b", s) for s in sentences), (
        "the debate bullet must say one arbiter delegate per round rules the objections one at a time"
    )
    ruling = [s for s in sentences if re.search(r"\beach ruling returns\b", s)]
    assert ruling, "the debate bullet must say what each ruling returns"
    assert re.search(r"\(`upheld` or `dismissed`\)", ruling[0]), f"each ruling's option is `upheld` or `dismissed`: {ruling[0]}"
    plain = re.sub(r"\s*\([^)]*\)", "", ruling[0])
    assert RULING_SHAPE in plain, f"each ruling must return one option, a one-line reason, and high or low confidence: {ruling[0]}"
    arbiter = " ".join(arbiter_definition().split())
    assert RULING_SHAPE in arbiter, "the arbiter's definition must return one option, a one-line reason, and high or low confidence"


def test_no_sentence_in_the_debate_bullet_or_the_arbiter_definition_says_a_round_is_one_call_or_one_call_returns_several_options() -> None:
    gloss = [s for s in debate_sentences() if re.search(r"\b(?:one call|a round is one)\b", s)]
    assert not gloss, f"a round is not one call: {gloss[0]}"
    for text in (*debate_sentences(), *re.split(r"(?<=[.!?])\s+", " ".join(arbiter_definition().split()))):
        assert not re.search(r"\b(?:returns|one call|a round)\b[^.]*\boptions\b", text), f"one ruling returns one option, not several: {text}"


def test_the_debate_cost_is_three_rounds_of_two_cynics_and_one_arbiter_delegate_not_counting_the_sizer() -> None:
    cost = [s for s in debate_sentences() if s.startswith("cost:")]
    assert cost, "the debate bullet must state its cost"
    assert re.search(
        r"\bat most nine delegates per large decision \(three rounds of two cynics and one arbiter delegate, not counting the sizer\)",
        cost[0],
    ), f"the cost must read: at most nine delegates per Large decision (three rounds of two cynics and one arbiter delegate, not counting the sizer): {cost[0]}"


def test_a_medium_decision_whose_panel_arbiter_upholds_an_objection_has_no_consensus_as_the_debate_tier_defines_it_and_is_built_as_returned() -> None:
    medium = [s for s in bullet_sentences("panel") if s.startswith("for a medium decision")]
    assert medium, "the panel bullet must have a sentence for a Medium decision"
    s = medium[0]
    assert re.search(r"\bupholds an objection \(it chooses the red team.s alternative\)", s), (
        f"upholding an objection in a panel means choosing the red team's alternative: {s}"
    )
    assert re.search(r"\bno consensus, as the debate tier defines it\b", s), f"the no-consensus is the debate tier's definition: {s}"
    assert re.search(r"\bupholds an objection\b.*\bhas no consensus\b.*\bthe answer is built as `returned`", s), (
        f"a Medium panel with an upheld objection has no consensus and is built as `returned`: {s}"
    )


def test_glossary_debate_says_an_upheld_objection_starts_the_next_round_the_surviving_objection_is_quoted_and_a_round_runs_on_heavy_review() -> None:
    sentences = re.split(r"(?<=[.!?])\s+", " ".join(defined_entry("Debate").split()))
    assert any(re.search(r"\ban upheld objection starts the next round\b", s) for s in sentences), (
        "Debate's entry must say an upheld objection starts the next round"
    )
    human = [s for s in sentences if re.search(r"\bfollows the `human` tier\b", s)]
    assert human and re.search(r"\bwith the surviving objection quoted\.?$", human[0]), (
        "Debate's entry must say the question follows the `human` tier with the surviving objection quoted"
    )
    rounds = [s for s in sentences if re.search(r"\ba round is two fresh cynics\b", s)]
    assert rounds, "Debate's entry must define a round as two fresh cynics"
    assert re.search(r"\bheavy-review\b[^.]*\bplus the arbiter\b", rounds[0]) and "planner" not in rounds[0], (
        f"a debate round runs on the heavy-review route, not the planner route, plus the arbiter: {rounds[0]}"
    )


# --- hard stops: the guard script declares the categories, prose points to it ---

GUARD = ROOT / "skills" / "autopilot" / "bin" / "run-guard.sh"
# One topic regex per guarded category (names come from `run-guard.sh status`).
STOP_TOPICS: Final = {
    "deploy": r"deploy",
    "remote-data": r"remote",
    "secrets": r"secret",
    "live-money": r"stripe|\blive\b",
    "force-push": r"force",
    "push-to-main": r"push(?:es)? (?:to|origin) main",
    "admin-merge": r"admin",
}


def guard_categories() -> list[str]:
    out = subprocess.run([str(GUARD), "status"], capture_output=True, text=True, check=True).stdout
    return next(line for line in out.splitlines() if line.startswith("stops:")).split()[1:]


def test_every_guarded_category_has_a_topic_pattern() -> None:
    assert set(guard_categories()) == set(STOP_TOPICS), "STOP_TOPICS must track the guard's categories"


def sibling_groups(text: str) -> list[str]:
    """Runs of consecutive lines at one indent: a paragraph, or the sibling items of one list level."""
    groups: list[list[str]] = []
    prev = None
    for line in text.splitlines():
        indent = len(line) - len(line.lstrip())
        if not line.strip():
            prev = None
        elif prev == indent:
            groups[-1].append(line)
            continue
        else:
            groups.append([line])
            prev = indent
    return ["\n".join(g) for g in groups]


def test_no_doc_restates_the_guarded_list() -> None:
    # Structural: a restated list is one paragraph, or one run of sibling list items, that names
    # 3+ distinct guarded categories. A parent item and its nested sub-list are separate groups,
    # so setup's deny rules (force-push and push-to-main only) stay under the bar.
    categories = guard_categories()  # one subprocess, not one per paragraph
    for path in (SKILL, README, SKILL.parent / "T3.md"):
        for block in sibling_groups(path.read_text()):
            # Ask's Sizing table is a decision gate for the sizer (it adds auth and public contracts), not a copy of the guard's stop list.
            if block.startswith("| Size | Test | Tier |"):
                continue
            # The charter template is the owner's Autonomy default (its `human` line names secrets and auth), not a copy of the guard's stop list.
            if block.startswith("```markdown\n# Charter"):
                continue
            hits = [c for c in categories if re.search(STOP_TOPICS[c], block, re.I)]
            assert len(hits) < 3, f"{path.name} restates guarded stops {hits}: {block[:80]!r}"


def build_hard_stops() -> str:
    return section("build").split("**Hard stops.**", 1)[1].split("\n\n**Report**", 1)[0]


def test_build_hard_stops_cite_the_guard_and_hold_the_judgment_list() -> None:
    text = build_hard_stops().lower()
    assert "run-guard.sh status" in text, "Hard stops must point to the guard's category list"
    for item in ("migration", "customer", "production config", "secrets", "irreversible"):
        assert item in text, f"judgment list must hold: {item}"


def test_run_intro_cites_the_guard_without_calling_judgment_stops_mechanical() -> None:
    intro = section("run").split("**First turn.**", 1)[0]
    assert "run-guard.sh" in intro, "run intro must cite the guard"
    for sentence in re.split(r"(?<=[.:])\s+", intro):
        if "mechanical" in sentence.lower():
            assert not re.search(r"email|production config", sentence, re.I), sentence


def test_readme_has_one_hard_stops_line_and_it_points_to_the_guard() -> None:
    prose = re.sub(r"```mermaid\n.*?```", "", README.read_text(), flags=re.S)  # diagram labels aren't a restated rule
    lines = [ln for ln in prose.splitlines() if re.search(r"hard.stops?", ln, re.I)]
    assert len(lines) == 1, f"README needs exactly one hard-stops line, found {len(lines)}"
    assert "run-guard.sh" in lines[0]


def test_setup_deny_rules_are_a_subset_of_two_guard_categories() -> None:
    para = section("setup").split("**Run guard, once per machine.**", 1)[1].split("\n   - Re-check", 1)[0]
    assert "subset" in para and "force-push" in para and "push-to-main" in para, (
        "deny rules must be described as a subset of the force-push and push-to-main categories"
    )


def test_run_guard_is_driven_by_on_off_and_status() -> None:
    text = SKILL.read_text()
    assert not re.search(r"touch[^\n]*autopilot-run", text), "run must call run-guard.sh on, not touch the marker"
    assert "remove that file" not in text.lower()
    run_sec = section("run")
    first = next(l for l in run_sec.splitlines() if l.startswith("**First turn.**"))
    assert re.search(r"run-guard\.sh\S*\s+on\s+<run", first), "First turn must call run-guard.sh on <run id>"
    stop = next(l for l in run_sec.splitlines() if l.startswith("6. **Stop"))
    assert re.search(r"off\s+<run", stop), "Stop must name off <run id>; the turn-bound stop lives there too (decision-criteria 03)"
    assert "status claude" in run_sec.split("**First turn.**", 1)[0], "run intro must check status claude"
    guard_step = section("setup").split("**Run guard, once per machine.**", 1)[1].split("\n   - Re-check", 1)[0]
    assert "status claude" in guard_step, "setup's Run guard step must check status claude"
    assert re.search(r"status[^\n]*each selected harness", T3_GUIDE.read_text()), "T3.md must say to run status for each selected harness"


def test_setup_guard_step_adds_the_codex_hook_in_the_same_ask() -> None:
    step = section("setup").split("**Run guard, once per machine.**", 1)[1].split("\n   - Re-check", 1)[0]
    assert "hooks.json" in step and "codex" in step.lower(), "setup's Run guard step must show and add the Codex hooks.json entry"
    assert "status codex" in step, "setup's Run guard step must check status codex"


def build_paragraph(start: str) -> str:
    build = section("build")
    at = build.index(start)
    return build[at:].split("\n\n", 1)[0]


def test_security_step_runs_security_review_on_a_private_clone_of_the_head() -> None:
    security = step_text(section("build"), "Security")
    for needle in (
        "/security-review",
        "private clone",
        "exactly the head sha",
        "git remote set-head origin <base>",
        "claude -p --model",
        '--allowedtools "bash(git:*)" read grep glob',
        "origin/head",
    ):
        assert needle in security, f"build's Security step must contain {needle!r}"
    for gone in ("/cso", "gstack-cso", "--comprehensive"):
        assert gone not in security, f"build's Security step must no longer contain {gone!r}"


def test_security_step_defines_the_status_line_and_not_assessed() -> None:
    security = step_text(section("build"), "Security")
    line = "security review of <head> against <base>: clean | findings | not assessed (<reason>)"
    assert line in security, f"build's Security step must define the status line {line!r}"
    assert re.search(r"first line of (its|the reviewer's) result", security), (
        "build's Security step must say the status line is the first line of the reviewer's result"
    )
    sentences = re.split(r"(?<=[.!?])\s+", security)
    not_assessed = " ".join(s for s in sentences if "not assessed" in s)
    for trigger in ("shell or git error", "empty output", "nonzero exit"):
        assert trigger in not_assessed, f"build's Security step must make {trigger!r} a NOT ASSESSED trigger"
    assert "no vulnerabilities were found" in security, (
        "build's Security step must require that CLEAN output says no vulnerabilities were found"
    )
    assert re.search(r"anything else[^.]*findings", security), (
        "build's Security step must say anything else is findings"
    )
    assert re.search(r"exits? 0", security), (
        "build's Security step must say /security-review can exit 0 on a shell failure"
    )


def test_security_step_gives_a_non_claude_route_a_plain_request_with_the_same_status_line() -> None:
    security = step_text(section("build"), "Security")
    sentences = re.split(r"(?<=[.!?])\s+", security)
    route = next((s for s in sentences if "non-claude" in s), "")
    assert route, "build's Security step must have a sentence about a non-claude route"
    for needle in ("plain request", "merge-base", "same status line"):
        assert needle in route, f"build's Security step must say, in its non-claude sentence, {needle!r}"
    for needle in ("audit the diff", "security problems"):
        assert needle in route, f"build's Security step must say the non-claude request is to {needle!r}"


def test_security_step_runs_once_per_pr_at_the_head_and_adhd_stays_per_ticket() -> None:
    security = step_text(section("build"), "Security")
    sentences = re.split(r"(?<=[.!?])\s+", security)
    once = next((s for s in sentences if "once per pr" in s), "")
    assert once, "build's Security step must have a sentence saying the review runs once per PR"
    for needle in ("head", "not once per ticket", "machine rule", "names a file"):
        assert needle in once, f"build's Security step must say, in its once-per-PR sentence, {needle!r}"
    adhd = next((s for s in sentences if "/adhd" in s), "")
    assert adhd, "build's Security step must have a sentence about /adhd"
    assert "per ticket" in adhd, "build's Security step must say /adhd stays per ticket"


def test_merge_gate_security_line_requires_clean_for_the_head() -> None:
    gate = build_paragraph("**The merge gate**")
    lines = [x.lower() for x in gate.splitlines() if x.lower().startswith("- the security check")]
    assert len(lines) == 1, f"merge gate needs exactly one bullet starting '- the security check': {lines}"
    line = lines[0]
    for needle in ("status line", "clean", "head", "findings", "not assessed"):
        assert needle in line, f"merge gate's security line must contain {needle!r}"
    assert "/cso" not in line, "merge gate's security line must no longer cite /cso"
    assert re.search(r"(not|never)[^.]*merge|does not merge|do not merge", line), "security line must say they do not merge"


def test_arbiter_trigger_excludes_security() -> None:
    # ask-module (PR #11) moved the arbiter into Ask; build keeps only its trigger sentence.
    arbiter = next(x for x in section("build").splitlines() if "[arbiter](#ask)" in x and "fails" in x)
    assert "proof or review fails" in arbiter.lower()
    assert "security" not in arbiter.lower()


def t3_review_dispatch() -> str:
    return next(p for p in T3_GUIDE.read_text().split("\n\n") if "delegate_task" in p and "reviewer" in p)


def test_t3_security_review_stage_row_inherits_the_review_route_and_names_the_security_step() -> None:
    rows = T3_GUIDE.read_text().splitlines()
    assert not any(x.startswith("| `cso` |") for x in rows), "the stage table must no longer have a `cso` row"
    row = next(x for x in rows if x.startswith("| `security-review` |"))
    cells = [c.strip() for c in row.strip("|").split("|")]
    assert cells[1] == "selected review route", f"security-review must inherit the selected review route: {cells[1]}"
    assert "Security" in cells[2], f"security-review work column must name build's Security step: {cells[2]}"


def test_t3_route_editor_security_review_inherits_the_selected_review_route() -> None:
    assert re.search(r"security review inheriting the selected review route", T3_GUIDE.read_text())


def test_t3_review_dispatch_covers_the_security_step() -> None:
    para = t3_review_dispatch()
    for needle in ("Security", "isolation=worktree", "candidate SHA", "HEAD", "clean tree",
                   "private clone", "/security-review", "plain request"):
        assert needle in para, f"T3 review dispatch must mention {needle}"
    for gone in ("launcher", "gstack-cso", "`cso`"):
        assert gone not in para, f"T3 review dispatch must no longer mention {gone}"
    assert re.search(r"(three|3) nested", para), "must authorize up to three nested challenge reviewers"
    assert re.search(r"post(ed)? nowhere|nowhere", para), "findings are returned and posted nowhere"


def test_t3_restates_nothing_from_the_security_step() -> None:
    t3 = T3_GUIDE.read_text()
    for stale in ("--base", "No supported findings", "auth, payments, email or secrets"):
        assert stale not in t3, f"T3.md restates build's Security step: '{stale}'"


def test_build_hard_stops_park_a_changed_acceptance_list() -> None:
    assert "acceptance.json" in build_hard_stops(), "a PR that edits the list never merges without the user"


# run-launch 01: one launch module, no prompt file.

def run_section() -> str:
    return section("run")


def test_goal_template_exists_once_and_only_in_launch() -> None:
    text = SKILL.read_text()
    lines = [x for x in text.splitlines() if x.startswith("/goal ")]
    assert len(lines) == 1, f"the /goal template must occur once in SKILL.md, found {len(lines)}"
    assert lines[0] in section("launch"), "the /goal template belongs to the launch section"
    assert lines[0] not in run_section()
    assert not [x for x in T3_GUIDE.read_text().splitlines() if x.startswith("/goal ")]


def test_launch_section_sits_just_before_run_and_names_its_placeholders() -> None:
    text = SKILL.read_text()
    heading = re.search(r"(?m)^## `/autopilot launch(?: \[repo\])?`", text)
    assert heading is not None, "launch needs a section heading styled like the other subcommands"
    assert heading.start() < text.index("## `/autopilot run`")
    assert text[heading.end():].split("\n## ", 2)[1].startswith("`/autopilot run`"), "launch sits just before run"
    goal = run_launcher()
    for token in ("<run id>", "<parent issue>", "<N>", "bin/acceptance", "tracker query"):
        assert token in goal, f"the condition must carry {token}"


def test_filled_condition_is_under_4000_characters_and_reads_no_prompt_file() -> None:
    goal = run_launcher()
    url = "https://github.com/some-owner/some-repository/issues/1234567"
    assert len(url) >= 60
    filled = (goal.replace("<run id>", "party-votes-20261203").replace("<parent issue>", url)
              .replace("<N>", "999").replace("<base>", "main"))
    assert len(filled) < 4000, f"filled condition is {len(filled)} characters"
    plain = goal.replace("`", "")
    assert plain.startswith(
        "/goal Follow ~/.claude/skills/autopilot/SKILL.md /autopilot run as run <run id> for <parent issue>"
    ), "the condition starts by following run as the named run, not by reading a prompt file"
    assert "Read ./" not in goal


def test_no_prompt_file_in_skill_or_t3_guide() -> None:
    for path in (SKILL, T3_GUIDE):
        assert "prompts/" not in path.read_text(), f"{path.name} still names a prompt file"


def test_run_first_turn_cites_launch_preflight() -> None:
    first = run_section().split("**First turn.**", 1)[1].split("**Each turn:**", 1)[0]
    cites = [m for m in STEP_CITATION.finditer(first) if m["owner"] == "launch" and m["external"] == "Preflight"]
    assert cites, "run's First turn must cite launch's **Preflight**"


def test_preflight_guard_check_lets_the_runs_own_first_turn_through() -> None:
    # First turn arms the guard with `on <run id>` before Preflight, so the check must accept that id.
    guard = next(x for x in step_text(section("launch"), "Preflight").splitlines() if "run-guard.sh status" in x)
    assert "**first turn**" in guard and "own run id" in guard, "Preflight's guard check must accept the run's own id"


def test_launch_start_has_a_t3_adapter_that_starts_the_run_thread() -> None:
    # Ticket 02 spike (2026-12-03): a launched claudeAgent thread honours /goal and loads the guard hook.
    start = step_text(section("launch"), "Start")
    for token in ("t3_thread_launch", "autopilot run <run id>", "full-access", "workspacestrategy: root",
                  "clientrequestid: autopilot-run-<run id>", "/goal",
                  "t3_thread_interrupt", "run-guard.sh off <run id>", "<confirm time>", "stop: true", "task_cancel",
                  "t3_thread_send", "t3_thread_search",
                  "autopilot-goal-<run id>-<confirm time>", "t3_thread_organize"):
        assert token in start, f"launch's Start T3 adapter must name {token}"
    # The lead is chosen before Confirm, and only on the Claude provider (another provider reads /goal as text).
    brief = step_text(section("launch"), "Brief")
    assert "orchestrator_capabilities" in brief and "claude provider" in brief
    # The /goal line goes out only after the thread reads back as full-access (recheck N1, PR #16).
    assert start.index("t3_thread_read") < start.index("t3_thread_send")


def test_t3_guide_points_unattended_start_at_launch() -> None:
    text = T3_GUIDE.read_text()
    assert "`/goal` exists only in Claude Code" not in text
    unattended = text.split("## Unattended run", 1)[1].split("\n## ", 1)[0]
    assert "launch's **Start**" in unattended, "T3.md's Unattended run must point at launch's Start"


def test_launch_has_the_four_named_steps_and_confirm_is_an_ask_to_start() -> None:
    launch = section("launch")
    for name in ("Preflight", "Brief", "Confirm", "Start"):
        assert step(launch, name) >= 0, f"launch is missing the {name} step"
    confirm = step_text(launch, "Confirm")
    ask = re.search(r"ask:[^\n]*\(recommended: start\b", confirm)
    assert ask, "Confirm is an ask whose recommended answer is start"


def test_launch_is_in_the_argument_hint_and_help_routes_goals_to_it() -> None:
    hint = re.search(r'(?m)^argument-hint: "(.*)"$', SKILL.read_text())
    assert hint is not None
    assert "launch" in [x.strip() for x in hint.group(1).split("  ")[0].split("|")]
    row = next(r for r in section("help").splitlines() if r.startswith("| Goals or a feature list"))
    assert "`/autopilot launch`" in row.split("|")[2]


def test_routing_long_run_line_names_launch_and_matches_claude_md() -> None:
    # run-launch spec check 4: setup's routing template and this repo's CLAUDE.md send long runs to launch.
    def long_run(text: str) -> str:
        return next(x for x in text.splitlines() if x.startswith("- Long unattended run"))
    template = long_run(SKILL.read_text())
    assert "/autopilot launch" in template and "fable-prompt-engine writes" not in template
    assert long_run((ROOT / "CLAUDE.md").read_text()) == template
    assert "/autopilot launch" in README.read_text().split("## Quick start", 1)[1].split("\n## ", 1)[0]


def test_no_charter_run_is_done_when_every_named_spec_is_merged() -> None:
    # Spec post-review-fixes "Run loop (01)", issue 06: without a charter there is no acceptance list or verdict line.
    done = "every named spec merged"
    # Brief fills a no-charter completion condition that drops the verdict requirement.
    brief = step_text(section("launch"), "Brief")
    assert done in brief, "launch's Brief must define no-charter done as every named spec merged"
    no_charter_lines = [x for x in brief.splitlines() if re.search(r"no[- ]charter", x)]
    assert any("verdict" in x for x in no_charter_lines), "Brief's no-charter variant must say the verdict requirement is dropped"
    # Stop carries the matching rule; the charter path still needs bin/acceptance exit 0 and (b) still covers parked or waiting specs.
    stop = step_text(section("run"), "Stop")
    assert done in stop, "run's Stop must end a no-charter run when every named spec is merged"
    assert "bin/acceptance" in stop and "exits 0" in stop, "Stop's charter path must still require bin/acceptance exit 0"
    assert "(b)" in stop and "parked" in stop and "waiting" in stop, "a parked or waiting spec must still end under (b)"
    # No charter yet states the same rule, and the full loop returns once a charter lands.
    assert done in step_text(section("run"), "No charter yet"), "No charter yet must name every named spec merged as done"


def test_no_charter_run_sizes_each_decision_through_ask() -> None:
    text = step_text(section("run"), "No charter yet")
    rule = re.compile(r"each decision that comes up in a build goes through \[ask\]\(#ask\), which sizes it with no charter\.")
    sentences = prose_sentences(text)
    assert any(rule.search(s) for s in sentences), (
        "run's No charter yet must say: each decision that comes up in a build goes through [Ask](#ask), which sizes it with no charter."
    )
    assert any("skip `plan --auto`" in s for s in sentences), "run's No charter yet must skip `plan --auto`"
    assert "human entry" not in text, "run's No charter yet must not post a human entry for each decision"


def test_pick_skips_a_region_held_on_an_open_entry() -> None:
    # Spec post-review-fixes "Run loop (01)", issue 07: a plan held on an open D<n> is not re-dispatched every turn.
    run = section("run")
    pick = step_text(run, "Pick the next unit from the state")
    # Pick skips a held region (a pushed plan/<slug> branch plus an open entry it waits on) until the entry is settled.
    assert re.search(r"\bheld\b", pick), "Pick must name a region held on an open entry"
    assert re.search(r"plan/<[\w-]+>", pick), "Pick must identify a held region by its pushed plan/<slug> branch"
    assert "open entry" in pick, "Pick must say the region waits on an open entry"
    assert "skip" in pick, "Pick must skip a held region"
    assert "settled" in pick, "Pick must skip the region until the entry is settled"
    # Once settled the region is takeable again and the next plan resumes from the pushed plan branch.
    assert "pushed" in pick, "Pick must say the next plan starts from the pushed plan branch"
    # A held region counts toward run's Stop: no unit is takeable.
    stop = step_text(run, "Stop")
    assert re.search(r"\bheld\b", stop), "Stop must count a held region as a reason no unit is takeable"


def test_turn_tally_is_checkpointed_and_resumed_after_compaction() -> None:
    # Spec post-review-fixes "Run loop (01)", issue 08: the tally lives in the checkpoint, so a compaction cannot reset it.
    # Roles is a `## Roles` section, not a `/autopilot X` one, so section() cannot reach it.
    roles = SKILL.read_text().split("\n## Roles", 1)[1].split("\n## ", 1)[0]
    record = next(x for x in roles.splitlines() if x.startswith("**Record.**")).lower()
    assert "turn tally" in record, "Roles' Record must list the turn tally among the checkpoint fields"
    tally_with_checkpoint = r"tally[^.]*checkpoint|checkpoint[^.]*tally"
    run = section("run")
    reload = step_text(run, "Reload state")
    assert re.search(tally_with_checkpoint, reload), "run's Reload state must resume the tally from a checkpoint"
    assert "latest" in reload, "Reload state must take the latest checkpoint's tally"
    report = step_text(run, "Report")
    assert re.search(tally_with_checkpoint, report), "run's Report must point the tally rule at the checkpoint, not only the wave report"
    assert "n minus 3" in step_text(run, "Stop"), "the N-3 rule lives in Stop (decision-criteria 03)"


def test_no_charter_run_never_runs_acceptance_or_waits_for_a_list() -> None:
    # Spec post-review-fixes "Run loop (01)": with no merged charter bin/acceptance exits 2, so run must not send a no-charter run through it or into Charter without acceptance.json.
    run = section("run")
    acceptance = step_text(run, "Acceptance checks")
    assert "no merged charter" in acceptance, "run's Acceptance checks must scope itself to a merged charter"
    assert re.search(r"no merged charter[^.]*\bstop\b", acceptance), "Acceptance checks must send a run with no merged charter to Stop"
    reload = step_text(run, "Reload state")
    assert "no merged charter" in reload, "Reload state must scope its acceptance re-run to a merged charter"
    missing_list = step_text(run, "Charter without `acceptance.json`")
    assert "a merged charter with no list" in missing_list, "Charter without acceptance.json must name a merged charter with no list as its trigger"
    assert "don't claim done" in missing_list, "Charter without acceptance.json must still say don't claim done"


def test_run_id_is_made_to_the_minute_and_a_resume_reuses_the_active_id() -> None:
    # Two runs launched on one day must not share an id; the format is stated once, in launch's Brief step.
    brief = step_text(section("launch"), "Brief")
    for token in ("repo folder name", "to the minute", "yyyy-mm-dd-hhmm", "reuse the active run's id"):
        assert token in brief, f"launch's Brief step must say {token!r}"
    assert "launch date" not in brief, "launch's Brief step must not make the run id from the launch date"
    run = run_section()
    assert "launch date" not in run.lower(), "the /autopilot run section must not make the run id from the launch date"
    example = re.search(r"for example, `([^`]+)`", run)
    assert example is not None, "the /autopilot run section must give an example run id"
    assert re.search(r"-\d{4}-\d{2}-\d{2}-\d{4}\b", example.group(1)), f"example run id {example.group(1)!r} must end in date plus HHMM"
    entry = (ROOT / "GLOSSARY.md").read_text().split("**Run id**", 1)[1].split("\n\n", 1)[0].lower()
    assert "minute" in entry and "launch date" not in entry, "GLOSSARY's Run id entry must say the minute, not the launch date"


# security-review 01 (review-debt 29 item 6): attack detail about a guard or runner script stays private.
def test_guard_and_runner_findings_stay_private_and_reviewer_briefs_carry_the_rule() -> None:
    build = section("build")
    security = build[step(build, "Security") :].lower()
    sentence = next(
        (s for s in re.split(r"(?<=[.!?])\s+", security) if "guard or runner script" in s), ""
    )
    assert sentence, "the Security step needs a sentence about a guard or runner script"
    for token in ("/adhd", "code review", "pr bodies", "review comments", "commit messages",
                  "tracker", "id, severity and file:line", "reviewer brief"):
        assert token in sentence, token
    review = re.search(r"(?ms)^\*\*Review\.\*\*.*?(?=\n\n|\Z)", roles_text())
    assert review, "## Roles needs the **Review.** paragraph"
    for token in ("reviewer brief", "guard or runner"):
        assert token in review.group(0).lower(), token


# security-review 01: every restatement agrees that /security-review replaced /cso.
def test_no_cso_remains_in_skills_readme_docs_glossary_or_claude_md() -> None:
    pattern = re.compile(r"/cso|gstack-cso|\bcso\b", re.IGNORECASE)
    files = [p for p in (ROOT / "skills").rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    files += [README, ROOT / "GLOSSARY.md", CLAUDE]
    files += [p for p in (ROOT / "docs").rglob("*") if p.is_file()]
    hits = []
    for path in files:
        if not path.is_file():
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        hits += [f"{path.relative_to(ROOT)}:{n}" for n, line in enumerate(lines, 1) if pattern.search(line)]
    assert not hits, "nothing may name /cso any more: " + ", ".join(hits)


def test_cso_is_not_in_the_installed_skills_list() -> None:
    assert "cso" not in GSTACK, "/security-review is built into Claude Code, so `cso` leaves the installed-skills list"


def test_routing_block_sends_security_to_security_review_in_skill_md_and_claude_md() -> None:
    blocks = {
        "SKILL.md": SKILL.read_text().split("## Skill routing\n", 1)[1].split("```", 1)[0],
        "CLAUDE.md": CLAUDE.read_text().split("## Skill routing\n", 1)[1],
    }
    for name, block in blocks.items():
        proof = next((x for x in block.splitlines() if x.startswith("- Proof →")), "")
        assert "security → /security-review" in proof, f"{name} routing block's Proof line must send security to /security-review: {proof!r}"


# security-review 02 (review-debt 29 item 1): a rule change returns its restatement list.
def test_claude_rule_change_returns_its_restatement_list() -> None:
    working = CLAUDE.read_text().partition("## Working in this repo\n")[2].split("\n## ", 1)[0]
    bullet = next((b.lower() for b in re.split(r"(?m)^- ", working) if "changes a rule" in b.lower()), "")
    assert bullet, "CLAUDE.md's Working in this repo needs a bullet about a ticket or fix that changes a rule"
    for token in ("restatement list", "skills/", "readme.md", "glossary.md", "docs/", "edited or standing",
                  "caller of any step it changes", "the lead rejects a report without the list"):
        assert token in bullet, token


# security-review 02 (review-debt 29 item 2): a reviewer's suggested fix is evidence, not a spec decision.
def test_attempts_treats_a_reviewers_suggested_fix_as_evidence_not_permission() -> None:
    attempts = roles_text().partition("**Attempts.**")[2].split("\n\n", 1)[0].lower()
    for token in ("a reviewer's suggested fix is not a spec decision", "a fixer brief gives a reviewer's finding as evidence",
                  "never its suggested fix as permission", "`--force`, a delete or a kill",
                  "the lead greps the module's original spec"):
        assert token in attempts, token


# security-review 02 (review-debt 29 item 3): no doubt goes back to reviewers unresolved.
def test_build_step_hands_reviewers_no_unresolved_doubt() -> None:
    text = step_text(section("build"), "Build")
    for token in ("no doubt goes back to reviewers unresolved", "a builder's or fixer's report",
                  "may not hand reviewers a doubt", "each doubt gets a tdd-worker test or a one-line reason first"):
        assert token in text, token


# security-review 02 (review-debt 29 item 4): every exit path of a run script says why.
def test_claude_run_script_exit_paths_say_why() -> None:
    working = CLAUDE.read_text().partition("## Working in this repo\n")[2].split("\n## ", 1)[0]
    bullet = next((b.lower() for b in re.split(r"(?m)^- ", working) if "nonzero exit" in b.lower()), "")
    assert bullet, "CLAUDE.md's Working in this repo needs a bullet about nonzero exits in skills/autopilot/bin/"
    for token in ("skills/autopilot/bin/", "every nonzero exit prints one line saying why",
                  "no `2>/dev/null` on a command whose failure sets the exit code", "each new exit path gets a test"):
        assert token in bullet, token


# security-review 02 (review-debt 29 item 7): the per-PR fixer cap counts only fixers dispatched after the PR exists.
def test_build_fixer_cap_counts_only_fixers_after_the_pr_exists() -> None:
    line = next((x.lower() for x in section("build").splitlines() if "fixer runs per pr" in x.lower()), "")
    assert line, "build needs the line that caps fixer runs per PR"
    for token in ("counts only fixers dispatched after the pr exists", "tickets keep their own three-attempt cap"):
        assert token in line, token


# security-review 02 (review-debt 29 item 8): "adds no code" means the diff touches no source, script, config or test file.
def test_adds_no_code_is_defined_as_touching_no_source_script_config_or_test_file() -> None:
    lines = roles_text().lower().splitlines()
    review = next(x for x in lines if x.startswith("**review.**"))
    worker = next(x for x in lines if x.startswith("**tdd worker**"))
    definition = "touches no source, script, config or test file"
    assert definition in review
    assert "its diff adds no code" not in review
    assert definition in worker


# --- decision-sizing PR review: every sentence that says the size selects the tier carries the --auto-grill exception ---

EXCEPT_AUTO_GRILL: Final = "except under `--auto-grill` outside `plan --auto`"


def test_ask_sizing_says_the_size_selects_the_tier_except_under_auto_grill() -> None:
    assert_says(
        ask_section(),
        lambda s: s.startswith("The size selects the tier"),
        f"The size selects the tier, {EXCEPT_AUTO_GRILL} (below).",
        "Ask must say the size selects the tier, except under `--auto-grill` outside `plan --auto` (below)",
    )


def test_ask_says_under_auto_grill_the_size_is_recorded_but_does_not_change_who_answers() -> None:
    assert_says(
        ask_section(),
        lambda s: s.startswith("Under `--auto-grill` outside `plan --auto`, sizing runs too"),
        "Under `--auto-grill` outside `plan --auto`, sizing runs too and its size is recorded, but the size does not change who answers: these are its own rules.",
        "Ask must say under `--auto-grill` outside `plan --auto` sizing runs and is recorded but does not change who answers",
    )


def test_glossary_ask_says_the_size_and_tier_answer_size_first_and_auto_grill_records_the_size_only() -> None:
    assert_says(
        glossary_entry("Ask"),
        lambda s: s.startswith("Unattended,"),
        "Unattended, the decision's size and the charter's Autonomy tier answer it, size first "
        "(except under `--auto-grill` outside `plan --auto`, where the size is recorded but does not change who answers); "
        "with no charter, the size alone answers it.",
        "the Ask glossary entry must say size first, no charter means size alone, and --auto-grill records the size without changing who answers",
    )


def test_glossary_autonomy_tier_says_the_stricter_of_pin_and_size_answers_except_under_auto_grill() -> None:
    assert_says(
        glossary_entry("Autonomy tier"),
        lambda s: s.startswith("A charter line pins"),
        f"A charter line pins its topic's tier; a decision's size selects a tier too, and the stricter of the two answers, {EXCEPT_AUTO_GRILL} (see Ask).",
        "the Autonomy tier entry must say the stricter of the pin and the size answers, except under `--auto-grill` outside `plan --auto`",
    )


def test_glossary_decision_size_says_the_size_selects_the_tier_and_a_line_only_stricter_except_under_auto_grill() -> None:
    assert_says(
        glossary_entry("Decision size"),
        lambda s: s.startswith("The size selects the tier"),
        f"The size selects the tier, and a charter line can only make that tier stricter, {EXCEPT_AUTO_GRILL} (see Ask).",
        "the Decision size entry must say the size selects the tier and a line can only make it stricter, except under `--auto-grill` outside `plan --auto`",
    )


def test_glossary_gate_says_no_agent_settles_a_gated_kind_except_under_auto_grill() -> None:
    assert_says(
        glossary_entry("Gate"),
        lambda s: s.startswith("A named kind of decision"),
        f"A named kind of decision no agent settles on its own ({EXCEPT_AUTO_GRILL}, see Ask): "
        "money movement, live data, a deploy, secrets, auth, a public contract used outside the repo, a data model already used outside the repo.",
        "the Gate entry must say no agent settles a named kind on its own, except under `--auto-grill` outside `plan --auto`, and list the kinds",
    )


def test_how_it_works_ask_says_under_auto_grill_the_size_is_recorded_but_does_not_change_who_answers() -> None:
    assert_says(
        ask_docs_raw(),
        lambda s: s.startswith("Under `--auto-grill`"),
        "Under `--auto-grill` outside `plan --auto` the size is recorded but does not change who answers (see Ask); "
        "the rest of this paragraph is about every other unattended run.",
        "how-it-works must say under `--auto-grill` outside `plan --auto` the size is recorded but does not change who answers, and the rest is about every other unattended run",
    )


# Word-flip survivors found in review: pin the whole sentence so a flipped word or dropped qualifier fails.


def test_glossary_debate_sentences_are_pinned_whole() -> None:
    entry = glossary_entry("Debate")
    for start, target in (
        ("The tier a Large", "The tier a Large decision selects."),
        ("A round is", "A round is two fresh cynics (red teams on the heavy-review route, each briefed as a cynic) plus the arbiter."),
        ("Consensus is", "Consensus is a round in which no objection is upheld, and the decision is then accepted."),
        (
            "An upheld objection",
            "An upheld objection starts the next round, at most three rounds in all, and after the last the question follows the `human` tier with the surviving objection quoted.",
        ),
    ):
        assert_says(entry, lambda s, start=start: s.startswith(start), target, f"the Debate entry must say: {target}")


def test_ask_panel_bullet_pins_the_medium_returned_rule_and_the_other_sizes_stand() -> None:
    lines = ask_section().splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith("- **panel:**"))
    end = next(i for i in range(start + 1, len(lines)) if not lines[i].strip() or lines[i].startswith("- **"))
    bullet = "\n".join(lines[start:end])
    assert_says(
        bullet,
        lambda s: s.startswith("For a Medium decision"),
        "For a Medium decision, a panel whose arbiter upholds an objection (it chooses the red team's alternative) has no consensus, "
        "as the **debate** tier defines it, and the answer is built as `returned`.",
        "the panel bullet must say a Medium panel whose arbiter upholds an objection has no consensus and is built as `returned`",
    )
    assert_says(
        bullet,
        lambda s: s.startswith("For any other size"),
        "For any other size the panel's answer stands.",
        "the panel bullet must say for any other size the panel's answer stands",
    )


# decision-sizing 04: live sizing. Each rule is one case-sensitive full-sentence match on a sentence found by
# a loose locator inside a named section, step or paragraph, so a flipped word, a dropped clause or an appended exception fails.
def _live_sentences(text: str) -> list[str]:
    """Sentences of a text, whitespace normalised, case and markup kept, a leading bullet dash dropped."""
    return [re.sub(r"^- ", "", s) for s in re.split(r"(?<=[.!?])\s+", " ".join(text.split()))]


def _has(part: str):
    return lambda s: part in s


def _starts(part: str):
    return lambda s: s.startswith(part)


def _pinned(sentences: list[str], where: str, locator, named: str, exact: str) -> None:
    hits = [s for s in sentences if locator(s)]
    assert len(hits) == 1, f"{where} must have exactly one sentence {named}; found {len(hits)}. It must say: {exact}"
    assert re.fullmatch(re.escape(exact), hits[0]), f"{where} must say exactly: {exact}\nfound: {hits[0]}"


def _ask_paragraph(prefix: str) -> str:
    whole = [p for p in re.split(r"\n\s*\n", SKILL.read_text()) if p.strip().startswith(prefix)]
    assert len(whole) == 1, f"SKILL.md must have exactly one paragraph starting {prefix!r}; found {len(whole)}"
    ask = [p.strip() for p in re.split(r"\n\s*\n", ask_section()) if p.strip().startswith(prefix)]
    assert len(ask) == 1, f"Ask must hold the paragraph starting {prefix!r}"
    return ask[0]


def _live_sizing_sentences() -> list[str]:
    return _live_sentences(_ask_paragraph("**Live sizing.**"))


def _resize_sentences() -> list[str]:
    return _live_sentences(_ask_paragraph("A re-size is a sizing"))


def _ask_table_row(label: str) -> str:
    hits = [x.strip() for x in ask_section().splitlines() if x.startswith(f"| {label} |")]
    assert len(hits) == 1, f"Ask must have exactly one table row starting '| {label} |'; found {len(hits)}"
    return hits[0]


def test_live_sizing_the_large_row_carries_the_dependents_counts_three_or_two_when_returned_and_unapproved() -> None:
    exact = "| **Large** | Changes persisted data shape, adds or changes a seam another region builds on, or three or more tickets or later decisions depend on it (two or more, for a decision recorded as `(returned)` and not yet approved) | `debate` |"
    row = _ask_table_row("**Large**")
    assert row == exact, f"Ask's Large row must say exactly: {exact}\nfound: {row}"


def test_live_sizing_the_sizer_receives_the_record_without_size_lines_for_a_resize() -> None:
    _pinned(_live_sentences(_ask_paragraph("**The sizer**")), "Ask's sizer paragraph", _has("For a re-size it also receives"), "containing 'For a re-size it also receives'",
            "For a re-size it also receives the decision's record with its `size:` lines left out, which shows whether the decision is `(returned)` and not yet approved, so it can check the Large row's dependents clause.")


def test_live_sizing_a_size_is_not_fixed_when_a_decision_is_recorded() -> None:
    _pinned(_live_sizing_sentences(), "Ask's Live sizing paragraph", _has("is not fixed"), "containing 'is not fixed'",
            "**Live sizing.** A size is not fixed when a decision is recorded.")


def test_live_sizing_only_a_decision_with_a_size_line_is_recounted() -> None:
    _pinned(_live_sizing_sentences(), "Ask's Live sizing paragraph", _has("Only a decision that carries"), "containing 'Only a decision that carries'",
            "Only a decision that carries a `size:` line is re-counted, and a decision the owner answered (in an attended session, by settling its `human` entry, or with ✗ on its returned entry) is never re-counted.")


def test_live_sizing_the_lead_recounts_each_such_decisions_dependents_at_ticket_writing_show_the_order_and_a_citing_decision() -> None:
    _pinned(_live_sizing_sentences(), "Ask's Live sizing paragraph", _has("re-counts each such"), "containing 're-counts each such'",
            "The lead re-counts each such decision's dependents, the tickets whose `Decisions:` line names it and the later decisions that cite it, when tickets are written, when build's **Show the order** runs, and when a new decision cites a recorded one.")


def test_live_sizing_the_count_reads_every_ticket_in_the_tracker_across_specs() -> None:
    _pinned(_live_sizing_sentences(), "Ask's Live sizing paragraph", _has("The count reads"), "containing 'The count reads'",
            "The count reads every ticket in the tracker that carries a `Decisions:` line, across specs, not only the spec being planned or built.")


def test_live_sizing_the_lead_is_the_run_lead_or_the_plan_or_build_session() -> None:
    _pinned(_live_sizing_sentences(), "Ask's Live sizing paragraph", _has("The lead is the run lead"), "containing 'The lead is the run lead'",
            "The lead is the run lead in a run, and the plan or build session when there is no run lead.")


def test_live_sizing_a_subagent_returns_the_decisions_it_cites_and_does_not_recount() -> None:
    _pinned(_live_sizing_sentences(), "Ask's Live sizing paragraph", _has("A subagent returns"), "containing 'A subagent returns'",
            "A subagent returns the decisions it cites in its result and does not re-count.")


def test_live_sizing_in_a_run_the_lead_recounts_around_each_unit_and_the_build_brief_names_the_tickets_that_wait() -> None:
    _pinned(_live_sizing_sentences(), "Ask's Live sizing paragraph", _has("In a run the lead re-counts"), "containing 'In a run the lead re-counts'",
            "In a run the lead re-counts when a unit returns tickets or decisions and before it delegates a build, and each build brief names the tickets that wait on a re-size, which that build does not start.")


def test_live_sizing_a_decision_is_sized_again_once_for_each_dependents_count_of_the_large_row_it_reaches() -> None:
    _pinned(_live_sizing_sentences(), "Ask's Live sizing paragraph", _has("is sized again once for each"), "containing 'is sized again once for each'",
            "A recorded decision is sized again once for each dependents count of the Large row that its dependents reach, however many re-counts follow.")


def test_live_sizing_a_resize_runs_only_unattended_and_attended_it_is_an_attended_ask() -> None:
    _pinned(_live_sizing_sentences(), "Ask's Live sizing paragraph", _has("runs only unattended"), "containing 'runs only unattended'",
            "A re-size runs only unattended: in an attended session a decision that reaches a count is put to the user as an attended ask, and no sizer, panel or debate runs; a count reached at build's **Show the order** is acted on once the build is unattended.")


def test_live_sizing_a_size_n_a_entry_carries_no_decision_and_is_never_recounted() -> None:
    _pinned(_live_sizing_sentences(), "Ask's Live sizing paragraph", _starts("An entry marked `size: n/a`"), "starting 'An entry marked `size: n/a`'",
            "An entry marked `size: n/a` carries no decision and is never re-counted.")


def test_live_sizing_a_resize_is_a_sizing_by_a_fresh_sizer_told_nothing_of_the_earlier_size() -> None:
    _pinned(_resize_sentences(), "Ask's re-size paragraph", _starts("A re-size is a sizing"), "starting 'A re-size is a sizing'",
            "A re-size is a sizing: the lead only counts, and a fresh sizer, which is not told the earlier size, sizes the decision again from the question, the options, and the tickets and decisions that now cite it.")


def test_live_sizing_a_resizes_options_are_those_recorded_and_the_answer_as_built_is_one_of_them() -> None:
    _pinned(_resize_sentences(), "Ask's re-size paragraph", _starts("The options are"), "starting 'The options are'",
            "The options are those the record holds, and the answer as built is always one of them; the debate's missing-option cynic applies as usual.")


def test_live_sizing_a_resize_only_moves_a_decision_up_a_size() -> None:
    _pinned(_resize_sentences(), "Ask's re-size paragraph", _has("only moves"), "containing 'only moves'",
            "A re-size only moves a decision up a size; a result that is not larger changes nothing.")


def test_live_sizing_a_decision_moved_up_gets_the_new_sizes_process_before_any_further_ticket_that_names_it() -> None:
    _pinned(_resize_sentences(), "Ask's re-size paragraph", _has("gets that size's process"), "containing \"gets that size's process\"",
            "A decision that moves up a size gets that size's process, the tier its new size selects with a matching charter line pinning as above, before any further ticket that names it starts.")


def test_live_sizing_a_ticket_naming_a_resized_decision_waits_and_a_running_ticket_is_not_stopped() -> None:
    _pinned(_resize_sentences(), "Ask's re-size paragraph", _has("already running"), "containing 'already running'",
            "A ticket that names it waits for that process, and for the owner's answer when the process ends as a `human` entry; a ticket already running is not stopped, and the rest of the frontier goes on.")


def test_live_sizing_in_a_resizes_panel_or_debate_the_answer_as_built_takes_the_recommended_answers_place() -> None:
    _pinned(_resize_sentences(), "Ask's re-size paragraph", _starts("In a re-size's panel or debate"), "starting \"In a re-size's panel or debate\"",
            "In a re-size's panel or debate the answer as built takes the place of the recommended answer: it is labelled as built, is not marked as the recommended option, and an objection is one that would replace it.")


def test_live_sizing_a_resize_that_upholds_no_objection_keeps_the_built_answer_and_records_the_size_line() -> None:
    _pinned(_resize_sentences(), "Ask's re-size paragraph", _starts("If the panel or debate upholds no objection"), "starting 'If the panel or debate upholds no objection'",
            "If the panel or debate upholds no objection (consensus, in the debate's sense), the built answer stands and the new `size:` line is recorded.")


def test_live_sizing_a_resize_that_ends_on_another_answer_follows_the_human_tier() -> None:
    _pinned(_resize_sentences(), "Ask's re-size paragraph", _starts("If it ends on an answer other than"), "starting 'If it ends on an answer other than'",
            "If it ends on an answer other than the one built (a panel whose arbiter upholds an objection, a debate that revises the answer, or a debate with no consensus after the third round), the decision follows the `human` tier: its entry recommends the outcome, quotes the upheld or surviving objection and names the tickets already built on the old answer.")


def test_live_sizing_the_medium_returned_build_rule_does_not_apply_to_a_resize() -> None:
    _pinned(_resize_sentences(), "Ask's re-size paragraph", _starts("The rule that builds a Medium"), "starting 'The rule that builds a Medium'",
            "The rule that builds a Medium decision's answer as `returned` does not apply to a re-size.")


def test_live_sizing_built_tickets_are_not_undone_and_nothing_built_changes_without_the_owner() -> None:
    _pinned(_resize_sentences(), "Ask's re-size paragraph", _starts("Tickets already built"), "starting 'Tickets already built'",
            "Tickets already built are not undone by the re-size itself, and nothing built is changed without the owner.")


def test_live_sizing_a_resize_that_sends_a_decision_to_the_owner_follows_up_an_open_human_entry_or_posts_one_linking_an_open_returned_entry() -> None:
    _pinned(_resize_sentences(), "Ask's re-size paragraph", _starts("A re-size that sends the decision to the owner"), "starting 'A re-size that sends the decision to the owner'",
            "A re-size that sends the decision to the owner adds a follow-up comment to its open `human` entry when it has one, with no second entry; otherwise it posts a `human` entry, which links the decision's open returned entry when there is one, and that returned entry's 👍 and ✗ keep their meaning.")


def test_live_sizing_the_old_resize_sentences_are_gone() -> None:
    text = " ".join(SKILL.read_text().split())
    for gone in (
        "the options with the answer as built marked among them",
        "At two dependents",
        "the entry then waits as a `human` entry",
        "Where the decision already has an open entry",
    ):
        assert gone not in text, f"SKILL.md must no longer say {gone!r}"


def test_live_sizing_a_resize_does_not_approve_a_returned_decision() -> None:
    _pinned(_resize_sentences(), "Ask's re-size paragraph", _has("does not approve"), "containing 'does not approve'",
            "A re-size does not approve a decision recorded as `(returned)`: its entry stays open for the owner's 👍 or ✗.")


def test_live_sizing_a_resize_is_recorded_as_a_second_size_line_or_a_follow_up_comment() -> None:
    _pinned(_resize_sentences(), "Ask's re-size paragraph", _has("second `size:` line"), "containing 'second `size:` line'",
            "A re-size that moves a decision up is recorded where the decision is recorded, as a second `size:` line beneath the first; a posted entry takes it in a follow-up comment.")


def test_live_sizing_a_resize_under_auto_grill_outside_plan_auto_does_not_change_who_answers() -> None:
    exact = "Under `--auto-grill` outside `plan --auto`, a re-size is recorded and, as sizing there, does not change who answers; the rest of this paragraph is about every other unattended run."
    sentences = _resize_sentences()
    _pinned(sentences, "Ask's re-size paragraph", _has("--auto-grill"), "containing '--auto-grill'", exact)
    assert sentences[1] == exact, f"Ask's re-size paragraph must say the --auto-grill sentence second, so it frames every tier sentence after it; its second sentence is: {sentences[1]}"


def _plan_spec_and_slice() -> str:
    plan = section("plan")
    start = step(plan, "Spec and slice")
    assert start >= 0, "plan needs its Spec and slice step"
    return plan[start:].split("\n### ", 1)[0]


def test_live_sizing_plans_spec_and_slice_adds_a_decisions_line_to_each_ticket() -> None:
    _pinned(_live_sentences(_plan_spec_and_slice()), "plan's Spec and slice step", _has("Decisions:"), "containing 'Decisions:'",
            "Add a `Decisions:` line to each ticket, naming the ADRs and decision-list entries it depends on (`None` when it names none), as you record its weight (autopilot's own: no pack skill names the decisions a ticket depends on).")


def test_live_sizing_plans_spec_and_slice_recounts_dependents_by_ask_without_restating_the_thresholds() -> None:
    text = _plan_spec_and_slice()
    _pinned(_live_sentences(text), "plan's Spec and slice step", _has("re-count"), "containing 're-count'",
            "Then re-count dependents as [Ask](#ask) says under live sizing.")
    for restated in ("reach three", "reach two"):
        assert restated not in text, f"plan's Spec and slice step must not restate the threshold {restated!r}: Ask defines it once"


def test_live_sizing_plan_auto_end_does_not_hold_to_spec_for_a_resize_entry_at_spec_and_slice() -> None:
    plan = section("plan")
    start = plan.find("### `plan --auto`")
    assert start >= 0, "plan needs its `plan --auto` subsection"
    text = plan[start:]
    _pinned(_live_sentences(text), "plan --auto", _has("re-size at **Spec and slice**"), "containing 're-size at **Spec and slice**'",
            "An open entry from a re-size at **Spec and slice** does not hold `to-spec`: publish the tickets that do not name its decision as ready, and the ones that name it wait as [Ask](#ask) says under live sizing.")
    end = next((x for x in text.splitlines() if x.startswith("- **End.**")), "")
    assert end, "plan --auto needs its End bullet"
    for restated in ("reach three", "reach two"):
        assert restated not in end, f"plan --auto's End bullet must not restate the threshold {restated!r}: Ask defines it once"


def _show_the_order() -> str:
    build = section("build")
    start = step(build, "Show the order")
    assert start >= 0, "build needs its Show the order step"
    rest = build[start:]
    following = re.search(r"(?m)^\d+\. ", rest[1:])
    return rest[: 1 + following.start()] if following else rest


def test_live_sizing_show_the_order_recounts_dependents_from_the_decisions_lines() -> None:
    text = _show_the_order()
    _pinned(_live_sentences(text), "build's Show the order step", _starts("**Dependents.**"), "starting '**Dependents.**'",
            "**Dependents.** Re-count each recorded decision's dependents as [Ask](#ask) says under live sizing.")
    for restated in ("reach three", "reach two"):
        assert restated not in text, f"build's Show the order step must not restate the threshold {restated!r}: Ask defines it once"


def test_live_sizing_show_the_order_lists_each_ticket_with_no_decisions_line_and_goes_on() -> None:
    _pinned(_live_sentences(_show_the_order()), "build's Show the order step", _has("because the re-count cannot see it"), "containing 'because the re-count cannot see it'",
            "List each ticket of this spec that has no `Decisions:` line, because the re-count cannot see it; the build goes on.")


def _run_stop() -> str:
    run = section("run")
    start = step(run, "Stop")
    assert start >= 0, "run needs its Stop step"
    return run[start:].split("\n\n**Steering the lead**", 1)[0]


def test_live_sizing_the_final_report_counts_decisions_per_size_and_the_upward_resizes() -> None:
    _pinned(_live_sentences(_run_stop()), "run's Stop step", _has("The final report counts"), "containing 'The final report counts'",
            "The final report counts decisions per size, each at its last `size:` line, and the upward re-sizes, one per added line; an `n/a` line is not a decision and is not counted.")


def test_live_sizing_the_final_status_table_carries_those_counts_and_ends_with_the_closing_list() -> None:
    _pinned(_live_sentences(_run_stop()), "run's Stop step", _has("Surface the final status table"), "containing 'Surface the final status table'",
            "Surface the final status table required by launch's **Brief** either way, with those counts, ending with the **closing list**.")


def test_live_sizing_the_counts_sentence_comes_before_the_status_table_sentence_in_run_stop() -> None:
    text = " ".join(_run_stop().split())
    counts, table = text.find("The final report counts"), text.find("Surface the final status table")
    assert counts >= 0 and table >= 0, "run's Stop step needs both the final-report counts sentence and the Surface the final status table sentence"
    assert counts < table, "run's Stop step must state the final report counts before it says to surface the final status table"


def test_live_sizing_is_defined_once_and_nothing_else_restates_the_thresholds() -> None:
    files = [SKILL, T3_GUIDE, README, ROOT / "GLOSSARY.md", CLAUDE, *sorted((ROOT / "docs").rglob("*.md"))]
    text = "\n".join(f.read_text() for f in files)
    for restated in ("reach three", "reach two"):
        assert text.count(restated) == 0, f"{restated!r} must not occur in skills, README, GLOSSARY, CLAUDE or docs: the thresholds live only in Ask's Large row; found {text.count(restated)}"
    large = _ask_table_row("**Large**")
    for count in ("three or more", "two or more"):
        assert large.count(count) == 1, f"Ask's Large row must say {count!r} exactly once; found {large.count(count)}"
    assert SKILL.read_text().count("**Live sizing.**") == 1, "SKILL.md must carry the **Live sizing.** label exactly once"
    assert "re-count" not in T3_GUIDE.read_text(), "T3.md must restate nothing about live sizing, so it never says re-count"


def test_live_sizing_the_glossary_says_a_decision_size_is_sized_again_upward_only() -> None:
    _pinned(_live_sentences(glossary_entry("Decision size")), "GLOSSARY.md's Decision size entry", _has("sized again"), "containing 'sized again'",
            "It is sized again, upward only, as tickets come to depend on it.")


def test_live_sizing_how_it_works_says_a_decision_is_sized_again_and_the_final_report_counts_sizes() -> None:
    text = (ROOT / "docs" / "how-it-works.md").read_text()
    paragraphs = [p for p in re.split(r"\n\s*\n", text) if p.strip().startswith("Before any tier")]
    assert len(paragraphs) == 1, f"docs/how-it-works.md must have exactly one paragraph starting 'Before any tier'; found {len(paragraphs)}"
    _pinned(_live_sentences(paragraphs[0]), "docs/how-it-works.md's 'Before any tier' paragraph", _has("sized again"), "containing 'sized again'",
            "A decision is sized again, never down, when tickets come to depend on it, and the run's final report counts decisions per size and the re-sizes.")


def test_live_sizing_reference_lists_the_decisions_line_under_labels_and_weights() -> None:
    labels = (ROOT / "docs" / "reference.md").read_text().partition("## Labels and weights")[2].split("\n## ", 1)[0]
    exact = "- **Decisions** line: each ticket names the ADRs and decision-list entries it depends on, so a decision's dependents can be counted ([Ask](../skills/autopilot/SKILL.md#ask), live sizing)."
    hits = [x.rstrip() for x in labels.splitlines() if x.startswith("- **Decisions** line")]
    assert len(hits) == 1, f"docs/reference.md's Labels and weights must have exactly one line starting '- **Decisions** line'; found {len(hits)}. It must say: {exact}"
    assert hits[0] == exact, f"docs/reference.md's Decisions line must say exactly: {exact}\nfound: {hits[0]}"


@pytest.mark.parametrize("path", [ROOT / "docs" / "how-it-works.md", README], ids=["how-it-works", "README"])
def test_live_sizing_the_sequence_diagram_status_line_carries_decision_counts(path: Path) -> None:
    exact = "R->>You: status table + decision counts + closing list (decisions, hard-stop commands)"
    hits = [x.strip() for x in path.read_text().splitlines() if "R->>You: status table" in x]
    assert len(hits) == 1, f"{path.name} must have exactly one 'R->>You: status table' diagram line; found {len(hits)}. It must say: {exact}"
    assert hits[0] == exact, f"{path.name}'s diagram line must say exactly: {exact}\nfound: {hits[0]}"


# decision-sizing 04, third attempt: a data model used outside the repo is Gated, a re-size on the `human` tier
# recommends the answer as built, and a re-size that reaches the owner follows up or links the open entry.
def test_live_sizing_the_gated_row_names_a_data_model_already_used_outside_the_repo() -> None:
    exact = "| **Gated** | Matches a named gate: money movement, live data, a deploy, secrets, auth, a public contract used outside the repo, a data model already used outside the repo | `human` |"
    row = _ask_table_row("**Gated**")
    assert row == exact, f"Ask's Gated row must say exactly: {exact}\nfound: {row}"


def test_live_sizing_only_the_gated_row_of_the_sizing_table_claims_a_data_model() -> None:
    rows = [x.strip() for x in ask_section().splitlines() if x.startswith("| **")]
    claiming = [r for r in rows if "data model" in r]
    assert len(claiming) == 1 and claiming[0].startswith("| **Gated** |"), (
        f"exactly one row of Ask's Sizing table, the Gated row, must claim a data model; found {claiming}"
    )


def test_live_sizing_how_it_works_before_any_tier_lists_a_data_model_used_outside_the_repo_as_gated() -> None:
    text = (ROOT / "docs" / "how-it-works.md").read_text()
    paragraphs = [p for p in re.split(r"\n\s*\n", text) if p.strip().startswith("Before any tier")]
    assert len(paragraphs) == 1, f"docs/how-it-works.md must have exactly one paragraph starting 'Before any tier'; found {len(paragraphs)}"
    _pinned(_live_sentences(paragraphs[0]), "docs/how-it-works.md's 'Before any tier' paragraph", _starts("Before any tier applies"), "starting 'Before any tier applies'",
            "Before any tier applies, a sizer sizes each unattended decision by what a wrong answer costs: Gated (money, live data, a deploy, secrets, auth, a public contract or a data model used outside the repo), Large, Medium or Small.")


def test_live_sizing_the_human_bullet_says_a_resizes_entry_recommends_the_answer_as_built() -> None:
    lines = ask_section().splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith("- **human:**")), None)
    assert start is not None, "Ask must hold a bullet starting '- **human:**'"
    end = next((i for i in range(start + 1, len(lines)) if not lines[i].strip() or lines[i].startswith("- **")), len(lines))
    _pinned(_live_sentences("\n".join(lines[start:end])), "Ask's human bullet", _has("recommendation the panel prepared"), "containing 'recommendation the panel prepared'",
            "A Gated question's entry carries a recommendation the panel prepared: one red team and the arbiter, as for a Medium decision, except that a re-size's entry recommends the answer as built (live sizing, below).")


def test_live_sizing_the_charter_says_a_returned_entry_never_waits_though_a_resize_can_add_a_human_entry() -> None:
    text = SKILL.read_text()
    charter = text.split("## `/autopilot charter`", 1)[1].split("\n## `/autopilot plan`", 1)[0]
    paragraphs = [p for p in re.split(r"\n\s*\n", charter) if p.strip().startswith("The Autonomy lines above are the default.")]
    assert len(paragraphs) == 1, f"the charter section must have exactly one paragraph starting 'The Autonomy lines above are the default.'; found {len(paragraphs)}"
    _pinned(_live_sentences(paragraphs[0]), "the charter's Autonomy paragraph", _starts("A `returned` entry never waits"), "starting 'A `returned` entry never waits'",
            "A `returned` entry never waits, though a re-size can add a separate `human` entry that does ([Ask](#ask), live sizing): nobody answering in time costs a cheap redo later, while waiting costs the whole run (party-votes' pricing decision held its tickets for 43 hours, and the owner then took the recommended answer).")
    stale = [s for s in _live_sentences(text) if "A `returned` decision never waits" in s]
    assert not stale, f"SKILL.md must no longer say 'A `returned` decision never waits': {stale}"


def test_live_sizing_a_returned_decision_approved_with_thumbs_up_is_still_recounted_at_the_ordinary_count() -> None:
    _pinned(_live_sizing_sentences(), "Ask's Live sizing paragraph", _has("approved with 👍"), "containing 'approved with 👍'",
            "A `(returned)` decision the owner approved with 👍, and whose `human` entry, if a re-size posted one, is not settled, is still re-counted, and the Large row's lower count for an unapproved one no longer applies to it.")


def test_live_sizing_a_resize_on_the_human_tier_runs_no_panel_and_recommends_the_answer_as_built() -> None:
    _pinned(_resize_sentences(), "Ask's re-size paragraph", _starts("Where that tier is `human`"), "starting 'Where that tier is `human`'",
            "Where that tier is `human` (the new size is Gated, or a charter line pins the topic to `human`), no panel or debate runs: its `human` entry recommends the answer as built and names the tickets already built on it.")


# decision-criteria 01: every review opens with a status line, and the merge gate reads it.
GLOSSARY = ROOT / "GLOSSARY.md"
HOW_IT_WORKS = ROOT / "docs" / "how-it-works.md"
REVIEW_LINE = "`Review of <head> against <base>: CLEAN | FINDINGS | NOT ASSESSED (<reason>)`"


def _roles_review() -> str:
    paragraphs = [p for p in roles_text().split("\n\n") if p.startswith("**Review.**")]
    assert len(paragraphs) == 1, "## Roles must have exactly one **Review.** paragraph"
    return paragraphs[0]


def _merge_gate() -> str:
    return section("build").split("**The merge gate**", 1)[1].split("**Hard stops.**", 1)[0]


def test_review_status_roles_review_states_the_status_line() -> None:
    _pinned(_live_sentences(_roles_review()), "Roles' Review", _has("open with"), "containing 'open with'",
            f"A ticket review and a PR review each open with {REVIEW_LINE}.")


def test_review_status_a_blocking_finding_cites_file_line_and_what_it_breaks_and_the_rest_are_nits() -> None:
    _pinned(_live_sentences(_roles_review()), "Roles' Review", _has("blocking finding cites"), "containing 'blocking finding cites'",
            "A blocking finding cites a file and line and the acceptance criterion, spec decision or documented standard it breaks; anything else is a nit, recorded and never blocking.")


def test_review_status_each_status_is_defined() -> None:
    _pinned(_live_sentences(_roles_review()), "Roles' Review", _has("`CLEAN` means"), "containing '`CLEAN` means'",
            "`CLEAN` means no blocking finding, `FINDINGS` one or more, and `NOT ASSESSED` that the reviewer could not read the diff or the base, or gave no status line.")


def test_review_status_no_review_in_the_skill_is_called_clean_or_non_clean_in_lowercase() -> None:
    text = SKILL.read_text()
    # The security check keeps its own wording; it is not a ticket or PR review.
    stale = [m.group(0) for m in re.finditer(r"[^.\n]*\b(?:non-clean|a clean review|reviews? (?:is|are) clean|is clean)\b[^.\n]*", text) if "security" not in m.group(0).lower()]
    assert not stale, f"SKILL.md must name the review status, not the word clean: {stale}"


def test_review_status_build_and_attempts_use_the_status() -> None:
    build = section("build")
    assert "Confirm every ticket review's status line reads **CLEAN** for its candidate." in build
    assert "The PR review's status line must read **CLEAN** for the head before merge." in build
    assert "a ticket review that is not `CLEAN`" in roles_text()


def test_review_status_t3_review_dispatch_asks_for_the_line_first() -> None:
    assert "Require the status line from SKILL.md's [`## Roles`](SKILL.md#roles) **Review** as the first line of the result." in T3_GUIDE.read_text()


def test_review_status_glossary_defines_review_status_blocking_finding_and_nit() -> None:
    glossary = GLOSSARY.read_text()
    for term in ("**Review status**", "**Blocking finding**", "**Nit**"):
        assert term in glossary, f"GLOSSARY.md must define {term}"


def test_review_status_how_it_works_states_the_gate_as_the_skill_does() -> None:
    assert "- every ticket review opens with CLEAN for its candidate, and the PR review with CLEAN for the head;" in HOW_IT_WORKS.read_text()


def test_review_status_build_sends_a_review_that_is_not_clean_to_the_fixer() -> None:
    _pinned(_live_sentences(section("build")), "build", _has("to the fixer with the findings"), "containing to the fixer with the findings",
            "Send a review that is not **CLEAN** to the fixer with the findings under Roles' attempt rule and review the revised candidate.")


def test_review_status_attempts_sends_a_fixer_only_after_a_review_that_is_not_clean() -> None:
    attempts = next(p for p in roles_text().split("\n\n") if p.startswith("**Attempts.**"))
    _pinned(_live_sentences(attempts), "Roles' Attempts", _has("send a fixer"), "containing 'send a fixer'",
            "If a ticket attempt remains after a review that is not `CLEAN`, send a fixer and count the round toward that ticket's attempts.")


def test_review_status_glossary_entries_say_what_each_term_means() -> None:
    glossary = " ".join(GLOSSARY.read_text().split())
    for entry in (
        "**Review status** The first line of a ticket review or a PR review: `Review of <head> against <base>: CLEAN | FINDINGS | NOT ASSESSED (<reason>)`. The merge gate reads a ticket review's line for its candidate and the PR review's for the head being merged.",
        "**Blocking finding** A review finding that cites a file and line and the acceptance criterion, spec decision or documented standard it breaks. One or more makes the status FINDINGS.",
        "**Nit** Any other review finding. It is recorded and never blocks a merge.",
    ):
        assert entry in glossary, f"GLOSSARY.md must say: {entry}"


def test_review_status_the_gate_reads_each_ticket_review_at_its_candidate_and_the_pr_review_at_the_head() -> None:
    lines = [l for l in _merge_gate().splitlines() if "every ticket review" in l]
    assert lines == ["- every ticket review opens with **CLEAN** for its candidate and the PR review with **CLEAN** for this head, under [Roles](#roles) **Review**; **FINDINGS** and **NOT ASSESSED** do not merge;"], f"found {lines}"


# decision-criteria 02: a disputed ruling cites a check someone else ran, and confidence means the check settled it.
def _arbiter_paragraph() -> str:
    paragraph = next((p for p in ask_section().split("\n\n") if p.startswith("**The arbiter**")), None)
    assert paragraph, "Ask must define **The arbiter**"
    return paragraph


def test_check_rule_a_disputed_ruling_cites_a_check_run_by_someone_other_than_the_claimant() -> None:
    _pinned(_live_sentences(_arbiter_paragraph()), "Ask's arbiter paragraph", _has("cites its check"), "containing 'cites its check'",
            "A ruling on a disputed finding, a disputed test or an objection cites its check (a command, a grep, a named source or a mutation), run by an agent other than the one that made the claim.")


def test_check_rule_with_no_check_the_disputed_claim_is_upheld() -> None:
    _pinned(_live_sentences(_arbiter_paragraph()), "Ask's arbiter paragraph", _has("no check is possible"), "containing 'no check is possible'",
            "When no check is possible the ruling says so, and the safer outcome wins: a disputed finding or objection is upheld, a disputed acceptance check counts as `red`, and a test the builder disputes stands.")


def test_check_rule_on_a_disputed_ruling_confidence_is_high_only_when_the_check_settles_it() -> None:
    _pinned(_live_sentences(_arbiter_paragraph()), "Ask's arbiter paragraph", _has("confidence is high"), "containing 'confidence is high'",
            "On such a ruling, confidence is high when the check settles the question as worded, and low when it settles a narrower question or no check was possible.")


def test_check_rule_t3_disputed_finding_cites_the_check_rule() -> None:
    assert "For a disputed finding, ask the arbiter to uphold or dismiss using the finding, the builder's rebuttal, the base and candidate SHAs, and the check [Ask](SKILL.md#ask)'s arbiter requires." in T3_GUIDE.read_text()


def test_check_rule_glossary_arbiter_defines_confidence_by_the_check() -> None:
    entry = " ".join(GLOSSARY.read_text().split()).split("**Arbiter**", 1)[1].split("**Ask**", 1)[0]
    assert "On a disputed finding, test or objection, high confidence means its check settled the question as worded; other rulings report confidence as before." in entry

# decision-criteria 03: a progressing run extends itself once, and no stop drops the guard on a live writer.
def _stop_sentences() -> list[str]:
    stop = next(l for l in run_turn_steps().splitlines() if l.startswith("6. **Stop"))
    return _live_sentences(stop)


def test_turn_bound_at_n_minus_3_the_lead_holds_dispatch_and_applies_the_progress_test() -> None:
    _pinned(_stop_sentences(), "run's Stop", _has("N minus 3"), "containing 'N minus 3'",
            "Use the bound N from launch's **Brief**: when the tally reaches N minus 3, the lead dispatches nothing new and applies one test: something merged in the last 10 turns, no unit is on its third attempt, and every remaining ticket is unblocked or waits only on a ticket in progress.")


def test_turn_bound_a_passing_test_grants_one_capped_extension_with_its_evidence() -> None:
    _pinned(_stop_sentences(), "run's Stop", _has("grants one extension"), "containing 'grants one extension'",
            "If it passes, the lead grants one extension of the remaining tickets times the run's average turns per finished ticket, capped at half of N, records the test's evidence and the new bound in its checkpoint, and dispatches again.")


def test_turn_bound_a_failing_test_or_the_extended_bound_stops_and_a_second_extension_is_the_owners() -> None:
    _pinned(_stop_sentences(), "run's Stop", _has("further extension"), "containing 'further extension'",
            "If it fails, and at the extended bound, the run stops under (b) in launch's **Brief**, and a further extension is a human entry per [Ask](#ask).")


def test_stop_the_guard_stays_on_until_every_writer_is_confirmed_stopped() -> None:
    _pinned(_stop_sentences(), "run's Stop", _has("confirmed stopped"), "containing 'confirmed stopped'",
            "At every stop, units in flight finish and the lead dispatches no new unit, and the guard stays on until every writer the run dispatched (queued, running, or with a reply that never arrived) has returned or is confirmed stopped; then run `~/.claude/skills/autopilot/bin/run-guard.sh off <run id>`.")


def test_stop_an_unconfirmed_writer_is_pending_cleanup_and_keeps_the_guard() -> None:
    _pinned(_stop_sentences(), "run's Stop", _has("pending cleanup"), "containing 'pending cleanup'",
            "A writer that can't be confirmed is listed in the final table as pending cleanup, and the guard stays on for it.")


def test_turn_bound_a_relaunched_run_counts_from_zero() -> None:
    _pinned(_stop_sentences(), "run's Stop", _has("counts its tally from zero"), "containing 'counts its tally from zero'",
            "A run that launch relaunches counts its tally from zero against the N in its new brief.")
    assert "unless launch relaunched the run" in step_text(section("run"), "Reload state"), "Reload state must not resume a relaunched run's old tally"


def test_turn_bound_the_goal_line_carries_the_extension() -> None:
    assert "If not done by about <N> turns, or by the end of one extension the lead grants under run's Stop, stop under (b)." in section("launch")


def test_turn_bound_no_stop_path_turns_the_guard_off_before_writers_are_confirmed() -> None:
    sentences = _live_sentences(run_turn_steps())
    offs = [s for s in sentences if "run-guard.sh off <run id>" in s]
    assert offs and all("confirmed stopped" in s for s in offs), f"every guard-off in the run loop waits for writers: {offs}"


def test_turn_bound_the_docs_say_a_progressing_run_extends_itself_once() -> None:
    reference = (ROOT / "docs" / "reference.md").read_text()
    assert "At the bound a run that is still making progress extends itself once; a second extension is yours." in reference
    for doc in (README, ROOT / "docs" / "reference.md"):
        assert "or the turn bound, with at most one extension it grants itself, is reached." in doc.read_text(), f"{doc.name} must say the run may extend once"


# decision-criteria 04: the launching thread stays the owner's thread and keeps a clean context.
OWNERS_THREAD = [
    "Under T3, the thread that ran launch is the owner's thread, and the run's lead stays the orchestrator of that run.",
    "After **Start** it schedules a check on the run thread every 20 minutes, because T3's thread wait returns at once while delegates are pending.",
    "A relaunch deletes any earlier schedule for the same run id before it schedules a new one.",
    "Each check reports the turn tally and each ticket's state in a line or two, and relays any owner answer to the run thread.",
    "When the run stops, it checks the run's claims against evidence (merged PRs, the guard reading `run: none`, the base's full-suite line), reports the status table and the closing list with a recommended answer per decision, and deletes the schedule.",
    "It never dispatches into a live run and never works one of its units; other work the owner sends it meanwhile is fine.",
    "It keeps a clean context: attended planning runs in its own planning session (under T3 the owner's thread launches it and gives the owner its link; in Claude Code the owner opens a new session), building goes to a run or to `implement-spec`, and a result handed back to it or to a run's lead is its status line, evidence lines and links, with the detail left in the delegate's thread and the tracker.",
    "In Claude Code without T3 the session that types the `/goal` line is both.",
]


def _owners_thread_step() -> str:
    launch = section("launch")
    assert "5. **Owner's thread.**" in launch, "launch must have an **Owner's thread** step after **Start**"
    assert launch.index("4. **Start.**") < launch.index("5. **Owner's thread.**"), "**Owner's thread** follows **Start**"
    return launch.split("5. **Owner's thread.**", 1)[1]


@pytest.mark.parametrize("sentence", OWNERS_THREAD, ids=range(len(OWNERS_THREAD)))
def test_owners_thread_step_states_each_rule(sentence: str) -> None:
    assert sentence in " ".join(_owners_thread_step().split()), f"launch's Owner's thread must say: {sentence}"


def test_owners_thread_t3_hands_the_launching_thread_to_the_step() -> None:
    assert "The launching thread then follows launch's **Owner's thread** in SKILL.md." in T3_GUIDE.read_text()


def test_owners_thread_glossary_names_both_roles() -> None:
    glossary = " ".join(GLOSSARY.read_text().split())
    assert "**Owner's thread** The thread the owner launched a run from." in glossary
    assert "**Orchestrator session** The run's lead." in glossary


def test_owners_thread_the_docs_list_it_after_start() -> None:
    for doc in (README, ROOT / "docs" / "reference.md"):
        assert "Preflight → Brief → Confirm → Start → Owner's thread." in doc.read_text(), f"{doc.name} must list the Owner's thread step"


# decision-criteria 05: a plan that needs more than five owner answers stops and re-scopes.
def test_question_cap_plan_auto_end_stops_at_the_sixth_human_entry() -> None:
    end = next(l for l in plan_auto_section().splitlines() if l.startswith("- **End.**"))
    _pinned(_live_sentences(end), "plan --auto's End", _has("sixth `human` entry"), "containing 'sixth `human` entry'",
            "When a plan's sixth `human` entry would be posted, the plan stops asking and ends with its list and one more entry recommending that the spec be re-scoped at product level; returned entries and hard stops are not counted.")


# decision-criteria 06: the run-end retrospective counts revised rulings.
DECISION_REVIEW = "Before the final status, a fresh delegate on the retrospective route runs the decision review: it lists each ruling later revised (an owner's ✗ or an answer against a recommendation, an upward re-size, a dismissed finding raised again), counts rulings made, rulings revised and rulings with no check possible, and proposes each change as a human entry per [Ask](#ask); it never edits the skill."


def test_decision_review_runs_at_every_stop_and_never_edits_the_skill() -> None:
    _pinned(_stop_sentences(), "run's Stop", _has("decision review"), "containing 'decision review'", DECISION_REVIEW)


def test_decision_review_harden_runs_it_too() -> None:
    harden = section("harden")
    assert "2. **Decision review.** Only when you run `/autopilot harden`, never from run's **Pick the next unit from the state**, run the decision review from run's **Stop** over the runs since the last harden." in harden
    assert "decision review" not in harden.split("2. **Decision review.**")[0]


def test_decision_review_t3_finish_is_the_same_delegate() -> None:
    assert "In a run it is the same delegate as the decision review in SKILL.md's run **Stop**, not a second one." in T3_GUIDE.read_text()


def test_reload_state_resumes_the_extended_bound() -> None:
    assert "resume the turn tally and any extended bound from the latest checkpoint" in section("run")


def test_orchestrator_is_the_session_that_runs_run() -> None:
    assert "The session that runs `run` is the **orchestrator**" in roles_text()
    assert "- orchestrator, which is the session that runs `run`;" in (ROOT / "docs" / "reference.md").read_text()


def test_decision_review_never_runs_from_the_mid_run_harden_call() -> None:
    pick = step_text(section("run"), "Pick the next unit from the state")
    assert "harden's **reflect and correct**" in pick
    assert "decision review" not in pick


def test_glossary_owners_thread_is_t3_only() -> None:
    glossary = (ROOT / "GLOSSARY.md").read_text()
    assert "Under T3 the owner talks to the owner's thread, not to it." in glossary
    assert "In Claude Code without T3, one session is both." in glossary


def test_harden_rows_name_the_decision_review() -> None:
    assert "for repeat mistakes, then the decision review. Needs pstack." in README.read_text()
    assert "lint rules or tests, then the decision review. Needs pstack." in (ROOT / "docs" / "reference.md").read_text()
    assert "reflect → correct → decision review" in (ROOT / "docs" / "how-it-works.md").read_text()
