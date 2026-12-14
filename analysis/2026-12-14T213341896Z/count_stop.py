"""Independently count verifier decisions in the OP126 owner stop extract.

Includes every directory without treating canaries and aborted trials as
comparable arms. Invoked on an offline copy. Never runs a model, deserializes
an object, contacts a service, or extracts a file from the archive.
"""
import csv, hashlib, io, json, statistics, sqlite3, zipfile, sys, re
from datetime import datetime, timezone, timedelta
from pathlib import Path
from collections import Counter, defaultdict
from decimal import Decimal as D

INPUT_SHA='f2953fe7daa8fb1d325376bbada084a7628f1416f7e945453ec85a93b9d2d10e'
CUT='2026-12-14T21:33:41.896+00:00'
TIMED={'cx62nh','cx62nu','cx62nx','cx63h','cx63nu','cx63u','cl_fable','cl_fableh','cl_opus55m'}
LONG={'cl_fable_nl','cl_fable_sub','cl_opus55_adv','cl_opus55m_nl','cx62nu_nl','cx62u_nl','cx63nu_nl','cx63u_nl'}
CUTS={'cl_opus55h','cx62u','cx63nh','cx63nx'}
GEM={'gem_neonhigh','gem_neonxh','gem_best'}
def check(test,what):
    if not test:raise ValueError(str(what))
def time(t):
    q=datetime.fromisoformat(t.replace('Z','+00:00'))
    check(q.tzinfo is not None,'missing time zone')
    return q.astimezone(timezone.utc)
def rows(z,name):
    a=list(csv.DictReader(io.StringIO(z.read(name).decode('utf-8-sig')),delimiter='\t'))
    check(all(None not in r and None not in r.values() for r in a),name)
    return a
def phase(when,cut):
    if not when:return 'ungraded'
    # Grade times are logged in whole seconds. Do not decide a same-second tie.
    if time(when)>=cut:return 'late'
    if time(when)+timedelta(seconds=1)>cut:return 'uncertain'
    return 'before'
def kind(a,b):
    if a in GEM:return 'extended'if b=='nolim3'else'gemini_pilot'
    if a in TIMED:return 'timed'
    if a in LONG:return 'extended'
    if a in CUTS:return 'interrupted'
    if 'canary'in a:return 'canary'
    if 'infra'in a:return 'setup'
    raise ValueError('check trial '+a)
def sqlcheck(detail):
    # One counter uses Python in trial order. A separate counter uses a
    # database anti-join on required grades, insensitive to the input order.
    db=sqlite3.connect(':memory:')
    db.execute('CREATE TABLE steps(arm, n, reward, stamp, fault, PRIMARY KEY(arm,n))')
    q=[(r['trial'],r['step'],r['reward'],r['at'][:19],r['exception'])for r in reversed(detail)]
    db.executemany('INSERT INTO steps VALUES(?,?,?,?,?)',q)
    db.execute('CREATE TABLE required(n INTEGER PRIMARY KEY)')
    db.executemany('INSERT INTO required VALUES (?)',[(i,)for i in range(1,527)])
    result={}
    for strong in (False,True):
        qry="""SELECT a.arm, min(r.n)-1 FROM (SELECT DISTINCT arm FROM steps) a
               CROSS JOIN required r LEFT JOIN steps s ON a.arm=s.arm AND s.n=r.n
               AND s.reward=1 AND length(s.stamp)=19 AND s.stamp<? %s
               WHERE s.n IS NULL GROUP BY a.arm"""%("AND s.fault=''"if strong else'')
        result[strong]=dict(db.execute(qry,(CUT[:19],)))
    db.close()
    return result

def cpu(z,base,start,stop):
    f=base+'/docker_stats.tsv'
    if f not in z.namelist():return []
    samples=[]
    for row in csv.reader(io.StringIO(z.read(f).decode()),delimiter='\t'):
        if len(row)!=4 or not row[1].endswith('env-main-1'):continue
        when=time(row[0])
        if start<=when<stop and re.fullmatch(r'[0-9.]+%',row[2]):
            samples.append(D(row[2][:-1]))
    return samples

