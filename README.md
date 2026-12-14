# hunt-model-comparison

Four language-model agents on one 525-step scavenger hunt (op126-v2-small, certified under Harbor 0.24),
with the time, score and machine use of every step.

## The hunt

`hunt/op126-v2-small/` holds the task as a contestant sees it: `task.toml`, the image definition in
`environment/`, and the 525 step texts in `steps/sNNNN/instruction.md`. The reference solutions and the
graders are not in this repository.

## The runs

| run | model | where | harness | state |
|---|---|---|---|---|
| `runs/gemini-neon-xhigh-mac2` | Gemini 4 Neon, xhigh | Mac mini 2 (macOS, 12 cores, 16 GB) | `harness/run_arm.sh` (host run, sandboxed) | running |
| `runs/codex-6.3-ultra` | gpt-6.3-astra, ultra | AWS, Harbor 0.24 | Harbor codex agent | started |
| `runs/codex-6.2-ultra` | gpt-6.2-astra, ultra | AWS, Harbor 0.24 | Harbor codex agent | started |
| `runs/claude` | Claude | AWS, Harbor 0.24 | Harbor claude-code agent | waiting for a sign-in token |

Every run stops at the first step whose grader does not award 1.0, as Harbor does.

### Gemini run: how it is isolated

- No internet: the agent runs under `sandbox-exec` with `harness/nonet.sb`, which allows network traffic only to
  localhost. Its one way out is `harness/relay.py`, a CONNECT relay that admits only Google's model and sign-in hosts
  and logs every request (`data/relay.log`). Before the run, a canary asked the agent to fetch a random number from
  random.org. It answered "NO WEB", and the relay logged the request as denied (`harness/canary.sh`).
- No graders: the sandbox denies reads of the whole harness folder except the answer folder `app/`, so the agent cannot
  open the graders, later steps' texts, logs or rewards (`data/ISOLATION_NOTES.txt`).
- A fresh agent home with no earlier conversations.
- Each step is graded after the agent finishes, outside the sandbox, by the hunt's own `test.sh`.
- Differences from Harbor: macOS host rather than Linux; Python 3.9 with numpy 2.0.2 rather than Python 3.12 with
  numpy 2.1.3; the step text tells the agent that `/app` is the local answer folder.

### Columns of `steps.tsv`

`step`, `start_utc`, `end_utc`, `wall_s` (agent time, model-quota waits excluded), `agent_rc`, `reward`,
`quota_waits`, `cpu_pct_avg` and `cpu_pct_max` (the agent's own process tree, sampled every 15 s), `agy_rss_mb_max`,
`load1_max` (the whole machine). `samples/sNNNN.tsv` holds the raw 15-second samples.
