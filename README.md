# Insurance Plan to Lean

A formalization toolkit for translating insurance policy language into executable, verifiable Lean 4 specifications.

Use it to convert policy documents, clauses, and benefit schedules into typed data structures, eligibility rules, payout calculations, and proofs that can be checked by the Lean compiler. The repository includes a reusable ontology, a Lean 4 agent skill, and a validation script that rejects incomplete proofs.

## Features

- Typed policy and claim primitives in `MoneyCents`, basis points, dates, policy holders, and claims
- Integer-based financial calculations with no floating-point currency
- Explicit handling of referrals, prior authorization, network status, and medical necessity attestations
- Compilable Lean 4 eligibility and payout rules
- Automated rejection of `sorry` placeholders
- Compiler-in-the-loop validation through `lake env lean` or `lean`

## Repository layout

```text
references/
  BaseOntology.lean  Shared Lean types and policy helpers
scripts/
  verify_lean.py     Compiles Lean files and checks for incomplete proofs
SKILL.md             Formalization workflow and Lean coding conventions
README.md
```

## Requirements

- Python 3
- Lean 4
- `lean` available on `PATH`
- Optional: a Lean Lake project with `lake` available on `PATH`

The repository does not include a `lakefile` or generated Lean package. Standalone files can import the base ontology when Lean is run with the repository root on the source path.

## Quick start

1. Start with the shared ontology:

   ```lean
   import references.BaseOntology
   ```

   For standalone files, make sure Lean can resolve the repository path or copy or import `references/BaseOntology.lean` as appropriate for the project layout.

2. Define plan-specific types, predicates, and payout functions.

   ```lean
   def physicalTherapyPayout
       (p : PolicyHolder)
       (c : Claim)
       (ytdPaid : MoneyCents)
       : MoneyCents :=
     if !isPolicyActive p c.dateOfService || !c.hasReferral then 0
     else
       let remainingDeductible := p.annualDeductible - p.deductibleMet
       if c.cost ≤ remainingDeductible then 0
       else
         let eligible := c.cost - remainingDeductible
         let rawPayout := applyPercent eligible 7500
         min rawPayout (150000 - ytdPaid)
   ```

3. Save the formalization as a `.lean` file and verify it:

   ```bash
   python3 scripts/verify_lean.py path/to/physical_therapy.lean
   ```

A successful verification prints:

```text
SUCCESS: path/to/physical_therapy.lean compiled and verified with zero errors.
```

## Verification

`scripts/verify_lean.py` performs two checks:

1. It rejects any file containing a `sorry` placeholder.
2. It invokes `lake env lean <file>` when running inside a Lake project, falling back to `lean <file>` when `lake` is unavailable.

If compilation fails, the script prints the Lean compiler's stdout and stderr and exits with a non-zero status.

## Formalization conventions

- Represent currency as `Nat` cents through `MoneyCents`.
- Represent percentages as basis points through `BasisPoints`, where `10000` means 100%.
- Use `Bool` predicates for executable eligibility and coverage rules.
- Evaluate policy status and exclusions before deductible or payout calculations.
- Represent subjective or external judgments as explicit fields or attestations rather than inventing policy assumptions.
- Do not use `Float` or leave proofs incomplete with `sorry`.

See [`SKILL.md`](SKILL.md) for the full policy translation workflow and Lean 4 coding rules.

## Example workflow

For a clause such as:

> Outpatient physical therapy is covered at 75% after the deductible, up to a maximum benefit of $1,500 per calendar year, provided a physician referral is on file.

The formalization should:

1. Reuse `PolicyHolder` and `Claim` from `BaseOntology.lean`.
2. Use cents for all monetary values and basis points for 75%.
3. Require an active policy and an on-file referral.
4. Apply the deductible before calculating the 75% payout.
5. Cap the claim by the remaining annual benefit.
6. Add proofs showing that payouts cannot exceed the plan limit or annual benefit cap.

## Important note

Lean formalizations are software specifications, not legal, clinical, or financial advice. Insurance policies can contain ambiguous or jurisdiction-specific language; the translation process should preserve unknown conditions as explicit inputs and require human review for legal interpretation.
