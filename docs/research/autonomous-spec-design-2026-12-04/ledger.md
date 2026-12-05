# Claims ledger

### C1
- claim: Elicitron claims more latent needs than human interviews and more diversity from context-aware agents.
- persona: Ferreira-Lind, Natarajan · question: Which LLM elicitation methods using simulated stakeholders (Elicitron or MARE style) surface requirements that a single-agent spec misses, and how is "missed requirement" measured without a human gold standard?
- source: Elicitron: An LLM Agent-Based Simulation Framework for Design Requirements Elicitation — https://arxiv.org/abs/2404.16045v1
- date: 2024-04
- quote: "identifying a greater number of latent needs than conventional human interviews"
- grade: D
- status: pending
- flags: none
- note: 

### C2
- claim: MARE structures RE into four tasks, evaluated with metrics on models and human evaluation of specifications.
- persona: Ferreira-Lind · question: Which LLM elicitation methods using simulated stakeholders (Elicitron or MARE style) surface requirements that a single-agent spec misses, and how is "missed requirement" measured without a human gold standard?
- source: MARE: Multi-Agents Collaboration Framework for Requirements Engineering — https://arxiv.org/abs/2405.03256v1
- date: 2024-05-06
- quote: "MARE divides the RE process into four tasks: elicitation, modeling, verification, and specification."
- grade: D
- status: pending
- flags: none
- note: 

### C3
- claim: LLM ISO 29148 assessment has high recall and low precision, and manual verification is still needed.
- persona: Ferreira-Lind · question: Does an LLM applying ISO 29148 quality rules, or a conflict check, find ambiguous or contradictory requirements better than an unconstrained judge, and what is the evidence?
- source: Leveraging LLMs for the Quality Assurance of Software Requirements (RE 2024, RE@Next!) — https://arxiv.org/html/2408.10886v1
- date: 2024-08-20
- quote: "manual verification is still required, even if the number of misclassified requirements is lower."
- grade: A
- status: pending
- flags: none
- note: 

### C4
- claim: Hybrid pipelines beat LLM-only for duplicate and conflict detection.
- persona: Ferreira-Lind · question: Does an LLM applying ISO 29148 quality rules, or a conflict check, find ambiguous or contradictory requirements better than an unconstrained judge, and what is the evidence?
- source: PassionNet: An Innovative Framework for Duplicate and Conflicting Requirements Identification — https://arxiv.org/abs/2412.01657
- date: 2024-12-02
- quote: "hybrid predictive pipelines consistently outperforms other two types predictive pipelines"
- grade: D
- status: pending
- flags: none
- note: 

### C5
- claim: One agent checks generated Gherkin scenarios against self-healing causal-effect graphs, scored on the authors' own benchmark.
- persona: Ferreira-Lind · question: Does translating a spec into a formal or executable form (LTL, SMT, generated scenarios) give the agent a non-LLM check for contradictions and gaps?
- source: Think Like an Engineer: A Neuro-Symbolic Collaboration Agent for Generative Software Requirements Elicitation and Self-Review — https://arxiv.org/abs/2507.14969
- date: 2025-07-20
- quote: "achieves an 87% coverage rate and raises diversity by 51.88%."
- grade: D
- status: pending
- flags: none
- note: 

### C6
- claim: The planner expands a 1-4 sentence prompt into a full product spec.
- persona: Oyelaran · question: What actually goes in the planner prompt of a working plan-then-build harness to decide scope and technical depth, and why not let the planner specify the implementation?
- source: Harness design for long-running application development — https://www.anthropic.com/engineering/harness-design-long-running-apps
- date: 2026-03-24
- quote: "took a simple 1-4 sentence prompt and expanded it into a full product spec."
- grade: A
- status: pending
- flags: none
- note: 

### C7
- claim: The planner stays high-level because granular errors in the spec would cascade into the implementation.
- persona: Oyelaran · question: What actually goes in the planner prompt of a working plan-then-build harness to decide scope and technical depth, and why not let the planner specify the implementation?
- source: Harness design for long-running application development — https://www.anthropic.com/engineering/harness-design-long-running-apps
- date: 2026-03-24
- quote: "the errors in the spec would cascade into the downstream implementation."
- grade: A
- status: pending
- flags: none
- note: 

