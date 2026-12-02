import Blocks

namespace CylinderGrid
open Dir

theorem move_edge (p : Fin m × Fin n) (d : Dir) : Torus m n p (move p d) := by
  cases d
  · left; constructor
    · simp only [move,Cycle,Path,next]; split <;> omega
    · rfl
  · left; constructor
    · simp only [move,Cycle,Path,prev]; split <;> omega
    · rfl
  · right; constructor
    · rfl
    · simp only [move,Cycle,Path,next]; split <;> omega
  · right; constructor
    · rfl
    · simp only [move,Cycle,Path,prev]; split <;> omega

def rowMod (i : Fin n) : Row := ⟨i.val % 12, Nat.mod_lt _ (by decide)⟩

theorem row_next (i : Fin (12*k)) : rowMod (next i) = next (rowMod i) := by
  apply Fin.ext
  simp only [rowMod,next]
  by_cases h : i.val + 1 < 12*k
  · simp only [ite_eq_left h, Nat.add_mod i.val 1 12]
    by_cases t : i.val % 12 + 1 < 12
    · simp [t, Nat.mod_eq_of_lt t]
    · simp [show i.val % 12 + 1 = 12 by omega]
  · have e : i.val + 1 = 12*k := by omega
    have he : (i.val % 12 + 1) % 12 = 0 := by
      calc
        _ = (i.val + 1) % 12 := (Nat.add_mod i.val 1 12).symm
        _ = 0 := by rw [e]; simp
    have ht : ¬ i.val % 12 + 1 < 12 := by
      intro ht
      rw [Nat.mod_eq_of_lt ht] at he
      omega
    simp [h,ht]

theorem row_prev (i : Fin (12*k)) : rowMod (prev i) = prev (rowMod i) := by
  have h := congrArg prev (row_next (prev i))
  simpa only [next_prev,prev_next] using h.symm

def projectRow (p : Fin m × Fin n) := (p.1, rowMod p.2)

theorem project_move (p : Fin m × Fin (12*k)) (d : Dir) :
    projectRow (move p d) = move (projectRow p) d := by
  cases d <;> simp [projectRow,move,row_next,row_prev]

-- A local injection is sufficient even for paths that close in the image.
theorem repeat_height {c : Ink (Fin m × Row) k} (h : Local (Torus m 12) c) (hm : 3 ≤ m)
    (r : Nat) : Local (Torus m (12*r)) (fun p q => c (projectRow p) (projectRow q)) := by
  apply h.pull projectRow
  · intro o x hx
    obtain ⟨d,rfl⟩ := torus_cases hx
    rw [project_move]
    apply move_edge
  · intro o x y hx hy eq
    obtain ⟨d,rfl⟩ := torus_cases hx
    obtain ⟨e,rfl⟩ := torus_cases hy
    rw [project_move,project_move] at eq
    rw [move_inj hm (by decide) _ _ _ eq]

def widen (h : a ≤ b) (x : Fin a) : Fin b := ⟨x.val,by omega⟩

theorem widen_inj (h : a ≤ b) (x y : Fin a) (e : widen h x = widen h y) : x = y :=
  Fin.ext (congrArg (fun z : Fin b => z.val) e)

theorem widen_path (h : a ≤ b) {x y : Fin a} (e : Path a x y) :
    Path b (widen h x) (widen h y) := e

theorem open_rows (hn : n ≤ t) (h : Colorable (Torus m t) k) : Colorable (Cylinder m n) k := by
  apply h.restrict (fun p => (p.1,widen hn p.2))
  · intro x y e
    have ⟨h1,h2⟩ := Prod.mk.inj e
    exact Prod.ext h1 (widen_inj hn _ _ h2)
  · intro x y e
    rcases e with ⟨e,f⟩|⟨e,f⟩
    · exact Or.inl ⟨e,congrArg (widen hn) f⟩
    · exact Or.inr ⟨e,Or.inl (widen_path hn f)⟩

theorem cylinder_from_period {c : Ink (Fin m × Row) k} (h : Local (Torus m 12) c)
    (hm : 3 ≤ m) (n : Nat) : Colorable (Cylinder m n) k :=
  open_rows (t := 12*(n+1)) (by omega) ⟨_,(repeat_height h hm (n+1)).star (cart_symm cycle_symm cycle_symm)⟩

theorem sum_cylinder_six {m : Nat} (h : WidthSum m) (n : Nat) : Colorable (Cylinder m n) 6 := by
  obtain ⟨c,hc⟩ := sum_local h
  obtain ⟨p,q,h,e⟩ := h
  exact cylinder_from_period hc (by omega) n

theorem cylinder_six {m : Nat} (h : TargetWidth m) (n : Nat) : Colorable (Cylinder m n) 6 :=
  sum_cylinder_six (target_sum h) n

-- The only cited mathematical premise is the lower half of Theorem 4
-- for P₃ □ P₅. Its short side is sent to the vertical coordinate.
def Theorem4Lower : Prop := ¬ Colorable (Rectangle 3 5) 5

theorem rectangle_inside (hm : 5 ≤ m) (hn : 3 ≤ n) (h : Colorable (Cylinder m n) k) :
    Colorable (Rectangle 3 5) k := by
  apply h.restrict (fun p => (widen hm p.2, widen hn p.1))
  · intro x y e
    have ⟨h1,h2⟩ := Prod.mk.inj e
    exact Prod.ext (widen_inj hn _ _ h2) (widen_inj hm _ _ h1)
  · intro x y e
    rcases e with ⟨e,f⟩|⟨e,f⟩
    · exact Or.inr ⟨congrArg (widen hm) f,widen_path hn e⟩
    · exact Or.inl ⟨Or.inl (widen_path hm f),congrArg (widen hn) e⟩

theorem cylinder_exact (lower : Theorem4Lower) (hm : TargetWidth m) (hn : 3 ≤ n) :
    Colorable (Cylinder m n) 6 ∧ ¬ Colorable (Cylinder m n) 5 := by
  have hm5 : 5 ≤ m := by rcases hm with h|h|h <;> omega
  exact ⟨cylinder_six hm n, fun h => lower (rectangle_inside hm5 hn h)⟩

theorem torus_exact (lower : Theorem4Lower) (hm : TargetWidth m) :
    Colorable (Torus m 12) 6 ∧ ¬ Colorable (Torus m 12) 5 :=
  ⟨torus_six hm,fun h => (cylinder_exact lower hm (by decide : 3 ≤ 12)).2 (open_rows (by decide : 12 ≤ 12) h)⟩

#print axioms witness_includes
#print axioms cyclic_blocks
#print axioms sum_torus_six
#print axioms torus_six
#print axioms repeat_height
#print axioms sum_cylinder_six
#print axioms cylinder_six
#print axioms cylinder_exact
#print axioms torus_exact
end CylinderGrid
