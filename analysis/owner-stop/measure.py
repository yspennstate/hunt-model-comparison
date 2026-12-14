"""Read verified run metrics and freeze a pre-intervention comparison.

No model invocations. Reads only numeric observation archives. The clock is
UTC on the host. Keep later evidence in the raw table even when a grade is
excluded from the main score.
"""
import argparse,collections,csv,datetime as dt,hashlib,io,json,statistics,zipfile
from pathlib import Path

LOCK='2026-12-14T21:33:41.896326830+00:00'
RUNS={
'cx62nu':'GPT-6.2 ultra, solo','cx63u':'GPT-6.3 ultra, helper','cx62nx':'GPT-6.2 xhigh, solo',
'cx63h':'GPT-6.3 high, helper','cx63nu':'GPT-6.3 ultra, solo','cx62nh':'GPT-6.2 high, solo',
'cl_fableh':'Fable 5.2 high','cl_opus55m':'Opus 5.5 max','cl_fable':'Fable 5.2 max',
'cx62nu_nl':'GPT-6.2 ultra, solo','cx63nu_nl':'GPT-6.3 ultra, solo',
'cx62u_nl':'GPT-6.2 ultra, helper','cx63u_nl':'GPT-6.3 ultra, helper',
'cl_fable_nl':'Fable 5.2 max','cl_opus55m_nl':'Opus 5.5 max',
'cl_opus55_adv':'Opus + Fable advisor','cl_fable_sub':'Fable + Sonnet helper',
'gem_neonhigh':'Neon high','gem_neonxh':'Neon extra high','gem_best':'Carbon high'}
CUT={'cx62u','cx63nx','cx63nh','cl_opus55h'}
LONG={k for k in RUNS if k.endswith(('_nl','_sub','_adv')) or k.startswith('gem_')}
UTC=dt.timezone.utc
def parsed(x):
    if not x:return None
    x=x.replace('Z','+00:00')
    if '.' in x and '+' in x:
        y,z=x.rsplit('+',1)
        a,b=y.split('.',1)
        x=a+'.'+(b+'000000')[:6]+'+'+z
    t=dt.datetime.fromisoformat(x)
    if t.tzinfo is None:raise ValueError('naive timestamp')
    return t.astimezone(UTC)
def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def table(z,n):
    raw=z.read(n)
    lines=raw.decode('utf-8-sig').splitlines()
    rows=list(csv.DictReader(lines,delimiter='\t'))
    if any(None in r for r in rows):raise ValueError('surplus columns in '+n)
    return rows
def num(s):
    return int(s) if s is not None and str(s).strip().isdigit() else None
def write_tsv(p,rows):
    if not rows:raise ValueError('empty output')
    with p.open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n',delimiter='\t')
        w.writeheader()
        w.writerows(rows)
def step_number(s):
    if not s.startswith('s') or len(s)!=5 or not s[1:].isdigit():raise ValueError('bad step')
    return int(s[1:])
def at(x):
    return parsed(x).isoformat() if x else ''
def gem_toks(z,prefix):
    groups=collections.defaultdict(list)
    filename=prefix+'/tokens.tsv'
    if filename not in z.namelist():return groups
    for x in table(z,filename):
        groups[x['step']].append(x)
    return groups
def normalize(arm,r,gem):
    if arm.startswith('gem_'):
        events=gem.get(r['step'],[])
        planned=num(r['tries'])
        seen=[num(x['try']) for x in events]
        keys=['input','cache_read','output','thinking']
        missing=any(num(x[k]) is None for x in events for k in keys)
        good=bool(planned and not missing and None not in seen and sorted(seen)==list(range(1,planned+1)))
        a,c,o,h=[sum(num(x[k]) or 0 for x in events) for k in keys]
        result=[a+c,c,o,h,None,None,None,None] if events else [None]*8
        method='gemini-all-tries' if good else 'gemini-incomplete'
        return result,good,method,len(events)
    keys=['in_tok','cached_tok','out_tok','reasoning_tok','helper_in_tok','helper_cached_tok','helper_out_tok','helper_reasoning_tok']
    fields=[num(r.get(k)) for k in keys]
    method=r['measurement']
    good=method in {'rollout','per-model-events','session'} and all(fields[i] is not None for i in (0,2,4,6))
    return fields,good,method,num(r['n_rollouts'])