### C8
- claim: Removing the planner made the generator under-scope.
- persona: Oyelaran · question: What actually goes in the planner prompt of a working plan-then-build harness to decide scope and technical depth, and why not let the planner specify the implementation?
- source: Harness design for long-running application development — https://www.anthropic.com/engineering/harness-design-long-running-apps
- date: 2026-03-24
- quote: "under-scoped"
- grade: A
- status: pending
- flags: none
- note: 

### C9
- claim: Spec Kit uses reasonable defaults for unspecified details and records assumptions.
- persona: Oyelaran · question: With no human to answer, how does the spec step handle ambiguity, so it neither guesses silently nor stalls?
- source: speckit-specify SKILL.md (mirror of Spec Kit specify template) — https://cdn.jsdelivr.net/npm/@harness-forge/cli@1.5.5/.agents/skills/speckit-specify/SKILL.md
- date: undated
- quote: "Use reasonable defaults for unspecified details (document assumptions in Assumptions section)"
- grade: D
- status: pending
- flags: none
- note: 

### C10
- claim: Spec Kit caps the spec-validation loop at 3 iterations.
- persona: Oyelaran · question: With no human to answer, how does the spec step handle ambiguity, so it neither guesses silently nor stalls?
- source: speckit-specify SKILL.md (mirror of Spec Kit specify template) — https://cdn.jsdelivr.net/npm/@harness-forge/cli@1.5.5/.agents/skills/speckit-specify/SKILL.md
- date: undated
- quote: "Re-run validation until all items pass (max 3 iterations)"
- grade: D
- status: pending
- flags: none
- note: 

### C11
- claim: Spec Kit /clarify asks at most 5 questions per session.
- persona: Oyelaran · question: With no human to answer, how does the spec step handle ambiguity, so it neither guesses silently nor stalls?
- source: speckit-clarify SKILL.md (mirror of Spec Kit clarify template) — https://cdn.jsdelivr.net/npm/@harness-forge/cli@1.5.5/skills/speckit-clarify/SKILL.md
- date: undated
- quote: "Maximum of 5 total questions across the whole session."
- grade: D
- status: pending
- flags: none
- note: 

### C12
- claim: A separate evaluator reviews the generator's pre-build sprint contract until they agree.
- persona: Oyelaran · question: What replaces the human approval gate before build when nobody is there to review the plan?
- source: Harness design for long-running application development — https://www.anthropic.com/engineering/harness-design-long-running-apps
- date: 2026-03-24
- quote: "iterated until they agreed"
- grade: A
- status: pending
- flags: none
- note: 

### C13
- claim: Devin waits for user approval only when unsure of its plan.
- persona: Oyelaran · question: What replaces the human approval gate before build when nobody is there to review the plan?
- source: Devin 2.1 — https://cognition.com/blog/devin-2-1
- date: 2025-05-15
- quote: "will wait for user approval when it is unsure about its plan."
- grade: A
- status: pending
- flags: none
- note: 

### C14
- claim: Kiro's spec gates are human confirmations.
- persona: Oyelaran · question: What replaces the human approval gate before build when nobody is there to review the plan?
- source: Kiro requirements-first feature specs — https://kiro.dev/docs/specs/feature-specs/requirements-first/
- date: 2026-11-15
- quote: "Confirm when requirements meet your needs."
- grade: A
- status: pending
- flags: none
- note: 

### C15
- claim: Spec Kit /analyze is strictly read-only.
- persona: Oyelaran · question: Once a spec and plan exist, what does a pre-build critique pass check, and can it be autonomous and read-only?
- source: speckit-analyze SKILL.md (mirror of Spec Kit analyze template) — https://cdn.jsdelivr.net/npm/@harness-forge/cli@1.5.5/skills/speckit-analyze/SKILL.md
- date: undated
- quote: "STRICTLY READ-ONLY: Do not modify any files. Output a structured analysis report."
- grade: D
- status: pending
- flags: none
- note: 

