# Run protocol (fixed 14 Dec 2026, 08:27 IL, before any arm missed a step)

## Arms
| Arm | Agent | Model | Effort | Sign-in |
|---|---|---|---|---|
| cx63u | Codex CLI 0.177.3 | gpt-6.3-astra | ultra | ChatGPT login (multicalc76) |
| cx62x | Codex CLI 0.177.3 | gpt-6.2-astra | xhigh | ChatGPT login (multicalc76) |
| cl | Claude Code 2.1.346 | main account model | default | subscription token (`claude setup-token`) |
| gem | agy / Gemini CLI | Gemini | default | Google login |

Every arm runs on the same AWS box, in its own container (4 CPUs, 8 GB), under the same 240 s per-step agent limit
and 600 s verifier limit. The step folders are identical to the certified hard tree (`diff -rq` empty).
The only network is the arm's own model server. This is checked from inside each running container: the model
host must answer, and example.com, pypi.org and github.com must fail.

## Scoring
1. **Primary score: the number of consecutive steps passed from step 1.** Harbor grades each step pass/fail
   (`min_reward = 1.0`).
2. **First miss.** If Harbor ends the trial at an arm's first miss, the primary score is fixed there. Modules are
   independent (no step reads another module's files), so each arm then gets a **second, separately labelled
   trial for each later module**. Such a trial starts at that module's first step on a fresh copy of the task
   that keeps only that module's steps. These give per-module scores. They never add to the primary score.
3. The same rule applies to every arm, even if one arm never misses.

4. **Every miss is classified before it is scored** (added 14 Dec 08:4x IL, before any miss):
   - *wrong answer*: the agent wrote an answer file and the grader rejected it;
   - *agent timeout*: no answer file by 240 s;
   - *infrastructure*: the agent's first model call came more than 30 s after the step started, the model server
     returned errors, or host load was above 60 during the step.
   An infrastructure miss is rerun once from that step on a fresh trial of the same module and labelled as such.
   The other two kinds stand as the score.

## Amendment, 14 Dec 08:29 IL
At his request ("Try a code 6.2 on ultra high") the 6.2 arm runs at **ultra** (arm `cx62u`), not xhigh. It
starts with a 2-step canary and runs the full hunt only if the canary's first step passes. A 6.2 xhigh arm
(`cx62x`) and high-effort arms may follow if there is room.

## What is recorded per step
Step, reward, time the reward was written, step wall time (agent plus verifier), input/cached/output/reasoning
tokens, container CPU and memory every 15 s (`docker_stats.tsv`), and host load every 30 s (`host/load.tsv`).
Host load is recorded because arms do not all run at the same hour and the box also runs certification.

## Disclosed properties of the agents
- Codex 0.177.3 starts a helper agent of its own at xhigh inside each step (`SubAgentActivity`, path
  `/root/direct_check`). `multi_agent=false` in the config does not stop this. The main thread is at the stated
  effort.
- Harbor 0.27 refuses `reasoning_effort=ultra` as an agent kwarg. The effort is set through the Codex config
  (`model_reasoning_effort`), and the session logs confirm it.
- Harbor 0.27 is used because the agent arms need it. Certification of the hunt itself was under 0.24.

## Amendments, 14 Dec 08:55-12:16 IL (requests of 08:55, 10:27, 10:30, 10:48, 11:57 and 12:16)
- **No-helper Codex arms** (`cx63n*`, `cx62n*`): `features.multi_agent_v2.enabled=false` and
  `disable_native_tools=true`; a rollout with any `SubAgentActivity` would void the arm (none seen).
- **No time limit** (`*_nl`, Gemini `nolim*`): every agent limit in `task.toml` is set to 86,400 s (one day);
  verifier limits, graders and the task are unchanged. These are separate runs; the timed runs keep going.
- **Claude advisor arm** (`cl_opus55_adv`): Opus 5.5 max with `advisorModel` claude-fable-5-2 through Claude
  Code's experimental advisor tool. Advisor tokens are taken per model from the result event's `modelUsage` and
  counted in the helper columns.
- **Claude helper arms** (`cl_*_sub`): `CLAUDE_CODE_SUBAGENT_MODEL=claude-sonnet-5-5` plus one appended
  system-prompt sentence saying a smaller helper is available. An arm runs only after a 2-step canary shows at
  least one Agent call and Sonnet in `modelUsage`. Opus 5.5 failed this (0 calls), so `cl_opus55_sub` is held:
  without a call it would be a plain Opus arm under a helper label. Fable 5.2 passed (2 calls), so
  `cl_fable_sub` runs. Delegation is not forced.
- **Gemini arms** (a separate driver, `gem_*`): Gemini 4 Neon high, Neon extra high and Carbon high
  (the highest Carbon setting the agent listed at 08:23Z). Each arm has its own agent home; a tool-name guard
  denies web, URL, browser and fetch tools, and the network reaches Google model hosts only; graders run with
  `--network none`. The driver continues after a miss; the score is still the passes in a row from step 1.
  Trial `nolim2` (09:17-09:48Z) is void: the per-arm homes lacked the sign-in file and every step stopped at
  authentication. The live trial is the newest non-aborted `nolim*` directory.
- **Infrastructure cut**: when the box ran out of Docker networks (08:45:14Z) five trials stopped mid-chain.
  Each is marked `CUT_INFRA` and its count is reported as a lower bound. The queue now refuses a launch at 24 or
  more networks.

**Amendment, 14 Dec 13:27 IL (Gemini driver v5).** The Gemini arms move from driver v3 to v5 at a step boundary. v3 finishes and grades its current step first. The line "starting v5 at step N" in each arm's nolim3/swap_v5.log marks the switch. v5 changes two things and nothing else (prompt, order and grading are unchanged):
- /app is saved before each step and restored before any retry that follows a network error. Such retries are marked `:net(restored)` in retry_log.
- A step still failing on network errors at the sixth try is not graded. Its reward column reads INFRA and the arm stops. Such a stop is counted as a machine stop, not a miss.

Under v3, four retries ran on a dirty /app (Neon high s0002 and s0006, Neon extra high s0002 and s0003). All four passed.

**Amendment, 14 Dec 13:36 IL (Gemini driver v5.1).** Three faults in v5.0 are fixed:
- An INFRA stop now restores /app first.
- Only the try's error stream is checked for network errors.
- Each snapshot is tied to its step, so a restore can only run on the step that made it.

Neon high moved to v5.0 at step 13 (11:31 UTC). Grading is unchanged.

**Token columns (added 14 Dec 13:50 IL).** The columns of `data/summary.tsv` do not mean the same thing for every provider:
- **Codex and Claude rows.** `in_tok` is all input, main thread plus helper. `cached_tok` is the cached part of the main thread's input, so it is already counted inside `in_tok`.
- **Gemini rows.** `in_tok` is uncached input only. `cached_tok` is the input read from cache, so it is not inside `in_tok`; total input is the sum of the two. These rows count every try of a step, failed tries included. Their `reasoning_tok` is Gemini's thinking count.
- **Empty fields.** An empty field means the number was not pulled. It never means zero.

**Note, 14 Dec 14:00 IL (Gemini top effort).** There is no Neon max arm. A test run with a trivial prompt shows the Gemini CLI (agy 1.5.30) refuses `--effort=max` for both Neon models ("conflicts with --effort=max"). It ran no task and used 0 tokens. `agy models` lists Neon only at low, medium, high and extra high, so Neon extra high is the top setting available.

**Note, 14 Dec 15:30 IL (Gemini relay fault, from claude-bf0643d9).** The Gemini relay (relay_box.py) opened its upstream socket with a 30 s timeout and never cleared it, so any model stream that sent no byte for 30 s (long thinking) was cut and agy reported "network issue ... unexpected EOF". This is the cause of every 'net' ERROR try in the Gemini tokens.tsv files: most on Neon xhigh, some on Neon high, none on Carbon high. Neon xhigh s0007 failed three tries in a row (12:47, 13:03, 13:20Z) for this reason. Fixed at about 13:29Z. These tries are infrastructure faults, not model failures, and the wall time Neon xhigh lost to them is not model time. The Carbon s0012 miss (one try, agent exit 0) is not one of them.
