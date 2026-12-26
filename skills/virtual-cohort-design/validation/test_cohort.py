from pathlib import Path
import sys,unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort import draw,describe,evaluate,quantile


class Checks(unittest.TestCase):
    def test_draw(self):
        args=([2,4],[.1,.4],[[1,.65],[.65,1]],19)
        for method in ['random','lhs','sobol','halton']:
            x=draw(4096,*args,method=method)
            np.testing.assert_equal(draw(4096,*args,method=method),x)
            r=describe(x)
            self.assertAlmostEqual(r['log_corr'][0][1],.65,delta=.06)
            np.testing.assert_allclose(r['log_sd'],[.1,.4],atol=.025)

    def test_singular(self):
        x=draw(50,[1,1],[1,1],[[1,-1],[-1,1]],12)
        np.testing.assert_allclose(x.prod(axis=1),1)
        for c in [[[1,2],[2,1]],[[1,1],[0,1]],[[1,0],[0,.5]]]:
            with self.assertRaises(ValueError):
                draw(20,[1,2],[.1,.1],c,42)

    def test_history(self):
        rows=[(i,g,t,v) for i,g,y in [('u','X',[10,6,6]),('v','X',[10,6,7]),
             ('w','Y',[20,13,15]),('q','Y',[20,np.nan,4]),('a','Y',[20,2])] for t,v in enumerate(y)]
        r=evaluate(reversed(rows),dict(X=.6,Y=.4))
        self.assertEqual(r['excluded'],['a','q'])
        self.assertAlmostEqual(r['ess'],1/.34)
        self.assertEqual((r['all_hits'],r['no_hits'],r['q90']),(.3,.4,15))
        self.assertEqual(quantile([1,2,3],[0,.9,.1],.9),2)
        for bad in [rows+rows[:1],rows+[('q','X',0,4)],rows[:6]]:
            with self.assertRaises(ValueError):
                evaluate(bad,dict(X=.6,Y=.4))


if __name__=='__main__':
    unittest.main()
