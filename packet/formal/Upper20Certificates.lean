import Upper20Tables

namespace CylinderGrid.Upper20

abbrev RowTable (m : Nat) := Vector (Vector Dye m) 12

/-- A positive edge is stored at its source. Read a negative edge at the
predecessor, including the seam into column zero or row zero. -/
def tableFace (h v : RowTable m) (p : Fin m × Row) : Dir → Dye
  | .east  => (h.get p.2).get p.1
  | .west  => (h.get p.2).get (prev p.1)
  | .north => (v.get p.2).get p.1
  | .south => (v.get (prev p.2)).get p.1

/-- A pair of distinct central edges has different colours. In at least
one direction the next edge cannot continue an alternating four-edge walk. -/
abbrev ColumnOK (f : (Fin m × Row) → Dir → Dye) (i : Fin m) :=
  ∀ (j : Row) (d e : Dir), d ≠ e →
    f (i,j) d ≠ f (i,j) e ∧
      ((∀ a, f (move (i,j) d) a ≠ f (i,j) e) ∨
       (∀ b, f (move (i,j) e) b ≠ f (i,j) d))

abbrev PortsOK (f : (Fin m × Row) → Dir → Dye) := ∀ i, ColumnOK f i

abbrev Before (f : (Fin m × Row) → Dir → Dye) (cut : Nat) :=
  ∀ i : Fin m, i.val < cut → ColumnOK f i

abbrev FromColumn (f : (Fin m × Row) → Dir → Dye) (cut : Nat) :=
  ∀ i : Fin m, cut ≤ i.val → ColumnOK f i

private theorem joinChecks {f : (Fin m × Row) → Dir → Dye}
    (left : Before f cut) (right : FromColumn f cut) : PortsOK f := by
  intro i
  by_cases h : i.val < cut
  · exact left i h
  · exact right i (by omega)

abbrev HasPeriod (m : Nat) := ∃ c : Ink (Fin m × Row) 6, Local (Torus m 12) c

theorem periodOfTable (hm : 3 ≤ m) (h v : RowTable m) (ok : PortsOK (tableFace h v)) :
    HasPeriod m := by
  refine ⟨_, port_certificate hm (by decide) (tableFace h v) ?_ ?_ ?_⟩
  · intro p d
    cases d <;> simp [tableFace, move, opposite]
  · exact fun p d e hde => (ok p.1 p.2 d e hde).1
  · intro p d e a b hde
    rcases (ok p.1 p.2 d e hde).2 with left | right
    · exact Or.inl (left a)
    · exact Or.inr (right b)

set_option maxRecDepth 10000
set_option maxHeartbeats 4000000

/-- The right boundary of the inserted four columns and the closing
edge of the 27-cycle both carry the closing colour of the source 23-cycle. -/
theorem seam27 : ∀ j : Row,
    (horizontal27.get j).get 3 = (horizontal23.get j).get 22 ∧
    (horizontal27.get j).get 26 = (horizontal23.get j).get 22 := by decide +kernel

theorem check22 : PortsOK (tableFace horizontal22 vertical22) := by decide +kernel
theorem check23 : PortsOK (tableFace horizontal23 vertical23) := by decide +kernel
theorem check27 : PortsOK (tableFace horizontal27 vertical27) := by decide +kernel
private theorem left31 : Before (tableFace horizontal31 vertical31) 15 := by decide +kernel
private theorem right31 : FromColumn (tableFace horizontal31 vertical31) 15 := by decide +kernel
theorem check31 : PortsOK (tableFace horizontal31 vertical31) := joinChecks left31 right31
private theorem left35 : Before (tableFace horizontal35 vertical35) 17 := by decide +kernel
private theorem right35 : FromColumn (tableFace horizontal35 vertical35) 17 := by decide +kernel
theorem check35 : PortsOK (tableFace horizontal35 vertical35) := joinChecks left35 right35

end CylinderGrid.Upper20
