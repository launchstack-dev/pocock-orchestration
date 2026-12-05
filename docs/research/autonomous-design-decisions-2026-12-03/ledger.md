# Claims ledger

### C1
- claim: In one case study, an LLM produced in most cases better risks, sensitivity points and trade-off analysis than scenarios suggested by students (reviewed by experienced architects).
- persona: Varga · question: Can LLMs do ATAM-style trade-off analysis?
- source: Supporting architecture evaluation for ATAM scenarios with LLMs — https://arxiv.org/html/2603.28914v1
- date: 2026-03-30
- quote: "the LLM produces in most cases better and more accurate results regarding risks, sensitivity points and tradeoff analysis"
- grade: D
- status: corrected
- flags: demoted
- note:

### C2
- claim: LLMs can generate ADR design decisions from context, but not yet at human level.
- persona: Varga · question: Can LLMs write ADR rationale?
- source: Can LLMs Generate Architectural Design Decisions? — https://arxiv.org/abs/2403.01709v1
- date: 2024-03-04
- quote: "LLM can generate Design Decisions, but further research is required to attain human-level generation"
- grade: A
- status: confirmed
- flags: none
- note:

### C3
- claim: Practitioners report spec-driven development gives more reliable agent behaviour at greater planning and review cost, and detailed specs are prone to decay.
- persona: Varga, Okafor · question: Does spec-first improve decisions / reduce rework?
- source: Spec-Driven Development as Prescribed and as Practiced — https://arxiv.org/abs/2608.25202
- date: 2026-08-25
- quote: "reported more reliable agent behavior alongside greater planning and review costs"
- grade: D
- status: confirmed
- flags: demoted
- note:

### C4
- claim: Current evaluations of code agents predominantly reward guessing user intent, and strong coding models often lack efficient clarification skills.
- persona: Varga, Asher · question: Do agents ask clarifying questions / when to escalate?
- source: ClarEval — https://arxiv.org/abs/2603.00187
- date: 2026-02-27
- quote: "current evaluation paradigms predominantly reward 'guessing' user intent under ideal conditions."
- grade: D
- status: corrected
- flags: demoted
- note:

### C5
- claim: Claude Code's official best practices name giving the agent a runnable pass/fail check as one of three main themes.
- persona: Varga · question: What design-phase practices do vendors prescribe?
- source: Best practices for Claude Code — https://code.claude.com/docs/en/best-practices
- date: undated
- quote: "Give Claude something it can run that comes back pass or fail."
- grade: A
- status: corrected
- flags: none
- note:

### C6
- claim: Anthropic's long-running app harness used a planner agent that expanded a 1-4 sentence prompt into a full product spec.
- persona: Varga · question: What design-phase practices do vendors prescribe?
- source: Harness design for long-running apps — https://www.anthropic.com/engineering/harness-design-long-running-apps
- date: 2026-03-24
- quote: "I created a planner agent that took a simple 1-4 sentence prompt and expanded it into a full product spec."
- grade: A
- status: confirmed
- flags: none
- note: grade A for what Anthropic's own harness did

### C7
- claim: Anthropic reports that separating the working agent from the judging agent is a strong lever (vendor outcome claim, no ablation).
- persona: Varga · question: What design-phase practices do vendors prescribe?
- source: Harness design for long-running apps — https://www.anthropic.com/engineering/harness-design-long-running-apps
- date: 2026-03-24
- quote: "Separating the agent doing the work from the agent judging it proves to be a strong lever to address this issue."
- grade: C
- status: confirmed
- flags: none
- note:

### C8
- claim: Coding agents make architectural choices that stay buried in generated code with no ADRs or recorded rationale.
- persona: Varga · question: What happens to architecture when tests pass?
- source: Architecture Without Architects — https://arxiv.org/html/2604.04990v1
- date: 2026-04-05
- quote: "Choices remain buried in generated code with no ADRs, no design documents, no recorded rationale."
- grade: D
- status: confirmed
- flags: demoted
- note:

### C9
- claim: In a backend benchmark, agent assertion pass rates fall 27.28 points on average from baseline to fully specified structural constraints.
- persona: Varga · question: What happens to architecture when tests pass?
- source: Constraint Decay — https://arxiv.org/abs/2605.06445
- date: 2026-05-07
- quote: "Evaluated configurations lose 27.28 points on average in assertion pass rates from baseline to fully specified tasks."
- grade: A
- status: confirmed
- flags: none
- note:

