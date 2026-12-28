# Lumo Math

**31.5 million synthetic math and physics problems in 18 datasets, ordered as a curriculum from basic arithmetic to research-style reasoning.**

![Records](https://img.shields.io/badge/records-31%2C555%2C000-blue) ![Datasets](https://img.shields.io/badge/datasets-18-blue) ![Format](https://img.shields.io/badge/format-JSONL%20(gzip%20%2F%20zstd)-informational) ![Language](https://img.shields.io/badge/language-English%20%2B%20LaTeX-informational)

Lumo Math is built for training and studying small math language models. Each dataset teaches one skill: exact calculation, algebra, reading word problems, finding mistakes, using tools, writing LaTeX, or working with Lean 4 statements. You can train on them in order or use any one on its own.

> **Before you train or evaluate, read [Known issues](#known-issues).** Several test splits share problems with their training split, and one dataset needs a small parsing fix.

**Contents:** [Curriculum](#curriculum) · [Datasets](#datasets) · [Download](#download) · [Load the data](#load-the-data) · [Record examples](#record-examples) · [Splits](#splits) · [Known issues](#known-issues) · [License](#license)

## Curriculum

```mermaid
flowchart LR
    A["Foundations<br/>D01-D03"] --> B["Reasoning<br/>D04-D06"]
    B --> C["Checking and tools<br/>D07-D08"]
    C --> D["Advanced topics<br/>D09-D11"]
    D --> E["Formal math<br/>D12-D13"]
    E --> F["Deep reasoning<br/>D14-D16"]
    F --> G["Research style<br/>D17-D18"]
```

## Datasets

| ID | Dataset | Records | What it teaches |
|---|---|---:|---|
| D01 | [Arithmetic](dataset_01_arithmetic) | 700,000 | Exact results for single operations |
| D02 | [Expressions](dataset_02_expressions) | 1,065,000 | Precedence, nesting and exact fractions |
| D03 | [Symbolic algebra](dataset_03_symbolic_algebra) | 1,075,000 | Simplifying, factoring and solving equations |
| D04 | [Structured reasoning](dataset_04_structured_reasoning) | 1,690,000 | Solutions written as explicit steps |
| D05 | [Natural language to math](dataset_05_natural_language_to_math) | 1,450,000 | Turning word problems into equations |
| D06 | [Multi-step reasoning](dataset_06_multistep_math_reasoning) | 1,500,000 | Longer problems, and saying when data is missing |
| D07 | [Error detection and correction](dataset_07_error_detection_correction) | 1,400,000 | Finding the first wrong step and fixing it |
| D08 | [Tool use](dataset_08_tool_use_mathematics) | 1,375,000 | When to call a tool, which one, and how to recover |
| D09 | [Competition math](dataset_09_competition_mathematics) | 1,500,000 | Contest-style algebra, number theory and counting |
| D10 | [University math](dataset_10_university_mathematics) | 1,500,000 | Calculus, linear algebra, ODEs and more, in LaTeX |
| D11 | [Mathematical physics](dataset_11_mathematical_physics_latex) | 1,500,000 | Physics problems with units and assumptions |
| D12 | [Formal math](dataset_12_formal_mathematics_latex) | 1,500,000 | Linking plain English, LaTeX and Lean 4 |
| D13 | [Proof targets](dataset_13_proof_verified_mathematics_latex) | 1,500,000 | Lean 4 theorem statements and proof repair |
| D14 | [Advanced reasoning](dataset_14_advanced_mathematical_reasoning) | 2,000,000 | Step-by-step work with self-checking |
| D15 | [Search and backtracking](dataset_15_search_verified_mathematical_reasoning) | 2,000,000 | Rejecting a wrong path and repairing it |
| D16 | [Advanced math and physics](dataset_16_advanced_mathematics_physics_reasoning) | 2,000,000 | Choosing principles and tracking assumptions |
| D17 | [Research-style math and physics](dataset_17_advanced_research_math_physics) | 3,450,000 | Derivations, limiting cases and sensitivity |
| D18 | [Research process](dataset_18_autonomous_mathematical_research) | 4,350,000 | Conjectures, counterexamples, lemmas and review |
| | **Total** | **31,555,000** | |

Record counts were checked by counting the lines in every data file.

## Download

**One dataset, as a zip.** All 18 archives are on the [release page](https://github.com/AtlasRoX/Lumo-Math/releases/tag/datasets-v1). With the GitHub CLI:

```bash
gh release download datasets-v1 -R AtlasRoX/Lumo-Math -p "dataset_05*"
```

**One dataset, from git:**

```bash
git clone --filter=blob:none --sparse https://github.com/AtlasRoX/Lumo-Math.git
cd Lumo-Math
git sparse-checkout set dataset_05_natural_language_to_math
```

**Everything:** install [Git LFS](https://git-lfs.com) first, because the D15 and D16 training files use it. The full checkout is about 1.6 GB.

```bash
git lfs install
git clone https://github.com/AtlasRoX/Lumo-Math.git
```

The D01 and D02 zips contain CSV files. The repository has the same splits as JSONL.

## Load the data

Every data file has one JSON record per line. This reader handles both compression types, the D13 parsing problem and the damaged files listed under [Known issues](#known-issues). Files ending in `.zst` need `pip install zstandard`.

```python
import gzip, io, json
from pathlib import Path

SKIP = {
    "dataset_01_arithmetic/data/train.jsonl/train.jsonl",                             # duplicate
    "dataset_14_advanced_mathematical_reasoning/data/train.jsonl.gz",                 # truncated
    "dataset_17_advanced_research_math_physics/data/cross_domain/cross_domain_000.jsonl.gz",  # truncated
}
_decoder = json.JSONDecoder()

def open_text(path):
    if path.suffix == ".zst":
        import zstandard
        raw = zstandard.ZstdDecompressor().stream_reader(open(path, "rb"), closefd=True)
        return io.TextIOWrapper(raw, encoding="utf-8")
    if path.suffix == ".gz":
        return gzip.open(path, "rt", encoding="utf-8")
    return open(path, encoding="utf-8")

def read_records(root, pattern):
    """Yield records from every data file under root that matches pattern."""
    root = Path(root)
    for path in sorted(root.glob(pattern)):
        if path.relative_to(root).as_posix() in SKIP:
            continue
        with open_text(path) as lines:
            for line in lines:
                yield _decoder.raw_decode(line)[0]  # ignores the extra "}" in D13

# Run from the repository root
for record in read_records(".", "dataset_07_*/data/train.jsonl.gz"):
    print(record["problem"], record["error_type"])
    break
```

| Dataset | Training file pattern |
|---|---|
| D01-D13, D15, D16 | `dataset_XX_*/data/train.jsonl.gz` |
| D14 | `dataset_14_*/data/d14_train.jsonl.gz` |
| D17 | `dataset_17_*/data/train/*.jsonl.zst` |
| D18 | `dataset_18_*/data/chunks/train/*.jsonl.zst` |

## Record examples

Field names differ between datasets, so check one record before writing a training pipeline. These are real records, shortened.

**D07, finding a wrong step**

```json
{
  "problem": "Solve 6x - 2 = 22.",
  "steps": ["6x - 2 = 22", "6x = 25", "x = 25/6"],
  "step_labels": ["correct", "incorrect", "incorrect"],
  "correction": "Correct intermediate result is 6x = 24; therefore x = 4.",
  "error_type": "arithmetic"
}
```

**D08, calling a tool**

```json
{
  "problem": "Check the proposed solution x = 7 for 9x + (-8) = 55.",
  "tool_call": {"tool": "verification", "arguments": {"equation": "9x+(-8)=55", "candidate": "x=7"}},
  "tool_result": "valid",
  "final_answer": "The proposed solution is correct."
}
```

**D12, English, LaTeX and Lean 4 together**

```json
{
  "input": {
    "natural_language": "For every integer k, 18 divides 18k.",
    "latex": "\\forall k\\in\\mathbb{Z},\\quad 18\\mid 18k.",
    "lean4_statement": "theorem dvd_mul (k : ℤ) : 18 ∣ 18 * k := by exact dvd_mul_right 18 k"
  }
}
```

<details>
<summary><b>Where to find the problem and answer in each dataset</b></summary>

| Dataset | Problem | Answer |
|---|---|---|
| D01-D06, D09 | `problem` | `answer` |
| D07 | `problem`, `steps` | `step_labels`, `correction` |
| D08 | `problem` | `tool_call`, `final_answer` |
| D10, D11 | `input.natural_language`, `input.latex` | `solution.final_answer` |
| D12 | `input` | `proof_target` |
| D13 | `input` | `solution` |
| D14 | `input` | `reasoning.answer` |
| D15 | `prompt`, `latex_input` | `gold_answer` |
| D16 | `input` | `verification.gold_answer` |
| D17 | `input` | `reasoning.final_answer` |
| D18 | `claim`, `latex` | `answer`, `gt` |

</details>

## Splits

| ID | Train | Validation | Test | Extra evaluation splits |
|---|---:|---:|---:|---|
| D01 | 500,000 | 50,000 | 50,000 | larger numbers, longer numbers |
| D02 | 750,000 | 75,000 | 75,000 | length, depth, 5 diagnostic sets |
| D03 | 750,000 | 75,000 | 75,000 | length, depth, structure, edge cases |
| D04 | 1,200,000 | 120,000 | 120,000 | extrapolation, structure, adversarial, error correction |
| D05 | 1,000,000 | 100,000 | 100,000 | composition, wording, adversarial, ambiguity |
| D06 | 1,000,000 | 100,000 | 100,000 | depth, composition, multiple paths, error correction, missing data |
| D07 | 900,000 | 100,000 | 100,000 | depth, wording, adversarial, first error, abstention |
| D08 | 1,000,000 | 100,000 | 100,000 | depth, tool choice, robustness, abstention, multiple tools, recovery |
| D09 | 1,000,000 | 100,000 | 100,000 | depth, composition, adversarial, alternative solutions, error correction |
| D10 | 1,000,000 | 100,000 | 100,000 | depth, composition, LaTeX stress, adversarial, error correction |
| D11 | 1,000,000 | 100,000 | 100,000 | depth, composition, LaTeX stress, units, error correction |
| D12 | 1,000,000 | 100,000 | 100,000 | depth, composition, LaTeX stress, counterexample, proof repair |
| D13 | 1,000,000 | 100,000 | 100,000 | depth, composition, LaTeX stress, counterexample, proof repair |
| D14 | 1,300,000 | 150,000 | 150,000 | depth, composition, adversarial, error correction, uncertainty |
| D15 | 1,200,000 | 150,000 | 150,000 | structure, adversarial, backtracking, verifier, calibration, composition, repair |
| D16 | 1,200,000 | 150,000 | 150,000 | math depth, physics depth, cross-domain, assumptions, repair, calibration, LaTeX stress |
| D17 | 2,000,000 | 250,000 | 250,000 | math depth, physics depth, research style, cross-domain, adversarial, repair, calibration, LaTeX stress |
| D18 | 1,200,000 | 150,000 | 150,000 | 13 research-skill sets, plus a separate 2,000-record evaluation pack |

## Known issues

### Repeated problems and train/test overlap

The data is generated from templates, so many problems repeat. Deduplicate before training, and **do not report accuracy on a built-in test split without removing problems that also appear in training.**

The table compares the first 120,000 training records (D17: 60,000 from each of two files, D18 likewise) with the first 20,000 test records. Overlap with the full training split will be the same or higher.

| ID | Unique problems in training sample | Test problems also in training sample |
|---|---:|---:|
| D01 | 100% | 0% |
| D02 | 100% | 0% |
| D03 | 27% | 31% |
| D04 | 95% | 5% |
| D05 | 57% | 52% |
| D06 | 34% | 75% |
| D07 | 7% | 99% |
| D08 | 47% | 66% |
| D09 | 43% | 61% |
| D10 | 28% | 77% |
| D11 | 31% | 80% |
| D12 | 0.1% | 100% |
| D13 | 4% | 100% |
| D14 | 6% | 100% |
| D15 | 44% | 62% |
| D16 | 0.4% | 100% |
| D17 | 8% | 100% |
| D18 | 1% | 100% |

Two records count as the same problem when their question text and LaTeX match (plus the Lean statement in D12). In D07 the same problem can appear with different steps to check. In D18 the same claim can appear with different research tasks.

### Problems in specific datasets

| ID | Issue | What to do |
|---|---|---|
| D01 | `data/train.jsonl/train.jsonl` holds the training split a second time | Use `data/train.jsonl.gz` |
| D10 | `solution.latex` was only placeholder text in all 50,000 training records checked | Use `solution.steps` and `solution.final_answer` |
| D13 | Every record checked ends with one extra `}`, so `json.loads` fails | Use the reader above |
| D12, D13 | Lean proofs have **not** been compiled | Check them with Lean 4 before treating them as proofs |
| D14 | `data/train.jsonl.gz` is truncated | Use `data/d14_train.jsonl.gz` |
| D15 | Rebuilt from its specification after the original archive was lost | None needed |
| D17 | `cross_domain_000.jsonl.gz` is truncated | Use `cross_domain_000.jsonl.zst` |
| D17 | Family `M01` (two linear equations) has wrong answers: 5,003 of 5,005 checked were incorrect | Drop records where `family` is `M01` |

### General limits

- All records are synthetic. None were written or fully reviewed by people.
- A `verified` or `pass` label comes from the generator. It is not an independent check. Only D01 (add, subtract, multiply, divide, modulo) and D17 `M01` answers were recalculated for this README. All 135,805 D01 answers checked were correct.
- Most generator scripts in the repository are short specifications, not full code that can rebuild the data.

## License

There is no single license for the whole collection yet. Each dataset's own terms apply:

| Dataset | Terms |
|---|---|
| D01 | Data: CC0 1.0. Code: MIT |
| D02 | See [LICENSE-DATA.txt](dataset_02_expressions/LICENSE-DATA.txt) and [LICENSE-CODE.txt](dataset_02_expressions/LICENSE-CODE.txt) |
| D03 | Data: CC BY 4.0. Code: MIT |
| D04 | No specific license stated |
| D05-D08 | Research and educational use |
| D09-D18 | No license stated |

For uses these terms do not cover, please [open an issue](https://github.com/AtlasRoX/Lumo-Math/issues).

## Citation

```bibtex
@misc{lumomath2026,
  title  = {Lumo Math: A Synthetic Curriculum for Mathematical Reasoning},
  author = {AtlasRoX},
  year   = {2026},
  url    = {https://github.com/AtlasRoX/Lumo-Math}
}
```