def summarize(arm,rows,tokens,cutoff):
    isgem=arm.startswith('gem_')
    n=0;miss=None;collected=[];raw=[];passed=0; seen=set();prev=None
    for r in rows:
        st=step_number(r['step'])
        if st in seen or (seen and st<max(seen)):raise ValueError('non-increasing record in '+arm)
        seen.add(st)
        reward=r['reward']
        ended=parsed(r['end_utc' if isgem else 'reward_utc'])
        wall=r['wall_s' if isgem else 'step_wall_s']
        ok=ended and ended<=cutoff
        if reward in ('pending','invalid',''): grade=None
        else:grade=float(reward)
        if grade not in (0,1,None):raise ValueError('unexpected grade')
        if ended and prev and ended<prev:raise ValueError('regressed clock')
        if ended:prev=ended
        if grade is not None and not ended:raise ValueError('missing reward timestamp')
        if ok and grade==1:passed+=1
        values,complete,method,count=normalize(arm,r,tokens)
        x,c,y,h,u,v,w,g=values
        observed=(x+(u or 0)+y+(w or 0)) if x is not None and y is not None else None
        reason='included'
        if grade is None:reason='ungraded'
        elif not ok:reason='after stop'
        elif grade!=1 and r.get('exception')=='ApiRateLimitError':reason='provider limit'
        elif miss is not None:reason='after first miss'
        elif st!=n+1:reason='gap'
        if reason=='included':
            if not wall or float(wall)<0:raise ValueError('unknown time '+arm+' '+str(st))
            if grade==0:miss=st
            else:n+=1
        entry=dict(arm=arm,step=st,grade=grade,utc=ended.isoformat() if ended else '',seconds=wall,role=reason,
                   main_input=x,main_cached=c,main_output=y,main_thinking=h,helper_input=u,helper_cache=v,
                   helper_output=w,helper_thinking=g,token_source=method,events=count,counts_complete=int(complete),
                   observed_total=observed,exception=r.get('exception',''),served_model=r.get('served_model',''))
        raw.append(entry)
        if reason=='included':collected.append(entry)
    if any(e['role']=='gap' for e in raw):raise ValueError('pre-miss gap in '+arm)
    times=[float(e['seconds']) for e in collected]
    observed=[e['observed_total'] for e in collected if e['observed_total'] is not None]
    valid=[e['observed_total'] for e in collected if e['counts_complete']]
    denom=len(collected)
    if not denom:raise ValueError('no graded steps in '+arm)
    event=('docker network' if arm in CUT else 'provider limit' if any(x['role']=='provider limit' for x in raw) else 'owner stop' if not miss else 'timeout' if collected[-1]['exception']=='AgentTimeoutError' else 'grade zero')
    m=dict(arm=arm,label=RUNS.get(arm,arm),day=int(arm in LONG),score=n,graded=denom,all_passes=passed,
           event=event,miss=miss,end=collected[-1]['utc'],median_s=round(statistics.median(times),3),
           total_s=round(sum(times),3),token_steps=len(valid),observed_tokens=sum(observed) if observed else None,
           total_tokens=sum(valid) if len(valid)==denom else None,
           tokens_per_grade=round(sum(valid)/denom,2) if len(valid)==denom else None)
    return m,raw
