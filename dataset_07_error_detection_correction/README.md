# Dataset 07 — Mathematical Error Detection & Correction v1.0.0

## Purpose
Dataset 07 teaches the verifier behavior needed by a reliable mathematical reasoning system:
- classify each step as correct/incorrect
- identify the first invalid step
- explain the failure
- produce the corrected state
- distinguish valid solutions from plausible-looking invalid ones
- abstain when the problem is underdetermined

## Research basis
PRM800K contains step-level correctness labels for model-generated MATH solutions and established process supervision as a useful signal for mathematical reasoning. OpenAI reports process supervision outperforming outcome-only supervision in its MATH experiments. Math-Shepherd explored automatically constructed process-wise supervision and showed use for verification and reinforcement learning. GSM8K also used verifiers to select among candidate solutions.

## Critical design
This dataset is not a generic "wrong answer" corpus. Errors are attached to a specific reasoning state, with an explicit error type and correction. This prevents the model from learning only outcome classification.

## Calibration
The corpus contains both correct and incorrect trajectories, hard negatives, underdetermined problems, semantic paraphrases, and longer held-out traces. The intended behavior is calibrated correctness, not forced agreement.

## Bias
No protected attributes, stereotypes, demographic claims, politics, or culture-dependent assumptions are needed for any mathematical decision. Names and social narratives are not used as predictive features.

## Size
1,400,000 examples.

Seed: 20260922