### C16
- claim: Spec Kit /analyze rates constitution conflicts as automatically CRITICAL.
- persona: Oyelaran · question: Once a spec and plan exist, what does a pre-build critique pass check, and can it be autonomous and read-only?
- source: speckit-analyze SKILL.md (mirror of Spec Kit analyze template) — https://cdn.jsdelivr.net/npm/@harness-forge/cli@1.5.5/skills/speckit-analyze/SKILL.md
- date: undated
- quote: "Constitution conflicts are automatically CRITICAL and require adjustment of the spec, plan, or tasks."
- grade: D
- status: pending
- flags: none
- note: 

### C17
- claim: MetaGPT's authors claim structured intermediate outputs raise code-generation success.
- persona: Oyelaran · question: Once a spec and plan exist, what does a pre-build critique pass check, and can it be autonomous and read-only?
- source: MetaGPT (ICLR 2024; arXiv copy) — https://ar5iv.labs.arxiv.org/html/2308.00352
- date: 2023-08
- quote: "The use of intermediate structured outputs significantly increases the success rate of target code generation."
- grade: D
- status: pending
- flags: none
- note: 

### C18
- claim: LLM-generated user stories had higher recall across all evaluated domains than analyst-written stories.
- persona: Brückner · question: When no stakeholder is available, what is documented about what LLM-elicited requirements miss (tacit knowledge, quality attributes)? Is the failure mode omission or imprecision?
- source: Cross-Pollination user-story benchmark (LIPIcs ESEM 2026, paper 82) — https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.82
- date: 2026-10-05
- quote: "LLM-generated user stories achieve higher recall across all evaluated domains"
- grade: A
- status: pending
- flags: none
- note: 

### C19
- claim: Missing stories traced back to gaps in the input documents from elicitation.
- persona: Brückner · question: When no stakeholder is available, what is documented about what LLM-elicited requirements miss (tacit knowledge, quality attributes)? Is the failure mode omission or imprecision?
- source: Exploring the Use of LLMs for Requirements Specification in an IT Consulting Company — https://arxiv.org/html/2507.19113v1
- date: 2025-07-25
- quote: "This is due to missing or limited information in the input documents resulting from the requirement elicitation phase."
- grade: D
- status: pending
- flags: none
- note: 

### C20
- claim: Analysts judged LLM user stories to lack concrete functional specificity.
- persona: Brückner · question: When no stakeholder is available, what is documented about what LLM-elicited requirements miss (tacit knowledge, quality attributes)? Is the failure mode omission or imprecision?
- source: Exploring the Use of LLMs for Requirements Specification in an IT Consulting Company — https://arxiv.org/html/2507.19113v1
- date: 2025-07-25
- quote: "the US provide a list of feature without giving specificity on the concrete functionality."
- grade: D
- status: pending
- flags: none
- note: 

### C21
- claim: LLMs struggle to self-correct without external feedback.
- persona: Brückner · question: Can the agent's own critique pass repair its spec, or does that need an external check?
- source: Large Language Models Cannot Self-Correct Reasoning Yet (ICLR 2024) — https://arxiv.org/abs/2310.01798
- date: 2023-10
- quote: "LLMs struggle to self-correct their responses without external feedback."
- grade: A
- status: pending
- flags: none
- note: 

### C22
- claim: Directly prompting LLMs to clarify ambiguity in a problem description often gives irrelevant or inconsistent edits.
- persona: Brückner · question: Can the agent's own critique pass repair its spec, or does that need an external check?
- source: Automated Repair of Ambiguous Problem Descriptions for LLM-Based Code Generation — https://arxiv.org/abs/2505.07270
- date: 2025-05-12
- quote: "We find that directly prompting LLMs to clarify ambiguity often produces irrelevant or inconsistent edits."
- grade: D
- status: pending
- flags: none
- note: 

