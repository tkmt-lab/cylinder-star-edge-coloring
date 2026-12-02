import Upper20Certificates

namespace CylinderGrid.Upper20

theorem period_ge20 (m : Nat) (hm : 20 ≤ m) : HasPeriod m := by
  by_cases wide : 36 ≤ m
  · exact sum_local (wide_sum m wide)
  have casesWidth : m = 20 ∨
      m = 21 ∨
      m = 22 ∨
      m = 23 ∨
      m = 24 ∨
      m = 25 ∨
      m = 26 ∨
      m = 27 ∨
      m = 28 ∨
      m = 29 ∨
      m = 30 ∨
      m = 31 ∨
      m = 32 ∨
      m = 33 ∨
      m = 34 ∨
      m = 35 := by omega
  rcases casesWidth with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl
  · exact sum_local ⟨5, 0, by decide, rfl⟩  -- 20
  · exact sum_local ⟨2, 1, by decide, rfl⟩  -- 21
  · exact periodOfTable (by decide) _ _ check22
  · exact periodOfTable (by decide) _ _ check23
  · exact sum_local ⟨6, 0, by decide, rfl⟩  -- 24
  · exact sum_local ⟨3, 1, by decide, rfl⟩  -- 25
  · exact sum_local ⟨0, 2, by decide, rfl⟩  -- 26
  · exact periodOfTable (by decide) _ _ check27
  · exact sum_local ⟨7, 0, by decide, rfl⟩  -- 28
  · exact sum_local ⟨4, 1, by decide, rfl⟩  -- 29
  · exact sum_local ⟨1, 2, by decide, rfl⟩  -- 30
  · exact periodOfTable (by decide) _ _ check31
  · exact sum_local ⟨8, 0, by decide, rfl⟩  -- 32
  · exact sum_local ⟨5, 1, by decide, rfl⟩  -- 33
  · exact sum_local ⟨2, 2, by decide, rfl⟩  -- 34
  · exact periodOfTable (by decide) _ _ check35

/-- A single height works on the torus for every circumference in this range. -/
theorem upper_ge20 (m : Nat) (hm : 20 ≤ m) :
    Colorable (Torus m 12) 6 ∧ ∀ n : Nat, 3 ≤ n → Colorable (Cylinder m n) 6 := by
  obtain ⟨c, hc⟩ := period_ge20 m hm
  exact ⟨⟨c, hc.star (cart_symm cycle_symm cycle_symm)⟩,
    fun n _ => cylinder_from_period hc (by omega) n⟩

theorem cylinder23 : ∀ n : Nat, 3 ≤ n → Colorable (Cylinder 23 n) 6 :=
  (upper_ge20 23 (by decide)).2

theorem cylinder31 : ∀ n : Nat, 3 ≤ n → Colorable (Cylinder 31 n) 6 :=
  (upper_ge20 31 (by decide)).2

theorem cylinder35 : ∀ n : Nat, 3 ≤ n → Colorable (Cylinder 35 n) 6 :=
  (upper_ge20 35 (by decide)).2

#check @upper_ge20
#print axioms upper_ge20
#check @cylinder23
#print axioms cylinder23
#check @cylinder31
#print axioms cylinder31
#check @cylinder35
#print axioms cylinder35
end CylinderGrid.Upper20
