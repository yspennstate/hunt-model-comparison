"""Verify the OP126 observation export against the separate on-host grade-file census.

The independent file enumeration shares original reward files with the
observation export. Agreement checks the extraction, not model correctness.
"""
from pathlib import Path
import io,zipfile,csv,hashlib,re,json,statistics,sys
from collections import defaultdict,Counter
from decimal import Decimal as D
from datetime import timedelta
from count_stop import check,calc,rows,time,write_tsv,GEM,TIMED,LONG,CUT,CUTS
CHECK_SHA='bd8f40570a0f728f4a7082645a03d9534274602df212a0244a78d3e0b4dbbb84'
def compare(frames,scan):
    check(hashlib.sha256(scan.read_bytes()).hexdigest()==CHECK_SHA,'grade census digest')
    with zipfile.ZipFile(scan)as z:
        grades=rows(z,'grade_check.tsv')
        final=rows(z,'end.tsv')
    ledger={}
    for q in grades:
        k=(q['arm'],q['trial'],int(q['step'][1:]))
        check(k not in ledger,('duplicated source',k))
        ledger[k]=q
    seen=set();late=[];mis=[];other=[]
    for r in frames:
        a=r['arm']
        if a in GEM:continue
        key=(a,r['trial'].split('_task__')[1],r['step'])
        k=(a,'task__'+key[1],key[2])
        check(k not in seen,('duplicated projected',k))
        seen.add(k)
        if k not in ledger:
            mis.append(('no grade directory',k,r['reward']))
            continue
        x=ledger[k]
        if r['reward']=='':
            check(x['grade']=='' and x['utc']=='' and int(x['reward_files'])==0,('pending mismatch',k))
            continue
        if x['grade']==''or D(x['grade'])!=r['reward']or time(x['utc'])!=time(r['at'])or int(x['reward_files'])!=1:
            mis.append(('different',k,x['grade'],x['utc'],x['reward_files']))
        if r['phase']=='late':
            late.append((a,r['step'],r['reward'],x['utc'],x['last_agent_write']))
    print('Docker grade census, projected, differences, extra',len(ledger),len(seen),len(mis),len(ledger.keys()-seen))
    print('mismatches',mis[:6],sorted(ledger.keys()-seen)[:6])
    print('late',late)
    check(not mis and seen==ledger.keys(),'check all differences')
    check(len(final)==37 and len({(x['arm'],x['trial'])for x in final})==37,'end manifest')
    return late

def n(s):
    if s is None or s=='':return None
    check(re.fullmatch(r'[0-9]+',s),'token syntax')
    return int(s)
def account(data,logs,gemini):
    used=[];by=defaultdict(dict)
    if gemini:
        for row in logs:
            step=int(row['step'][1:]);t=int(row['try'])
            check(t not in by[step],('dup',step,t))
            v=[n(row[x])for x in ('input','output','cache_read')]
            valid=None not in v
            if valid:check(sum(v[:2])==n(row['total']),'Gemini source identity')
            by[step][t]=(sum(v)if valid else None)
    for r in data:
        if gemini:
            v=by[int(r['step'][1:])]
            covered=(set(v)==set(range(1,int(r['tries'])+1))and None not in v.values())
            total=sum(v.values()) if covered else None
        else:
            v=[n(r[x])for x in ('in_tok','out_tok','helper_in_tok','helper_out_tok')]
            total=sum(v)if None not in v else None
        check(total is None or total>0,'zero token record')
        used.append(total)
    return used

def audit_more(held,tries):
    # The new extract includes one row per provider attempt. Preserve each
    # retry separately. One later attempt per Gemini trial lacks a grade.
    print('supplement',len(tries.namelist()))
    seen=0; extra=0
    for a in GEM:
        base=a+'/nolim3/'
        d,original=held[a]
        reward=rows(tries,base+'grades.tsv')
        y={int(q['step'][1:]):q for q in reward}
        check(len(y)==len(reward)==len(d) and set(y)==set(d),a+' reward shape')
        attempts=rows(tries,base+'tokens.tsv')
        for r in original:
            i=int(r['step'][1:])
            check(D(y[i]['reward'])==D(r['reward']),(a,i,'Gemini reward'))
            check(time(r['start_utc'])<=time(y[i]['wrote_utc'])<min(time(CUT),time(r['end_utc'])+timedelta(seconds=1)),(a,i,'grade clock'))
            it=[v for v in attempts if v['step']==r['step']]
            check(sorted(int(v['try']) for v in it)==list(range(1,int(r['tries'])+1)),(a,i,'tries'))
            check(sum(v['status']=='SUCCESS'for v in it)==1,(a,i,'final status'))
            seen+=len(it)
        tail=[q for q in attempts if int(q['step'][1:])not in d]
        check(len(tail)==1 and time(tail[0]['wrote_utc'])>=time(CUT)and tail[0]['status']=='ERROR',(a,'Gemini final'))
        extra+=1
    print('Gemini attempts and ungraded tails',seen,extra)
    logs=rows(tries,'rollouts.tsv')
    grouped=defaultdict(list)
    for r in logs:
        check(int(r['input'])+int(r['output'])==int(r['total']),'source consistency')
        grouped[(r['arm'],r['step'])].append(r)
    check(len(logs)==3552,'rollout census')
    diff=[];matches=0;missing=[];rolls=defaultdict(Counter)
    perrole=[]
    for a,(d,data)in sorted(held.items()):
        if not a.startswith('cx'):continue
        for q in data:
            i=int(q['step'][1:])
            if d[i]['phase']!='before':continue
            rr=grouped.get((a,q['step']),[])
            if not rr:
                missing.append((a,i));continue
            check(len(set((v['pseudonym'],v['role'])for v in rr))==len(rr),(a,i,'duplicate'))
            check(all(v['role'] in ('main','helper') and int(v['readings'])>0 for v in rr),'unrecognized source role')
            part={}
            for role in ('main','helper'):
                part[role]={k:sum(int(t[k])for t in rr if t['role']==role)for k in ('input','output','cached','reasoning','total')}
            flags=False
            for field,other in [('input','in_tok'),('output','out_tok'),('cached','cached_tok'),('reasoning','reasoning_tok')]:
                merged=part['main'][field]+part['helper'][field]
                observed=int(q[other])+int(q['helper_'+other])
                if merged!=observed:diff.append((a,i,field,merged,observed))
                if part['main'][field]!=int(q[other]):flags=True
            if flags:rolls[a]['split_disagrees']+=1
            if len(rr)!=int(q['n_rollouts']):rolls[a]['count_diff']+=1
            rolls[a]['samples']+=1
            if part['helper']['total']:rolls[a]['used']+=1
            if i<=333 and a in LONG:
                rolls[a]['first333_main']+=part['main']['total']
                rolls[a]['first333_helpers']+=part['helper']['total']
            matches+=1
            perrole.append(dict(arm=a,step=i,total=part['main']['total']+part['helper']['total'],main=part['main']['total'],helper=part['helper']['total'],num_rollouts=len(rr),split_diff=int(flags)))
    print('rollouts',matches,'merged differences',len(diff),'absent',len(missing),diff[:4])
    print('role counters',dict(rolls))
    check(not diff and not missing,'inspect raw rollout discrepancies')
    return perrole

