cd ~/m4t; for a in cl_adv_canary cl_canary cl_opus55m_nl; do python3 rows.py ~/m4t/$a >/dev/null 2>&1; echo "== $a"; cut -f1,2,6- ~/m4t/$a/steps.tsv | head -4; done
