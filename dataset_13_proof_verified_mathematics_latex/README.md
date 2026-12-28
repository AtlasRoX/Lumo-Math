# D13 — Proof-Verified Mathematics + Native LaTeX I/O

**Certification-ready, not compiler-certified.**

LaTeX is first-class input/output. The corpus includes Lean 4 proof targets, structured derivations, proof-repair and genuine counterexample tasks, plus held-out structural/generalization splits.

The build environment has no Lean/Lake, so no record is labeled compiler-verified. Run `verifier/verify_dataset.py` in an exact Lean 4.30.0 + pinned Mathlib environment and retain only proofs accepted by the Lean kernel/typechecker.