def report(a,b):
    trials,frames,held,common=calc(a)
    late=compare(frames,b)
    primary=[r for r in trials if r['group'] in ('extended','timed')]
    token_rows=[];per=[];raw=defaultdict(list)
    extra=Path('tries_221339.zip')
    check(hashlib.sha256(extra.read_bytes()).hexdigest()=='9124f7e66138ee80b46d2e63286def2e646393e37b07f8e8042dd669f4370dd9','try source')
    with zipfile.ZipFile(a)as z, zipfile.ZipFile(extra)as tries:
        role_table=audit_more(held,tries)
        for row in primary:
            arm=row['arm'];isgem=arm in GEM
            d,data=held[arm]
            # A clock stop or ordinary zero counts as the final measured attempt.
            # Keep provider/host terminations outside this exposure measure.
            take=row['prefix']+int(row['first_stop']in ('zero','AgentTimeoutError'))
            excerpt=data[:take]
            check(take>0 and all(v['step']=='s%04d'%i for i,v in enumerate(excerpt,1)),'step sequence')
            tokens=account(excerpt,rows(tries,row['trial']+'/tokens.tsv')if isgem else [],isgem)
            have=[v for v in tokens if v is not None]
            missing=take-len(have)
            check(len(have)>0 and all(v is not None for v in tokens[:len(have)]),'interior gap '+arm)
            spans=[D(r['wall_s'if isgem else'step_wall_s'])for r in excerpt]
            check(all(t>0 for t in spans),'bad span')
            total=sum(have)
            token_rows.append(dict(arm=arm,day=arm not in TIMED,score=row['prefix'],graded=take,
                sec=float(statistics.median(spans)),total=total,token_steps=len(have),missing=missing,
                average=total/len(have),event=row['first_stop'],exceptions=row['flags_on_pass']))
            for i,(tok,dur)in enumerate(zip(tokens,spans),1):
                per.append(dict(arm=arm,step=i,reported_tokens=tok if tok is not None else'',
                                wall_seconds=str(dur),grade=d[i]['reward'],exception=d[i]['exception']))
                raw[arm].append((tok,dur))
            if not isgem:
                # Sum raw meter columns vertically, after the row-wise pass.
                ok=excerpt[:len(have)]
                independent=sum(sum(int(t[k]) for t in ok)for k in ('in_tok','out_tok','helper_in_tok','helper_out_tok'))
                check(independent==total,arm)
            else:
                other=rows(tries,row['trial']+'/tokens.tsv')
                independent=sum(int(t['total'])+int(t['cache_read']) for t in other if int(t['step'][1:])<=len(have))
                check(independent==total,arm)
    print('counted through ordinary stops',len(per),'token gaps',sum(v['missing'] for v in token_rows))
    for r in token_rows:
        print(r['arm'],r['score'],r['graded'],r['sec'],r['token_steps'],r['total'])
    windows={}
    for v in ['62','63']:
        solo='cx'+v+'nu_nl';assisted='cx'+v+'u_nl'
        for stop in (200,333):
            x,y=raw[solo][:stop],raw[assisted][:stop]
            check(len(x)==len(y)==stop and all(k is not None for k,t in x+y),'common data')
            IN,OUT=sum(k for k,t in x),sum(k for k,t in y)
            T,U=sum(t for k,t in x),sum(t for k,t in y)
            stat=[IN,OUT,str(T),str(U),OUT/IN,float(100*(U/T-1))]
            print('matched',v,stop,stat)
            windows[v+'-'+str(stop)]=stat
    return {'cutoff':CUT,'runs':token_rows,'matched':windows},per,role_table

def main():
    res,per,role_table=report(Path(sys.argv[1]),Path(sys.argv[2]))
    if len(sys.argv)>3:
        p=Path(sys.argv[3])
        p.mkdir(exist_ok=True)
        b=(json.dumps(res,indent=2,sort_keys=True)+'\n').encode()
        m=p/'summary.json'
        if m.exists():check(m.read_bytes()==b,'summary already differs')
        else:
            with m.open('xb')as h:h.write(b)
        print('summary',hashlib.sha256(b).hexdigest())
        write_tsv(p/'exposures.tsv',per)
        write_tsv(p/'role_census.tsv',role_table)
if __name__=='__main__':main()