def recalibrate(arm,rows,trace,cli):
    for r in rows:
        key=arm,r['step']
        if arm.startswith('cx'):
            parts=trace.get(key,[])
            if not parts:continue
            if sum(x['role']=='main' for x in parts)!=1 or any(x['role'] not in {'main','helper'} for x in parts):
                raise ValueError('ambiguous role '+str(key))
            if len({x['pseudonym'] for x in parts})!=len(parts):raise ValueError('repeated session within step')
            combined=lambda k:sum(int(x[k]) for x in parts)
            for k,k1,k2 in [('input','in_tok','helper_in_tok'),('output','out_tok','helper_out_tok'),
                            ('cached','cached_tok','helper_cached_tok'),('reasoning','reasoning_tok','helper_reasoning_tok')]:
                if combined(k)!=int(r[k1])+int(r[k2]):raise ValueError('usage readback mismatch '+str((key,k,combined(k),r[k1],r[k2])))
                r[k1]=str(sum(int(x[k]) for x in parts if x['role']=='main'))
                r[k2]=str(sum(int(x[k]) for x in parts if x['role']=='helper'))
            r['measurement']='rollout'
            r['served_model']='+'.join(sorted(set(x['model'] for x in parts)))
        if arm.startswith('cl_') and key in cli:
            events=cli[key]
            prior='claude-opus-5-5' if arm.startswith('cl_opus') else 'claude-fable-5-2'
            # Result.usage is incremental. modelUsage is cumulative within the step.
            # Verify the latter's trajectory before counting the final helper total once.
            main=[0]*3
            latest={}
            for e in events:
                u=e['usage']
                m=e.get('models') or {}
                x=[sum(u.get(k,0) or 0 for k in ('input_tokens','cache_creation_input_tokens','cache_read_input_tokens')),u.get('cache_read_input_tokens') or 0,u.get('output_tokens') or 0]
                main=[i+j for i,j in zip(main,x)]
                if m:
                    if prior not in m:raise ValueError('missing main in per-model event '+str(key))
                    stats={k:[sum(v.get(j,0) or 0 for j in ('inputTokens','cacheReadInputTokens','cacheCreationInputTokens')),v.get('cacheReadInputTokens') or 0,v.get('outputTokens') or 0] for k,v in m.items()}
                    if main!=stats[prior]:
                        if main[2]>stats[prior][2]:
                            raise ValueError('per-turn count exceeds final model count '+str((key,main,stats[prior])))
                        print('kept per-model total',arm,key[1],main[2],stats[prior][2])
                    for label,old in latest.items():
                        if label not in stats or any(v<w for v,w in zip(stats[label],old)):
                            raise ValueError('multiturn stream reset '+str(key))
                    latest=stats
            if prior in latest:main=latest[prior]
            otherkeys=set(latest)-{prior}
            other=[sum(latest[label][i] for label in otherkeys) for i in range(3)]
            for k,x in zip(('in_tok','cached_tok','out_tok','helper_in_tok','helper_cached_tok','helper_out_tok'),main+other):
                r[k]=str(x)
            r['measurement']='per-model-events'
            r['served_model']='+'.join([prior]+sorted(otherkeys))
            r['helper_reasoning_tok']=''
            r['n_rollouts']=str(len(events))

