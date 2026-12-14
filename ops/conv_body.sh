cat > /tmp/conv.py <<'PY'
import re,os
N=os.path.expanduser("~/certq024/work/000_w_00_1_hx_opchain-op126-v2/opchain-op126-v2/steps")
H=os.path.expanduser("~/zh/op126_tree/steps")
def sents(t): return {re.sub(r"\s+"," ",s).strip() for s in re.split(r"(?<=[.!?])\s+",t) if s.strip()}
mods={}
for i,s in enumerate(sorted(os.listdir(N))):
    m=i//25+1
    a=sents(open(f"{N}/{s}/instruction.md").read()); b=sents(open(f"{H}/{s}/instruction.md").read())
    drop=[x for x in a-b if not re.search(r"[Tt]ime limit",x)]
    mods.setdefault(m,[0,0]); mods[m][0]+=1; mods[m][1]+= bool(drop)
print("module steps steps_dropping_nontime_sentence")
for m,(n,k) in sorted(mods.items()): print(m,n,k)
print("modules with every step dropping one:",sum(1 for n,k in mods.values() if k==n),"of",len(mods))
PY
python3 /tmp/conv.py | tr '\n' ';'
