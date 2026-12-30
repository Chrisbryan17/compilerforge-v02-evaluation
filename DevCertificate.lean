import Std.Tactic.BVDecide
inductive E where
  | v : Nat → E
  | c : Nat → E
  | add : E → E → E
  | mul : E → E → E
  | band : E → E → E
  | bor : E → E → E
  | bxor : E → E → E
  | bnot : E → E
  | sel : E → E → E → E
deriving Repr, DecidableEq

def eval {w : Nat} (ρ : Nat → BitVec w) : E → BitVec w
  | .v i => ρ i
  | .c n => BitVec.ofNat w n
  | .add a b => eval ρ a + eval ρ b
  | .mul a b => eval ρ a * eval ρ b
  | .band a b => eval ρ a &&& eval ρ b
  | .bor a b => eval ρ a ||| eval ρ b
  | .bxor a b => eval ρ a ^^^ eval ρ b
  | .bnot a => ~~~(eval ρ a)
  | .sel c a b => if eval ρ c = 0 then eval ρ b else eval ρ a

inductive Rewrite : E → E → Prop where
  | addComm a b : Rewrite (.add a b) (.add b a)
  | addAssocL a b c : Rewrite (.add a (.add b c)) (.add (.add a b) c)
  | addAssocR a b c : Rewrite (.add (.add a b) c) (.add a (.add b c))
  | mulComm a b : Rewrite (.mul a b) (.mul b a)
  | mulAssocL a b c : Rewrite (.mul a (.mul b c)) (.mul (.mul a b) c)
  | mulAssocR a b c : Rewrite (.mul (.mul a b) c) (.mul a (.mul b c))
  | bandComm a b : Rewrite (.band a b) (.band b a)
  | bandAssocL a b c : Rewrite (.band a (.band b c)) (.band (.band a b) c)
  | bandAssocR a b c : Rewrite (.band (.band a b) c) (.band a (.band b c))
  | borComm a b : Rewrite (.bor a b) (.bor b a)
  | borAssocL a b c : Rewrite (.bor a (.bor b c)) (.bor (.bor a b) c)
  | borAssocR a b c : Rewrite (.bor (.bor a b) c) (.bor a (.bor b c))
  | bxorComm a b : Rewrite (.bxor a b) (.bxor b a)
  | bxorAssocL a b c : Rewrite (.bxor a (.bxor b c)) (.bxor (.bxor a b) c)
  | bxorAssocR a b c : Rewrite (.bxor (.bxor a b) c) (.bxor a (.bxor b c))
  | addmulFactor00 a b c : Rewrite (.add (.mul a b) (.mul a c)) (.mul a (.add b c))
  | addmulFactor01 a b c : Rewrite (.add (.mul a b) (.mul c a)) (.mul a (.add b c))
  | addmulFactor10 a b c : Rewrite (.add (.mul b a) (.mul a c)) (.mul a (.add b c))
  | addmulFactor11 a b c : Rewrite (.add (.mul b a) (.mul c a)) (.mul a (.add b c))
  | addmulDistL a b c : Rewrite (.mul a (.add b c)) (.add (.mul a b) (.mul a c))
  | addmulDistR a b c : Rewrite (.mul (.add a b) c) (.add (.mul a c) (.mul b c))
  | borbandFactor00 a b c : Rewrite (.bor (.band a b) (.band a c)) (.band a (.bor b c))
  | borbandFactor01 a b c : Rewrite (.bor (.band a b) (.band c a)) (.band a (.bor b c))
  | borbandFactor10 a b c : Rewrite (.bor (.band b a) (.band a c)) (.band a (.bor b c))
  | borbandFactor11 a b c : Rewrite (.bor (.band b a) (.band c a)) (.band a (.bor b c))
  | borbandDistL a b c : Rewrite (.band a (.bor b c)) (.bor (.band a b) (.band a c))
  | borbandDistR a b c : Rewrite (.band (.bor a b) c) (.bor (.band a c) (.band b c))
  | bandborFactor00 a b c : Rewrite (.band (.bor a b) (.bor a c)) (.bor a (.band b c))
  | bandborFactor01 a b c : Rewrite (.band (.bor a b) (.bor c a)) (.bor a (.band b c))
  | bandborFactor10 a b c : Rewrite (.band (.bor b a) (.bor a c)) (.bor a (.band b c))
  | bandborFactor11 a b c : Rewrite (.band (.bor b a) (.bor c a)) (.bor a (.band b c))
  | bandborDistL a b c : Rewrite (.bor a (.band b c)) (.band (.bor a b) (.bor a c))
  | bandborDistR a b c : Rewrite (.bor (.band a b) c) (.band (.bor a c) (.bor b c))
  | bxorbandFactor00 a b c : Rewrite (.bxor (.band a b) (.band a c)) (.band a (.bxor b c))
  | bxorbandFactor01 a b c : Rewrite (.bxor (.band a b) (.band c a)) (.band a (.bxor b c))
  | bxorbandFactor10 a b c : Rewrite (.bxor (.band b a) (.band a c)) (.band a (.bxor b c))
  | bxorbandFactor11 a b c : Rewrite (.bxor (.band b a) (.band c a)) (.band a (.bxor b c))
  | bxorbandDistL a b c : Rewrite (.band a (.bxor b c)) (.bxor (.band a b) (.band a c))
  | bxorbandDistR a b c : Rewrite (.band (.bxor a b) c) (.bxor (.band a c) (.band b c))
  | addZero a : Rewrite (.add a (.c 0)) a
  | borZero a : Rewrite (.bor a (.c 0)) a
  | bxorZero a : Rewrite (.bxor a (.c 0)) a
  | mulOne a : Rewrite (.mul a (.c 1)) a
  | mulZero a : Rewrite (.mul a (.c 0)) (.c 0)
  | bandZero a : Rewrite (.band a (.c 0)) (.c 0)
  | bandIdem a : Rewrite (.band a a) a
  | borIdem a : Rewrite (.bor a a) a
  | xorSelf a : Rewrite (.bxor a a) (.c 0)
  | xorCancel a b : Rewrite (.bxor (.bxor a b) b) a
  | notNot a : Rewrite (.bnot (.bnot a)) a
  | selectSame a b : Rewrite (.sel a b b) b
  | selectZero a b : Rewrite (.sel (.c 0) a b) b
  | selectOne a b : Rewrite (.sel (.c 1) a b) a
  | addL {a a'} b : Rewrite a a' → Rewrite (.add a b) (.add a' b)
  | addR a {b b'} : Rewrite b b' → Rewrite (.add a b) (.add a b')
  | mulL {a a'} b : Rewrite a a' → Rewrite (.mul a b) (.mul a' b)
  | mulR a {b b'} : Rewrite b b' → Rewrite (.mul a b) (.mul a b')
  | bandL {a a'} b : Rewrite a a' → Rewrite (.band a b) (.band a' b)
  | bandR a {b b'} : Rewrite b b' → Rewrite (.band a b) (.band a b')
  | borL {a a'} b : Rewrite a a' → Rewrite (.bor a b) (.bor a' b)
  | borR a {b b'} : Rewrite b b' → Rewrite (.bor a b) (.bor a b')
  | bxorL {a a'} b : Rewrite a a' → Rewrite (.bxor a b) (.bxor a' b)
  | bxorR a {b b'} : Rewrite b b' → Rewrite (.bxor a b) (.bxor a b')
  | notC {a a'} : Rewrite a a' → Rewrite (.bnot a) (.bnot a')
  | selC {c c'} a b : Rewrite c c' → Rewrite (.sel c a b) (.sel c' a b)
  | selT c {a a'} b : Rewrite a a' → Rewrite (.sel c a b) (.sel c a' b)
  | selF c a {b b'} : Rewrite b b' → Rewrite (.sel c a b) (.sel c a b')

theorem preserve8 {a b : E} (h : Rewrite a b) (ρ : Nat → BitVec 8) : eval ρ a = eval ρ b := by
  induction h <;> simp_all [eval, BitVec.mul_add, BitVec.add_mul] <;> try ac_rfl
  all_goals
    apply BitVec.eq_of_getLsbD_eq
    intro i hi
    simp only [BitVec.getLsbD_and, BitVec.getLsbD_or, BitVec.getLsbD_xor]
    grind

theorem preserve16 {a b : E} (h : Rewrite a b) (ρ : Nat → BitVec 16) : eval ρ a = eval ρ b := by
  induction h <;> simp_all [eval, BitVec.mul_add, BitVec.add_mul] <;> try ac_rfl
  all_goals
    apply BitVec.eq_of_getLsbD_eq
    intro i hi
    simp only [BitVec.getLsbD_and, BitVec.getLsbD_or, BitVec.getLsbD_xor]
    grind

inductive Trace : E → E → Prop where
  | refl x : Trace x x
  | step {x y z} : Rewrite x y → Trace y z → Trace x z
inductive ProgramTrace : List E → List E → Prop where
  | nil : ProgramTrace [] []
  | cons {a b : E} {xs ys : List E} : Trace a b → ProgramTrace xs ys → ProgramTrace (a::xs) (b::ys)
theorem trace8 {a b : E} (h : Trace a b) (ρ : Nat → BitVec 8) : eval ρ a = eval ρ b := by
  induction h with
  | refl => rfl
  | step r _ ih => exact (preserve8 r ρ).trans ih
theorem program8 {a b : List E} (h : ProgramTrace a b) (ρ : Nat → BitVec 8) : a.map (eval ρ) = b.map (eval ρ) := by
  induction h with
  | nil => rfl
  | cons tr _ ih => simp only [List.map_cons, trace8 tr ρ, ih]
#print axioms preserve8
#print axioms program8
theorem trace16 {a b : E} (h : Trace a b) (ρ : Nat → BitVec 16) : eval ρ a = eval ρ b := by
  induction h with
  | refl => rfl
  | step r _ ih => exact (preserve16 r ρ).trans ih
theorem program16 {a b : List E} (h : ProgramTrace a b) (ρ : Nat → BitVec 16) : a.map (eval ρ) = b.map (eval ρ) := by
  induction h with
  | nil => rfl
  | cons tr _ ih => simp only [List.map_cons, trace16 tr ρ, ih]
#print axioms preserve16
#print axioms program16

example : ProgramTrace [(.add (.mul (.v 0) (.v 2)) (.add (.mul (.v 0) (.v 3)) (.mul (.v 1) (.v 0)))), (.bxor (.bxor (.add (.add (.mul (.v 0) (.v 3)) (.mul (.v 0) (.v 2))) (.mul (.v 1) (.v 3))) (.v 0)) (.v 0)), (.bnot (.bnot (.add (.add (.mul (.v 0) (.v 3)) (.mul (.v 1) (.v 3))) (.mul (.v 0) (.v 2)))))] [(.add (.add (.mul (.v 0) (.v 2)) (.mul (.v 0) (.v 3))) (.mul (.v 1) (.v 0))), (.add (.add (.mul (.v 0) (.v 2)) (.mul (.v 0) (.v 3))) (.mul (.v 1) (.v 3))), (.add (.add (.mul (.v 0) (.v 2)) (.mul (.v 0) (.v 3))) (.mul (.v 1) (.v 3)))] := (ProgramTrace.cons (Trace.step (by apply Rewrite.addAssocL) (Trace.refl (.add (.add (.mul (.v 0) (.v 2)) (.mul (.v 0) (.v 3))) (.mul (.v 1) (.v 0))))) (ProgramTrace.cons (Trace.step (by apply Rewrite.xorCancel) (Trace.step (Rewrite.addL (.mul (.v 1) (.v 3)) (by apply Rewrite.addComm)) (Trace.refl (.add (.add (.mul (.v 0) (.v 2)) (.mul (.v 0) (.v 3))) (.mul (.v 1) (.v 3)))))) (ProgramTrace.cons (Trace.step (by apply Rewrite.notNot) (Trace.step (by apply Rewrite.addComm) (Trace.step (by apply Rewrite.addAssocL) (Trace.refl (.add (.add (.mul (.v 0) (.v 2)) (.mul (.v 0) (.v 3))) (.mul (.v 1) (.v 3))))))) ProgramTrace.nil)))
