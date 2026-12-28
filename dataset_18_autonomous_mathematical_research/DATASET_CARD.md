# D18 — Autonomous Mathematical Research & Discovery

Version: 1.0.0
Records: 4,350,000

## Purpose
D18 is a research-behavior curriculum: it trains a model to formalize a question, explore examples, generate and mutate conjectures, actively seek counterexamples, discover lemmas, branch between proof and disproof, use computation as evidence, prepare formal specifications, review arguments, reason about provenance/novelty, formulate follow-up problems, calibrate uncertainty, and communicate results in LaTeX.

## What makes it different
Earlier datasets in the progression emphasize solving increasingly difficult problems. D18 changes the learning target from **answer production** to **research-state transitions**. Each record encodes an action plus a verifiable epistemic state.

## Ground-truth policy
Records are synthetic and rule-verified. They are not claimed to be novel mathematics and do not contain copied paper text. `proof`, `counterexample`, `experiment`, `formalization`, and `novelty` are deliberately represented as different evidence classes.

## Limitations
Synthetic trajectories cannot substitute for expert-authored frontier mathematics. Formalization records are specification-ready, not compiler-certified here. The included novelty tasks are synthetic relations, not real prior-art judgments. The starter evaluation pack is not contamination-proof.

## Recommended use
SFT/behavior cloning → verifier/reward model → search-agent training → tool-use RL → expert-reviewed Gold Research Set.
