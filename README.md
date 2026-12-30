# CompilerForge v0.2 — standalone evaluation source snapshot

**Scope:** source-only portfolio evaluation release. No trained weights, raw blind traces, private orchestration or vendor implementation are included.

Source-level tests: python -m unittest -v test_env; lean Semantics.lean and the included certificates in a compatible Lean 4.29.0-rc8 environment; python oracle.py if requested separately. Models, raw blind results, generated executable artifacts and the rejected NativeProofAttempt.lean are intentionally withheld. Existing freeze/evaluate/run-policy paths expect original private checkpoints and raw artifacts not provided. This release is exact original source plus independent aggregates, not a fully reproducible frozen-model benchmark. GCC function bytes are not hardware latency or matched total compile-time; one shifted-family confidence interval includes zero.

- [Historical original README](HISTORICAL_README.md) (byte-identical to the verified archive).
- [Release scope](RELEASE_SCOPE.md) and [smoke verification](CANDIDATE_TEST_RESULTS.md).
- [Exact archived-source manifest](ARCHIVE_SOURCE_SHA256.json) and [license scope](NOTICE.md).

Historical benchmark instructions may reference withheld artifacts. These are synthetic, bounded results, not production or external SOTA claims.
