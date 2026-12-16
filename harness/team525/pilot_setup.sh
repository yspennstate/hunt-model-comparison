# pilot setup on the box: team copy of the canonical 525 (Codex hosts), trimmed to s0001-s0005, plus a job config
# for a dry run with a SYNTHETIC non-secret credential (plumbing only: no model can answer, every try fails).
set -e
cd ~/team525
C=~/team525/hmc/hunt/op126-v2-hard
[ -f $C/task.toml ] || { echo "no canonical copy"; exit 1; }
rm -rf pilot_codex
python3 kit/team_task.py $C pilot_codex --hosts chatgpt.com,auth.openai.com
python3 kit/trim5.py pilot_codex 5
echo "synthetic-not-a-credential" > ~/team525/fake_cred.txt
cat > ~/team525/job_dry.yaml <<EOF
jobs_dir: /home/hunt/team525/jobs
n_attempts: 1
orchestrator:
  n_concurrent_trials: 1
agents:
  - import_path: team_agent:TeamAgent
    kwargs: {team: codex, n: 1, brain: 0, max_tries: 1, auth_file: /home/hunt/team525/fake_cred.txt}
tasks:
  - path: /home/hunt/team525/pilot_codex
EOF
echo "pilot ready: $(grep -c '^\[\[steps\]\]' pilot_codex/task.toml) steps"
echo ENDPS
