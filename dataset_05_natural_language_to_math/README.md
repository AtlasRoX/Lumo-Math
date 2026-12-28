# Dataset 05 — Natural Language to Mathematics v1.0.0

## Goal
Bridge Dataset 04 (structured mathematical reasoning) and later multi-step reasoning by teaching a model to interpret natural-language mathematical statements, extract quantities/relations, form the correct mathematical structure, and produce an exact answer.

## Size
Total: 1,450,000 examples.

- train: 1,000,000
- validation: 100,000
- test: 100,000
- compositional_test: 75,000
- linguistic_test: 75,000
- adversarial_test: 50,000
- ambiguity_test: 50,000

## Core families
Arithmetic word problems, algebra, percentages, ratios, averages, rates, unit conversion, geometry, probability, combinations, sequences, multi-step problems.

## Reliability / calibration
Examples are procedurally generated. Exact integer/rational arithmetic is used where applicable. Every row contains a semantic representation that can be independently checked. Difficulty is not defined solely by large numbers; it reflects operation count and conceptual structure.

## Bias controls
This is a mathematics dataset, not a demographic dataset. It avoids protected attributes, stereotypes, political/social claims, culturally dependent assumptions, and demographic performance proxies. Names, when used, are neutral placeholders and are not associated with demographic claims.

## Important negative capability
The model must learn that some prompts are not solvable as stated. Dedicated test suites contain:
- insufficient information
- missing units
- missing reference values
- notation ambiguity
- domain restrictions

The correct target is an explicit statement of what is missing or ambiguous, rather than guessing.

## Research basis
The design follows the procedural/curriculum philosophy of the DeepMind Mathematics Dataset, the linguistic diversity and verifier motivation of GSM8K, and exact symbolic checking principles documented by SymPy.

## Intended progression
D1 numerical arithmetic
→ D2 mathematical expressions
→ D3 symbolic algebra
→ D4 structured reasoning
→ D5 natural language → mathematics
→ D6 multi-step mathematical problems

Seed: 20260922