def run(observations,supplement,directory,attempts=None):
    out=Path(directory)
    out.mkdir(exist_ok=False)
    cutoff=parsed(LOCK)
    summaries=[]; steps=[]; kept=set()
    trials=[]; left=[]
    with zipfile.ZipFile(observations) as z, zipfile.ZipFile(supplement) as sz:
        assert z.testzip() is None and sz.testzip() is None
        independent={(r["arm"],r["trial"],r["step"]):r for r in table(sz,'grade_check.tsv')}
        assert len(independent)==len(table(sz,'grade_check.tsv'))
        cli={(a,s):data for a,s,data in json.loads(sz.read('claude_events.json'))}
        trace=collections.defaultdict(list)
        if attempts:
            with zipfile.ZipFile(attempts) as az:
                for x in table(az,'rollouts.tsv'):
                    trace[(x['arm'],x['step'])].append(x)
        trials=table(z,"trials.tsv")
        for r in trials:
            prefix=r["trial"]
            arm=prefix.split('/')[0]
            trial='task__'+prefix.split('task__')[-1]
            rr=table(z,prefix+'/steps.tsv')
            for x in rr:
                key=arm,trial,x["step"]
                raw=independent.pop(key)
                if (x["reward"]=='pending') != (not raw["grade"]):
                    raise ValueError('changed grade availability '+str(key))
                if raw["grade"]:
                    assert float(raw["grade"])==float(x["reward"])
                    assert parsed(raw['utc'])==parsed(x['reward_utc'])
            if arm not in RUNS and arm not in CUT:continue
            assert arm not in kept
            kept.add(arm)
            recalibrate(arm,rr,trace,cli)
            current,data=summarize(arm,rr,None,cutoff)
            summaries.append(current);steps+=data
        assert not independent
        gemini_runs=table(z,'gemini.tsv')
        for r in gemini_runs:
            prefix=r['trial']
            if not prefix.endswith('/nolim3'):continue
            arm=prefix.split('/')[0]
            if arm not in RUNS:continue
            assert arm not in kept
            kept.add(arm)
            rr=table(z,prefix+'/steps.tsv')
            tokens=gem_toks(z,prefix)
            if attempts:
                with zipfile.ZipFile(attempts) as az:
                    fresh=gem_toks(az,prefix)
                    g={x['step']:float(x['reward']) for x in table(az,prefix+'/grades.tsv')}
                    if g!={x['step']:float(x['reward']) for x in rr}:raise ValueError('Gemini grade mismatch')
                for key,events in tokens.items():
                    for e in events:
                        if e.get('input') and e.get('turns'):
                            same=[x for x in fresh[key] if x['try']==e['try']]
                            if len(same)!=1:raise ValueError('raw try missing')
                            for k in ('input','output','thinking','cache_read'):
                                if e.get(k) and int(float(e[k]))!=int(float(same[0][k] or 0)):raise ValueError('try disagrees '+str((k,key,e[k],same[0][k])))
                tokens=fresh
            current,data=summarize(arm,rr,tokens,cutoff)
            summaries.append(current);steps+=data
    assert kept==set(RUNS)|CUT
    admitted={(e['arm'],'s%04d'%e['step']) for e in steps if e['role']=='included'}
    lengths=collections.Counter((a,r['pseudonym']) for (a,s),rr in trace.items() if (a,s) in admitted for r in rr)
    if any(n!=1 for n in lengths.values()):raise ValueError('repeated session in scored attempts')
    if attempts:
        if any(e['arm'].startswith('cx') and (e['arm'],'s%04d'%e['step']) not in trace for e in steps if e['role']=='included'):
            raise ValueError('missing raw rollout')
    main=[x for x in summaries if x['arm'] in RUNS]
    main.sort(key=lambda x:(x['day'],-x['score'],x['arm']))
    write_tsv(out/'summary.tsv',main)
    write_tsv(out/'interruptions.tsv',[x for x in summaries if x['arm'] in CUT])
    write_tsv(out/'steps.tsv',steps)
    armset=[a for a in RUNS if a.startswith('cx') and a in LONG]
    endpoint=min(s['score'] for s in main if s['arm'] in armset)
    matched=[]
    for a in armset:
        rr=[r for r in steps if r['arm']==a and r['role']=='included' and r['step']<=endpoint]
        if len(rr)!=endpoint or set(x['grade'] for x in rr)!={1}:raise ValueError('bad matched set')
        measured=sum(x['counts_complete'] for x in rr)
        matched.append(dict(arm=a,through=endpoint,seconds=round(sum(float(x['seconds']) for x in rr),3),
                            measured=measured,tokens=sum(x['observed_total'] for x in rr) if measured==endpoint else None))
    write_tsv(out/'matched.tsv',matched)
    summary={'evidence_sha256':{Path(f).name:digest(f) for f in (observations,supplement,attempts) if f},
             'stop_flag_utc':LOCK,'comparisons':len(main),'network_interruptions':len(CUT),
             'prefix_passes':sum(r['score'] for r in main),
             'counted_steps':sum(r['graded'] for r in main),'all_passes':sum(r['all_passes'] for r in main),
             'other_runs':len(trials)+len(gemini_runs)-len(kept),
             'complete_token_records':sum(r['total_tokens'] is not None for r in main),
             'after_stop':[(r['arm'],r['step'],r['grade']) for r in steps if r['role']=='after stop']}
    (out/'totals.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
    print(json.dumps(summary))
    for r in main:print(r['arm'],r['score'],r['all_passes'],r['event'],r['token_steps'],'/',r['graded'],r['observed_tokens'])
    print('matched',matched)
    print('tokens',collections.Counter(r['token_source'] for r in steps if r['role']=='included'))

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('obs',nargs='?',default='observations.zip')
    ap.add_argument('supp',nargs='?',default='supplement.zip')
    ap.add_argument('out',nargs='?',default='result')
    ap.add_argument('--attempts',default='attempts.zip' if Path('attempts.zip').exists() else None)
    a=ap.parse_args()
    run(a.obs,a.supp,a.out,a.attempts)

