"""Reconstruct the published totals from the small, credential-free tables.

No inputs outside this directory are required. Supports Python 3.9+ with the
standard library. Run with python -B verify_tables.py or unittest discovery.
"""
from collections import Counter, defaultdict
from pathlib import Path
import json, csv, statistics
from decimal import Decimal as D
from datetime import datetime, timezone, timedelta
import io

CUTOFF = datetime(2026,12,14,21,33,41,896000,tzinfo=timezone.utc)
TASK_SIZE = 525
EXPECTED = {
    'timed': {
        'cx62nu':144,'cx63u':141,'cx62nx':48,'cx63h':44,'cx63nu':41,
        'cx62nh':27,'cl_fableh':10,'cl_opus55m':1,'cl_fable':0
    },
    'extended': {
        'cx62nu_nl':407,'cx62u_nl':369,'cx63u_nl':363,'cx63nu_nl':333,
        'gem_neonhigh':70,'gem_neonxh':35,'gem_best':11,
        'cl_opus55m_nl':39,'cl_fable_sub':29,'cl_fable_nl':25,'cl_opus55_adv':16
    }
}


def require(b, what):
    if not b:
        raise ValueError(what)


def table(blob):
    out = list(csv.DictReader(io.StringIO(blob.decode('utf8')),delimiter='\t'))
    require(all(None not in row and None not in row.values() for row in out), 'TSV width')
    return out


def unique(rows,key):
    x={key(r):r for r in rows}
    require(len(x)==len(rows),'duplicate row key')
    return x


def load(path):
    return [table((path/f).read_bytes()) for f in
            ('trials_at_stop.tsv','decisions.tsv','exposures.tsv','role_census.tsv')] + [
            json.loads((path/'summary.json').read_text(encoding='utf8'))]


def classify(stamp):
    if not stamp:
        return 'ungraded'
    t=datetime.fromisoformat(stamp.replace('Z','+00:00'))
    require(t.tzinfo is not None, 'grade timezone')
    if t>=CUTOFF:
        return 'late'
    if t+timedelta(seconds=1)>CUTOFF:
        return 'uncertain'
    return 'before'


