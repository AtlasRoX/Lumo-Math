# Dataset 11 — Mathematical Physics Reasoning + Native LaTeX I/O v1.0.0

Rows: 1,500,000
Seed: 20260922

LaTeX is a first-class input and output representation.

Coverage: mechanics, thermodynamics, electromagnetism, waves/optics, relativity, quantum/modern physics, fluid mechanics, vectors and dimensional mathematical physics.

Every record contains natural-language input, canonical LaTeX input, structured derivation, final answer, LaTeX solution, units, assumptions, verification metadata and neutral-domain metadata.

Splits:
{
  "train": 1000000,
  "validation": 100000,
  "test": 100000,
  "depth_extrapolation": 75000,
  "concept_composition": 75000,
  "latex_stress": 50000,
  "unit_dimension": 50000,
  "error_correction": 50000
}

Special suites: depth_extrapolation, concept_composition, latex_stress, unit_dimension, error_correction.

Scientific limitation: synthetic procedural data provides scale and exact labels but cannot replace independent human-authored physics or machine-checkable evaluation. No dataset can honestly guarantee perfection or zero bias.
