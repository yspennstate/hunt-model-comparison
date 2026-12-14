"""A separate check from raw rewards, the event archive and the machine-readable paper tables."""
from pathlib import Path
import json,csv,zipfile,io,hashlib,datetime as dt,collections,statistics,math,sys

def rows(f):
    return list(csv.DictReader(io.StringIO(f.decode("utf-8-sig")),delimiter='\t'))
def verify(p,hexdigest):
    data=Path(p).read_bytes()
    if hashlib.sha256(data).hexdigest()!=hexdigest:raise RuntimeError("unrecognized archive "+p)
    return zipfile.ZipFile(io.BytesIO(data))
def stamp(s):
    if s.endswith("Z"):s=s[:-1]+"+00:00"
    return dt.datetime.fromisoformat(s).timestamp()

def examine():
    start=1797284021896326830 / 1e9
    obs=verify("observations.zip","f2953fe7daa8fb1d325376bbada084a7628f1416f7e945453ec85a93b9d2d10e")
    independent=verify("supplement.zip","a30ab957dcaa9c3e8bd5f962af68bd9eb7ee6a99098697c677ebd6701dd97c5f")
    clients=verify("attempts.zip","9124f7e66138ee80b46d2e63286def2e646393e37b07f8e8042dd669f4370dd9")
    published=rows(Path('result/summary.tsv').read_bytes())
    cut=rows(Path('result/interruptions.tsv').read_bytes())
    graded=collections.defaultdict(dict); usage=collections.defaultdict(list); ctr=collections.Counter()
    billed=collections.defaultdict(list)
    for x in rows(independent.read('grade_check.tsv')):
        if not x['grade']:continue
        if stamp(x['utc'])>=start:continue
        key=int(x['step'][1:])
        assert key not in graded[x['arm']]
        graded[x['arm']][key]=int(float(x['grade']))
    for n in clients.namelist():
        if not n.startswith('gem_'):continue
        a=n.split('/')[0]
        if n.endswith('grades.tsv'):
            for row in rows(clients.read(n)):
                if stamp(row['wrote_utc'])<start:
                    graded[a][int(row['step'][1:])]=int(float(row['reward']))
        if n.endswith('tokens.tsv'):
            for r in rows(clients.read(n)):
                if not r['input']:continue
                s=int(r['step'][1:])
                assert int(r['thinking'])<=int(r['output'])
                assert int(r['total'])==int(r['input'])+int(r['output'])
                usage[a,s].append(int(r['total'])+int(r['cache_read']))
    for r in rows(clients.read('rollouts.tsv')):
        assert int(r['cached'])<=int(r['input']) and int(r['reasoning'])<=int(r['output'])
        assert int(r['input'])+int(r['output'])==int(r['total'])
        key=r['arm'],int(r['step'][1:])
        usage[key].append(int(r['total']))
        if r['role']=='helper':ctr[r['arm']]+=1
    def cost(v):
        return sum(v.get(k) or 0 for k in ['inputTokens','cacheCreationInputTokens','cacheReadInputTokens','outputTokens'])
    for a,st,events in json.loads(independent.read('claude_events.json')):
        if not events:continue
        s=int(st[1:])
        models=events[-1].get('models',{})
        if not models:continue
        # Each modelUsage count is cumulative. The terminal model list covers the full step.
        usage[a,s].append(sum(cost(u) for u in models.values()))
        billed[a,s].append(sum(float(u.get('costUSD',0)) for u in models.values()))
    assert len(set(r['arm'] for r in published+cut))==24 and len(published)==20
    summ=collections.Counter()
    checks=[]
    for z in published+cut:
        a=z['arm']
        raw=graded[a]
        assert raw or a in ('cl_fable','cl_fableh')
        prefix=next(i for i in range(1,526+1) if raw.get(i)!=1)-1
        if int(z['score'])!=prefix:raise ValueError((a,prefix,z['score']))
        assert int(z['all_passes'])==sum(raw.values()),a
        n=prefix+(z['event'] in ('grade zero','timeout'))
        assert int(z['graded'])==n
        if z['event'] in ('grade zero','timeout'):assert raw[prefix+1]==0
        if 'solo' in z['label']:assert not ctr[a]
        checkable=[i for i in range(1,n+1) if usage[a,i]]
        counted=sum(sum(usage[a,i]) for i in checkable)
        if len(checkable)==n:
            if z['total_tokens'] and int(z['total_tokens'])!=counted:
                raise ValueError(('total_tokens',a,counted,z['total_tokens']))
        checks.append([a,prefix,n,len(checkable),counted])
        if z in published:
            summ['passes']+=prefix;summ['grades']+=n;summ['actual']+=sum(raw.values())
            summ[z['event']]+=1
            summ['independently_costed_steps']+=len(checkable)
    totals=json.loads(Path('result/totals.json').read_text())
    assert (totals['prefix_passes'],totals['counted_steps'],totals['all_passes'])==(summ['passes'],summ['grades'],summ['actual'])
    print('independent check',dict(summ))
    Path('result/audit.json').write_text(json.dumps(dict(grades_and_stops=dict(summ),columns=['arm','score','graded','token_steps_from_client_events','tokens_on_those_steps'],checks=checks),indent=2)+'\n')
if __name__=='__main__':examine()

