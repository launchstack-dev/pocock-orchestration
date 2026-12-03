"""Every skill SKILL.md sequences still exists after a pack upgrade."""

import glob
import os
import re
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "autopilot" / "SKILL.md"
HOME = Path.home()
ROOTS = [HOME / ".claude/skills", HOME / ".agents/skills"]
# The installed plugin, not the marketplace clone (Cursor-flavoured source).
PSTACK = sorted(glob.glob(str(HOME / ".claude/plugins/cache/*/pstack/*/skills")))

GSTACK = ["plan-design-review", "plan-eng-review", "design-consultation",
          "design-shotgun", "design-review", "cso", "land-and-deploy", "canary"]
POCOCK = ["setup-matt-pocock-skills", "grill-with-docs", "prototype",
          "codebase-design", "to-spec", "to-tickets", "implement-spec", "tdd",
          "code-review", "triage", "wayfinder", "grilling"]
OURS = ["flows"]  # this repo's own skills, symlinked into ~/.claude/skills
PSTACK_SKILLS = ["create-verification-skill", "maintain-verification-skill",
                 "blast-radius", "interrogate", "show-me-your-work", "ketchup",
                 "reflect", "correct", "architect", "setup-pstack"]


def found(name, roots):
    return any((Path(r) / name / "SKILL.md").is_file() for r in roots)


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


def test_build_announces_a_missing_verify_skill_first():
    build = SKILL.read_text().split("## `/autopilot build`")[1]
    check = build.find("verify-skill check")
    assert 0 <= check < build.find("6. **Build.**"), "verify check must come first"


def test_verify_map_refresh_only_up_front_or_in_harden():
    text = SKILL.read_text()
    build = text.split("## `/autopilot build`")[1].split("\n## ")[0]
    preflight, after_start = build.split("6. **Build.**")
    harden = text.split("## `/autopilot harden`")[1]
    assert "maintain-verification-skill" not in after_start, "maintain runs mid-build"
    assert "stale" in preflight.lower(), "build must offer a stale-map refresh up front"
    assert "maintain-verification-skill" in harden


def test_build_requires_setup_and_routing_names_one_owner_per_job():
    text = SKILL.read_text()
    setup = text.split("## `/autopilot setup`")[1].split("## `/autopilot plan`")[0]
    block = setup.split("```markdown")[1].split("```")[0]
    assert block.lstrip().startswith("## Skill routing"), "gstack must see its heading"
    assert "<!-- autopilot" in block
    for gone in ("/review", "/investigate", "/spec", "/verify"):
        line = next(x for x in block.splitlines() if x.startswith("- Not used"))
        assert gone in line, f"{gone} must be marked not used"
    build = text.split("## `/autopilot build`")[1]
    assert build.find("setup check") < build.find("verify-skill check") < build.find(
        "6. **Build.**"
    ), "build must check setup, then the verify skill, before any work"


def test_missing_setup_asks_then_runs_it():
    text = SKILL.read_text()
    build = text.split("## `/autopilot build`")[1].split("6. **Build.**")[0]
    assert "AskUserQuestion" in build
    assert "run every **`/autopilot setup`** step" in build
    assert "tell the user to run" not in build, "must ask and execute, not instruct"


def section(name):
    text = SKILL.read_text()
    return text.split(f"## `/autopilot {name}")[1].split("\n## ")[0]


def test_help_routes_every_subcommand():
    table = section("help")
    for cmd in ("setup", "plan", "build", "verify", "harden"):
        assert f"`/autopilot {cmd}`" in table, f"help never routes to {cmd}"


def test_setup_installs_packs_first_with_one_approval():
    setup = section("setup")
    assert setup.find("Packs, once per machine") < setup.find("1. **Pocock.**")
    assert "AskUserQuestion" in setup
    assert "Skip its step 7" in setup, "setup-pstack must not build a second verify"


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
    build = section("build").split("6. **Build.**")[0]
    assert "CONTEXT.md" in build and "GLOSSARY.md" in build


