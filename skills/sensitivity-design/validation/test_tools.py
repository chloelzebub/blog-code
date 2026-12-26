"""Known answers, deliberate faults and reproducibility. Run with Python and NumPy."""
from itertools import product
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import sensitivity as sa
import example


class Checks(unittest.TestCase):
    box = {"x": (-1,1), "y": (-1,1), "z": (0,1)}
    point = {"x": 0., "y": 0., "z": .5}

    @staticmethod
    def f(p):
        return p['x']*(1+p['y'])

    def test_exact_design(self):
        points = list(product((-1,1),repeat=3))
        a,b = zip(*product(points, repeat=2))
        rows = list(sa.design(a,b,self.box))
        for r in rows:
            r['value'] = self.f(r['inputs'])+1e6
        out = sa.archive(a,b,self.box,reversed(rows),independent=True)
        self.assertEqual(out['effects'],dict(x=dict(first=.5,total=1.),y=dict(first=0.,total=.5),
                                              z=dict(first=0.,total=0.)))

    def test_audit(self):
        rows = list(sa.design([[1,2,3]],[[4,5,6]],self.box))
        for r in rows:
            r['value'] = self.f(r['inputs'])
        bad = [dict(r) for r in rows[:-1]]
        bad[2]['inputs'] = dict(x=4,y=2,z=6)
        bad[3]['value'] += 1
        bad += [rows[0],dict(id="ghost")]
        errors = sa.audit(rows,bad)
        self.assertEqual(errors,{"A:0":["duplicate"],"C0:0":["inputs"],"C1:0":["output"],
                                 "C2:0":["missing"],"ghost":["unexpected"]})
        with self.assertRaises(ValueError):
            sa.archive([[1,2,3]],[[4,5,6]],self.box,bad,independent=True)

    def test_monte_carlo(self):
        opts = dict(n=8192,independent=True,seed=36,resamples=40)
        out = sa.sobol(self.f,self.box,**opts)
        self.assertEqual(out,sa.sobol(self.f,self.box,**opts))
        # Uniform inputs have variance 1/3 instead of 1 for a two-point input.
        for k, first, total in [('x',.75,1.),('y',0.,.25),('z',0.,0.)]:
            self.assertAlmostEqual(out['effects'][k]['first'], first, delta=.045)
            self.assertAlmostEqual(out['effects'][k]['total'], total, delta=.045)
        self.assertEqual(out["effects"]['z']['total_ci'],[0.,0.])
        self.assertGreater(out['contrasts'][0]['ci'][0],0)

    def test_morris(self):
        ans = sa.morris(lambda p: -3*p["x"]+p["y"], self.box)
        self.assertAlmostEqual(ans["effects"]["x"]["mu"],-6)
        self.assertAlmostEqual(ans["effects"]["x"]["mu_star"],6)
        self.assertEqual(ans["effects"]["z"]["sigma"],0)
        for path in ans["paths"]:
            changes = [k for l,r in zip(path,path[1:]) for k in self.box if l["inputs"][k]!=r["inputs"][k]]
            self.assertCountEqual(changes,self.box.keys())

    def test_local_and_reversals(self):
        ans = sa.local(example.model,example.bounds,example.point)
        self.assertAlmostEqual(ans['effects']['V']['refined'],0,places=6)
        self.assertLess(ans['effects']['V']['low_change'],0)
        self.assertLess(ans['effects']['V']['high_change'],0)
        scan = sa.scan(example.model,example.bounds,example.point,**example.scans[0])
        self.assertTrue(scan["nominal"]["passes"])
        self.assertEqual(len(scan['brackets']),2)
        for a,b in scan['brackets']:
            self.assertLessEqual(b['x']-a['x'],1e-8)
            self.assertNotEqual(a['passes'],b['passes'])
        tie = sa.scan(self.f,self.box,self.point,'x',0,rule='<')
        self.assertFalse(tie['nominal']['passes'])

    def test_guards(self):
        with self.assertRaisesRegex(ValueError,'constant'):
            sa.sobol(lambda p: .1,self.box,n=8,independent=True)
        with self.assertRaisesRegex(ValueError,'run A:0'):
            sa.sobol(lambda p: np.nan,self.box,n=8,independent=True)
        with self.assertRaises(ValueError):
            sa.sobol(self.f,self.box,independent=False)
        with self.assertRaises(ValueError):
            sa.indices([1,2],[2,3],dict(x=[2]),independent=True)
        with self.assertRaises(ValueError):
            sa.local(self.f,self.box,dict(self.point,x=1.))


if __name__=='__main__':
    unittest.main()
