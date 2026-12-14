T=~/certq024/work/000_w_00_1_hx_opchain-op126-v2-hard/opchain-op126-v2-hard
S=$T/steps/$(ls $T/steps | sed -n 3p); ls $S/tests; ls $T/tests 2>&1 | head -3
grep -vE "^\s*#|^\s*$" $S/tests/test.sh | grep -vE "answer|expect" | head -20 | cut -c1-180
