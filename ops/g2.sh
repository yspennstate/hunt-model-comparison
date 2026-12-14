for g in gem_neonhigh gem_neonxh gem_best; do echo "== $g"; head -1 ~/m4t/$g/nolim1/steps.tsv; tail -2 ~/m4t/$g/nolim1/steps.tsv; cat ~/m4t/$g/nolim1/RESULT.txt 2>/dev/null | head -5; done
