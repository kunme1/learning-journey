"""Independent factorial checks and refusal of contaminated comparisons."""
from pathlib import Path
import unittest,itertools,json,math,random,copy
import counter,studio

class Tests(unittest.TestCase):
    def test_formula(self):
        rng=random.Random(831)
        for n in range(1,7):
            v=[[rng.randint(-3000,3000) for _ in range(2**n)] for _ in range(2)]
            z=counter.partition(list(range(n)),v)
            for idx,arr in enumerate(v):
                s=[0]*n
                for permutation in itertools.permutations(range(n)):
                    mask=0
                    for i in permutation:
                        new=mask|1<<i
                        s[i]+=arr[new]-arr[mask]
                        mask=new
                for i,x in enumerate(s):
                    self.assertAlmostEqual(z['byBuyer'][i][('underA','underB')[idx]],x/math.factorial(n))
            self.assertAlmostEqual(sum(z['average']),z['total'])
            self.assertAlmostEqual(z['early'][1]-z['late'][1],z['interaction'])
    def test_negative(self):
        with self.assertRaises(ValueError):counter.partition(['b'],[[1],[1]])
    def test_reversed(self):
        a,b=[studio.decode(json.loads((Path(__file__).resolve().parent/'examples'/(x+'.json')).read_text())) for x in ['8d09c95e7ca9c417','dc274e7c2ea3bb62']]
        backup=copy.deepcopy((a,b))
        first,later=counter.diagnose(a,b,studio.common(a,b))
        self.assertTrue(first['ok'])
        self.assertFalse(later['ok'])
        other=counter.diagnose(b,a,studio.common(b,a))[0]
        self.assertEqual(first['replays'],8)
        self.assertAlmostEqual(first['metrics']['gap']['total'],-8.372093023255815)
        self.assertEqual(first['metrics']['gap']['average'][1],0)
        for k,m in first['metrics'].items():
            self.assertAlmostEqual(m['total'],-other['metrics'][k]['total'])
            self.assertAlmostEqual(m['average'][1],-other['metrics'][k]['average'][1])
        self.assertEqual((a,b),backup)
        b['changes'][0]['patch']['rate']=19
        self.assertFalse(counter.diagnose(a,b,studio.common(a,b))[0]['ok'])
        b=backup[1]
        b['events'][9]['ledger']['profit']+=1
        self.assertFalse(counter.diagnose(a,b,studio.common(a,b))[0]['ok'])
if __name__=='__main__':unittest.main()
