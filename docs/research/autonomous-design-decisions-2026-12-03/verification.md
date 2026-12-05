# Verification

8 Sonnet verifiers, about 7 claims each, covering all 56 cited claims. No retries were needed.

## Tally (counted from ledger.md)
- N = 56 claims sent to verification
- X = 0 false
- Y = 7 corrected (C1, C4, C5, C11, C38, C44, C51)
- Z = 32 demoted (every claim whose final grade is D: preprints, blogs, practitioner opinion)
- U = 0 unverified

## Verdict notes
- **Grade raised to A** because the paper appeared in a peer-reviewed venue: C2 (ICSA 2024), C9 (COLM 2026), C40 (ICLR 2024), C46 (ISSTA 2026, per the arXiv page), C48 (TOSEM 2025), C51 (IEEE TSE 2024).
- **C28 lowered to D.** The verifier found no venue listed. The interviewer said ICLR 2026, and I took the lower grade.
- **C24 kept at A** (NeurIPS 2024, per the interviewer). The verifier saw only the arXiv page.
- **C1** compares LLM output with student-suggested scenarios that architects reviewed, and is true "in most cases". The claim that experts validated the output was dropped.
- **C4.** The original quote did not show up on the page. It was replaced with the abstract's "predominantly reward 'guessing'" sentence.
- **C5.** The pass/fail check is one of three main themes, not the centre.
- **C11.** The abstract does not say "generic".
- **C38.** The quote is Kiro's claim to be first, which is about competitors, grade D and unused. The GA date comes from the post date.
- **C44.** The source says "some" tools generate lengthy specs.
- **C12.** The verifier confirmed that features start as failing, so the ledger claim was updated.
- **C52.** The abstract says the result "does not establish equivalence", and the reviewers' error overlap was 41.2% (Jaccard).
- **C7** (grade C) is corroborated by C53, which is independent, so it stays as a caveat and is not demoted.
- Counter-sources for C18 and C19 were small unreviewed pilots (arXiv 2608.14711, and the github.com/h-a-forster/overclaim repo). They do not change the grades.
- **Caveat on method.** Most verifiers read arXiv abstract pages only, not full PDFs. Verifier 8 read the ESEM PDF text directly.

## Independent review (Opus, given outline + ledger only)
Top 5 findings by evidence quality:
1. **LLMs over-trust their own judgments** (C24, C25, C26, C51): 8
2. **Agents guess instead of asking** (C27, C28, C4): 7
3. **Specs show no effect on defects or rework** (C14 to C17): 6. All grade A, but one paper.
4. **Agents claim "done" more often than they pass** (C18, C19): 5. Two D preprints.
5. **A fresh context matters more than a different model** (C52, C7): 3

Runner-up: behavioral obligations help (C23, C21), scored 6.

- **Weakest link.** The 4.4 "reconciled" line rested on a non-significant result (C52). It is now marked CONTESTED and moved to Open Questions.
- **Bias.** The Okafor and Lindqvist verification skepticism frames the story. Underweighted: the design decisions themselves, positive outcome evidence, and governance and escalation.
- **Blind spot.** Partly right. The reviewer names a more important missing lens: decision triage by reversibility and cost of error (one-way vs two-way doors). A second gap is field telemetry from real autonomous runs.
- **Overall grade: C+.** The ledger is honest, but most claims are D-graded preprints and several sections rest on a single paper.

## Fixes applied to outline.md (reviewer item 6)
All 20 flags were fixed:
- "universal" became "most consistent".
- 4.4 "reconciled" was replaced with a CONTESTED note.
- C20 is now attributed as "one paper proposes".
- The C25, C26 and C22 hedges ("can be", "reliably … reasoning", "generally") were restored, and C51 is scoped to ChatGPT (GPT-3.5).
- The C4, C41, C8 and C53 claims are now attributed to their single studies.
- C31 is scoped to a benchmark of building agent systems.
- C9 was moved to its own subsection (3.2).
- C49 now reads "not yet … not focused on code", and "generic" was dropped from C11.
- C56 now reads "best balance", C3 "prone to decay", and C29 and C30 are attributed.
- "One of the few" was dropped from C42.
- The BMAD sentence is now attributed to BMAD.
- "failing-first" was kept, because the verifier confirmed C12 and the claim was updated.
