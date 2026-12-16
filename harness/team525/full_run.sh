# FULL 525-step Codex team run (his 10:49 order, "No time limit"; proofswarm per his 17:43 mail): 4 x gpt-6.3-astra,
# no brain, no hooks, network cut. Pilot of 5 steps passed 16 Dec 20:01-20:08Z, reward 1.0, 5/5 full_team.
set -e
cd ~/team525
if [ -f full_codex.pid ] && kill -0 $(cat full_codex.pid) 2>/dev/null; then echo "already running pid $(cat full_codex.pid)"; exit 0; fi
sha256sum kit/team_agent.py | grep -q "^83f70dcf79eb" || { echo "team_agent sha mismatch"; exit 3; }
[ -s /home/hunt/.codex-team525/auth.json ] || { echo "no team525 sign-in"; exit 1; }
C=~/team525/canon; [ -d $C/steps ] || C=$(dirname $(ls -d ~/team525/*/steps ~/team525/*/*/steps 2>/dev/null | grep -v "pilot\|team_codex" | head -1)); echo "canon: $C steps=$(ls $C/steps | wc -l)"
[ -f team_codex/task.toml ] || rm -rf team_codex
[ -d team_codex ] || python3 kit/team_task.py $C team_codex --hosts chatgpt.com,auth.openai.com | tail -1
echo "steps: $(grep -c '^\[\[steps\]\]' team_codex/task.toml)"
python3 ~/.local/share/nonet/nonet_check.py team_codex | tail -1
export PYTHONPATH=~/team525/kit
nohup nice -n 10 harbor run -p ~/team525/team_codex -a team_agent:TeamAgent \
  --ak team=codex --ak n=4 --ak brain=0 --ak max_tries=3 --ak auth_file=/home/hunt/.codex-team525/auth.json \
  > ~/team525/full_codex.log 2>&1 &
echo $! > ~/team525/full_codex.pid; sleep 20
echo "full run pid $(cat ~/team525/full_codex.pid) alive=$(kill -0 $(cat full_codex.pid) 2>/dev/null && echo yes || echo no)"
tail -c 300 ~/team525/full_codex.log | sed 's/[^[:print:]]//g'
echo ENDFR
