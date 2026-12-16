set -e
# REAL 5-step Codex team pilot (his 10:49 order; proofswarm per his 17:43 mail): 4 x gpt-6.3-astra, no brain, no hooks, network cut.
cd ~/team525
sha256sum kit/team_agent.py | grep -q "^83f70dcf79eb" || { echo "team_agent sha mismatch"; exit 3; }
[ -s /home/hunt/.codex-team525/auth.json ] || { echo "no team525 sign-in"; exit 1; }
python3 ~/.local/share/nonet/nonet_check.py pilot_codex | tail -1
export PYTHONPATH=~/team525/kit
nohup nice -n 10 harbor run -p ~/team525/pilot_codex -a team_agent:TeamAgent \
  --ak team=codex --ak n=4 --ak brain=0 --ak max_tries=3 --ak auth_file=/home/hunt/.codex-team525/auth.json \
  > ~/team525/pilot_codex.log 2>&1 &
echo $! > ~/team525/pilot_codex.pid; sleep 15
echo "pilot pid $(cat ~/team525/pilot_codex.pid)"; tail -c 400 ~/team525/pilot_codex.log | sed 's/[^[:print:]]//g'
echo ENDPL
