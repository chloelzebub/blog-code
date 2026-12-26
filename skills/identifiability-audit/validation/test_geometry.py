from pathlib import Path
import sys,unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from identifiability import geometry,profile


class Checks(unittest.TestCase):
    def test_weighting(self):
        r=geometry(lambda p:[p[0]**2, p[1]+2*p[0]],[2,3,4],[2,4],subsets=True)
        np.testing.assert_allclose(r['matrix'],[[4,0,0],[1,.75,0]],atol=1e-9)
        self.assertEqual((r['rank'],r['zero'],r['gamma']),(2,[2],np.inf))
        self.assertTrue(np.isfinite(r['subsets'][0]['gamma']))
        self.assertTrue(np.isinf(geometry(lambda p:[sum(p)],[1,1],[1])['gamma']))

    def test_refit(self):
        g=np.linspace(-3,3,13)
        r=profile(lambda p: (p[0]-p[1])**2+p[1]**2+25,[(-3,3)]*2,0,g,2)
        np.testing.assert_allclose(r['profile'],g*g/2,atol=1e-7)
        np.testing.assert_allclose(r['intervals'],[[-2,2]],atol=1e-6)

    def test_disjoint_and_clipped(self):
        g=np.linspace(-2,1,25)
        r=profile(lambda p:(p[0]**2-1)**2,[(-2,1)],0,g,.25)
        np.testing.assert_allclose(r['intervals'],[[-np.sqrt(1.5),-np.sqrt(.5)],[np.sqrt(.5),1]],atol=1e-6)
        self.assertEqual(r['clipped'],[[False,False],[False,True]])

    def test_guards(self):
        with self.assertRaises(ValueError):
            geometry(lambda p:p,[1,2],[1,0])
        with self.assertRaises(ValueError):
            profile(lambda p:np.nan,[(0,1)],0,[0,1])


if __name__=='__main__':
    unittest.main()