### C23
- claim: LLM-based test generation mainly captures actual program behaviour, which makes bug detection difficult.
- persona: Brückner · question: If the spec is made executable (tests as oracle), is that an independent oracle when the same agent writes the tests?
- source: Can we find bugs using LLM-generated oracles? — https://arxiv.org/abs/2410.21136
- date: 2024-10-28
- quote: "LLM-based test generation approaches mainly capture the actual program behavior making bug detection difficult."
- grade: D
- status: pending
- flags: none
- note: 

### C24
- claim: Design choices in LLM test generators can unintentionally validate faulty code.
- persona: Brückner · question: If the spec is made executable (tests as oracle), is that an independent oracle when the same agent writes the tests?
- source: Design choices made by LLM-based test generators prevent them from finding bugs — https://arxiv.org/abs/2412.14137
- date: 2024-12-18
- quote: "unintentionally validate faulty code"
- grade: D
- status: pending
- flags: none
- note: 

### C25
- claim: AWS tiers agent actions so that high-risk or irreversible ones need explicit human approval.
- persona: Brückner · question: Is there a documented rule for which design decisions an autonomous agent may take alone and which need a human?
- source: AGENTREL02-BP05 tiered human oversight (AWS Well-Architected Agentic AI Lens) — https://docs.aws.amazon.com/wellarchitected/latest/agentic-ai-lens/agentrel02-bp05.html
- date: undated
- quote: "Approve actions are high-risk or irreversible and require explicit human approval."
- grade: C
- status: pending
- flags: none
- note: 

### C26
- claim: Microsoft guidance requires approval for irreversible or production-affecting agent actions.
- persona: Brückner · question: Is there a documented rule for which design decisions an autonomous agent may take alone and which need a human?
- source: Define risk-based autonomy and action boundaries (Microsoft Learn) — https://learn.microsoft.com/en-gb/training/modules/governance-guardrails-operations/2-define-risk-based-autonomy
- date: 2026-05-22
- quote: "Require approval when actions are irreversible or affect production systems."
- grade: C
- status: pending
- flags: none
- note: 

### C27
- claim: AI-generated execution plans are prone to overreliance.
- persona: Brückner · question: Is there evidence that reviewers rubber-stamp coherent AI-authored plans?
- source: An Experimental Comparison of Cognitive Forcing Functions for Execution Plans in AI-Assisted Writing — https://arxiv.org/abs/2601.18033
- date: 2026-01-25
- quote: "these plans are themselves AI-generated and prone to overreliance"
- grade: D
- status: pending
- flags: none
- note: 

### C28
- claim: MetaGPT encodes Standardized Operating Procedures into prompt sequences.
- persona: Natarajan · question: What is MetaGPT's design-phase mechanism, and what headline numbers does the peer-reviewed paper report?
- source: MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework (ICLR 2024) — https://proceedings.iclr.cc/paper_files/paper/2024/hash/6507b115562bb0a305f1958ccc87355a-Abstract-Conference.html
- date: 2024
- quote: "MetaGPT encodes Standardized Operating Procedures (SOPs) into prompt sequences for more streamlined workflows"
- grade: A
- status: pending
- flags: none
- note: 

### C29
- claim: MetaGPT's Architect agent produces system architecture diagrams and interface definitions.
- persona: Natarajan · question: What is MetaGPT's design-phase mechanism, and what headline numbers does the peer-reviewed paper report?
- source: MetaGPT (arXiv HTML v6) — https://arxiv.org/html/2308.00352v6
- date: 2024
- quote: "the Architect agent devises technical specifications including system architecture diagrams and interface definitions."
- grade: D
- status: pending
- flags: none
- note: 

### C30
- claim: MetaGPT's headline numbers are code Pass@1, not design-quality scores.
- persona: Natarajan · question: What is MetaGPT's design-phase mechanism, and what headline numbers does the peer-reviewed paper report?
- source: MetaGPT (arXiv HTML v6) — https://arxiv.org/html/2308.00352v6
- date: 2024
- quote: "MetaGPT achieves a new state-of-the-art (SoTA) with 85.9% and 87.7% in Pass@1."
- grade: D
- status: pending
- flags: none
- note: 

