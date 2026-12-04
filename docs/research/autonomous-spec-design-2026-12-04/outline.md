# How LLM agents autonomously design specs and make design decisions
_STORM outline · panel: discover · 23 questions · 54 claims · 2026-12-04_

<!-- 4a draft (topic + discovery headings only): 1 Framework landscape · 2 Eliciting requirements with no human · 3 Writing the spec (planner, templates, assumptions) · 4 Deciding: ask, assume or defer · 5 Architecture and trade-off decisions · 6 Checking the spec and design before build · 7 Replacing the human gate · 8 How design-phase quality is measured · 9 Cost of design-phase passes. Refined below. 9 was merged into 6.3 (one claim). -->

## 1. The framework landscape: role pipelines that pass artifacts
### 1.1 What the frameworks do in the design phase
MetaGPT encodes SOPs as prompt sequences, and its Architect turns the PRD into architecture diagrams and interface definitions. ChatDev drives design, coding and testing through a chat chain. MARE splits RE into elicitation, modeling, verification and specification agents. MAAD uses Analyst, Modeler, Designer and Evaluator agents. — [Natarajan, Ferreira-Lind] [C28, C29, C36, C2, C34]
### 1.2 What their numbers measure
Headline numbers mostly score code or other proxies, not the design: MetaGPT reports code Pass@1, MARE reports up to 15.4% better requirements models, SpecGen counts verifier passes (279 of 385 programs), and MAAD's evidence is qualitative architect feedback on 11 specifications. — [Natarajan] [C30, C31, C33, C35]

## 2. Eliciting requirements with no human present
### 2.1 Simulated stakeholders
Elicitron's simulated users are reported to surface more latent needs than conventional human interviews (one preprint). In a COLM 2026 study, LLM user simulators were overly cooperative and gave more positive feedback than real users, which inflates agent success. ICAE-Bench's simulator reveals hidden constraints from fixed records but reports no comparison with real users. — [Ferreira-Lind, Moderator] [C1, C53, C54]
> CONTESTED: more latent needs [C1] vs simulators that are easier than real users [C53]. Different tasks; no study compares simulated and real stakeholders on requirements.
### 2.2 What autonomous elicitation misses
In an ESEM 2026 benchmark, LLM-generated user stories had higher recall than analysts' across all domains. In one industrial case study, missing stories traced back to gaps in the input documents, and analysts found the stories lacked concrete functional specificity. — [Brückner] [C18, C19, C20]

## 3. Writing the spec from a short goal
### 3.1 The planner stays at product level
Anthropic's harness had a planner expand a 1-4 sentence prompt into a full product spec, kept at high-level design because errors in a granular spec would cascade into the implementation. Removing the planner left the generator under-scoped. — [Oyelaran] [C6, C7, C8]
### 3.2 Defaults recorded as assumptions, with caps
Spec Kit's template (read from an npm mirror) fills unspecified details with reasonable defaults recorded as assumptions, caps re-validation at 3 iterations, and caps /clarify at 5 questions. — [Oyelaran] [C9, C10, C11]

## 4. Deciding: ask, assume or defer
### 4.1 The threshold
One preprint derives a cost-based escalation threshold: escalate when the estimated probability of being correct falls below it. Value-of-information frameworks weigh the expected utility gain of a question against its cost to the user, and REVOIR infers that asking is not always efficient. — [Ekwueme] [C39, C40, C41]
### 4.2 Confidence is the weak input
Model confidence estimates are miscalibrated in model-specific ways (one preprint). SAGE-Agent separates uncertainty about what the user wants from uncertainty in the model's own predictions, and reports 7-39% higher coverage with 1.5-2.7x fewer questions (one preprint). — [Ekwueme] [C47, C48, C49]
### 4.3 Reversibility and timing
Amazon describes reversible decisions as two-way doors that can use a light-weight process. AWS and Microsoft guidance require human approval for irreversible or high-risk agent actions; this is guidance about actions, not evidence about design decisions. One preprint finds that goal clarification loses nearly all its value after 10% of execution. — [Ekwueme, Brückner] [C42, C25, C26, C43]

