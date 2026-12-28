# Dataset 06 — Multi-Step Mathematical Problem Solving v1.0.0

Total: 1,500,000 examples.

## Why this dataset exists
D1–D5 establish arithmetic, expression manipulation, symbolic algebra, structured reasoning, and natural-language interpretation. D6 combines them into complete multi-step problem solving.

## Critical design choices
1. **Step-level state transitions:** each solution records explicit mathematical states rather than a vague final rationale.
2. **Verification:** dedicated error-correction examples teach checking intermediate results.
3. **Abstention:** dedicated underdetermined problems teach the model not to fabricate missing values.
4. **Generalization:** depth, concept composition, and path-diversity splits are isolated.
5. **Exact arithmetic:** integer/rational operations are generated exactly.
6. **Neutrality:** no protected attributes, demographic claims, stereotypes, politics, or culturally necessary assumptions.

## Research basis
The structure is informed by DeepMind's procedural Mathematics Dataset, GSM8K's multi-step word problems and verifier framing, MATH's step-by-step solutions, and process supervision research showing the value of supervising intermediate reasoning steps.

Seed: 20260922
