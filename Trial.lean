import Std.Tactic.BVDecide
example (a b c : BitVec 8) : a*b+a*c = a*(b+c) := by
  rw [BitVec.mul_add]
example (a b c : BitVec 8) : (a &&& b) ||| (a &&& c) = a &&& (b ||| c) := by bv_decide
example (a b : BitVec 8) : a ^^^ b ^^^ b = a := by bv_decide
