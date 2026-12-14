"""Reconstruct the one-page benchmark from per-step records. No model calls or network."""
import csv,io,json,zipfile,re,statistics as st,sys,hashlib,collections,math,datetime as dt
from pathlib import Path
from decimal import Decimal
LABELS={
 "cx62nu":"GPT-6.2 ultra, solo","cx63u":"GPT-6.3 ultra, helper","cx62nx":"GPT-6.2 xhigh, solo",
 "cx63h":"GPT-6.3 high, helper","cx63nu":"GPT-6.3 ultra, solo","cx62nh":"GPT-6.2 high, solo",
 "cl_fableh":"Fable 5.2 high","cl_opus55m":"Opus 5.5 max","cl_fable":"Fable 5.2 max",
 "cx62nu_nl":"GPT-6.2 ultra, solo","cx62u_nl":"GPT-6.2 ultra, helper","cx63u_nl":"GPT-6.3 ultra, helper","cx63nu_nl":"GPT-6.3 ultra, solo",
 "gem_neonhigh_raw":"Neon high","gem_neonxh_raw":"Neon xhigh","gem_best_raw":"Carbon high",
 "cl_opus55m_nl":"Opus 5.5 max","cl_fable_nl":"Fable 5.2 max","cl_opus55_adv":"Opus max + Fable advisor","cl_fable_sub":"Fable max + Sonnet helper"}
CUT={'cx62u','cx63nx','cx63nh','cl_opus55h'}
LONG=set(list(LABELS)[9:])
def sha(b):return hashlib.sha256(b).hexdigest()
def check(ok,why):
 if not ok:raise ValueError(str(why))
def rows(raw):return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
def number(v):
 if v is None or v=='':return None
 check(re.fullmatch('[0-9]+',v),'non-integer token count')
 return int(v)
def tokens(row,gem):
 fields=['input','output','cache_read'] if gem else ['in_tok','out_tok','helper_in_tok','helper_out_tok']
 vals=[number(row.get(k)) for k in fields]
 if None in vals:return None
 if gem and row.get('total'):check(sum(vals[:2])==int(row['total']),'Gemini total mismatch')
 check(sum(vals)>0,'no reported tokens')
 return sum(vals)
def measure(data,a,cutoff):
 g=a.startswith("gem_")
 base='data/'+a+'/'
 allrows=rows(data[base+'steps.tsv'])
 r=[v for v in allrows if v['reward'] not in ('pending','INFRA')]
 check(all(v['reward'] in ('1.0','0.0','1','0') for v in r),(a,'bad reward'))
 clock='end_utc' if g else 'reward_utc'
 check(all(re.fullmatch(r'20\d\d-\d\d-\d\dT\d\d:\d\d:\d\dZ',v[clock]) for v in r),(a,'invalid timestamp'))
 r=[v for v in r if v[clock]<=cutoff]
 ns=[int(v['step'][1:]) for v in r]
 check(ns==sorted(set(ns)),(a,'duplicate or disordered id'))
 check(ns and ns[0]==1 and ns[-1]<=525,(a,'no step 1 or too many'))
 ignored=[n for n in range(1,ns[-1]+1) if n not in ns]
 stop=next((j for j,t in enumerate(r) if float(t['reward'])!=1),len(r))
 scored=r[:stop+1]
 check(ns[:len(scored)]==list(range(1,len(scored)+1)),(a,'nonconsecutive primary outcome'))
 check(not ignored or (g and all(x>stop+1 for x in ignored)),(a,'unexpected gap'))
 event='continuing' if stop==len(r) else ('timeout' if scored[-1].get('exception')=='AgentTimeoutError' else 'miss')
 if stop==525:event='complete'
 if event=='miss':check(not scored[-1].get('exception'),(a,'infrastructure exception on scored miss'))
 if a in CUT:
  check(any(t.get('exception')=='RuntimeError' and t.get('reward')=='pending' for t in allrows) or base+'CUT_INFRA' in data,a+' no cut marker')
  event='machine'
 elif a not in LONG:
  check(event in ('miss','timeout','complete'),(a,'timed run without result'))
 times=[Decimal(t['wall_s' if g else 'step_wall_s']) for t in scored]
 check(all(t>0 and t.is_finite() for t in times),(a,'invalid wall time'))
 uses=[]
 if g:
  by=collections.defaultdict(dict)
  for t in rows(data[base+'tokens.tsv']):
   key=t['step']; k=int(t['try'])
   check(k not in by[key],(a,key,'duplicate attempt'))
   by[key][k]=tokens(t,True)
  for t in scored:
   parts=by[t['step']]
   wanted=set(range(1,int(t['tries'])+1))
   uses.append(sum(parts.values()) if set(parts)==wanted and None not in parts.values() else None)
 else:
  uses=[tokens(t,False) for t in scored]
 check(all(isinstance(v,int) and v>0 for v in uses[:min(len(uses),11)]),a+' missing early counts')
 known=next((k for k,u in enumerate(uses) if u is None),len(uses))
 check(all(u is None for u in uses[known:]),(a,'internal reporting gap'))
 stats=base+'docker_stats.tsv'
 cpu=[];mem=[]
 if stats in data:
  for line in data[stats].decode().splitlines():
   values=line.split('\t')
   if len(values)<4 or values[0]>scored[-1][clock] or 'env-main' not in values[1]:continue
   m=re.match(r'([0-9.]+)([KkMG]i?B)',values[3])
   if m and values[2].endswith('%'):
    cpu.append(float(values[2][:-1]));mem.append(float(m[1])*{'K':1/1024,'M':1,'G':1024}[m[2][0].upper()])
 probe=data.get(base+'netprobe.txt',b'').decode()
 return dict(arm=a,label=LABELS.get(a,'cut'),day=a in LONG,score=stop,graded=len(scored),
  end=scored[-1][clock],event=event,miss=stop+1 if stop<len(r) else None,passed_all=sum(int(float(t['reward'])) for t in r),
  total_rows=len(r),skips=ignored,sec=float(st.median(times)),total_sec=float(sum(times)),token_steps=known,
  total=sum(uses[:known]),average=sum(uses[:known])/known,missing=len(uses)-known,times=list(map(float,times)),counts=uses,
  netprobe=all(x in probe for x in ('model_host=200','example_blocked_ok','pypi_blocked_ok')) if probe else None,
  samples=len(cpu),cpu_median=st.median(cpu) if cpu else None,peak_mib=max(mem) if mem else None)
