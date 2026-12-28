# Dataset 09 — Competition Mathematics & Olympiad-Style Reasoning v1.0.0

Total: 1,500,000 synthetic records  
Seed: 20260922

## Splits
{
  "train": 1000000,
  "validation": 100000,
  "test": 100000,
  "depth_extrapolation": 75000,
  "concept_composition": 75000,
  "adversarial": 50000,
  "solution_diversity": 50000,
  "error_correction": 50000
}

## Core coverage
Algebra, Vieta/power sums, modular arithmetic, gcd/lcm, combinatorics, permutations, probability, sequences, geometry, pigeonhole/invariant-style reasoning, plus composition and robustness suites.

## Reliability design
- Exact/procedural answer construction.
- Structured solution steps rather than opaque final answers.
- Independent verification claims.
- Difficulty based on mathematical structure, not merely larger numbers.
- Held-out depth and concept-composition splits.
- Adversarial distractors.
- Alternative derivations.
- Localized error correction.
- No copied contest statements.
- No protected attributes, stereotypes, politics, or culture-dependent assumptions.

## Important scientific limitation
“Perfect” cannot be honestly guaranteed. This dataset is engineered to be as clean, calibrated, neutral, reproducible, and verifiable as possible, but synthetic procedural data can still underrepresent genuinely novel contest insight. For a serious model, combine it with human-authored/formal datasets and keep uncontaminated evaluation sets.

## Research basis
MATH, DeepMind Mathematics Dataset, Lean Workbook, and AIME-style exact-answer evaluation informed the design.
