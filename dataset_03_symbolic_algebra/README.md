# Dataset 03 – Symbolic Algebra & Equation Solving v1.0.0

A procedural symbolic-algebra corpus for the third stage of a progressive mathematics model.

## Size
**1,075,000 rows**: 900,000 core train/validation/test + 100,000 extrapolation + 50,000 structural + 25,000 error/edge.

## Core tasks
- Symbolic simplification: 150k
- Expansion: 100k
- Factoring: 100k
- Linear equations: 200k
- Quadratic equations: 150k
- Systems of equations: 100k
- Inequalities: 75k
- Rational expressions + domain restrictions: 50k
- Polynomial operations: 50k
- Substitution: 25k

## Splits
Train 750k; validation 75k; test 75k; extrapolation_length 50k; extrapolation_depth 50k; structural_test 50k; error_edge_test 25k.

## Design
The corpus uses procedural generation, backward construction from known solutions for equations, exact rational arithmetic, explicit domain constraints, structured solution traces on approximately 20% of positive core examples, and held-out extrapolation/structural tests. This follows the generalization-oriented philosophy of the DeepMind Mathematics Dataset, which uses procedural generation and explicit interpolation/extrapolation tests.

## Verification
The generator uses algebraic identities and exact construction. SymPy is the intended independent checker for canonical equivalence and solving. SymPy documents that generic `simplify()` is heuristic and recommends task-specific operations such as `expand()` and `factor()` when exact form matters.

## Error suite
`error_edge_test` contains deliberately incorrect algebra steps for error detection/correction evaluation. Keep it separate from positive supervised training unless training an error-correction head.

## Format
All data files are UTF-8 compressed JSONL. Each positive example includes `id`, `task`, `problem`, `answer`, `difficulty`, and `variables`; structured examples additionally include `steps`. Rational-expression examples may include `constraints`.
