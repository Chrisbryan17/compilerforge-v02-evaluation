from ir import *
MAP={'not':'bnot'}
def lean(e):
    if isinstance(e,str):return e
    tag=MAP.get(e[0],e[0])
    return f'(.{tag} '+ ' '.join(str(x) if isinstance(x,int) else lean(x) for x in e[1:])+')'
def vars_in(e):
    if isinstance(e,str):return {e}
    if e[0] in ('v','c'):return set()
    return set().union(*(vars_in(x) for x in e[1:]))
s='''import Std.Tactic.BVDecide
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
'''
for name,p,q in RULES:
    v=' '.join(sorted(vars_in(p)|vars_in(q)))
    s+=f'  | {name} {v} : Rewrite {lean(p)} {lean(q)}\n'
for op in OPS:
    s+=f'  | {op}L {{a a\'}} b : Rewrite a a\' → Rewrite (.{op} a b) (.{op} a\' b)\n'
    s+=f'  | {op}R a {{b b\'}} : Rewrite b b\' → Rewrite (.{op} a b) (.{op} a b\')\n'
s+='''  | notC {a a'} : Rewrite a a' → Rewrite (.bnot a) (.bnot a')
  | selC {c c'} a b : Rewrite c c' → Rewrite (.sel c a b) (.sel c' a b)
  | selT c {a a'} b : Rewrite a a' → Rewrite (.sel c a b) (.sel c a' b)
  | selF c a {b b'} : Rewrite b b' → Rewrite (.sel c a b) (.sel c a b')

'''
for w in (8,16):
    s+=f'''theorem preserve{w} {{a b : E}} (h : Rewrite a b) (ρ : Nat → BitVec {w}) : eval ρ a = eval ρ b := by
  induction h <;> simp_all [eval, BitVec.mul_add, BitVec.add_mul] <;> try ac_rfl
  all_goals
    apply BitVec.eq_of_getLsbD_eq
    intro i hi
    simp only [BitVec.getLsbD_and, BitVec.getLsbD_or, BitVec.getLsbD_xor]
    grind

'''
s+='''inductive Trace : E → E → Prop where
  | refl x : Trace x x
  | step {x y z} : Rewrite x y → Trace y z → Trace x z
inductive ProgramTrace : List E → List E → Prop where
  | nil : ProgramTrace [] []
  | cons {a b : E} {xs ys : List E} : Trace a b → ProgramTrace xs ys → ProgramTrace (a::xs) (b::ys)
'''
for w in (8,16):
    s+=f'''theorem trace{w} {{a b : E}} (h : Trace a b) (ρ : Nat → BitVec {w}) : eval ρ a = eval ρ b := by
  induction h with
  | refl => rfl
  | step r _ ih => exact (preserve{w} r ρ).trans ih
theorem program{w} {{a b : List E}} (h : ProgramTrace a b) (ρ : Nat → BitVec {w}) : a.map (eval ρ) = b.map (eval ρ) := by
  induction h with
  | nil => rfl
  | cons tr _ ih => simp only [List.map_cons, trace{w} tr ρ, ih]
#print axioms preserve{w}
#print axioms program{w}
'''
if __name__=='__main__':open('Semantics.lean','w').write(s)
