"""Regression tests for OP126. All measurements come from archived data."""
import unittest
from pathlib import Path
from copy import deepcopy
from verify_tables import load, validate, classify


class StopReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables=load(Path(__file__).resolve().parent)

    def test_good(self):
        self.assertEqual(validate(*self.tables)['consecutive'],2153)

    def test_order_independence(self):
        tables=deepcopy(self.tables)
        for t in tables[:4]:
            t.reverse()
        tables[4]['runs'].reverse()
        self.assertEqual(validate(*tables)['metered'],2163)

    def test_clock(self):
        tests=[
            ('','ungraded'),
            ('2026-12-14T21:33:40+00:00','before'),
            ('2026-12-14T21:33:41+00:00','uncertain'),
            ('2026-12-14T21:33:41.896+00:00','late'),
            ('2026-12-14T23:34:01+02:00','late'),
        ]
        for stamp,phase in tests:
            self.assertEqual(classify(stamp),phase)
        with self.assertRaises(ValueError):
            classify('2026-12-14T21:30:00')

    def bad(self,f):
        t=deepcopy(self.tables)
        f(*t)
        with self.assertRaises(ValueError):
            validate(*t)

    def test_late_positive(self):
        def add_after_stop(t,d,u,h,s):
            r,=[r for r in d if r['phase']=='late' and r['reward']=='1']
            r['phase']='before'
        self.bad(add_after_stop)

    def test_gap(self):
        def skip_first(t,d,u,h,s):
            r=next(v for v in d if v['arm']=='cx62nu_nl' and v['step']=='1')
            r['step']='525'
        self.bad(skip_first)

    def test_interior_zero(self):
        def toggle(t,d,u,h,s):
            next(x for x in d if x['arm']=='cx62u_nl' and x['step']=='311')['reward']='0'
        self.bad(toggle)

    def test_duplicate(self):
        self.bad(lambda t,d,u,h,s:u.__setitem__(-1,u[0]))

    def test_hide_timeout(self):
        def mutate(t,d,u,h,s):
            v=next(x for x in d if x['arm']=='cx63u' and x['step']=='41')
            v['exception']=''
        self.bad(mutate)

    def test_missing_gemini_retry(self):
        def alter(t,d,u,h,s):
            next(x for x in u if x['arm']=='gem_neonhigh' and x['step']=='35')['reported_tokens']='1000'
        self.bad(alter)

    def test_ratio(self):
        self.bad(lambda t,d,u,h,s:s['matched']['63-333'].__setitem__(4,2.0))

    def test_trailing_quota(self):
        def append(t,d,u,h,s):
            u.append(dict(u[-1],arm='cl_opus55m_nl',step='40',grade='0'))
        self.bad(append)

    def test_swapped_meter(self):
        def mutate(t,d,u,h,s):
            x=next(x for x in h if int(x['helper'])>0)
            x['helper']='0'
        self.bad(mutate)

    def test_summary_changed(self):
        self.bad(lambda t,d,u,h,s:s['runs'][0].update(score=525))

    def test_time(self):
        self.bad(lambda t,d,u,h,s:u[10].update(wall_seconds='0.01'))

    def test_role_count(self):
        def mutate(t,d,u,h,s):
            x=next(v for v in h if int(v['helper'])>0)
            x['main'],x['helper']=x['total'],'0'
        self.bad(mutate)


if __name__=='__main__':
    unittest.main()