## 5. Architecture and trade-off decisions
### 5.1 Exploring alternatives
Agents building agent systems ship the first design that runs. In one LLM-scored experiment, merging parallel independent designs scored below single-shot. — [Moderator] [C51, C50]
### 5.2 Trade-off analysis and decision records
In one small case study, an LLM produced better ATAM risks and trade-offs than students did. NASA's decision analysis requires the record to list criteria considered but judged not meaningful, plus assumptions, uncertainties and sensitivities. Supplying prior ADRs as context matters more than model scale for the fidelity of generated ADRs, with a short recency window working best. — [Ekwueme, Moderator] [C46, C44, C45, C52]

## 6. Checking the spec and design before build
### 6.1 LLM checks: high recall, low precision
An LLM applying ISO 29148 reached high recall but precision of 0.13 to 0.50, and manual verification was still required. For conflict detection, hybrid pipelines beat LLM-only ones (one preprint). — [Ferreira-Lind] [C3, C4]
### 6.2 Self-repair and self-written oracles fail
LLMs struggle to self-correct without external feedback. Directly prompting an LLM to clarify ambiguity often gives irrelevant or inconsistent edits (one preprint). LLM-generated tests mainly capture what the code actually does, and design choices in LLM test generators can end up validating faulty code (preprints, tests derived from code). — [Brückner] [C21, C22, C23, C24]
### 6.3 Independent review is what helps, slightly
In one LLM-scored experiment, cross-model and adversarial review beat single-shot by a small margin, and the review gains cost more. Spec Kit's /analyze is a separate, read-only pass that rates any conflict with the constitution as CRITICAL. MARE gates its specification on a smell-detecting verification task, but its ablation does not isolate that step. — [Moderator, Oyelaran, Natarajan] [C50, C15, C16, C37, C38]
### 6.4 Non-LLM checks
SpecGen mutates the specs an LLM generates and keeps the ones a verifier accepts. A neuro-symbolic elicitation agent checks Gherkin scenarios against causal-effect graphs, scoring 87% coverage on its own benchmark. — [Natarajan, Ferreira-Lind] [C32, C5]

## 7. Replacing the human gate
In Anthropic's harness, the generator proposes a testable sprint contract and a separate evaluator reviews it until both agree. Devin waits for approval only when it is unsure of its plan. Kiro's gates are human confirmations. AI-written execution plans invite overreliance (writing-task evidence). — [Oyelaran, Brückner] [C12, C13, C14, C27]
> CONTESTED: a separate LLM evaluator as the gate [C12, C13] vs low LLM-judge precision [C3], failed self-correction [C21] and miscalibrated confidence [C47]. Partly reconciled: the review gain came from a different model, not the same one [C50].

## 8. Open Questions
- Do formal or solver checks (SMT, LTL) make a reliable non-LLM consistency gate for LLM-written specs? — why: no primary source (could not be fetched)
- Is an agent's self-assessment of spec completeness optimistic? — why: no evidence found
- Does template-constrained (EARS) LLM checking beat unconstrained judging? — why: no evidence found
- Does an independent pre-build check of a spec or design reduce downstream defects or rework, measured by ground truth from execution or humans rather than LLM scoring? — why: no evidence found (the resolving question)
- How faithful are simulated stakeholders in requirements elicitation specifically? — why: no evidence found
- Does reversibility-gated escalation improve design outcomes? — why: no evidence found (guidance only)
- Can LLM-weighted trade studies be audited (weight sensitivity, consistency ratios)? — why: no primary source
- Do human approvers rubber-stamp AI-written software plans? — why: no evidence found (writing tasks only)
- Is design-space search worth it for software design (best-of-N with a selector)? — why: contested (C50 merging did worse; no study of selection)
