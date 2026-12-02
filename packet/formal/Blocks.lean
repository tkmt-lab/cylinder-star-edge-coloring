import Witness

namespace CylinderGrid

inductive Block | short | long
open Block

def width : Block → Nat | short => 4 | long => 13
def total : List Block → Nat | [] => 0 | b :: bs => width b + total bs

-- A segment carries a sentinel at index m. Its label there and at 0 is 0,
-- so concatenation retains the final transition of the left segment.
structure Segment (m : Nat) where
  col : Nat → Col
  first : col 0 = 0
  last : col m = 0
  follows : ∀ i : Fin m, ∃ b, col (i.val+1) = advance (col i.val) b

def segmentOf (b : Block) : Segment (width b) where
  col i := ⟨(i % width b) % 13, Nat.mod_lt _ (by decide)⟩
  first := by cases b <;> decide
  last := by cases b <;> decide
  follows := by cases b <;> decide +kernel

def Segment.join (f : Segment s) (g : Segment t) : Segment (s+t) where
  col i := if i < s then f.col i else g.col (i-s)
  first := by split <;> simp [f.first,g.first]
  last := by simp [show ¬s+t<s by omega,g.last]
  follows i := by
    by_cases h : i.val < s
    · obtain ⟨b,hb⟩ := f.follows ⟨i.val,h⟩
      refine ⟨b,?_⟩
      simp only [ite_eq_left h]
      split
      · exact hb
      · have he : i.val+1 = s := by omega
        simpa [he,f.last,g.first] using hb
    · obtain ⟨b,hb⟩ := g.follows ⟨i.val-s,by omega⟩
      refine ⟨b,?_⟩
      have h' : ¬ i.val+1 < s := by omega
      have he : i.val+1-s = (i.val-s)+1 := by omega
      simp only [ite_eq_right h,ite_eq_right h',he]
      exact hb

def segments : (bs : List Block) → Segment (total bs)
  | [] => ⟨fun _ => 0,rfl,rfl,fun i => Fin.elim0 i⟩
  | b::bs => (segmentOf b).join (segments bs)

def Segment.close (s : Segment m) : Track m where
  col i := s.col i.val
  follows i := by
    obtain ⟨b,h⟩ := s.follows i
    refine ⟨b,?_⟩
    simp only [next]
    split
    · exact h
    · have e : i.val+1=m := by omega
      simpa only [e,s.last,s.first] using h

theorem nonempty_width {bs : List Block} (h : bs ≠ []) : 4 ≤ total bs := by
  cases bs with
  | nil => contradiction
  | cons b bs => cases b <;> simp [total,width] <;> omega

theorem cyclic_blocks (bs : List Block) (h : bs ≠ []) :
    ∃ c : Ink (Fin (total bs) × Row) 6, Local (Torus (total bs) 12) c :=
  ⟨_,track_local (segments bs).close (by have := nonempty_width h; omega)⟩

theorem total_append (bs cs : List Block) : total (bs ++ cs) = total bs + total cs := by
  induction bs with
  | nil => simp [total]
  | cons b bs ih => simp [total,ih,Nat.add_assoc]

theorem total_repeat (b : Block) (n : Nat) : total (List.replicate n b) = width b * n := by
  induction n with
  | zero => simp [total]
  | succ n ih => simp [List.replicate_succ,total,ih,Nat.mul_succ,Nat.add_comm]

def WidthSum (m : Nat) : Prop := ∃ p q : Nat, 0 < p+q ∧ m = 4*p+13*q

theorem sum_blocks {m : Nat} (h : WidthSum m) : ∃ bs, bs ≠ [] ∧ total bs = m := by
  obtain ⟨p,q,h,e⟩ := h
  refine ⟨List.replicate p short ++ List.replicate q long,?_,?_⟩
  · intro he
    have hl := congrArg List.length he
    simp at hl
    omega
  · rw [total_append,total_repeat,total_repeat,e]
    rfl

theorem add_four {m : Nat} (h : WidthSum m) : WidthSum (m+4) := by
  obtain ⟨p,q,h,e⟩ := h
  exact ⟨p+1,q,by omega,by omega⟩

theorem wide_sum (m : Nat) (h : 36 ≤ m) : WidthSum m := by
  induction m using Nat.strongRecOn with
  | ind m ih =>
    by_cases big : 40 ≤ m
    · have h' := add_four (ih (m-4) (by omega) (by omega))
      simpa [show m-4+4 = m by omega] using h'
    · have : m = 36 ∨ m = 37 ∨ m = 38 ∨ m = 39 := by omega
      rcases this with rfl|rfl|rfl|rfl
      · exact ⟨9,0,by decide,by decide⟩
      · exact ⟨6,1,by decide,by decide⟩
      · exact ⟨3,2,by decide,by decide⟩
      · exact ⟨0,3,by decide,by decide⟩

def TargetWidth (m : Nat) := m = 13 ∨ m = 17 ∨ 36 ≤ m

theorem target_sum {m : Nat} (h : TargetWidth m) : WidthSum m := by
  rcases h with rfl|rfl|h
  · exact ⟨0,1,by decide,by decide⟩
  · exact ⟨1,1,by decide,by decide⟩
  · exact wide_sum m h

theorem sum_local {m : Nat} (h : WidthSum m) :
    ∃ c : Ink (Fin m × Row) 6, Local (Torus m 12) c := by
  obtain ⟨bs,hn,rfl⟩ := sum_blocks h
  exact cyclic_blocks bs hn

theorem sum_torus_six {m : Nat} (h : WidthSum m) : Colorable (Torus m 12) 6 := by
  obtain ⟨c,hc⟩ := sum_local h
  exact ⟨c,hc.star (cart_symm cycle_symm cycle_symm)⟩

theorem torus_six {m : Nat} (h : TargetWidth m) : Colorable (Torus m 12) 6 :=
  sum_torus_six (target_sum h)

end CylinderGrid
