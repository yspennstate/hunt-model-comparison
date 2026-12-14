ls -d ~/m4t/gem_* ~/agyarm 2>/dev/null; ls -lt ~/agyarm 2>/dev/null | head -8
for d in ~/m4t/gem_*; do echo "== $d"; ls -t $d | head -6; for t in $(ls -d $d/*/ 2>/dev/null | head -3); do echo "  $t $(tail -2 $t/steps.tsv 2>/dev/null | tr '\n' '|')"; done; done
pgrep -af 'agy|gemini' | grep -v pgrep | cut -c1-160 | head -8
ls -t ~/agyarm/*canary* ~/agyarm/web* 2>/dev/null | head -5
