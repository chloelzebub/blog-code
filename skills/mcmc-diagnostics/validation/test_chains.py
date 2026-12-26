from pathlib import Path
import sys, tempfile, unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import chains


class Checks(unittest.TestCase):
    def setUp(self):
        self.x=np.random.default_rng(44).normal(size=(4,2001))

    def test_scale(self):
        self.assertFalse(chains.diagnose(self.x)["hold"])
        y=self.x.copy()
        y[:2]*=4
        r=chains.diagnose(y,prior_sd=1)
        self.assertLess(r['rank_rhat'],1.01)
        self.assertGreater(r['folded_rhat'],1.1)
        self.assertLess(r['contraction'],0)
        self.assertTrue(r['hold'])
        self.assertEqual(r['split_draws'],8000)

    def test_sticky(self):
        s=chains.diagnose(np.repeat(self.x[:,:40],50,axis=1))
        self.assertLess(s['bulk_ess'],400)
        self.assertLess(s['tail_ess'],400)
        self.assertTrue(s['hold'])

    def test_unsafe(self):
        self.assertTrue(chains.diagnose(self.x,divergences=1)['hold'])
        self.assertTrue(chains.diagnose(np.ones((4,100)))['hold'])
        self.x[0]=0
        self.assertTrue(chains.diagnose(self.x)['hold'])
        self.x[1,2]=np.nan
        with self.assertRaises(ValueError):
            chains.diagnose(self.x)

    def test_import(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,'input.csv')
            p.write_text("chain,draw,y\na,2,4\na,1,3\nb,1,2\nb,2,5\n")
            np.testing.assert_equal(chains.load_csv(p)['y'],[[3,4],[2,5]])
            for extra in ['a,1,3','b,3,8']:
                p.write_text('chain,draw,y\na,1,3\n'+extra+'\n')
                with self.assertRaises(ValueError):
                    chains.load_csv(p)


if __name__=='__main__':
    unittest.main()
