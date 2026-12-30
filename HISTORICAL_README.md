# CompilerForge v0.2 — bitvector multi-output dataflow

Separate from the immutable v0.1 arithmetic pilot. A 3-output, pure SSA-like typed
dataflow IR with BitVec8 and BitVec16 semantics. Each root is a typed expression;
identical subexpressions are hash-consed across all roots and charged once, as a
DAG, not once per syntax occurrence. Operations include modular addition and
multiplication, bitwise AND/OR/XOR/NOT, and a data-dependent select
(condition nonzero). No undefined signed overflow, shifts, division, pointer
aliasing, actual basic blocks, or loops are claimed in this stage.

## Proof and independent semantic path

- 53 root rewrites and 14 contextual congruence constructors, including
  associativity/commutativity, four distributive/factoring families, identities,
  idempotence, XOR cancellation and conditional select.
- Lean proves arbitrary Rewrite and Trace preserve both supported widths and
  proves full ProgramTrace preserves ordered multi-output values.
- The native bv_decide experiment is preserved as NativeProofAttempt.lean and
  native-attempt.log but **not** accepted as proof evidence: the resulting native
  axioms enlarged the trust base. Semantics.lean instead uses kernel-checked
  bit-extensionality and Boolean simplification; see semantics.log.
- Independent register bytecode compiler/VM in verify.py validates inputs,
  executes modular values with NumPy, and independently charges DAG instruction
  cost. native.py independently emits unsigned C and compiles using GCC 14.2.
  No arbitrary host code execution in the RL environment.
- Python search has a fixed masked-frontier API (env.py). Policy inference
  compacts valid rows to reproduce exact NumPy ranking. Gymnasium wrapper is a
  possible PufferLib adapter, not a verified native PufferLib integration.

## Experimental design

Cost = one per add/bitwise/not, four per multiply, two per select, zero for
input/literal; identical DAG nodes charged once. This is a declared abstract
cost, not hardware latency. Each optimizer can expand 16 unique states and
process 240 legal rewrite edges from a lazy iterator; the AST size cap is initial
+8. Strong deterministic comparators: cost best-first, structural heuristic
best-first, dev-tuned feature grid and dev-tuned reuse grid. RL is CEM
derivative-free episodic policy search over linear action scores, with two
independent seed lines and dev-only checkpoint selection.

The cross-field analogy is shared infrastructure: two factories can lower
portfolio cost if they agree on the same intermediate part, even when neither
factory's locally cheapest design changes. This transfers to cross-root CSE
and canonical equivalence class alignment; it does not justify assuming
arbitrary common expressions are equivalent. Smallest decisive test: two
output roots share a nonlinear common expression; changing an expression's
syntax to align the shared DAG should reduce whole-program cost without
altering either output. Exact depth-two reachability oracle on separate small
examples checks this mechanism. It is not a global oracle for the full bank.

Train 96, fixed dev 48, locked test 96 IID +96 shifted-family kernels. All
fingerprints disjoint; train/dev contain ADD/MUL, OR/AND and XOR/AND factoring,
shifted replication uses AND/OR factoring absent from train/dev. Each bank
alternates 8/16-bit widths. Policy sees syntax only, not test oracle answers.

Established classical comparison: GCC -O2 and -Os on identical original C
kernels vs the same compiler/backend/flags/ABI on each frozen learned output.
Report actual function bytes from nm, not latency; both pipelines have the
same two compiler flag options, with learned search time separately reported.
The GCC pipeline does not receive RL search or use the abstract DAG cost.
Do not interpret the comparison as matched total compile time: the learned
pipeline does extra search. Native compiled output parity is checked on common
random vectors and exhaustive pairs of 8-bit inputs with two inputs fixed.

## Reproduce

Use Python/NumPy, Lean 4.29.0-rc8, gcc 14.2 and binutils, one CPU thread.
After training and freezing, run python evaluate.py in a new copy of the
directory, lean BlindCertificates.lean, python -m unittest -v, python oracle.py.
The freeze manifest includes exact source and checkpoint digests and is checked
before blind evaluation starts. See RESULTS.md for actual gate outcomes and
limitations. Do not rerun freeze or select checkpoints after accessing blind
results.

Quick recorded-artifact verification:
- LEAN=/path/to/lean ./verify_existing.sh
- python run_policy.py --checkpoint 91 --seed 93001
- python run_policy.py --parity --count 24
- python size_stats.py
- python evaluate.py only in a COPY, after validating freeze.json.

The generated native-output .c, .asm, .o and .so files are retained for independent
audit. Shared objects are Linux x86_64 artifacts; rebuild from C on another
compatible target. The GCC comparison also includes the strongest deterministic
grid2 prepass under the same abstract search budget and compiler options.
