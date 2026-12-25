-- BaseOntology.lean
abbrev MoneyCents := Nat
abbrev BasisPoints := Nat -- 10000 = 100.00%

structure Date where
  year : Nat
  month : Nat
  day : Nat
  deriving Repr, DecidableEq, Ord

instance : LE Date where
  le a b := compare a b != Ordering.gt

instance : DecidableRel (· ≤ · : Date → Date → Prop) :=
  fun a b => inferInstanceAs (Decidable (compare a b != Ordering.gt))

structure PolicyHolder where
  id : String
  effectiveDate : Date
  expirationDate : Date
  deductibleMet : MoneyCents
  annualDeductible : MoneyCents
  oopMet : MoneyCents
  oopMax : MoneyCents
  deriving Repr, DecidableEq

structure Claim where
  claimId : String
  serviceCode : String
  cost : MoneyCents
  dateOfService : Date
  inNetwork : Bool
  priorAuthObtained : Bool
  hasReferral : Bool
  medicallyNecessary : Bool -- External clinical attestation flag
  deriving Repr, DecidableEq

def isPolicyActive (p : PolicyHolder) (d : Date) : Bool :=
  p.effectiveDate ≤ d && d ≤ p.expirationDate

def applyPercent (amount : MoneyCents) (bps : BasisPoints) : MoneyCents :=
  (amount * bps) / 10000
