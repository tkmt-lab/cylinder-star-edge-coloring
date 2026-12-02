import Grid

namespace CylinderGrid.CylinderPaper

/-- The least palette size admitting a star edge-colouring of the graph. -/
def Index (A : Rel V) (k : Nat) : Prop :=
  Colorable A k ∧ ∀ j : Nat, j < k → ¬ Colorable A j

-- Propositions specify the numbered mathematical statements. They carry no proof.
def torusTwelve : Prop := ∀ m : Nat, 20 ≤ m → Index (Torus m 12) 6

def cylinderUpper : Prop := ∀ m n : Nat, 20 ≤ m → 3 ≤ n → Index (Cylinder m n) 6

def fixedWidths : Prop := ∀ m n : Nat,
  (m = 13 ∨ m = 17 ∨ m = 23 ∨ m = 31 ∨ m = 35) → 3 ≤ n → Index (Cylinder m n) 6

def eleven : Prop := (∀ n : Nat, 3 ≤ n → n ≤ 8 → Index (Cylinder 11 n) 6) ∧
  (∀ n : Nat, 9 ≤ n → Index (Cylinder 11 n) 7)

def nineteenShort : Prop := ∀ n : Nat, 3 ≤ n → n ≤ 16 → Index (Cylinder 19 n) 6

def nineteenPeriodic : Prop := ∀ n : Nat, 3 ≤ n → Index (Torus 19 n) 7

def sufficientHeight (n₀ : Nat) : Prop := 3 ≤ n₀ ∧ ∀ n : Nat, n₀ ≤ n → Index (Cylinder 19 n) 7

def nineteenFree : Prop := ∃ n₀ : Nat, sufficientHeight n₀

/-- Both threshold arguments range over nonnegative integers. The width is at least three. -/
def quadrant (k₁ k₂ : Nat) : Prop :=
  ∀ m n : Nat, 3 ≤ m → k₁ ≤ m → k₂ ≤ n → Index (Cylinder m n) 6

def optimalThreshold : Prop := ∀ k₂ : Nat, 3 ≤ k₂ →
  quadrant 20 k₂ ∧ (∀ k₁ : Nat, quadrant k₁ k₂ → 20 ≤ k₁) ∧
  ∀ n₀ : Nat, sufficientHeight n₀ → Index (Cylinder 19 (max k₂ n₀)) 7

end CylinderGrid.CylinderPaper
