# Dataset 01 – Numerical Arithmetic v1

A clean, synthetic arithmetic foundation for the planned Math AI curriculum.

## Split sizes
- train.csv: 500,000
- validation.csv: 50,000
- test.csv: 50,000
- extrapolation_range.csv: 50,000
- extrapolation_length.csv: 50,000
- total: 700,000

## Training operation mix
- addition: 120,000
- subtraction: 120,000
- multiplication: 120,000
- division: 80,000
- modulo: 25,000
- power: 15,000
- square root: 10,000
- absolute value: 10,000

Each operation is internally distributed across four difficulty buckets: easy 25%, medium 35%, hard 25%, extreme 15%.

## Model-facing columns
`id,operand_a,operator,operand_b,expression,result`

Dataset 01 contains no natural-language questions, explanations, reasoning traces, or physics. Those appear in later curriculum datasets.

## Numeric semantics
- Addition/subtraction/multiplication use exact Decimal arithmetic and include signed values plus a controlled share of fixed-point decimals in the in-training difficult buckets.
- Division is exact by construction; there are no repeating-decimal targets in this dataset.
- Modulo uses integer operands and a positive divisor.
- Power uses integer base and non-negative integer exponent.
- Square root uses perfect squares only.
- Absolute value includes signed inputs and some fixed-point decimals.

## Evaluation design
`test.csv` is interpolation/IID-style: examples are unseen but live inside the training numerical regime.

`extrapolation_range.csv` increases the numeric magnitude beyond normal training ranges.

`extrapolation_length.csv` increases digit length beyond normal training ranges. Neither extrapolation file is used for training.

## Reproducibility
Seed: `20260922`. `generator.py` reproduces the package from scratch. `audit_dataset.py` independently recomputes every result and checks duplicates across all splits.

## Package
- `data/*.csv` – model-facing data
- `generator.py` – deterministic dataset generator
- `audit_dataset.py` – independent audit
- `metadata/dataset_config.json` – frozen configuration
- `metadata/schema.csv` – schema
- `metadata/operation_map.csv` – operation semantics
- `metadata/research_basis.md` – research references
- `reports/statistics.*` – generated statistics
- `reports/audit_report.json` – audit result
- `reports/manifest.json` – checksums/sizes
- `examples/preview_1000.csv` – annotated inspection sample
- `notebooks/colab_dataset01_inspection.ipynb` – Colab inspection notebook

## Recommended first experiment
Train only on `data/train.csv`. Use `validation.csv` for checkpoint selection. Evaluate on `test.csv`, then separately report extrapolation performance.
