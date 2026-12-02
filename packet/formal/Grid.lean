import Std

namespace CylinderGrid

abbrev Rel (V : Type) := V → V → Prop
abbrev Ink (V : Type) (k : Nat) := V → V → Fin k

def cart (A : Rel X) (B : Rel Y) : Rel (X × Y) :=
  fun p q => (A p.1 q.1 ∧ p.2 = q.2) ∨ (p.1 = q.1 ∧ B p.2 q.2)

def Path (n : Nat) : Rel (Fin n) := fun a b => a.val + 1 = b.val ∨ b.val + 1 = a.val

def Cycle (n : Nat) : Rel (Fin n) := fun a b =>
  Path n a b ∨ (a.val + 1 = n ∧ b.val = 0) ∨ (b.val + 1 = n ∧ a.val = 0)

abbrev Torus (m n : Nat) := cart (Cycle m) (Cycle n)
abbrev Cylinder (m n : Nat) := cart (Cycle m) (Path n)
abbrev Rectangle (m n : Nat) := cart (Path m) (Path n)

-- Two overlapping lists of four distinct vertices allow exactly a simple
-- four-edge path or a four-cycle. Edges below are read outwards from o.
def Shape (u x o y v : V) : Prop :=
  [u,x,o,y].Nodup ∧ [x,o,y,v].Nodup

def Symm (A : Rel V) := ∀ p q, A p q → A q p

theorem path_symm : Symm (Path n) := by
  intro p q h
  exact h.symm

theorem cycle_symm : Symm (Cycle n) := by
  intro p q h
  rcases h with h|h|h
  · exact Or.inl (path_symm _ _ h)
  · exact Or.inr (Or.inr h)
  · exact Or.inr (Or.inl h)

theorem cart_symm (a : Symm A) (b : Symm B) : Symm (cart A B) := by
  intro p q h
  rcases h with ⟨h,e⟩|⟨e,h⟩
  · exact Or.inl ⟨a _ _ h,e.symm⟩
  · exact Or.inr ⟨e.symm,b _ _ h⟩

def AtMostTwo (a b c d : Fin k) : Prop := ∃ s t,
  (a=s ∨ a=t) ∧ (b=s ∨ b=t) ∧ (c=s ∨ c=t) ∧ (d=s ∨ d=t)

private theorem three_colors {a b c d : Fin k} (hab : a ≠ b) (hbc : b ≠ c) (hcd : c ≠ d)
    (halt : a ≠ c ∨ d ≠ b) : ¬ AtMostTwo a b c d := by
  rintro ⟨s,t,h⟩
  grind

structure Star (A : Rel V) (c : Ink V k) : Prop where
  reverse : ∀ p q, A p q → c p q = c q p
  proper : ∀ o x y, A o x → A o y → x ≠ y → c o x ≠ c o y
  four : ∀ o x y u v, A o x → A o y → A x u → A y v → Shape u x o y v →
    ¬ AtMostTwo (c x u) (c o x) (c o y) (c y v)

def Colorable (A : Rel V) (k : Nat) := ∃ c : Ink V k, Star A c

-- Local, stronger certificate. Even if distant vertices coincide after
-- projection, distinct neighbors of the middle vertex suffice.
structure Local (A : Rel V) (c : Ink V k) : Prop where
  reverse : ∀ p q, A p q → c p q = c q p
  proper : ∀ o x y, A o x → A o y → x ≠ y → c o x ≠ c o y
  four : ∀ o x y u v, A o x → A o y → A x u → A y v → x ≠ y →
    c x u ≠ c o y ∨ c y v ≠ c o x

theorem Local.star (h : Local A c) (sym : Symm A) : Star A c := by
  refine ⟨h.reverse,h.proper,?_⟩
  intro o x y u v hx hy hu hv hs
  simp [Shape] at hs
  have hxy : x ≠ y := by grind
  apply three_colors _ (h.proper _ _ _ hx hy hxy) _ (h.four _ _ _ _ _ hx hy hu hv hxy)
  · rw [h.reverse o x hx]
    exact h.proper _ _ _ hu (sym _ _ hx) (by grind)
  · rw [h.reverse o y hy]
    exact h.proper _ _ _ (sym _ _ hy) hv (by grind)

theorem Local.pull {A : Rel X} {B : Rel Y} {c : Ink Y k} (h : Local B c)
    (f : X → Y) (edge : ∀ o x, A o x → B (f o) (f x))
    (inj : ∀ o x y, A o x → A o y → f x = f y → x = y) :
    Local A (fun p q => c (f p) (f q)) := by
  constructor
  · exact fun p q hp => h.reverse _ _ (edge p q hp)
  · exact fun o x y hx hy hn => h.proper _ _ _ (edge _ _ hx) (edge _ _ hy)
      (fun e => hn (inj _ _ _ hx hy e))
  · exact fun o x y u v hx hy hu hv hn => h.four _ _ _ _ _
      (edge _ _ hx) (edge _ _ hy) (edge _ _ hu) (edge _ _ hv) (fun e => hn (inj _ _ _ hx hy e))

