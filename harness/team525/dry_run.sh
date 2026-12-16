# dry run of the team runner (synthetic credential, n=1, max_tries=1, 5 steps): plumbing only, no model can answer.
# The no-internet shim takes a real agent only as -a/-p on a checked tree, so no jobs config here.
set -e
cd ~/team525
[ -d pilot_codex ] || { bash kit/pilot_setup.sh > pilot_setup.log 2>&1 || { tail -5 pilot_setup.log; exit 1; }; }
python3 ~/.local/share/nonet/nonet_check.py pilot_codex | tail -1
echo "synthetic-not-a-credential" > ~/team525/fake_cred.txt; chmod 600 ~/team525/fake_cred.txt
export PYTHONPATH=~/team525/kit
nohup nice -n 10 harbor run -p ~/team525/pilot_codex -a team_agent:TeamAgent \
  --ak team=codex --ak n=4 --ak brain=0 --ak max_tries=1 --ak auth_file=/home/hunt/team525/fake_cred.txt \
  > ~/team525/dry_run.log 2>&1 &
echo $! > ~/team525/dry_run.pid; sleep 20
echo "dry run pid $(cat ~/team525/dry_run.pid)"; head -c 600 ~/team525/dry_run.log | sed 's/[^[:print:]]//g' | cut -c1-200
echo ENDDR