def calc(filename):
    check(hashlib.sha256(filename.read_bytes()).hexdigest()==INPUT_SHA,'wrong source')
    out=[];detail=[];counts=Counter();held={};common=defaultdict(list)
    with zipfile.ZipFile(filename) as z:
        names=z.namelist()
        check(len(set(names))==len(names)==88 and z.testzip()is None,'archive mismatch')
        check(all(n.endswith('.tsv')for n in names),'unexpected format')
        dock=rows(z,'trials.tsv')
        meta={r['trial']:r for r in dock}
        gem={r['trial']:r for r in rows(z,'gemini.tsv')}
        bases=sorted(n.rsplit('/',1)[0]for n in names if n.endswith('/steps.tsv'))
        check(set(bases)<=set(meta)|set(gem),'unknown trial')
        check(len(meta)==37 and len(gem)==9,'trial manifest')
        cutoff=time(CUT)
        for base in sorted(set(meta)|set(gem)):
            a,b=base.split('/')
            group=kind(a,b)
            counts[group]+=1
            if base not in bases:
                check(group in ('setup','canary'),'no file for '+base)
                out.append(dict(trial=base,arm=a,group=group,coverage='missing'))
                continue
            data=rows(z,base+'/steps.tsv')
            if not data:
                check(group in ('setup','canary'),'no records for '+base)
                out.append(dict(trial=base,arm=a,group=group,coverage='empty'))
                continue
            details=[]
            for v in data:
                s=v['step']
                check(re.fullmatch(r's[0-9]{4}',s)and 1<=int(s[1:])<=525,s)
                r=v['reward']
                check(r in ('0.0','1.0','pending','0','1'),(a,s,r))
                value='' if r=='pending' else int(float(r))
                at=v.get('reward_utc',v.get('end_utc',''))
                check((value=='')==(not at),(a,s,r,at))
                status=phase(at,cutoff)
                exc=v.get('exception','')
                if a in GEM:
                    if v.get('quota')=='1':exc='quota'
                    elif v.get('agent_rc','0')!='0':exc='rc_'+v['agent_rc']
                wall=v.get('step_wall_s',v.get('wall_s',''))or''
                details.append(dict(trial=base,arm=a,group=group,step=int(s[1:]),at=at,
                                    reward=value,phase=status,exception=exc,seconds=wall))
            seq=[x['step']for x in details]
            check(seq==sorted(set(seq)),('duplicate or nonmonotonic step',a))
            detail+=details
            bystep={x['step']:x for x in details}
            if a not in GEM:
                check(sum(x['reward']==1 for x in details)==int(meta[base]['passes']),(a,'total passes'))
                check(sum(x['reward']==0 for x in details)==int(meta[base]['misses']),(a,'total misses'))
            def streak(clean):
                n=0
                while n<525:
                    x=bystep.get(n+1)
                    if not x or x['phase']!='before' or x['reward']!=1:break
                    if clean and x['exception']:break
                    n+=1
                return n
            n=streak(False);q=streak(True)
            eligible=[x for x in details if x['phase']=='before']
            successful=[x for x in eligible if x['reward']==1]
            first=bystep.get(n+1)
            if not first:
                event='gap' if seq[-1]>n else 'end_of_records'
            elif first['phase']!='before':event=first['phase']
            else:event=first['exception']or'zero'
            end=bystep[n]['at']if n else''
            raw=D(0)
            if end:
                start=time(meta[base]['start_utc']if a not in GEM else data[0]['start_utc'])
                finish=time(end)
                raw=D(str((finish-start).total_seconds()))
                check(raw>=0,a)
                samples=cpu(z,base,start,finish)
            else:samples=[]
            durations=[D(x['seconds'])for x in details if x['step']<=n and x['seconds']]
            if group in ('timed','extended'):
                check(len(durations)==n,(a,len(durations),n))
                held[a]=(bystep,data)
                common[group].append(n)
            out.append(dict(trial=base,arm=a,group=group,coverage='observed',prefix=n,
                       prefix_no_exception=q,first_stop=event,last_pass_utc=end,seen=len(data),
                       gaps=','.join(map(str,sorted(set(range(1,max(seq)+1))-set(seq)))),
                       before=len(eligible),before_pass=len(successful),
                       flags_on_pass=sum(bool(x['exception'])for x in successful),
                       before_zero=sum(x['reward']==0 for x in eligible),
                       late=sum(x['phase']=='late' for x in details),
                       ungraded=sum(x['phase']=='ungraded'for x in details),
                       uncertain=sum(x['phase']=='uncertain'for x in details),
                       prefix_elapsed_s=str(raw)if n else '',
                       prefix_sum_s=str(sum(durations))if len(durations)==n and n else'',
                       prefix_median_s=str(statistics.median(durations))if durations else'',
                       env_cpu_samples=len(samples),
                       env_cpu_mean_pct=str(round(statistics.mean(samples),2))if samples else''))
    checks=sqlcheck(detail)
    for row in out:
        if 'prefix'not in row:continue
        t=row['trial']
        check(checks[False][t]==row['prefix']and checks[True][t]==row['prefix_no_exception'],t)
    check(set(held)==TIMED|LONG|GEM,'comparison cohort')
    return out,detail,held,common