def test_build_checks_ticket_graph_before_implement_spec():
    pre = section("build").split("6. **Build.**")[0]
    graph = pre.find("ticket-graph check")
    assert graph > pre.find("verify-skill check") >= 0, "graph check runs last"
    assert "Blocked by:" in pre and "waves" in pre
    assert "Never build it" in pre and "/autopilot triage" in pre


def test_prove_is_off_unless_flagged():
    build = section("build")
    assert "OFF by default" in build and "`--prove`" in build
    assert "only with `--prove`" in build.split("6. **Build.**")[0]


def test_arena_is_human_only_and_not_in_build():
    text = SKILL.read_text()
    assert "/pstack:arena" in text.split("## `/autopilot help")[0]
    assert "arena" not in section("build").lower()


def test_models_are_assigned_per_delegation():
    models = SKILL.read_text().split("## Models")[1].split("\n## ")[0]
    for row in ("implementers", "fixer", "arbiter", "/cso", "independent review"):
        assert row in models
    assert models.count("`opus`") >= 3 and "`sonnet`" in models


def test_builders_escalate_and_can_be_overridden():
    models = SKILL.read_text().split("## Models")[1].split("\n## ")[0]
    assert "attempt 3 and later run on Opus" in models
    assert "--builder opus" in models and "--judge sonnet" in models


def test_qa_routed_by_hand_and_waves_avoid_file_collisions():
    text = SKILL.read_text()
    assert "/qa-only" in text.split("## `/autopilot setup`")[0]
    assert "/qa-only" not in section("build")
    assert "Collisions" in section("build")


def test_triage_routes_ready_issues_to_a_build_order():
    t = section("triage")
    assert "Pocock `triage`" in t and "ready-for-agent" in t
    assert "to-spec" in t and "to-tickets" in t, "related issues get edges"
    assert "/autopilot build #<n>" in t and "/autopilot plan" in t


def test_unattended_run_has_charter_bound_and_tracker_evidence():
    text = SKILL.read_text()
    assert text.find("## `/autopilot charter`") < text.find("## `/autopilot plan`"), "charter before plan"
    run = text.split("## `/autopilot run`")[1].split("\n## ")[0]
    assert "charter.md" in run and "Stop after <N> turns" in run, "run needs a charter and a turn bound"
    assert "tracker query" in run, "the /goal evaluator must see tracker output"


def test_plan_maps_flows_before_grilling():
    plan = SKILL.read_text().split("## `/autopilot plan`")[1].split("### `plan --auto`")[0]
    assert 0 <= plan.find("0. **Flows.**") < plan.find("1. **Decide.**"), "flows must come before grilling"


def test_plan_auto_never_waits_for_the_user():
    auto = SKILL.read_text().split("### `plan --auto`")[1].split("\n## ")[0]
    assert "Nothing in `--auto` waits for the user" in auto
    for step in ("grill-with-docs", "/plan-eng-review", "codebase-design", "to-spec", "to-tickets", "/plan-design-review"):
        assert step in auto, f"--auto must say who answers {step}'s questions"


def test_plan_auto_commits_its_files_on_the_integration_branch():
    auto = SKILL.read_text().split("### `plan --auto`")[1].split("\n## ")[0]
    assert "plan/<spec-slug>" in auto and "integration branch" in auto


def test_run_is_done_when_the_acceptance_checks_pass():
    text = SKILL.read_text()
    charter = text.split("## `/autopilot charter`")[1].split("\n## `/autopilot plan`")[0]
    assert "acceptance.json" in charter and '"check": "owner"' in charter
    assert "stop before build: off" in charter and "- returned:" in charter
    run = text.split("## `/autopilot run`")[1].split("\n## ")[0]
    assert "acceptance check" in run and "closing list" in run
    assert "docs/agents/acceptance.json on the base branch HEAD" in run, "launcher needs surfaced check output"
    assert "Unattended run" in (SKILL.parent / "T3.md").read_text()
