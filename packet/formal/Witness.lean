import Tables

namespace CylinderGrid
open Dir
abbrev Col := Fin 13
abbrev Row := Fin 12
abbrev Dye := Fin 6

def horiz (i : Col) (j : Row) := (hTable.get j).get i
def vert (i : Col) (j : Row) := (vTable.get j).get i

theorem wrap_match : ∀ j : Row, horiz 3 j = horiz 12 j := by decide +kernel

-- Column labels increase until the end of a block. Only 3 has two exits.
def advance (i : Col) (cut : Bool) : Col := if i = 3 ∧ cut = true then 0 else next i

structure Track (m : Nat) where
  col : Fin m → Col
  follows : ∀ x, ∃ b, col (next x) = advance (col x) b

structure Window where
  ll : Col
  l : Col
  c : Col
  r : Col
  rr : Col
  deriving DecidableEq

def around (f : Fin m → Col) (i : Fin m) : Window :=
  ⟨f (prev (prev i)), f (prev i), f i, f (next i), f (next (next i))⟩

def forward (i : Col) (a b c d : Bool) : Window :=
  let j := advance i a
  let k := advance j b
  let l := advance k c
  ⟨i,j,k,l,advance l d⟩

theorem around_forward (t : Track m) (i : Fin m) :
    ∃ a b c d, around t.col i = forward (t.col (prev (prev i))) a b c d := by
  obtain ⟨a,ha⟩ := t.follows (prev (prev i))
  obtain ⟨b,hb⟩ := t.follows (prev i)
  obtain ⟨c,hc⟩ := t.follows i
  obtain ⟨d,hd⟩ := t.follows (next i)
  simp only [next_prev] at ha hb
  exact ⟨a,b,c,d,by simp only [around,forward,← ha,← hb,← hc,← hd]⟩

-- Both orders of a mixed join occur on the same 17-cycle.
def pairCols (s t : Nat) (i : Fin (s+t)) : Col :=
  ⟨(if i.val < s then i.val else i.val-s) % 13, Nat.mod_lt _ (by decide)⟩

abbrev Hit (w : Window) :=
  (∃ i, w = around (pairCols 4 4) i) ∨
  (∃ i, w = around (pairCols 4 13) i) ∨
  (∃ i, w = around (pairCols 13 13) i)

set_option maxRecDepth 10000
set_option maxHeartbeats 2000000

theorem windows_cover : ∀ i : Col, ∀ a b c d : Bool, Hit (forward i a b c d) := by decide +kernel

theorem track_window (t : Track m) (i : Fin m) : Hit (around t.col i) := by
  obtain ⟨a,b,c,d,h⟩ := around_forward t i
  rw [h]
  apply windows_cover

-- Color of an outgoing edge. Its horizontal tail is either the center
-- column or its left neighbor. Downward edges use the preceding row.
def ports (left center : Col) (j : Row) : Dir → Dye
  | east => horiz center j
  | west => horiz left j
  | north => vert center j
  | south => vert center (prev j)

def inner (w : Window) := ports w.l w.c
def outer (w : Window) (j : Row) : Dir → Dir → Dye
  | east => ports w.c w.r j
  | west => ports w.ll w.l j
  | north => inner w (next j)
  | south => inner w (prev j)

abbrev WindowOK (w : Window) := ∀ j : Row, ∀ d e : Dir, d ≠ e →
  inner w j d ≠ inner w j e ∧
    ((∀ a : Dir, outer w j d a ≠ inner w j e) ∨ (∀ b : Dir, outer w j e b ≠ inner w j d))

theorem check8 : ∀ i, WindowOK (around (pairCols 4 4) i) := by decide +kernel
theorem check17 : ∀ i, WindowOK (around (pairCols 4 13) i) := by decide +kernel
theorem check26 : ∀ i, WindowOK (around (pairCols 13 13) i) := by decide +kernel

theorem track_ok (t : Track m) (i : Fin m) : WindowOK (around t.col i) := by
  rcases track_window t i with ⟨k,h⟩ | ⟨k,h⟩ | ⟨k,h⟩
  · exact h ▸ check8 k
  · exact h ▸ check17 k
  · exact h ▸ check26 k

def face (t : Track m) (p : Fin m × Row) := ports (t.col (prev p.1)) (t.col p.1) p.2
noncomputable def paint (t : Track m) := edgeInk (face t) move

theorem outer_move (t : Track m) (p : Fin m × Row) (d : Dir) :
    face t (move p d) = outer (around t.col p.1) p.2 d := by
  cases d <;> simp [outer,inner,around,face,move]

theorem local_of_windows (t : Track m) (ok : ∀ i, WindowOK (around t.col i)) (hm : 3 ≤ m) : Local (Torus m 12) (paint t) := by
  apply port_certificate hm (by decide)
  · intro p d
    cases d <;> simp [face, ports, move, opposite]
  · exact fun p d e h => (ok p.1 p.2 d e h).1
  · intro p d e a b h
    rw [outer_move,outer_move]
    rcases (ok p.1 p.2 d e h).2 with left | right
    · exact Or.inl (left a)
    · exact Or.inr (right b)

theorem track_local (t : Track m) (hm : 3 ≤ m) : Local (Torus m 12) (paint t) :=
  local_of_windows t (track_ok t) hm

def small : Track 4 := ⟨fun i => ⟨i.val,by omega⟩, by decide +kernel⟩
def large : Track 13 := ⟨id, by decide +kernel⟩

theorem check4 : ∀ i, WindowOK (around small.col i) := by decide +kernel
theorem check13 : ∀ i, WindowOK (around large.col i) := by decide +kernel

theorem horizontal_four_cycle : ∀ j : Row,
    horiz 0 j ≠ horiz 2 j ∨ horiz 1 j ≠ horiz 12 j := by decide +kernel

theorem small_star : Star (Torus 4 12) (paint small) :=
  (local_of_windows small check4 (by decide)).star (cart_symm cycle_symm cycle_symm)

theorem large_star : Star (Torus 13 12) (paint large) :=
  (local_of_windows large check13 (by decide)).star (cart_symm cycle_symm cycle_symm)

-- The first four consecutive fibers, retaining their vertical and internal
-- horizontal edges, with the original last-to-first color on the new wrap.
def IncludesFirstFour (big : Ink (Fin 13 × Row) 6) (little : Ink (Fin 4 × Row) 6) : Prop :=
  Star (Torus 13 12) big ∧ Star (Torus 4 12) little ∧ ∀ (i : Fin 4) (j : Row),
    let k : Fin 13 := ⟨i.val,by omega⟩
    little (i,j) (move (i,j) north) = big (k,j) (move (k,j) north) ∧
    let k' : Fin 13 := if i.val = 3 then 12 else k
    little (i,j) (move (i,j) east) = big (k',j) (move (k',j) east)

theorem witness_includes : IncludesFirstFour (paint large) (paint small) := by
  refine ⟨large_star,small_star,?_⟩
  intro i j
  simp only [paint,edgeInk_at _ (by decide : 3 ≤ 4) (by decide : 3 ≤ 12),
    edgeInk_at _ (by decide : 3 ≤ 13) (by decide : 3 ≤ 12)]
  constructor
  · rfl
  · by_cases hi : i.val = 3
    · have he : i = 3 := Fin.ext hi
      subst i
      exact wrap_match j
    · simp [hi,face,ports,small,large]

end CylinderGrid
