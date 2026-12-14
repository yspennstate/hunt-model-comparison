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