### C31
- claim: MARE reports requirements models up to 15.4% better than state-of-the-art approaches.
- persona: Natarajan · question: Which LLM systems autonomously elicit requirements (Elicitron, MARE), and what do they report?
- source: MARE (arXiv abstract) — https://arxiv.org/abs/2405.03256
- date: 2024-05-06
- quote: "MARE can generate more correct requirements models and outperform the state-of-the-art approaches by 15.4%"
- grade: D
- status: pending
- flags: none
- note: 

### C32
- claim: SpecGen applies mutation operators to LLM-generated specs and selects verifiable ones.
- persona: Natarajan · question: What is SpecGen's generate-then-repair mechanism, and what success rate does it report?
- source: SpecGen: Automated Generation of Formal Program Specifications via Large Language Models — https://arxiv.org/abs/2401.08807
- date: 2024-01-16
- quote: "applies four mutation operators to the model-generated specifications and selects verifiable specifications from the mutated ones"
- grade: D
- status: pending
- flags: none
- note: 

### C33
- claim: SpecGen produced verifiable specs for 279 of 385 programs, against 247 for AutoSpec.
- persona: Natarajan · question: What is SpecGen's generate-then-repair mechanism, and what success rate does it report?
- source: SpecGen (arXiv HTML v5) — https://arxiv.org/html/2401.08807v5
- date: 2025
- quote: "279 out of the total 385 programs, outweighing 247 for AutoSpec"
- grade: D
- status: pending
- flags: none
- note: 

### C34
- claim: MAAD orchestrates four agents, Analyst, Modeler, Designer and Evaluator.
- persona: Natarajan · question: Beyond MAAD, R2ABench and Dhar et al., does any architecture generator report a quantified pre-build self-critique or repair step?
- source: MAAD: Automate Software Architecture Design through Knowledge-Driven Multi-Agent Collaboration — https://arxiv.org/abs/2507.21382
- date: 2025-07-28
- quote: "MAAD orchestrates four specialized agents (i.e., Analyst, Modeler, Designer and Evaluator)"
- grade: D
- status: pending
- flags: none
- note: 

### C35
- claim: MAAD's practical evidence is feedback from industrial architects across 11 specifications.
- persona: Natarajan · question: Beyond MAAD, R2ABench and Dhar et al., does any architecture generator report a quantified pre-build self-critique or repair step?
- source: MAAD (arXiv abstract) — https://arxiv.org/abs/2507.21382
- date: 2025-07-28
- quote: "Feedback from industrial architects across 11 requirements specifications further reinforces MAAD's practical usability."
- grade: D
- status: pending
- flags: none
- note: 

### C36
- claim: ChatDev guides agents through a chat chain with communicative dehallucination.
- persona: Natarajan · question: Beyond MAAD, R2ABench and Dhar et al., does any architecture generator report a quantified pre-build self-critique or repair step?
- source: ChatDev: Communicative Agents for Software Development (ACL 2024) — https://aclanthology.org/2024.acl-long.810/
- date: 2024
- quote: "guided in what to communicate (via chat chain) and how to communicate (via communicative dehallucination)"
- grade: A
- status: pending
- flags: none
- note: 

### C37
- claim: MARE's verification task detects requirements smells in the draft and model.
- persona: Natarajan · question: Does MARE quantify what its verification (self-critique) step contributes?
- source: MARE (arXiv HTML v1) — https://arxiv.org/html/2405.03256v1
- date: 2024-05
- quote: "The task detects requirements smells S in the requirements draft D and requirements model M with 'accept criteria'."
- grade: D
- status: pending
- flags: none
- note: 

### C38
- claim: MARE's ablation compares individual LLMs with MARE and does not isolate the verification step.
- persona: Natarajan · question: Does MARE quantify what its verification (self-critique) step contributes?
- source: MARE (arXiv HTML v1) — https://arxiv.org/html/2405.03256v1
- date: 2024-05
- quote: "We conduct an ablation study comparing individual LLMs with MARE on requirements modeling task."
- grade: D
- status: pending
- flags: none
- note: 

