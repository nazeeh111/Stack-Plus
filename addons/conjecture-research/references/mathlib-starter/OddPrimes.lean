module

public import Mathlib.Data.Nat.Prime.Infinite
public import Mathlib.Data.Nat.Prime.Basic

public theorem unbounded_odd_primes (bound : Nat) :
    ∃ p : Nat, bound < p ∧ Nat.Prime p ∧ Odd p := by
  obtain ⟨p, hp, hPrime⟩ := Nat.exists_infinite_primes (max (bound + 1) 3)
  have hbound : bound < p := Nat.lt_of_succ_le ((le_max_left _ _).trans hp)
  have hthree : 3 ≤ p := (le_max_right _ _).trans hp
  exact ⟨p, hbound, hPrime, hPrime.odd_iff.mpr hthree⟩
