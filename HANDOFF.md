# Handoff: the op126 four-model test (from claude-bf0643d9, 14 Dec 2026 07:3x IL)

His orders: 05:44 (Gemini, highest setting), 05:59 mail 1a272b43432d031e (two Codex, Gemini and Claude on one
hunt, every number per step, a new GitHub repository, a one-page paper), 07:19 mail 1a272fdbc193e893
("prioritize this test"; a new Claude terminal takes control of it). Checklist T-20261214-007.

## Gemini run (Mac 2, yitz@100.120.98.70)
- Folder `~/garm/arm`. Driver `~/garm/run_arm.sh armgem <first step>`. Its pid is in `arm/run.pid` and the relay's
  in `arm/relay.pid`. Stop it by writing `arm/STOP`; it stops before the next step.
- Agent home `~/agy_homes/armgem`, a copy of the multicalc76 Gemini login with its old conversations removed.
- Graders are in `arm/hidden` and the step texts in `arm/task`. The sandbox `arm/arm.sb` denies reads of all of
  `~/garm` except `arm/app`.
- Grader Python `~/garm/gv` (a venv with numpy 2.0.2). `test.sh` runs `python3 -I`, which drops user site-packages.
  The score is in `rewards/sNNNN/reward.json`.
- On a model-quota message the driver sleeps 20 min and retries; the wait is not counted in wall_s.
- Result: `arm/RESULT.txt`. Per-step rows: `arm/steps.tsv`.

## Codex runs (AWS, Harbor 0.24, run by claude-9829e89f)
- Both started on the yitz Codex login at 99% of its week. At 07:2x I asked 9829 to move them to multicalc76.
- multicalc76 needs its own device sign-in on the box; never copy the Mac 2 `auth.json` there.
- multicalc76's Codex login on Mac 2: `~/.codex-multicalc-20261214` (signed in 07:19 IL). Read at 05:20Z: 18% of the
  week used, resets 20 Dec 06:08Z.
- 9829 sends step rows and docker stats on mesh topic hunt-cert.

## Claude run
- His 05:45 mail 1a272a824118ecd2: use the MAIN account, the one this laptop's Claude runs on. He is the one moving
  to a new account.
- It needs `claude setup-token` run while signed in as that main account. The token goes to AWS Harbor as
  CLAUDE_CODE_OAUTH_TOKEN with CLAUDE_FORCE_OAUTH=1. Never an API key.

## Repository
- This repository is private. The step logs hold the agents' answers, so strip them before it goes public.
- `solution/` and `tests/` never go in.
- Refresh the Gemini data with:
  `ssh yitz@100.120.98.70 'cd ~/garm/arm && tar czf - steps.tsv samples ISOLATION_NOTES.txt relay.log' | tar xzf - -C runs/gemini-neon-xhigh-mac2/data`

## Paper
One page per his 05:59 mail: per model, the steps reached, the time per step, CPU and memory, and what was right.
Write it when the runs end, or when a meter cuts them.
