from pathlib import Path
from measure import analyse,measure,rows,sha,tokens,LABELS,CUT
from zipfile import ZipFile
import collections
import unittest
import csv,io
CUTOFF='2026-12-14T16:55:00Z'
A="source01.zip"
with ZipFile(A) as z:D={n:z.read(n) for n in z.namelist()}
def modify(arm,row,k,value,fn='steps.tsv'):
 path='data/'+arm+'/'+fn
 r=rows(D[path])
 if value is None:del r[row]
 else:r[row][k]=value
 out=io.StringIO()
 w=csv.DictWriter(out,delimiter='\t',fieldnames=r[0])
 w.writeheader();w.writerows(r)
 return dict(D,**{path:out.getvalue().encode()})
class Bench(unittest.TestCase):
 def test_score(self):
  c=analyse(A,CUTOFF); self.assertEqual(len(c['runs']),20);self.assertEqual(len(c['exclusions']),4)
  self.assertEqual([sum(x['score'] for x in c['runs'] if x['day']==b) for b in [False,True]],[456,1091])
  self.assertEqual(sum(x['graded'] for x in c['runs']),1557)
 def test_carbon_after_miss_excluded(self):
  c=measure(D,'gem_best_raw',CUTOFF);self.assertEqual([c[k] for k in ['score','graded','token_steps','total_rows']],[11,12,12,29])
  d=measure(modify('gem_best_raw',12,'reward','1.0'),'gem_best_raw',CUTOFF)
  self.assertEqual(c['score'],d['score']); self.assertEqual(c['total'],d['total'])
 def test_missing_suffix(self):
  c=measure(D,'gem_neonhigh_raw',CUTOFF)
  self.assertEqual((c['score'],c['token_steps']),(39,34));self.assertEqual(c['average'],c['total']/34)
 def test_unreported_helper(self):
  with self.assertRaises(ValueError):measure(modify('cx63u',30,'helper_out_tok',''),'cx63u',CUTOFF)
 def test_duplicate(self):
  with self.assertRaises(ValueError):measure(modify('cx63u',4,'step','s0004'),'cx63u',CUTOFF)
 def test_missing(self):
  with self.assertRaises(ValueError):measure(modify('cx63u',4,'step',None),'cx63u',CUTOFF)
 def test_gem_attempt_missing(self):
  with self.assertRaises(ValueError):measure(modify('gem_neonhigh_raw',1,'status',None,'tokens.tsv'),'gem_neonhigh_raw',CUTOFF)
 def test_incomplete_counters(self):
  self.assertIsNone(tokens(dict(input='100',output='50',cache_read=''),True))
 def test_gem_no_double_count_thinking(self):
  self.assertEqual(tokens(dict(input='100',output='50',thinking='30',cache_read='300',total='150'),True),450)
 def test_bad_total(self):
  with self.assertRaises(ValueError):tokens(dict(input='100',output='50',thinking='30',cache_read='300',total='450'),True)
 def test_helpers_count_once(self):
  self.assertEqual(tokens(dict(in_tok='100',cached_tok='80',reasoning_tok='10',out_tok='20',helper_in_tok='60',helper_out_tok='15'),False),195)
 def test_machinestop(self):
  with self.assertRaises(ValueError):measure(modify('cx63u',141,'exception','RuntimeError'),'cx63u',CUTOFF)
 def test_no_silent_zero(self):
  with self.assertRaises(ValueError):measure(modify('cx63u',2,'reward','NA'),'cx63u',CUTOFF)
 def test_finite(self):
  with self.assertRaises(ValueError):measure(modify('cx63u',5,'step_wall_s','Infinity'),'cx63u',CUTOFF)
if __name__=="__main__":unittest.main()
