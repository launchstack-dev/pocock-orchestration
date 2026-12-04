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
    assert "N minus 3" in report or "N − 3" in report, "it stops dispatching and writes the table at N minus 3"
    assert "check-ins" in report, "the tally counts background-task notices and check-ins"
    assert "**Brief**" in report or "**Launcher**" in report, "the Report step names the condition's home so 'about N' and (b) resolve"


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
    for tier in ("agent", "panel", "returned", "human"):
        assert f"**{tier}:**" in ask, f"Ask must define the {tier} tier"
        assert f"**{tier}:**" not in plan_auto, f"plan --auto restates the {tier} tier"
    assert "red team" in ask and "red team" not in plan_auto
    assert "Ask" in plan_auto


def test_ask_states_tier_selection_order_and_the_defaults() -> None:
    ask = ask_section()
    assert re.search(r"human\W+(?:→\W*)?returned\W+(?:→\W*)?panel\W+(?:→\W*)?agent", ask)
    assert re.search(r"no line matches[^.]*`agent`", ask)
    assert re.search(r"setup, triage,? (?:or |and )?charter[^.]*`human`", ask)
    assert re.search(r"no charter[^.]*`human`", ask)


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
    for tier in ("agent", "panel", "returned", "human"):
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
    for tier in ("agent", "panel", "returned", "human"):
        assert f"**{tier}:**" not in flows


def test_t3_returns_asks_and_records_open_entries_without_restating_tiers() -> None:
    t3 = T3_GUIDE.read_text()
    assert re.search(r"(?i)\basks?\b[^.]*return|return[^.]*\basks?\b", t3)
    assert "human-tier" in t3 or "human tier" in t3
    assert "entry" in t3.lower()
    for tier in ("agent", "panel", "returned", "human"):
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


# PR #11 recheck: the no-charter default must cover every unattended question, not one case.
def test_ask_no_charter_default_covers_every_unattended_question() -> None:
    ask = ask_section()
    assert re.search(r"[Ww]ith no charter, every unattended question[^.]*`human`", ask), "Ask: with no charter, every unattended question is human"
    assert "every such question" not in ask, "Ask: 'such' narrows the no-charter default to one case"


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
    report = next(l for l in run_sec.splitlines() if l.startswith("5. **Report"))
    assert re.search(r"off\s+<run", stop), "Stop must name off <run id>"
    assert re.search(r"off\s+<run", report), "the turn-bound stop in Report must name off <run id>"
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
    assert "n minus 3" in report, "the N-3 stop rule stays in Report"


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
