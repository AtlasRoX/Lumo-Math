# Research basis

Dataset 02 is a focused compositional-arithmetic curriculum stage. It follows several established observations from arithmetic-learning research:

1. **Procedural generation and curriculum matter.** DeepMind's Mathematics Dataset is procedurally generated and its original release used 2 million question-answer pairs per module with train-easy/train-medium/train-hard splits, including arithmetic mixed expressions. The generator is published so the data can be reproduced and extended.
   - https://github.com/google-deepmind/mathematics_dataset
   - https://arxiv.org/abs/1904.01557

2. **Length extrapolation is a separate capability.** ICLR 2025 work on arithmetic Transformers reports that operand length and operand count generalization are difficult and studies explicit training/test length differences. Earlier work likewise shows that models can fail when arithmetic sequences become longer than the training regime.
   - https://arxiv.org/abs/2410.15787
   - https://arxiv.org/abs/2306.15400

3. **Representation and structural bias matter.** Position Coupling work shows that arithmetic sequence structure can be important for length generalization; this motivates keeping expression structure, operand length, AST depth, and operator count as explicit audit dimensions.
   - https://arxiv.org/abs/2405.20671

4. **Operator precedence deserves targeted evaluation.** Controlled arithmetic-expression studies vary operator order and parentheses because a model may appear competent on arithmetic while still failing the structural interpretation of expressions.
   - https://arxiv.org/abs/2510.13908

5. **Diagnostic datasets should isolate specific algebraic behaviors.** Recent symbolic-arithmetic benchmarks and diagnostics use controlled test families instead of one random holdout; this package therefore includes precedence pairs, equivalence pairs, unary edge cases, magnitude extrapolation, and structural-composition diagnostics.
   - https://github.com/chili-lab/Symbolic-Arithmetic

## Design consequence

The package deliberately separates the 1,000,000-row main corpus from 65,000 diagnostic rows. Diagnostics should normally remain evaluation-only so that the model's performance on them measures generalization rather than memorization.
