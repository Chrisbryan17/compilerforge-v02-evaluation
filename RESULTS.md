# CompilerForge v0.2 — frozen scaled pilot results

**Abstract search gate: PASS (mean-direction). Native code-size gate: material benefit in this synthetic workload.** Both independent frozen CEM policies beat every deterministic comparator in both blind banks under matched edge caps. Three of four paired confidence intervals exclude zero; the shifted seed92 comparison is statistically inconclusive, so we do not claim two statistically established shifted-family wins.

## Blind optimization
| Method | IID 96 | Unseen AND/OR 96 | Combined 192 |
|---|---:|---:|---:|
| Cost best-first | 13.4271 | 9.9063 | 11.6667 |
| Structural heuristic | 14.4063 | 10.5417 | 12.4740 |
| Dev-tuned grid | 13.4063 | 9.4896 | 11.4479 |
| Dev-selected stronger reuse grid (grid2) | 13.4583 | 9.4583 | 11.4583 |
| Frozen seed91 | **13.0104** | **9.3125** | **11.1615** |
| Frozen seed92 | **13.0104** | **9.4375** | **11.2240** |

| Frozen comparison vs predeclared grid2 | Mean gain | Relative gain | 95% paired bootstrap interval | Win/tie/loss |
|---|---:|---:|---:|---:|
| seed91 IID | 0.4479 | 3.33% | [0.3021, 0.6042] | 34/59/3 |
| seed92 IID | 0.4479 | 3.33% | [0.2917, 0.6146] | 30/63/3 |
| seed91 shifted | 0.1458 | 1.54% | [0.0104, 0.2813] | 22/62/12 |
| seed92 shifted | 0.0208 | 0.22% | [-0.0938, 0.1458] | 16/65/15 |

All methods processed exactly 23,040 legal candidate edges per bank (240 per kernel) and respected 16-state-expansion and initial AST+8 size caps. Same resource caps do not imply identical realized wall time. Timing diagnostics are saved in blind-results.json; order-dependent Python caching prevents latency conclusions.

The strongest grid2 was selected on fixed dev only, not chosen retroactively on blind data. The cost and original grid baselines were slightly stronger on IID than grid2, and both learned seeds also beat them. Shifted family AND/OR factoring was genuinely absent from train/dev; only the static grammar permitted those actions. Width 8/16 alternates in both banks.

## Independent established GCC comparison
GCC 14.2.0 on x86_64; identical C codegen/ABI/flags, separate actual optimization and code-size measurement (nm symbol bytes), same original inputs, no test-based checkpoint selection. All variants compile with both -O2 and -Os. Per-kernel best flag is reported for each pipeline, including original GCC and the strongest deterministic prepass, making the comparison more demanding.

| Pipeline | -O2 mean bytes | -Os mean bytes | Best-of-two mean bytes | Win/tie/loss vs GCC alone |
|---|---:|---:|---:|---:|
| Original DAG + GCC | 61.9219 | 61.5990 | 61.5990 | 0/192/0 |
| Deterministic grid2 prepass + GCC | 56.2760 | 56.0052 | 56.0000 | 91/88/13 |
| Frozen seed91 prepass + GCC | 53.1563 | 52.8698 | **52.8698** | 104/88/0 |
| Frozen seed92 prepass + GCC | 53.4375 | 53.1094 | **53.1094** | 102/90/0 |

Against original GCC, seed91 reduces mean function bytes 14.17%; seed92 reduces 13.78%. Neither produced a larger kernel under the best-flag metric in this bank. Paired bootstrap intervals for native code-byte gain are recorded in native-size-statistics.json. Against strongest deterministic prepass + GCC, their mean reductions are 5.59% and 5.16%; per-kernel win/tie/loss are 34/148/10 and 30/150/12.

Important scope: GCC alone does not receive the extra RL search, so this is not a matched TOTAL compile-time comparison. All compiler flag/backend choices are equal, and deterministic and learned prepasses have identical search constraints. Per-pipeline compilation times and prepass search times are recorded. Code bytes are not throughput, latency, power, or real application SOTA; the 192 kernels are synthetic pure typed dataflow, shared across all methods, not a standard external benchmark.

## Verification
- 53 root rewrites, 14 contextual rules, arbitrary expression traces and ordered multi-output ProgramTrace preservation theorems for BitVec8 and BitVec16. Ordinary Lean kernel proof with propext, Classical.choice and Quot.sound; no native bv_decide axioms or sorryAx in accepted proof. Earlier native-proof trust-base attempt retained as a failure.
- Exact depth-two oracle returned a cost optimum on all 8 small CSE mechanism cases, exploring the complete reachable bounded-depth graph. This is not an exact oracle for the 192 main workloads.
- 4/4 unit tests, including independent randomized modular interpreter parity across all enumerated local actions in 32 generated programs at both widths, DAG cost and strict budgets, malformed type and semantic mutation rejection.
- Native GCC execution check: 393,216 common random input-vector comparisons across compiled variants, plus 2,097,152 exhaustive 8-bit two-variable input-vector comparisons with the other two inputs fixed, across four selected kernels and eight compiled variants. Each comparison matches all three outputs against the independent VM. Zero discrepancies; 192 deliberately corrupted endpoint mutants rejected.
- Actual 192×6 = 1,152 full program trace certificates kernel accepted (Lean exit 0), covering 5,070 chosen rewrite steps across all methods. Independent persisted-artifact audit verified 22 frozen hashes, 324,480 intermediate VM input checks, 1,152 rejected semantic mutations, and 98,304 additional fresh native input checks. Frozen masked-action policy parity passed 48/48. An intentionally invalid conditional selection proof was rejected by Lean with a type mismatch. See lean-certificates.log, lean-mutation.log, independent-audit.json and environment-parity.json.
- Results, checkpoint/source hashes and native artifacts frozen. No blind data was used for training or reselection.

## Remaining boundary
This advances from v0.1 arithmetic trees to modular multi-output shared dataflow and a real established GCC comparator, but does not yet establish basic-block/loop control-flow, a true e-graph congruence-closure optimizer, memory semantics, LLVM/MLIR, native PufferLib actor-critic training or external benchmark performance. See V03_PLAN.md for the next distinct lane.
