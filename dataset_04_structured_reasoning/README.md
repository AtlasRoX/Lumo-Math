# Dataset 04 – Structured Mathematical Reasoning v1.0.0

Total: **1,690,000 examples**.

Splits: train 1,200,000; validation 120,000; test 120,000; extrapolation 75,000; structural_test 75,000; adversarial_test 50,000; error_correction 50,000.

Task families: arithmetic reasoning, algebra, ratio/proportion, percentage, sequences/patterns, number theory, counting/combinatorics, probability, geometry, logic, controlled word problems, and verification/correction.

Structured `steps` are verified mathematical state transitions, not unrestricted hidden chain-of-thought. The dataset follows the procedural/curriculum philosophy of the DeepMind Mathematics Dataset and uses exact arithmetic plus independent symbolic audit tooling. SymPy documentation recommends targeted transformations over relying on generic `simplify()` when a specific operation is required.

References: https://github.com/google-deepmind/mathematics_dataset ; https://docs.sympy.org/latest/
Seed: 20260922.