### C39
- claim: An agent should escalate when its estimated probability of being correct falls below a cost-derived threshold.
- persona: Ekwueme · question: For a single open design question, what explicit rule (threshold on calibrated confidence, cost of error, cost of asking) decides between asking and acting?
- source: Act or Escalate? Evaluating Escalation Behavior in Automation with Language Models — https://arxiv.org/html/2604.08588
- date: 2026-03-31
- quote: "The agent escalates when its estimated probability of being correct p̂ falls below a threshold τ."
- grade: D
- status: pending
- flags: none
- note: 

### C40
- claim: Value-of-Information weighs the expected utility gain of asking against the cognitive cost to users.
- persona: Ekwueme · question: For a single open design question, what explicit rule (threshold on calibrated confidence, cost of error, cost of asking) decides between asking and acting?
- source: Value of Information: A Framework for Human-Agent Communication — https://arxiv.org/abs/2601.06407
- date: 2026-01-10
- quote: "the expected utility gain from asking questions against the cognitive cost imposed on users"
- grade: D
- status: pending
- flags: none
- note: 

### C41
- claim: REVOIR infers that asking questions is not always efficient.
- persona: Ekwueme · question: For a single open design question, what explicit rule (threshold on calibrated confidence, cost of error, cost of asking) decides between asking and acting?
- source: Rational Clarification by Assistive Agents via Value-of-Information Reasoning (REVOIR) — https://neurips.cc/virtual/2026/173278
- date: 2026
- quote: "REVOIR naturally infers that asking questions is not always efficient"
- grade: D
- status: pending
- flags: none
- note: 

### C42
- claim: Many decisions are reversible two-way doors that can use a light-weight process.
- persona: Ekwueme · question: How should irreversibility (one-way versus two-way doors, and how late a commitment is) change the ask/assume/defer rule?
- source: Amazon 2016 Letter to Shareholders — https://www.aboutamazon.com/news/company-news/2016-letter-to-shareholders
- date: 2017-04-17
- quote: "Many decisions are reversible, two-way doors."
- grade: A
- status: pending
- flags: none
- note: 

### C43
- claim: Goal clarification loses nearly all its value after 10% of execution.
- persona: Ekwueme · question: How should irreversibility (one-way versus two-way doors, and how late a commitment is) change the ask/assume/defer rule?
- source: Ask Early, Ask Late, Ask Right: When Does Clarification Timing Matter for Long-Horizon Agents? — https://arxiv.org/abs/2605.07937
- date: 2026-05-08
- quote: "goal clarification loses nearly all value after 10% of execution"
- grade: D
- status: pending
- flags: none
- note: 

### C44
- claim: NASA requires that criteria judged not meaningful still be documented as considered.
- persona: Ekwueme · question: What must a trade-study decision record contain to be auditable, and have LLMs been shown to do architecture trade analysis?
- source: NASA Systems Engineering Handbook, 6.8 Decision Analysis — https://www.nasa.gov/reference/6-8-decision-analysis
- date: 2023-07-26
- quote: "Some criteria may not be meaningful to a decision; however, they should be documented as having been considered."
- grade: A
- status: pending
- flags: none
- note: 

### C45
- claim: NASA requires the decision report to cover assumptions, uncertainties and sensitivities.
- persona: Ekwueme · question: What must a trade-study decision record contain to be auditable, and have LLMs been shown to do architecture trade analysis?
- source: NASA Systems Engineering Handbook, 6.8 Decision Analysis — https://www.nasa.gov/reference/6-8-decision-analysis
- date: 2023-07-26
- quote: "assumptions, uncertainties, and sensitivities in the evaluations and recommendations"
- grade: A
- status: pending
- flags: none
- note: 

### C46
- claim: In one case study, an LLM produced better risks, sensitivity points and trade-off analysis than students.
- persona: Ekwueme · question: What must a trade-study decision record contain to be auditable, and have LLMs been shown to do architecture trade analysis?
- source: Towards Supporting Quality Architecture Evaluation with LLM Tools — https://arxiv.org/abs/2603.28914
- date: 2026-03-30
- quote: "the LLM produces in most cases better and more accurate results regarding risks, sensitivity points and tradeoff analysis"
- grade: D
- status: pending
- flags: none
- note: 