def analyse(source,cutoff):
 with zipfile.ZipFile(source) as z:
  meta=json.loads(z.read('snapshot.json'))
  data={k:z.read(k) for k in meta['sha256']}
  check(all(sha(v)==meta['sha256'][k] for k,v in data.items()),'changed record')
 expected=set(LABELS)|CUT
 arms={k.split('/')[1] for k in data if k.endswith('/steps.tsv')}
 check(arms==expected,('unexpected arms',arms^expected))
 allmeasures={a:measure(data,a,cutoff) for a in sorted(arms)}
 m=[allmeasures[k] for k in LABELS]
 # Check the experiment's nominal agent budgets independently of the text of the paper.
 tt=data['hunt/op126-v2-hard/task.toml'].decode()
 limits=[int(float(re.search(r'(?m)^timeout_sec\s*=\s*(\d+(?:\.\d+)?)',x).group(1))) for x in tt.split('[steps.agent]')[1:]]
 check(len(limits)==525 and min(limits)==24 and max(limits)==480,'task variant or missing agent limits')
 history=rows(data['data/zero_history/op126_v2.tsv'])
 check(len(history)==525 and all(x['step']=='s%04d'%j and x['reward_real']=='1.0' for j,x in enumerate(history,1)),'history mismatch')
 unaffected=[x['step'] for x in history if x['reward_offw']=='1.0']
 check(unaffected==['s%04d'%j for j in range(26,526,25)],('unexpected module boundary',unaffected))
 check(sum(x['reward_offw']=='0.0' for x in history)==504,'dependency count')
 # Recompute primary scores using an independent longest-all-pass prefix and sum the raw meter columns again.
 for v in m:
  a=v['arm']; base='data/'+a
  g=a.startswith('gem_')
  raw=[l.split('\t') for l in data[base+'/steps.tsv'].decode().splitlines() if l.strip()]
  h=raw.pop(0); reward=h.index('reward'); stamp=h.index('end_utc' if g else 'reward_utc')
  check(all(len(line)>max(reward,stamp) for line in raw), (a, "incomplete TSV row"))
  rr=[l for l in raw if l[reward] in ('1.0','0.0','1','0') and l[stamp]<=cutoff]
  wins={int(l[0][1:]) for l in rr if float(l[reward])==1}
  check(v['score']==min(set(range(1,527))-wins)-1,('independent score',a))
  spans=sorted(float(l[h.index('wall_s' if g else 'step_wall_s')]) for l in rr[:v['graded']])
  check(abs(v['sec']-(spans[(len(spans)-1)//2]+spans[len(spans)//2])/2)<.001,('independent median',a))
  if g:
   tr=[l.split('\t') for l in data[base+'/tokens.tsv'].decode().splitlines() if l.strip()]
   th=tr.pop(0)
   total=sum(int(l[th.index("total")])+int(l[th.index("cache_read")]) for l in tr if int(l[0][1:])<=v['token_steps'])
  else:
   total=sum(sum(int(l[h.index(k)]) for l in rr[:v['token_steps']]) for k in ['out_tok','in_tok','helper_out_tok','helper_in_tok'])
  check(total==v['total'],('independent total',a))
 matched={}
 for ver in ('62','63'):
  p=allmeasures['cx'+ver+'nu_nl'];q=allmeasures['cx'+ver+'u_nl']
  n=200
  check(min(p['score'],q['score'],p['token_steps'],q['token_steps'])>=n,'common 200 not attained')
  matched[ver]=[[sum(item['counts'][:n]),round(math.fsum(item['times'][:n]),1)] for item in [p,q]]
 summary={'cutoff':cutoff,'source':sha(Path(source).read_bytes()),'origin':meta,'runs':m,'limits':limits,'matched':matched,
   'exclusions':{k:allmeasures[k]['score'] for k in sorted(CUT)}}
 return summary
def compact(c):
 for v in c['runs']:
  print(v['arm'],v['score'],v['graded'],v['event'],v['sec'],round(v['total']/1e6,2),round(v['average']/1e3,1),v['token_steps'],'net',v['netprobe'],'cpu',v['samples'],v['cpu_median'],v['peak_mib'])
 for group in [False,True,None]:
  z=[x for x in c['runs'] if group==None or group==x['day']]
  print('day',group,len(z),sum(x['score'] for x in z),sum(x['graded'] for x in z),sum(x['total'] for x in z))
 print(c['matched'],c['exclusions'])
 print('limits',[(i+1,c['limits'][i]) for i in [41,141,144]])
if __name__=='__main__':
 v=analyse(sys.argv[1],sys.argv[2])
 compact(v)
 if len(sys.argv)>3:
  with open(sys.argv[3],'x',encoding='utf-8') as f:json.dump(v,f,sort_keys=True)
