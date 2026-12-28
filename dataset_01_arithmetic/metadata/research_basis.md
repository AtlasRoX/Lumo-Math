# Research basis

Dataset 01 is original synthetic data. No external dataset rows are copied into the CSVs.

- DeepMind Mathematics Dataset: https://github.com/google-deepmind/mathematics_dataset
  Provides a mathematical generator and explicit easy/medium/hard curriculum splits; its arithmetic modules cover pairwise and mixed arithmetic.
- Saxton et al., *Analysing Mathematical Reasoning Abilities of Neural Models*: https://arxiv.org/abs/1904.01557
  Motivates systematic interpolation/extrapolation evaluation for synthetic mathematics.
- McLeish et al., *Transformers Can Do Arithmetic with the Right Embeddings*: https://arxiv.org/abs/2405.17399
  Shows that explicit digit-position information can materially improve arithmetic learning and length extrapolation.
- Sabbaghi et al., *Explicitly Encoding Structural Symmetry is Key to Length Generalization in Arithmetic Tasks*: https://arxiv.org/abs/2406.01895
  Motivates explicit length-generalization tests instead of relying only on IID accuracy.
- Symbolic Arithmetic benchmark/code: https://github.com/chili-lab/Symbolic-Arithmetic
  Motivates controlled digit-length and operation-generalization evaluation.

Design decision: use a moderate, reproducible 700k-row package for the first Colab experiment, with 500k training examples and deliberately separate interpolation and extrapolation evaluation.
