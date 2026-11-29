import OddPrimes

example (b : Nat) : ∃ p : Nat, b < p ∧ Nat.Prime p ∧ Odd p :=
  unbounded_odd_primes b

#print axioms unbounded_odd_primes

example : ¬ Odd (2 : Nat) := by decide

example : ¬ (∃ p : Nat, 2 < p ∧ Nat.Prime p ∧ Even p) := by
  rintro ⟨p, hbound, hprime, heven⟩
  exact (Nat.ne_of_gt hbound) (hprime.even_iff.mp heven)
