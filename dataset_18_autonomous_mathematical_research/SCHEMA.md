# Record schema

`id`: globally unique deterministic ID
`v`: dataset version
`split`: split name
`type`: research action type
`domain`: compact domain code
`family`: mathematical primitive family
`depth`: target difficulty band
`synthetic`: provenance flag
`claim`: natural-language mathematical statement
`latex`: canonical mathematical representation
`target`: task-specific structured target
`answer`: concise behavioral target (not hidden chain-of-thought)
`gt.truth`: exact rule-ground-truth truth value
`gt.proof`: proof sketch when true
`gt.counterexample`: counterexample when false
`gt.refinement`: repaired/generalized direction
`policy`: epistemic and provenance constraints