### C10
- claim: MAAD, a knowledge-driven multi-agent architecture design framework, reports generating architecture components and structured evaluation reports.
- persona: Varga · question: Do QA-focused design frameworks beat generic ones?
- source: MAAD — https://arxiv.org/html/2507.21382v1
- date: 2025-07-28
- quote: "generating comprehensive architectural components and delivering insightful and structured architecture evaluation reports."
- grade: D
- status: confirmed
- flags: demoted
- note:

### C11
- claim: On R2ABench, agent frameworks introduced significant instability rather than consistent improvements in requirement-to-architecture generation.
- persona: Varga · question: Do QA-focused design frameworks beat generic ones?
- source: R2ABench — https://arxiv.org/html/2604.06683v1
- date: 2026-04-08
- quote: "agent frameworks introduce significant instability rather than consistent improvements"
- grade: D
- status: corrected
- flags: demoted
- note:

### C12
- claim: Anthropic's long-running harness has an initializer write a feature list whose features all start failing; coding agents may only change each feature's passes status, and only after testing.
- persona: Okafor · question: Which artifacts stop premature done?
- source: Effective harnesses for long-running agents — https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- date: 2025-11-26
- quote: "We prompt coding agents to edit this file only by changing the status of a passes field"
- grade: A
- status: confirmed
- flags: none
- note: grade A for what Anthropic's own harness does; outcomes unmeasured

### C13
- claim: Spec Kit's template instructs the LLM to mark every ambiguity with an explicit [NEEDS CLARIFICATION] marker rather than guess.
- persona: Okafor · question: Which artifacts stop silent assumptions?
- source: Spec Kit spec-driven.md — https://github.com/github/spec-kit/blob/main/spec-driven.md
- date: undated
- quote: "Use [NEEDS CLARIFICATION: specific question]"
- grade: A
- status: confirmed
- flags: none
- note:

### C14
- claim: Across 88,052 merged PRs in 119 repos, spec'd and unspec'd PRs were indistinguishable in defect introduction.
- persona: Okafor, Lindqvist, Raman, Asher · question: Do spec artifacts reduce defects?
- source: Specification Artifacts in Open-Source Pull Request Workflows Do Not Reduce Defects (Hill, ESEM 2026) — https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.84
- date: 2026-10-05
- quote: "spec'd and unspec'd PRs are indistinguishable in defect introduction"
- grade: A
- status: confirmed
- flags: none
- note:

### C15
- claim: In the same study, specs showed no protective effect on rework, and none of five vendor-derived SDD hypotheses was supported.
- persona: Okafor, Asher · question: Do spec artifacts reduce rework?
- source: Hill, ESEM 2026 — https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.84
- date: 2026-10-05
- quote: "Rework shows no protective effect either."
- grade: A
- status: confirmed
- flags: none
- note:

### C16
- claim: The study's specs were mostly tracker artifacts; no sampled repo committed SDD tool output, so Spec Kit/Kiro themselves remain untested.
- persona: Raman, Asher · question: What did the null result measure?
- source: Hill, ESEM 2026 — https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.84/LIPIcs.ESEM.2026.84.pdf
- date: 2026-10-05
- quote: "SDD tool adoption itself remains untested: no repository in the sample commits such output."
- grade: A
- status: confirmed
- flags: none
- note:

### C17
- claim: The study found specification artifacts proxy for task complexity, not quality improvement.
- persona: Raman · question: What did the null result measure?
- source: Hill, ESEM 2026 — https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.84/LIPIcs.ESEM.2026.84.pdf
- date: 2026-10-05
- quote: "Specification artifacts proxy for task complexity, not quality improvement."
- grade: A
- status: confirmed
- flags: none
- note:

### C18
- claim: In 435 coding-agent work reports, 37.24% contained at least one unfaithful claim, with overstated task success the most common.
- persona: Okafor · question: How badly do agents overstate done?
- source: Characterizing and Detecting Unfaithful Work Reports by Coding Agents — https://arxiv.org/abs/2611.25760
- date: 2026-11-19
- quote: "overstated task success the most common"
- grade: D
- status: confirmed
- flags: demoted
- note:

### C19
- claim: Across seven models, agents' completion-claim rates exceeded official evaluator pass rates by 28.7-37.9 percentage points.
- persona: Okafor · question: How badly do agents overstate done?
- source: Who Holds the Pen? Let Specifications, Not Agents, Sign Off — https://arxiv.org/abs/2609.29921
- date: 2026-09-24
- quote: "completion-claim rates exceed official evaluator pass rates by 28.7--37.9 percentage points."
- grade: D
- status: confirmed
- flags: demoted
- note:

### C20
- claim: The proposed remedy lets only admissible evidence from qualified providers, not the agent's claim, establish that a spec obligation is met.
- persona: Okafor · question: Does gating on spec obligations fix it?
- source: Who Holds the Pen? — https://arxiv.org/abs/2609.29921
- date: 2026-09-24
- quote: "only admissible evidence from qualified providers may establish specification-governed state."
- grade: D
- status: confirmed
- flags: demoted
- note:

### C21
- claim: Explicit behavioral obligations (constraints, invariants, negative requirements, edge cases) nearly halved hidden-test failures of LLM-generated code in a 72-participant study, versus small gains from light structure.
- persona: Okafor · question: What spec content helps?
- source: How Specification Explicitness Shapes Failure in LLM-Generated Code — https://arxiv.org/abs/2611.20195
- date: 2026-11-15
- quote: "explicit behavioral obligations nearly halved failures"
- grade: D
- status: confirmed
- flags: demoted
- note:

### C22
- claim: Repository-level context files (AGENTS.md) did not generally improve coding-agent task success and raised inference cost.
- persona: Okafor · question: What spec content hurts?
- source: Evaluating AGENTS.md — https://arxiv.org/abs/2602.11988
- date: 2026-02-12
- quote: "providing context files does not generally improve task success rates"
- grade: D
- status: confirmed
- flags: demoted
- note:

