H=~/certq024/work/000_w_00_1_hx_opchain-op126-v2-hard/opchain-op126-v2-hard/steps
N=~/certq024/work/000_w_00_1_hx_opchain-op126-v2/opchain-op126-v2/steps
ls $N | sed -n 28p; ls $H | sed -n 28p
diff <(tr '\n' ' ' < $N/$(ls $N | sed -n 28p)/instruction.md | sed 's/\. /.\n/g') <(tr '\n' ' ' < $H/$(ls $H | sed -n 28p)/instruction.md | sed 's/\. /.\n/g') | grep -E "^[<>]" | cut -c1-260
