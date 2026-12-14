for g in gem_neonhigh gem_best; do T=$(ls -d ~/m4t/$g/nolim[0-9]* 2>/dev/null | grep -v ABORTED | sort -V | tail -1); echo "T=$T"; ls $T | head; ls $T/* | head -8; done
