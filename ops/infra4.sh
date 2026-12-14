Q=~/m4t/queue
sed -n 1,40p $Q/run_queue.sh | cut -c1-200
grep -E '^cx' $Q/QUEUE
docker network ls --format '{{.Name}}' > /tmp/nets_c833.txt
echo "nets=$(wc -l < /tmp/nets_c833.txt) verifier=$(grep -c __verifier__ /tmp/nets_c833.txt) builtin=$(grep -cxE 'bridge|host|none' /tmp/nets_c833.txt)"
grep -v __verifier__ /tmp/nets_c833.txt | grep -vxE 'bridge|host|none' | sed -E 's/__[A-Za-z0-9]+_default$//; s/_default$//' | cut -c1-40 | sort | uniq -c | sort -rn | head -20
for a in cx63u cx63h cx63nu cx62nu cx62nx cx62nh cl_fableh cl_fable_nl cl_opus55_adv cx63nu_nl cx62nu_nl gem_neonhigh; do echo "$a running=$(pgrep -f "harbor.real run -p /home/hunt/m4t/$a/" | wc -l) $(tail -1 ~/m4t/$a/steps.tsv 2>/dev/null | cut -f1-2)"; done