### C47
- claim: Model self-estimates of confidence are miscalibrated in model-specific ways.
- persona: Ekwueme · question: Can an agent's self-reported confidence be trusted as the input to that threshold?
- source: Act or Escalate? — https://arxiv.org/html/2604.08588
- date: 2026-03-31
- quote: "self-estimates are miscalibrated in model-specific ways."
- grade: D
- status: pending
- flags: none
- note: 

### C48
- claim: SAGE-Agent separates specification uncertainty from model uncertainty.
- persona: Ekwueme · question: Can an agent's self-reported confidence be trusted as the input to that threshold?
- source: Structured Uncertainty guided Clarification for LLM Agents (SAGE-Agent) — https://arxiv.org/abs/2511.08798
- date: 2026-04-10
- quote: "cleanly separating specification uncertainty (what the user wants) from model uncertainty (what the LLM predicts)"
- grade: D
- status: pending
- flags: none
- note: 

### C49
- claim: SAGE-Agent reports 7-39% higher coverage with 1.5-2.7x fewer clarification questions.
- persona: Ekwueme · question: Can an agent's self-reported confidence be trusted as the input to that threshold?
- source: SAGE-Agent — https://arxiv.org/abs/2511.08798
- date: 2026-04-10
- quote: "7-39% higher coverage on ambiguous tasks while reducing clarification questions by 1.5-2.7x"
- grade: D
- status: pending
- flags: none
- note: 

### C50
- claim: In a 520-run design-refinement experiment scored by LLM evaluators, parallel merging of independent designs scored below single-shot, while cross-model and adversarial review scored slightly above it.
- persona: Moderator · question: Does generating several candidate designs and selecting or merging them beat a single-shot design, and which structure helps?
- source: LLM Consortium for Software Design Refinement: A Controlled Experiment on Multi-Agent Collaboration Topologies — https://arxiv.org/html/2606.01490v1
- date: 2026-05-31
- quote: "Parallel merge is fundamentally broken"
- grade: D
- status: pending
- flags: none
- note: 

### C51
- claim: Agents building agent systems experiment too little with architecture and ship the first design that runs.
- persona: Moderator · question: Does generating several candidate designs and selecting or merging them beat a single-shot design, and which structure helps?
- source: τ^τ-Bench: An Environment for End-To-End, Realistic Agent Construction — https://arxiv.org/abs/2609.04611
- date: 2026-09-04
- quote: "shipping the first design that runs"
- grade: D
- status: pending
- flags: none
- note: 

### C52
- claim: In ADR generation, context engineering (supplying prior decision records) matters more than model scale for fidelity, with a short recency window giving the best trade-off.
- persona: Moderator · question: Does feeding prior ADRs (decision memory) into design generation improve consistency, and how many records are needed?
- source: Context Matters: Evaluating Context Strategies for Automated ADR Generation Using LLMs (EASE 2026) — https://arxiv.org/abs/2604.03826
- date: 2026-04-04
- quote: "context engineering, rather than model scale alone, is the dominant factor"
- grade: A
- status: pending
- flags: none
- note: 

### C53
- claim: LLM user simulators give uniformly more positive feedback than real users and are overly cooperative, which inflates agent success.
- persona: Moderator · question: How faithful are LLM user simulators to real users, and in which direction do they err?
- source: Mind the Sim2Real Gap in User Simulation for Agentic Tasks (COLM 2026) — https://arxiv.org/abs/2603.11245
- date: 2026-03-11
- quote: "simulated users produce uniformly more positive feedback"
- grade: A
- status: pending
- flags: none
- note: 

### C54
- claim: ICAE-Bench's user agent reveals hidden constraints from fixed records and reports no fidelity measurement against real users.
- persona: Moderator · question: How faithful are LLM user simulators to real users, and in which direction do they err?
- source: ICAE-Bench: Evaluating Coding Agents as Interactive Project Builders — https://arxiv.org/abs/2607.21217
- date: 2026-07-23
- quote: "allowing the User Agent to reveal hidden constraints without inventing new requirements"
- grade: D
- status: pending
- flags: none
- note: 
