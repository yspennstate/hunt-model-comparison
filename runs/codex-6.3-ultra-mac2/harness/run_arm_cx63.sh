#!/bin/bash
# Gemini cold arm on op126-v2-small (his 05:44 / 05:59 orders). No internet: sandbox-exec (deny all outbound but localhost)
# plus relay.py (CONNECT to Google model/sign-in hosts only). Graders sit in a folder the sandbox cannot read.
# swarm-conn-checked: a cold test arm: no brain read or write by design (brain vs no-brain is not this test).
# Codex gpt-6.3-astra variant. usage: run_arm_cx63.sh <arm dir name> [first step]
# Same sandbox, relay and graders as the Gemini run; one login home ~/.codex-multicalc-20261214 (never copied off this Mac).
G=$HOME/garm; A=$G/$1; W=$A/app; FIRST=${2:-1}; T=$G/arm; CX=$HOME/cx177/vendor/bin/codex; CH=$HOME/.codex-multicalc-20261214
unset OPENAI_API_KEY
mkdir -p $W $A/logs $A/rewards $A/samples
unset GEMINI_API_KEY GOOGLE_API_KEY GOOGLE_GENAI_USE_VERTEXAI GOOGLE_CLOUD_PROJECT GOOGLE_APPLICATION_CREDENTIALS
echo $$ > $A/run.pid
# sandbox profile for this arm: the nonet profile plus no reads of the graders
cat $G/nonet.sb > $A/arm.sb; printf "(deny file-read* (subpath \"%s\"))\n(allow file-read* (subpath \"%s\"))\n" "$G" "$W" >> $A/arm.sb
pgrep -f "garm/relay_cx.py 18444" >/dev/null || { nohup python3 $G/relay_cx.py 18444 $A/relay.log > /dev/null 2>&1 & echo $! > $A/relay.pid; sleep 2; }
[ -f $A/steps.tsv ] || printf "step\tstart_utc\tend_utc\twall_s\tagent_rc\treward\tquota_waits\tcpu_pct_avg\tcpu_pct_max\tagent_rss_mb_max\tload1_max\n" > $A/steps.tsv
for i in $(seq $FIRST 525); do
  s=$(printf "s%04d" $i); [ -f $A/STOP ] && break
  ans=$(grep -o 'CX_ANSWER_DIR:-[^}]*' $T/hidden/$s/tests/test.sh | sed "s#CX_ANSWER_DIR:-/app#$W#"); mkdir -p $ans
  P="You are working on step $s of a multi-step task, inside a Linux-like shell on macOS. The task text says /app; on this machine /app is $W (so /app/op126-m1 is $W/op126-m1). Write every answer file the task asks for under $W. Python 3 with numpy is available as python3. You have no internet. Earlier steps' files are already in $W. The task:

$(cat $T/task/$s/instruction.md)"
  nr=0; qw=0; t0=$(date -u +%s); st=$(date -u +%FT%TZ)
  while :; do
    ( cd $W && CODEX_HOME=$CH HTTPS_PROXY=http://127.0.0.1:18444 HTTP_PROXY=http://127.0.0.1:18444 https_proxy=http://127.0.0.1:18444 ALL_PROXY=http://127.0.0.1:18444 NO_PROXY= \
      timeout 1800 sandbox-exec -f $A/arm.sb $CX exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -m gpt-6.3-astra -c service_tier="default" -c model_reasoning_effort="ultra" -c tools.web_search=false "$P" ) > $A/logs/$s.log 2>&1 &
    AP=$!; : > $A/samples/$s.tsv
    while kill -0 $AP 2>/dev/null; do
      kids=$AP; frontier=$AP; while [ -n "$frontier" ]; do nx=$(for q in $frontier; do pgrep -P $q; done | tr '\n' ' '); kids="$kids $nx"; frontier=$nx; done
      c=$(ps -o %cpu=,rss= -p $(echo $kids | tr ' ' ',') 2>/dev/null | awk '{c+=$1; r+=$2} END {printf "%.1f\t%.0f", c, r/1024}')
      l=$(sysctl -n vm.loadavg | awk '{print $2}'); echo "$(date -u +%s)	$c	$l" >> $A/samples/$s.tsv; sleep 15
    done
    wait $AP; rc=$?
    if [ $rc -ne 0 ] && grep -qE "network issue|retryable\":true|stream disconnected|error sending request|Reconnecting" $A/logs/$s.log && [ ${nr:-0} -lt 4 ]; then nr=$((${nr:-0}+1)); cp $A/logs/$s.log $A/logs/$s.neterr$nr.log; echo "$s neterr $nr $(date -u +%FT%TZ)" >> $A/infra_retries.log; sleep 60; continue; fi
    if grep -qE "hit your usage limit|rate limit reached" $A/logs/$s.log; then qw=$((qw+1)); cp $A/logs/$s.log $A/logs/$s.quota$qw.log; sleep 1200; t0=$(( t0 + 1200 )); continue; fi
    break
  done
  t1=$(date -u +%s)
  rm -rf $A/rewards/$s; mkdir -p $A/rewards/$s
  PATH=$G/gv/bin:$PATH CX_ANSWER_DIR=$ans CX_REWARD_DIR=$A/rewards/$s timeout 600 bash $T/hidden/$s/tests/test.sh > $A/logs/$s.verify.log 2>&1
  r=$(sed -n "s/.*\"reward\":\([0-9.]*\).*/\1/p" $A/rewards/$s/reward.json 2>/dev/null); r=${r:-NA}
  agg=$(awk -F'\t' '{n++; s+=$2; if($2>m)m=$2; if($3>rr)rr=$3; if($4>ll)ll=$4} END {printf "%.1f\t%.1f\t%.0f\t%.2f", (n?s/n:0), m, rr, ll}' $A/samples/$s.tsv)
  printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n" $s $st $(date -u +%FT%TZ) $((t1-t0)) $rc $r $qw "$agg" >> $A/steps.tsv
  case "$r" in 1|1.0) ;; *) echo "STOPPED at $s reward=$r" > $A/RESULT.txt; break;; esac
done
[ -f $A/RESULT.txt ] || echo "FINISHED through $(tail -1 $A/steps.tsv | cut -f1)" > $A/RESULT.txt
