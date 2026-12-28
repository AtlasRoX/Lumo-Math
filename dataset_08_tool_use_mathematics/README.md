# Dataset 08 — Tool-Use Mathematics v1.0.0

## Goal
Train the model to use computation tools as part of mathematical reasoning rather than trying to do every computation internally.

The model learns:
1. whether a tool is necessary;
2. which tool is appropriate;
3. how to construct the call;
4. how to consume the result;
5. how to verify the result;
6. how to recover from tool failure;
7. how to orchestrate multiple tools;
8. when to abstain instead of making a fabricated calculation.

## Research
Toolformer demonstrated learning when/how to call APIs and incorporate returned results. Program of Thoughts explicitly separates reasoning from computation by delegating execution to an external interpreter. DeepMind's Mathematics Dataset supports procedural generation and curriculum-style evaluation.

## Tool abstraction
The corpus uses provider-neutral tool names:
- calculator
- symbolic
- unit_converter
- python
- verification

Adapt these schemas to the actual tool runtime used during training. Do not treat the abstract tool protocol as a production API.

## Calibration
The dataset deliberately contains both tool-required and tool-unnecessary examples, plus wrong-tool, malformed-call, result-misread, retry, cross-check and abstention cases.

## Bias
No protected attributes, demographic claims, stereotypes, politics or culture-dependent assumptions are needed.

Total: 1,375,000 examples.
Seed: 20260922