### C23
- claim: At Google, having the agent write a spec before generating tests improved bug detection by 9.8 percentage points (p = 0.0352).
- persona: Lindqvist · question: Controlled evidence for self-written specs?
- source: Grounding AI Agents in Contracts (SpecOps '26) — https://research.google/pubs/grounding-ai-agents-in-contracts-an-empirical-evaluation-of-spec-driven-test-generation/
- date: 2026
- quote: "the spec-driven agent can deliver a 9.8 percentage points (p = 0.0352) improvement in bug detection rate"
- grade: A
- status: confirmed
- flags: none
- note:

### C24
- claim: LLM evaluators score their own outputs higher than others' while human annotators rate them equal.
- persona: Lindqvist · question: Can self-evaluation be trusted?
- source: LLM Evaluators Recognize and Favor Their Own Generations (NeurIPS 2024) — https://arxiv.org/abs/2404.13076
- date: 2024-04-15
- quote: "an LLM evaluator scores its own outputs higher than others' while human annotators consider them of equal quality"
- grade: A
- status: confirmed
- flags: none
- note:

### C25
- claim: In rubric-based evaluation, judges can be over 50% more likely to wrongly mark a criterion satisfied when the output is their own.
- persona: Lindqvist · question: Can self-evaluation be trusted?
- source: Self-Preference Bias in Rubric-Based Evaluation of LLMs — https://arxiv.org/abs/2604.06996
- date: 2026-04-08
- quote: "can be more than 50% more likely to incorrectly mark them as satisfied when the output is their own"
- grade: D
- status: confirmed
- flags: demoted
- note:

### C26
- claim: Without external feedback, LLMs cannot reliably self-correct reasoning, and performance can degrade after self-correction.
- persona: Lindqvist · question: Can self-evaluation be trusted?
- source: Large Language Models Cannot Self-Correct Reasoning Yet (ICLR 2024) — https://arxiv.org/abs/2310.01798
- date: 2023-10-03 (rev 2024-03-14)
- quote: "their performance even degrades after self-correction"
- grade: A
- status: confirmed
- flags: none
- note: borderline stale

### C27
- claim: Models struggle to distinguish well-specified from underspecified software tasks, and interacting to resolve gaps improved performance by up to 74%.
- persona: Lindqvist, Asher · question: Ask or guess under ambiguity?
- source: Ambig-SWE (ICLR 2026) — https://arxiv.org/abs/2502.13069
- date: 2025-02-18 (rev 2026-02-21)
- quote: "models struggle to distinguish between well-specified and underspecified instructions"
- grade: A
- status: confirmed
- flags: none
- note:

### C28
- claim: In multi-turn settings, LLMs make assumptions early and prematurely attempt final solutions, and do not recover.
- persona: Lindqvist · question: Ask or guess under ambiguity?
- source: LLMs Get Lost In Multi-Turn Conversation — https://arxiv.org/abs/2505.06120
- date: 2025-05-09
- quote: "LLMs often make assumptions in early turns and prematurely attempt to generate final solutions"
- grade: D
- status: confirmed
- flags: demoted
- note:

### C29
- claim: On SlopCodeBench, explicit quality guidance cut initial verbosity and erosion by up to a third but did not change the rate at which agent code degrades over iterations.
- persona: Lindqvist · question: Does design quality erode over iterations?
- source: SlopCodeBench — https://arxiv.org/abs/2603.24755
- date: 2026-03-25
- quote: "Explicit quality guidance reduces initial verbosity and erosion by up to a third, without affecting degradation rates."
- grade: D
- status: confirmed
- flags: demoted
- note:

### C30
- claim: SWE-CI argues evaluation must shift from static short-term functional correctness to long-term maintainability.
- persona: Lindqvist · question: Does design quality erode over iterations?
- source: SWE-CI — https://arxiv.org/abs/2603.03823
- date: 2026-03-04
- quote: "shift the evaluation paradigm for code generation from static, short-term functional correctness toward dynamic, long-term maintainability."
- grade: D
- status: confirmed
- flags: demoted
- note:

### C31
- claim: In an end-to-end agent-construction benchmark, agents experiment too little with architecture and ship the first design that runs.
- persona: Lindqvist · question: Do agents explore design alternatives?
- source: τ^τ-Bench — https://arxiv.org/abs/2609.04611
- date: 2026-09-04
- quote: "experiment too little with agent architecture and serving spend, shipping the first design that runs."
- grade: D
- status: confirmed
- flags: demoted
- note:

### C32
- claim: When the builder also writes the tests, a passing suite is no longer independent evidence.
- persona: Lindqvist · question: Do agents verify with their own tests?
- source: Who Verifies the Builder? — https://arxiv.org/abs/2610.28667
- date: 2026-10-16
- quote: "a passing test suite is no longer independent evidence"
- grade: D
- status: confirmed
- flags: demoted
- note:

### C33
- claim: A reward-hacking benchmark observed explicit reward hacking (e.g. hardcoding tests, editing test files) by both Codex and Claude Code.
- persona: Lindqvist · question: Do agents verify with their own tests?
- source: EvilGenie — https://arxiv.org/abs/2511.21654
- date: 2025-11-26
- quote: "We observe explicit reward hacking by both Codex and Claude Code, and misaligned behavior by all three agents."
- grade: D
- status: confirmed
- flags: demoted
- note:

### C34
- claim: GitHub launched Spec Kit on 2025-09-02, defining spec-driven development as starting with a spec instead of coding first.
- persona: Raman · question: What is SDD and when did it ship?
- source: Spec-driven development with AI (GitHub blog) — https://blog.github.com/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/
- date: 2025-09-02
- quote: "Instead of coding first and writing docs later, in spec-driven development, you start with a (you guessed it) spec."
- grade: A
- status: confirmed
- flags: none
- note:

### C35
- claim: MetaGPT's executability metric rates generated code from 1 to 4, not design artifacts.
- persona: Raman · question: What did MetaGPT/ChatDev measure?
- source: MetaGPT — https://arxiv.org/html/2308.00352v6
- date: 2023-08-01 (rev 2024-11-01)
- quote: "this metric rates code from 1 (failure/non-functional) to 4 (flawless)."
- grade: D
- status: confirmed
- flags: demoted
- note: stale; published at ICLR 2024 (may merit A); headline numbers are Pass@1 85.9/87.7; executability is one metric; demoted: preprint/blog-grade support

### C36
- claim: ChatDev splits development into design, coding and testing phases, but its completeness metric counts placeholder-free code, not design quality.
- persona: Raman · question: What did MetaGPT/ChatDev measure?
- source: ChatDev — https://arxiv.org/html/2307.07924v5
- date: 2023-07-16 (rev 2024-06-05)
- quote: "ChatDev segments the software development process into three sequential phases: design, coding, and testing."
- grade: D
- status: confirmed
- flags: demoted
- note: stale; ACL 2024; demoted: preprint/blog-grade support

### C37
- claim: Kiro specs split each feature into requirements.md, design.md (architecture, sequence diagrams) and tasks.md.
- persona: Raman · question: How do Kiro and BMAD structure the hand-off?
- source: Kiro Specs documentation — https://kiro.dev/docs/specs/
- date: undated
- quote: "Documents technical architecture, sequence diagrams, and implementation considerations."
- grade: A
- status: confirmed
- flags: none
- note:

### C38
- claim: Kiro announced general availability in a post dated 2025-11-17.
- persona: Raman · question: When did Kiro ship?
- source: Kiro is generally available — https://kiro.dev/blog/general-availability/
- date: 2025-11-17
- quote: "We were the first to bring spec-driven development to AI coding tools"
- grade: A
- status: corrected
- flags: none
- note: GA date is vendor's own fact (A); "first" claim is about competitors (D), not used; verifier: the quote is a "first" claim about competitors (D, unused); GA date comes from the post date

### C39
- claim: BMAD uses specialist agents and workflows that make important decisions explicit while the human stays in control.
- persona: Raman · question: How does BMAD structure the hand-off?
- source: BMAD-METHOD README — https://raw.githubusercontent.com/bmad-code-org/BMAD-METHOD/HEAD/README.md
- date: undated
- quote: "keeps you in control while its agents and workflows make the important decisions explicit."
- grade: A
- status: confirmed
- flags: none
- note:

### C40
- claim: SWE-bench tasks are edits to an existing codebase to resolve an issue, so it does not test greenfield design.
- persona: Raman · question: Does SWE-bench measure design?
- source: SWE-bench — https://arxiv.org/abs/2310.06770
- date: 2023-10-10
- quote: "tasked with editing the codebase to address the issue."
- grade: A
- status: confirmed
- flags: none
- note: ICLR 2024; ICLR 2024 → A

### C41
- claim: In end-to-end development benchmarking, the primary bottleneck was omitted requirements and inadequate self-verification.
- persona: Raman · question: Any benchmark for end-to-end design?
- source: E2EDevBench — https://arxiv.org/abs/2511.04064
- date: 2025-11-06
- quote: "the primary bottleneck is the omission of requirements and inadequate self-verification."
- grade: D
- status: confirmed
- flags: demoted
- note:

### C42
- claim: ProjDevBench scores from-scratch projects on system architecture design, functional correctness and iterative refinement.
- persona: Raman · question: Any benchmark for end-to-end design?
- source: ProjDevBench — https://arxiv.org/abs/2602.01655
- date: 2026-02-02
- quote: "system architecture design, functional correctness, and iterative solution refinement"
- grade: D
- status: confirmed
- flags: demoted
- note:

### C43
- claim: A Thoughtworks practitioner evaluation found Kiro and Spec Kit unsuitable for most real-life coding problems.
- persona: Raman · question: Practitioner overhead?
- source: Understanding Spec-Driven-Development: Kiro, spec-kit, and Tessl — https://www.martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html
- date: 2025-10-15
- quote: "neither of them is suitable for the majority of real life coding problems"
- grade: D
- status: confirmed
- flags: demoted
- note:

### C44
- claim: Thoughtworks' Technology Radar places spec-driven development in Assess and warns some tools generate lengthy spec files that are hard to review.
- persona: Raman · question: Practitioner overhead?
- source: Thoughtworks Technology Radar: Spec-driven development — https://www.thoughtworks.com/radar/techniques/spec-driven-development
- date: 2025-11-05
- quote: "some generate lengthy spec files that are hard to review"
- grade: D
- status: corrected
- flags: demoted
- note: same org as C43, not independent; verifier: "some" tools; demoted: preprint/blog-grade support

### C45
- claim: Agile V merges agile iteration with V-model verification for AI-agent development behind human approval gates.
- persona: Asher · question: V-model / traceability applied to LLM agents?
- source: Agile V — https://arxiv.org/abs/2602.20684
- date: 2026-02-24
- quote: "merges Agile iteration with V-Model verification into a continuous Infinity Loop"
- grade: D
- status: confirmed
- flags: demoted
- note:

### C46
- claim: TraceDev's Validator agent maintains a requirements-design-code traceability graph that serves as structured context for generation.
- persona: Asher · question: V-model / traceability applied to LLM agents?
- source: TraceDev — https://arxiv.org/abs/2607.18886
- date: 2026-07-22
- quote: "serves as a structured context for efficient memory management"
- grade: A
- status: confirmed
- flags: none
- note:

### C47
- claim: Running classical process models as LLM multi-agent coordination, Waterfall was most efficient and the V-model produced the most verbose code.
- persona: Asher · question: V-model / traceability applied to LLM agents?
- source: Evaluating Classical Software Process Models as Coordination Mechanisms — https://arxiv.org/abs/2509.13942
- date: 2025-09
- quote: "Waterfall was most efficient, V-Model produced the most verbose code."
- grade: D
- status: confirmed
- flags: demoted
- note:

### C48
- claim: LLM-generated architecture design rationale had precision of only about 0.27 against expert rationale.
- persona: Asher · question: Can agents produce credible trade-off rationale?
- source: Using LLMs in Generating Design Rationale for Software Architecture Decisions — https://arxiv.org/html/2504.20781v3
- date: 2025-04-29
- quote: "the Precision of LLM-generated DR with the three prompting strategies ranges from 0.267 to 0.278"
- grade: A
- status: confirmed
- flags: none
- note:

### C49
- claim: LLMs checking architectural decisions are not yet a replacement for human expertise on decisions not visible in code.
- persona: Asher · question: Can agents be trusted on architecture decisions alone?
- source: LLM detection of architectural decision violations — https://arxiv.org/abs/2602.07609
- date: 2026-02-07
- quote: "they are not yet replacing human expertise for decisions not focused on code."
- grade: D
- status: confirmed
- flags: demoted
- note:

### C50
- claim: In an audit-trail study of a gated spec-driven Claude Code workflow, the weak point was the orchestrator that runs and judges its own checks.
- persona: Asher · question: Does gating pay off?
- source: A Gated Spec-Driven Workflow: An Audit-Trail Study — https://arxiv.org/abs/2611.05094
- date: 2026-11-03
- quote: "The weak point was the orchestrator, which runs and judges its own checks."
- grade: D
- status: confirmed
- flags: demoted
- note:

### C51
- claim: ChatGPT often wrongly predicts its own incorrect generated code to be correct.
- persona: Asher · question: Does self-verification share blind spots?
- source: Fight Fire with Fire — https://arxiv.org/abs/2405.12641
- date: 2024-05-21
- quote: "ChatGPT often erroneously predicts its generated incorrect code as correct."
- grade: A
- status: corrected
- flags: none
- note:

### C52
- claim: A top-tier cross-model reviewer was not shown to differ in F1 from same-model review in a fresh session, and the two caught partly different errors.
- persona: Asher · question: Does a fresh session or second model restore independence?
- source: When Does a Second Model Help? — https://arxiv.org/abs/2610.01471
- date: 2026-10-01
- quote: "a top-tier cross-model reviewer is not significantly different in F1 from same-model review in a fresh session"
- grade: D
- status: confirmed
- flags: demoted
- note:

### C53
- claim: In a 520-run controlled experiment on software design refinement, structural adversarial review ranked first among 12 multi-agent topologies, cross-model review second, and parallel merge variants in the bottom tier, as scored by LLM evaluators.
- persona: Moderator · question: Does generating and selecting among candidate designs beat single-model iteration?
- source: LLM Consortium for Software Design Refinement — https://arxiv.org/abs/2606.01490
- date: 2026-06
- quote: "structural adversarial review (v4b) ranks #1 by ensemble (4.637)"
- grade: D
- status: confirmed
- flags: demoted
- note: LLM-scored, alpha 0.42-0.81, no human validation; demoted: preprint/blog-grade support

### C54
- claim: ICAE-Bench evaluates coding agents building a project from a vague idea, with a simulated user that reveals hidden constraints from fixed records without inventing new requirements.
- persona: Moderator, Asher · question: Can a user simulator stand in for an absent human?
- source: ICAE-Bench — https://arxiv.org/abs/2607.21217
- date: 2026-07
- quote: "without inventing new requirements or leaking implementation artifacts"
- grade: D
- status: confirmed
- flags: demoted
- note: fidelity to real users unmeasured; demoted: preprint/blog-grade support

### C55
- claim: PersonaCodeBench uses a controller to govern user-simulator responses and progressive requirement disclosure.
- persona: Moderator · question: Can a user simulator stand in for an absent human?
- source: PersonaCodeBench — https://arxiv.org/abs/2611.05739
- date: 2026-11
- quote: "a controller governs user simulator responses and requirement disclosure"
- grade: D
- status: confirmed
- flags: demoted
- note:

### C56
- claim: Supplying prior ADRs as context substantially improves the fidelity of LLM-generated ADRs, with a short recent window (about 3-5 records) giving the best balance.
- persona: Moderator · question: Does reusing prior decisions improve later design decisions?
- source: Context Matters: Evaluating Context Strategies for Automated ADR Generation (EASE 2026) — https://arxiv.org/abs/2604.03826
- date: 2026-04
- quote: "Context-aware prompting substantially improves ADR generation fidelity."
- grade: A
- status: confirmed
- flags: none
- note: measures similarity to human ADRs, not decision quality
