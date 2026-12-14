for a in cx62nh cl_fableh cx63h; do J=$(ls -d ~/m4t/$a/out/*/task__* | tail -1); python3 -c "
import json,sys
r=json.load(open(sys.argv[1]))
print(sys.argv[2], r.get(\"finished_at\"), len(r.get(\"step_results\") or []))
for i,s in enumerate(r.get(\"step_results\") or []):
  e=s.get(\"exception_info\")
  if e: print(\"  step\",i+1,e.get(\"exception_type\"),(e.get(\"exception_message\") or \"\")[-220:].replace(chr(10),\" \"))
" $J/result.json $a; cat ~/m4t/$a/DONE 2>/dev/null; done
