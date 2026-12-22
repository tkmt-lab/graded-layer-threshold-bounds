import Std

namespace CubicLayer

open Lean.Grind

section Coefficients

variable {K : Type} [CommRing K]

/-- Value and formal derivative by Horner's rule, in ascending degree order. -/
def jet (s : K) : List K → K × K
  | [] => (0, 0)
  | c :: cs =>
    let (v, d) := jet s cs
    (c + s * v, v + s * d)

def q (s : K) := 4 - 15*s^2 + 10*s^3
def B (s : K) := 1 - 3*s^2 + 2*s^3

-- 2F and 10G clear the denominators of the phase primitives.
def twoF : List K := [0, 0, 0, 2, -1]
def tenG : List K := [0, 0, 0, 0, 10, -4, -20, 20, -5]

theorem phasePrimitives (s : K) :
    q s + 1 = 5 * B s ∧
    (jet s twoF).2 = 2 * (1 - B s) ∧
    (jet s tenG).2 = 20 * B s * (jet s twoF).1 := by
  simp only [q, B, twoF, tenG, jet]
  grind

theorem endpoints :
    (jet (0 : K) twoF).1 = 0 ∧ (jet (0 : K) tenG).1 = 0 ∧
    (jet (1 : K) twoF).1 = 1 ∧ (jet (1 : K) tenG).1 = 1 := by
  simp only [twoF, tenG, jet]
  grind

end Coefficients

/-- Integral from zero to one of a rational polynomial in ascending order.
    The head at index n-1 contributes its coefficient divided by n. -/
def momentFrom (n : Nat) : List Rat → Rat
  | [] => 0
  | c :: cs => c / (n : Rat) + momentFrom (n+1) cs

def polyAdd : List Rat → List Rat → List Rat
  | [], bs => bs
  | as, [] => as
  | a :: as, b :: bs => (a+b) :: polyAdd as bs

def polyMul : List Rat → List Rat → List Rat
  | [], _ => []
  | a :: as, bs => polyAdd (bs.map (a * ·)) (0 :: polyMul as bs)

-- F = ∫ f, T(s) = ∫_s^1 B. The two lists are exactly 2F and 2T.
def bCoeffs {K : Type} [CommRing K] : List K := [1, 0, -3, 2]
def twoT {K : Type} [CommRing K] : List K := [1, -2, 0, 2, -1]

theorem momentInputs {K : Type} [CommRing K] (s : K) :
    (jet s bCoeffs).1 = B s ∧ (jet s twoT).2 = -(2 * B s) ∧
    (jet (1 : K) twoT).1 = 0 := by
  simp only [bCoeffs, B, twoT, jet]
  grind

theorem moments :
    momentFrom 1 (polyMul bCoeffs twoF) = 1/20 ∧
    momentFrom 1 (polyMul (polyMul bCoeffs twoF) twoT) = 1/126 ∧
    momentFrom 1 (polyMul (polyMul bCoeffs twoF) twoF) = 1/63 := by
  decide +kernel

/-- Cleared denominators: d = H − atan 2 and r = d − w²/10.
    The two estimates for r are hypotheses here. They follow from the
    strict bound in Proposition 2 of the paper. -/
theorem fromRemainder {K : Type} [CommRing K] [LE K] [LT K]
    [Std.IsLinearOrder K] [Std.LawfulOrderLT K] [OrderedRing K]
    (w d r : K) (hw : 0 < w) (half : 2*w ≤ 1)
    (expansion : 10*d = w^2 + 10*r)
    (lower : -(19*w^3) ≤ 504*r) (upper : 84*r ≤ w^3) :
    w^2 < 16*d ∧ 8*d < w^2 := by
  have hsq := OrderedRing.mul_lt_mul_of_pos_left hw hw
  have hsq0 : 0 ≤ w*w := by grind
  have hc := OrderedRing.mul_le_mul_of_nonneg_left half hsq0
  grind

/-- In a linearly ordered field, use the physical widths directly. -/
theorem widthBounds {K : Type} [Field K] [LE K] [LT K]
    [Std.IsLinearOrder K] [Std.LawfulOrderLT K] [OrderedRing K]
    (w H a₀ r : K) (hw : 0 < w) (half : w ≤ 1/2)
    (expansion : H - a₀ = w^2/10 + r)
    (lower : -(19*w^3)/504 ≤ r) (upper : r ≤ w^3/84) :
    w^2/16 < H - a₀ ∧ H - a₀ < w^2/8 := by
  have h := fromRemainder w (H-a₀) r hw (by grind) (by grind) (by grind) (by grind)
  grind

-- Removing the positive-width hypothesis admits the sharp limiting equality.
theorem zeroAttack : ¬ ((0 : Rat)^2 < 16*0) := by grind

#print axioms phasePrimitives
#print axioms endpoints
#print axioms momentInputs
#print axioms moments
#print axioms fromRemainder
#print axioms widthBounds
#print axioms zeroAttack

end CubicLayer
