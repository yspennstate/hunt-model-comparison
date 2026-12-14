# Before this repository goes public

Checked 14 Dec 12:3x: `hunt/` holds contestant copies only (1,050 `instruction.md`, two `task.toml`,
Dockerfiles and `p0000`): no `solution/`, `tests/` or answer files. Keep it that way.

## Remove or rewrite
- `NEXT.md`, `HANDOFF.md`, `AUDIT.md`: working notes with agent ids, mail ids and box paths. Delete them.
- `PROTOCOL.md`: keep the rules. Replace agent ids and "his mails" with dated plain statements.
- `ops/`: keep `pull.sh`, `pull.py`, `rows.py`, `report.py`, `launch.sh`, `build_ship.py` and the plotting script.
  Delete `ship_*.sh` (they carry base64 bodies), `*.out`, `note_*.html`, `reply_*.html`, `report_*.html`,
  `g*.sh`, `infra*.sh`, `requeue.sh`, `rq_body.sh`, `nl*_body.sh`, `patch_*.py`, `splice_tc.py`, `tc_new.py`,
  `orc.sh`, `qual.py`, `mu.sh`, `hto.sh`, and the laptop route path in `pull.py`.
- `runs/`: read every file; keep only what states a run's settings.
- `data/`: keep `steps.tsv`, `docker_stats.tsv`, `host/load.tsv`, `summary.tsv`, `RESULT.txt`. Drop `wait.log` and any
  file that holds a step's answer value.

## Scans before the switch
1. `scan_secrets.py` over the whole tree, not only the last range.
2. `grep -rE "claude-[0-9a-f]{8}|tadpole|gmail|/home/hunt|C:/Users"`. Every hit is removed or rewritten.
3. Transcripts and trial directories never go into this repo. They contain the step answers and stay in a private
   release.
4. The paper (branch `paper-draft`) links only public things: no private repo, no agent name, no machine name.

The switch to public is his decision. He has said the repo "will eventually go public".

## Git history
Deleting files from HEAD leaves them in every earlier commit. Publish as a fresh repository (or an orphan branch squashed to one commit) holding only the cleaned tree. Never flip this repository's visibility.
