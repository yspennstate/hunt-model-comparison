Q=~/m4t/queue
for src in cl cx63u; do S=~/m4t/$src/task; T=~/m4t/${src}_nolimit_task; rm -rf $T; cp -rL $S $T
  before=$(grep -c '^timeout_sec = 240.0$' $T/task.toml); sed -i 's/^timeout_sec = 240.0$/timeout_sec = 86400.0/' $T/task.toml
  echo "$src: agent limits changed $before -> $(grep -c '^timeout_sec = 86400.0$' $T/task.toml); left at 240: $(grep -c '^timeout_sec = 240.0$' $T/task.toml); verifier 120: $(grep -c '^timeout_sec = 120.0$' $T/task.toml); steps=$(ls $T/steps | wc -l)"
  diff <(grep -v '^timeout_sec' $S/task.toml) <(grep -v '^timeout_sec' $T/task.toml) >/dev/null && echo "  only timeout lines differ"; diff -rq $S/steps $T/steps >/dev/null && echo "  steps identical"; diff -rq $S/environment $T/environment >/dev/null && echo "  environment identical"
  python3 ~/.local/share/nonet/nonet_check.py $T | tail -1; done
mk() { a=$1; src=$2; m=$3; mkdir -p ~/m4t/$a; [ -d ~/m4t/$a/task ] || cp -rL ~/m4t/${src}_nolimit_task ~/m4t/$a/task; echo $m > ~/m4t/$a/MODEL; echo "$a $(grep -m1 allowed_hosts ~/m4t/$a/task/task.toml | cut -c17-) agent_limit=$(grep -m1 '^timeout_sec' ~/m4t/$a/task/task.toml)"; }
mk cl_opus55m_nl cl claude-opus-5-5; mk cl_fable_nl cl claude-fable-5-2; mk cx63nu_nl cx63u gpt-6.3-astra; mk cx62nu_nl cx63u gpt-6.2-astra
grep -q '^cl_opus55m_nl ' $Q/QUEUE || printf '%s\n' "cl_opus55m_nl claude claude-opus-5-5 max - -" "cl_fable_nl claude claude-fable-5-2 max - -" "cx63nu_nl codex gpt-6.3-astra ultra nohelp -" "cx62nu_nl codex gpt-6.2-astra ultra nohelp -" >> $Q/QUEUE
tail -6 $Q/QUEUE; echo "nets=$(docker network ls -q | wc -l)"
