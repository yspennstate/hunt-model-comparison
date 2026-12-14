import csv, glob, os, statistics as st, collections as C
walls = C.defaultdict(list); miss = C.defaultdict(list)
for p in glob.glob('data/*/steps.tsv'):
    a = p.split(os.sep)[-2] if os.sep in p else p.split('/')[-2]
    for r in csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'):
        if r['reward'] == 'pending': continue
        try: w = float(r['step_wall_s'])
        except: continue
        walls[r['step']].append(w)
        if r['reward'] != '1.0': miss[r['step']].append((a, (r.get('exception') or 'wrong')[:16]))
print('steps with misses:'); [print(' ', s, v) for s, v in sorted(miss.items())]
print('slowest median steps (>=3 arms):')
for s, v in sorted(((s, v) for s, v in walls.items() if len(v) >= 3), key=lambda x: -st.median(x[1]))[:12]:
    print(f'  {s} n={len(v)} median={st.median(v):.0f}s max={max(v):.0f}s')
