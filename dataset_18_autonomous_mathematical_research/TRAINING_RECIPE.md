# Recommended training recipe

## Stage A — behavior SFT
Train on `train` while masking or weighting `answer`, `target`, and evidence labels. Preserve LaTeX exactly.

## Stage B — research preference / reward
Construct preferences favoring: counterexample-first behavior for risky universal claims; explicit assumptions; proof/evidence separation; useful lemmas; correct backtracking; provenance discipline; calibrated uncertainty.

## Stage C — tool-agent training
Map `computational_experiment` records to executable tool traces. Successful finite tests receive evidence credit only; proof credit requires a verifier.

## Stage D — formal bridge
Route `formalization` records through Lean 4/other ITP verification in your training environment. Treat compiler success as a hard signal.

## Stage E — research loop
At inference, cycle: formulate → explore → conjecture → falsify → refine → prove/disprove → verify → review → write → propose next question.

Never train the model to expose private chain-of-thought. Use concise, auditable research states, proof sketches, tool results, verifier outcomes, and structured decisions instead.