def write_tsv(path,table):
    names=list(dict.fromkeys(key for row in table for key in row))
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=names,delimiter='\t',lineterminator='\n')
    w.writeheader()
    w.writerows(table)
    b=buf.getvalue().encode()
    if path.exists():check(path.read_bytes()==b,('different prior',path))
    else:
        with path.open('xb')as h:h.write(b)
    print(path.name,len(table),hashlib.sha256(b).hexdigest())

def main():
    out,detail,held,common=calc(Path(sys.argv[1]))
    print('archive rows',len(detail),'classes',Counter(x['group'] for x in out))
    for g in common:
        print(g,'trial count, sum and minimum',len(common[g]),sum(common[g]),min(common[g]))
    for r in out:
        if r['group'] not in common:continue
        qry=('arm','prefix','prefix_no_exception','first_stop','before_pass','flags_on_pass',
             'before_zero','late','ungraded','gaps','prefix_elapsed_s','prefix_sum_s','env_cpu_samples','env_cpu_mean_pct')
        print(*(str(r[k])or'-' for k in qry))
    print('after',[(v['arm'],v['step'],v['reward'],v['at'][11:19])for v in detail if v['phase']=='late'][:24])
    print('accepted faults',[(v['arm'],v['step'],v['exception'])for v in detail if v['phase']=='before'and v['group']in common and v['exception']and v['reward']==1][:30])
    for arm in sorted(GEM):
        print(arm,'exceptions or zeros',[(a['step'],a['reward'],a['exception'])for a in held[arm][0].values()if a['exception']or a['reward']==0][:16])
    # Matched stretches use the same steps on all four preserved runs.
    extended=sorted(a for a in LONG if a.startswith('cx'))
    reach=min(r['prefix']for r in out if r['arm']in extended)
    print('4 codex matched window',reach)
    for arm in extended:
        d=held[arm][0]
        durations=[D(d[i]['seconds'])for i in range(1,reach+1)]
        print(arm,'matched seconds, median',sum(durations),statistics.median(durations))
    if len(sys.argv)>2:
        dest=Path(sys.argv[2])
        dest.mkdir(exist_ok=True)
        write_tsv(dest/'trials_at_stop.tsv',out)
        write_tsv(dest/'decisions.tsv',detail)
if __name__=='__main__':main()