def validate(trials,decisions,usage,roles,report):
    check=require
    check(datetime.fromisoformat(report['cutoff'])==CUTOFF,'snapshot time')
    index=unique(trials,lambda x:x['trial'])
    check(len(index)==46 and len(decisions)==2438,'source census')
    groups=defaultdict(dict)
    for r in decisions:
        t=r['trial']
        check(t in index and index[t]['arm']==r['arm'] and index[t]['group']==r['group'],'row attribution')
        i=int(r['step'])
        check(0<i<=TASK_SIZE and i not in groups[t],'duplicate or out of range')
        check(r['phase']==classify(r['at']),'grade window')
        check(r['reward'] in (('0','1')if r['at']else ('',)), 'reward clock')
        groups[t][i]=r
    summary=unique(report['runs'],lambda r:r['arm'])
    check(len(summary)==20,'run count')
    exposures=unique(usage,lambda r:(r['arm'],int(r['step'])))
    role=unique(roles,lambda r:(r['arm'],int(r['step'])))
    check(len(exposures)==2163 and len(role)==1923,'meter size')
    check(set(role)=={p for p in exposures if p[0].startswith('cx')},'role coverage')
    counts=defaultdict(dict)
    used=set()
    accepted=Counter()
    meters=defaultdict(Counter)
    for name,r in index.items():
        seq=groups[name]
        if not seq:
            check(r['coverage']in ('missing','empty') and r['group']in ('canary','setup'),'empty primary')
            continue
        check(r['coverage']=='observed' and int(r['seen'])==len(seq),'seen rows')
        grp=r['group']
        a=r['arm']
        def prefix(clean):
            ok={i for i,v in seq.items() if v['phase']=='before' and v['reward']=='1'
                and (not clean or not v['exception'])}
            return min(set(range(1,TASK_SIZE+2))-ok)-1
        n=prefix(False)
        q=prefix(True)
        check((n,q)==(int(r['prefix']),int(r['prefix_no_exception'])),'prefix '+a)
        check(int(r['before_pass'])==sum(v['phase']=='before' and v['reward']=='1' for v in seq.values()),'positive grades')
        if grp not in EXPECTED:
            continue
        check(a not in counts[grp] and a in summary,'cohort')
        counts[grp][a]=n
        s=summary[a]
        check(s['score']==n and s['day']==(grp=='extended'),'summary settings')
        first=seq.get(n+1)
        if first is None:
            event='gap' if max(seq)>n else 'end_of_records'
        elif first['phase']!='before':
            event=first['phase']
        else:
            event=first['exception'] or 'zero'
        check(s['event']==event==r['first_stop'],'stop type')
        m=n+int(event in ('zero','AgentTimeoutError'))
        check(m==s['graded']==s['token_steps'] and s['missing']==0,'exposure size')
        spans=[]
        tokens=[]
        for i in range(1,m+1):
            k=(a,i)
            check(k in exposures and k not in used,'missing or reused measurement')
            e=exposures[k]
            v=seq[i]
            check(v['phase']=='before' and v['reward']==e['grade']==str(int(i<=n)),'grade in meter')
            check(v['exception']==e['exception'],'flag')
            if i<=n and e['exception']:
                accepted[e['exception']]+=1
            check(D(e['wall_seconds'])==D(v['seconds'])>0,'duration')
            count=int(e['reported_tokens'])
            check(count>0,'token exposure')
            tokens.append(count)
            spans.append(D(v['seconds']))
            if k in role:
                rr=role[k]
                check(int(rr['helper'])+int(rr['main'])==int(rr['total'])==count,'role accounting')
                check(int(rr['main'])>0 and int(rr['helper'])>=0,'signed tokens')
            used.add(k)
            if i<=333:
                meters[a]['tokens']+=count
                meters[a]['seconds']+=spans[-1]
        check(sum(tokens)==s['total'] and sum(tokens)/m==s['average'],'token summary')
        check(float(statistics.median(spans))==s['sec'],'median step')
    check(set(exposures)==used,'surplus exposure')
    check(counts==EXPECTED,'score manifest')
    check(sum(counts['timed'].values())==456 and sum(counts['extended'].values())==1697,'totals')
    check(sum(x['grade']=='1' for x in usage)==2153,'positive exposures')
    check(accepted=={'AgentTimeoutError':9,'ApiRateLimitError':1},'flags')
    check(sum(int(x['helper'])>0 for x in roles)==874,'role activity')
    for v in ('62','63'):
        x,y=meters['cx'+v+'nu_nl'],meters['cx'+v+'u_nl']
        i,j,t,u=x['tokens'],y['tokens'],x['seconds'],y['seconds']
        report_row=report['matched'][v+'-333']
        check((i,j,t,u)==(report_row[0],report_row[1],D(report_row[2]),D(report_row[3])),'matching')
        check(i>0 and t>0 and report_row[4]==j/i and float((u/t-1)*100)==report_row[5],'ratios')
    check({r['arm']:int(r['prefix_no_exception']) for r in trials if r.get('prefix') and
           r['prefix']!=r['prefix_no_exception'] and r['group'] in EXPECTED}==
          {'cx63u':40,'cx63h':42,'cl_opus55_adv':15},'strict prefixes')
    check(sum(int(x['before_pass']) for x in trials if x['group'] in EXPECTED)==2168,'including Carbon after zero')
    check(sum(int(v['phase']=='late')for v in decisions)==4,'post-cutoff grades')
    return {'runs':len(summary),'consecutive':sum(sum(d.values())for d in counts.values()),
            'metered':len(exposures),'flags_on_pass':dict(accepted),'means_by_setting':2153/20}


if __name__=='__main__':
    print(json.dumps(validate(*load(Path(__file__).resolve().parent)),indent=2))
