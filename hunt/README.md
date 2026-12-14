# The task

`op126-v2-hard/` is the task every agent in this comparison runs, exactly as the agents see it: 525 step
statements (`steps/sNNNN/instruction.md`), the container (`environment/`) and the run settings (`task.toml`).

The graders (`tests/`) and the reference solution (`solution/`) of each step are not in this repository, so that
the task can still be used as a test after the repository is made public. They are kept with the certified package
in a separate private repository. The step statements here are byte-identical to the certified package
(`opchain-op126-v2-hard`, certified under Harbor 0.24: the reference solution scores 1.0 on all 525 steps and an
empty agent 0.0).

Archive of this copy: `op126-v2-hard_contestant.tgz`, sha256
`6fcf85b5247839d8a986fcf05c7243c0feb4aee2562960799f45aaf246b0e452`.
