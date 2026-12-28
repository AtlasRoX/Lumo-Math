# Dataset 10 — University Mathematics with Native LaTeX I/O v1.0.0

**Rows:** 1,500,000  
**Seed:** 20260922

## Purpose
This dataset moves the model from competition mathematics into undergraduate/university mathematics while making **LaTeX a first-class interface**.

Every ordinary record contains:
- natural-language mathematical input
- LaTeX mathematical input
- structured derivation steps
- final answer
- LaTeX solution field
- verification metadata

## Coverage
linear algebra, calculus diff, calculus integral, calculus limit, ode linear, ode forced, probability, statistics mean, complex num, sequence, combinatorics, abstract group, real analysis, topology, numerical, optimization, vector calc, induction, logic

## Splits
{
  "train": 1000000,
  "validation": 100000,
  "test": 100000,
  "depth_extrapolation": 75000,
  "concept_composition": 75000,
  "latex_stress": 50000,
  "adversarial": 50000,
  "error_correction": 50000
}

## Special suites
- `depth_extrapolation`: more complex reasoning chains
- `concept_composition`: multiple university concepts
- `latex_stress`: dense LaTeX expressions and formatting
- `adversarial`: irrelevant information
- `error_correction`: intentionally corrupted derivations with correction targets

## Scientific caution
This is a high-quality synthetic training corpus, not a claim of mathematical perfection. Procedural data can be structurally biased toward its generators and cannot fully replace human-authored advanced mathematics or machine-checked proof corpora. The package therefore explicitly separates training/generalization suites and recommends later integration with formal proof data.

## Recommended model target
Input:
`natural language | LaTeX | mixed`

Output:
`structured reasoning -> verified result -> polished LaTeX`
