---
name: insurance-to-lean
description: Translates natural language insurance policy documents, clauses, and benefit schedules into formally verified Lean 4 code and proofs. Use when asked to formalize insurance policies, verify coverage rules, audit policy contradictions, or prove claim payout calculations in Lean.
---

# Insurance Plan to Lean 4 Formalization Skill

## Objective
Convert unstructured insurance policy text into type-safe, executable Lean 4 specifications and mathematical proofs (`theorem` / `example`), ensuring zero compilation errors via iterative compiler verification.

## Workflow
1. **Load Base Ontology:** Read `references/BaseOntology.lean` first. Reuse its types (`Date`, `MoneyCents`, `Claim`, `PolicyHolder`, `CoverageDecision`) instead of inventing duplicate primitives.
2. **Extract Policy Rules:** Break the input document into four categories:
   - **Definitions & Enums:** Extend inductive types (e.g., `ServiceType`, `ExclusionReason`).
   - **Eligibility Predicates:** Map waiting periods, active dates, and network rules to `Bool` functions.
   - **Exclusions:** Map hard denials (e.g., experimental care, pre-existing conditions) so they short-circuit payout logic.
   - **Cost-Sharing & Payouts:** Map deductibles, copays, coinsurance, and out-of-pocket maximums using integer arithmetic.
3. **Handle Ambiguity Explicitly:** Never guess subjective legal or clinical terms (e.g., *"medically necessary"*, *"reasonable and customary"*). Represent them as explicit `Bool` fields on the `Claim` or `Attestation` structure.
4. **Generate Lean 4 File:** Write the formalization and target verification theorems to a `.lean` file.
5. **Compiler-in-the-Loop Verification:** Run `python3 scripts/verify_lean.py <path_to_file.lean>`.
   - If the compiler returns errors, read the exact line/column diagnostic, fix the Lean code, and re-run until exit code is `0` with zero `sorry` placeholders.

## Strict Lean 4 Coding Rules
- **No Floating Point:** NEVER use `Float` for currency or percentages. Represent all currency in `Nat` (cents) and percentages in basis points (`10000` = 100%, `8000` = 80%).
- **Prefer Computable `Bool` over `Prop` for Rules:** Write policy rules as `Bool` functions (with `Decidable` instances) so proofs can be automated with `decide` and `simp`. Reserve `Prop` for high-level invariants and theorems.
- **No `sorry`:** A proof containing `sorry` is considered incomplete. Use `simp`, `decide`, `omega` (for linear integer arithmetic), and `split` (for `if/match` branching).
- **Precedence of Exclusions:** Always evaluate policy active status and exclusions *before* calculating deductibles or coinsurance.

## Few-Shot Translation Pattern

**Input Clause:**
> *"Outpatient physical therapy is covered at 75% after the deductible, up to a maximum benefit of $1,500 per calendar year, provided a physician referral is on file."*

**Target Lean 4 Output:**
```lean
def physicalTherapyPayout (p : PolicyHolder) (c : Claim) (ytdPtPaid : MoneyCents) : MoneyCents :=
  if !(isPolicyActive p c.dateOfService) || !c.hasReferral then 0
  else
    let remainingDeductible := p.annualDeductible - p.deductibleMet
    if c.cost ≤ remainingDeductible then 0
    else
      let eligible := c.cost - remainingDeductible
      let rawPayout := (eligible * 7500) / 10000
      let annualCap := 150000 -- $1,500.00 in cents
      let remainingCap := annualCap - ytdPtPaid
      min rawPayout remainingCap

theorem pt_never_exceeds_annual_cap (p : PolicyHolder) (c : Claim) (ytd : MoneyCents)
    (h_cap : ytd ≤ 150000) :
    physicalTherapyPayout p c ytd ≤ 150000 - ytd := by
  unfold physicalTherapyPayout
  split
  · omega
  · split
    · omega
    · exact Nat.min_le_right _ _
```