theorem Colorable.restrict {A : Rel X} {B : Rel Y} (h : Colorable B k)
    (f : X → Y) (inj : ∀ x y, f x = f y → x = y)
    (edge : ∀ o x, A o x → B (f o) (f x)) : Colorable A k := by
  obtain ⟨c,h⟩ := h
  refine ⟨fun p q => c (f p) (f q), ?_, ?_, ?_⟩
  · exact fun p q hp => h.reverse _ _ (edge _ _ hp)
  · exact fun o x y hx hy hn => h.proper _ _ _ (edge _ _ hx) (edge _ _ hy) (fun e => hn (inj _ _ e))
  · intro o x y u v hx hy hu hv hs
    apply h.four _ _ _ _ _ (edge _ _ hx) (edge _ _ hy) (edge _ _ hu) (edge _ _ hv)
    simp [Shape] at hs ⊢
    grind

def next (i : Fin n) : Fin n := ⟨if i.val+1<n then i.val+1 else 0, by split <;> omega⟩
def prev (i : Fin n) : Fin n := ⟨if i.val=0 then n-1 else i.val-1, by split <;> omega⟩

@[simp] theorem next_prev (i : Fin n) : next (prev i) = i := by
  apply Fin.ext
  simp only [next, prev]
  (repeat' split) <;> omega

@[simp] theorem prev_next (i : Fin n) : prev (next i) = i := by
  apply Fin.ext
  simp only [next, prev]
  (repeat' split) <;> omega

theorem cycle_cases {a b : Fin n} (h : Cycle n a b) : b = next a ∨ b = prev a := by
  simp only [Cycle, Path, next, prev, Fin.ext_iff] at *
  (repeat' split) <;> omega

inductive Dir | east | west | north | south deriving DecidableEq, Repr
open Dir

instance (p : Dir → Prop) [DecidablePred p] : Decidable (∀ d, p d) :=
  decidable_of_iff (p east ∧ p west ∧ p north ∧ p south)
    ⟨fun ⟨a,b,c,e⟩ d => by cases d <;> assumption, fun h => ⟨h _,h _,h _,h _⟩⟩

def opposite : Dir → Dir
  | east => west | west => east | north => south | south => north

def move (p : Fin m × Fin n) : Dir → Fin m × Fin n
  | east => (next p.1,p.2) | west => (prev p.1,p.2)
  | north => (p.1,next p.2) | south => (p.1,prev p.2)

@[simp] theorem move_back (p : Fin m × Fin n) (d : Dir) :
    move (move p d) (opposite d) = p := by cases d <;> simp [move, opposite]

theorem torus_cases {p q : Fin m × Fin n} (h : Torus m n p q) : ∃ d, q = move p d := by
  rcases h with ⟨h,e⟩ | ⟨e,h⟩
  · rcases cycle_cases h with a|a
    · exact ⟨east, Prod.ext a e.symm⟩
    · exact ⟨west, Prod.ext a e.symm⟩
  · rcases cycle_cases h with a|a
    · exact ⟨north, Prod.ext e.symm a⟩
    · exact ⟨south, Prod.ext e.symm a⟩

theorem move_inj (hm : 3 ≤ m) (hn : 3 ≤ n) (p : Fin m × Fin n) (d e : Dir)
    (h : move p d = move p e) : d = e := by
  cases d <;> cases e <;> try rfl
  all_goals simp only [move, Prod.mk.injEq, Fin.ext_iff, next, prev] at h
  all_goals (repeat' split at h) <;> omega

noncomputable def edgeInk (face : V → Dir → Fin k) (step : V → Dir → V) (p q : V) : Fin k := by
  classical
  exact if h : ∃ d, q = step p d then face p (Classical.choose h) else face p east

theorem edgeInk_at (face : (Fin m × Fin n) → Dir → Fin k) (hm : 3 ≤ m) (hn : 3 ≤ n)
    (p : Fin m × Fin n) (d : Dir) : edgeInk face move p (move p d) = face p d := by
  classical
  have h : ∃ e, move p d = move p e := ⟨d,rfl⟩
  simp only [edgeInk, dite_eq_left h]
  rw [← move_inj hm hn p d _ (Classical.choose_spec h)]

theorem port_certificate (hm : 3 ≤ m) (hn : 3 ≤ n) (face : (Fin m × Fin n) → Dir → Fin k)
    (rev : ∀ p d, face p d = face (move p d) (opposite d))
    (proper : ∀ p d e, d ≠ e → face p d ≠ face p e)
    (four : ∀ p d e a b, d ≠ e →
      face (move p d) a ≠ face p e ∨ face (move p e) b ≠ face p d) :
    Local (Torus m n) (edgeInk face move) := by
  have atPort := edgeInk_at face hm hn
  constructor
  · intro p q h
    obtain ⟨d,rfl⟩ := torus_cases h
    have hr := atPort (move p d) (opposite d)
    rw [move_back] at hr
    rw [atPort,hr]
    exact rev p d
  · intro p x y hx hy h
    obtain ⟨d,rfl⟩ := torus_cases hx
    obtain ⟨e,rfl⟩ := torus_cases hy
    simpa only [atPort] using (show face p d ≠ face p e from proper p d e (fun eq => h (eq ▸ rfl)))
  · intro p x y u v hx hy hu hv h
    obtain ⟨d,rfl⟩ := torus_cases hx
    obtain ⟨e,rfl⟩ := torus_cases hy
    obtain ⟨a,rfl⟩ := torus_cases hu
    obtain ⟨b,rfl⟩ := torus_cases hv
    simpa only [atPort] using four p d e a b (fun eq => h (eq ▸ rfl))

end CylinderGrid
