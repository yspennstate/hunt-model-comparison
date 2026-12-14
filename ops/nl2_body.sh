for a in cl_opus55m_nl cl_fable_nl cx63nu_nl cx62nu_nl; do pgrep -f "harbor(.real)? run -p $HOME/m4t/$a/task" >/dev/null && echo "RUNNING $a"; [ -f ~/m4t/$a/STARTED ] && echo "STARTED $a"; done
fix() { awk '/^\[/{sec=$0} /^timeout_sec = / && (sec=="[agent]" || sec=="[steps.agent]"){print "timeout_sec = 86400.0"; next} {print}' $1 > $1.new && mv $1.new $1; }
for T in ~/m4t/cl_nolimit_task ~/m4t/cx63u_nolimit_task ~/m4t/cl_opus55m_nl/task ~/m4t/cl_fable_nl/task ~/m4t/cx63nu_nl/task ~/m4t/cx62nu_nl/task; do
  [ -f ~/m4t/$(basename $(dirname $T))/STARTED ] && { echo "skip started $T"; continue; }
  fix $T/task.toml; echo "$T agent86400=$(grep -c '^timeout_sec = 86400.0$' $T/task.toml) other=$(grep '^timeout_sec' $T/task.toml | grep -v '86400.0\|= 120.0\|= 600.0\|= 3600.0' | wc -l) verifier120=$(grep -c '^timeout_sec = 120.0$' $T/task.toml)"; done
S=~/m4t/cx63u/task/task.toml; T=~/m4t/cx63nu_nl/task/task.toml; diff <(grep -v '^timeout_sec' $S) <(grep -v '^timeout_sec' $T) >/dev/null && echo "non-timeout lines identical"
python3 ~/.local/share/nonet/nonet_check.py ~/m4t/cx63nu_nl/task | tail -1; python3 ~/.local/share/nonet/nonet_check.py ~/m4t/cl_opus55m_nl/task | tail -1
