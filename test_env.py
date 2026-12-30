import unittest,random
import numpy as np
from ir import *
import verify
from search import search,EXPANSIONS,EDGES
class TestIR(unittest.TestCase):
    def test_root_rewrites(self):
        rng=np.random.default_rng(77)
        checked=0
        for p in generate(5001,32):
            for width in (8,16):
                x=rng.integers(0,2**width,(32,4),dtype=np.uint32)
                expected=verify.run(p,width,x)
                for _,_,_,n in iter_actions(p):
                    self.assertTrue(np.array_equal(expected,verify.run(n,width,x)))
                    self.assertEqual(cost(n),verify.cost(n,width));checked+=1
        self.assertGreater(checked,1000)
    def test_negative(self):
        p=generate(5002,1)[0];x=np.zeros((2,4),dtype=np.uint32)
        n=(B('bxor',p[0],C(1)),*p[1:])
        self.assertFalse(np.array_equal(verify.run(p,8,x),verify.run(n,8,x)))
        with self.assertRaises(ValueError):verify.run((V(4),*p[1:]),8,x)
        with self.assertRaises(ValueError):verify.run((('add',V(1)),*p[1:]),8,x)
    def test_dag_sharing(self):
        e=B('mul',V(1),V(2));p=(e,e,e)
        self.assertEqual(cost(p),4);self.assertEqual(verify.cost(p,8),4)
        n=(S(V(0),e,e),e,e)
        self.assertEqual(cost(n),6)
    def test_exact_budget(self):
        for p in generate(5003,8):
            c,tr,expanded,edges=search(p);self.assertLessEqual(c,cost(p));self.assertLessEqual(expanded,EXPANSIONS);self.assertLessEqual(edges,EDGES)
if __name__=='__main__':unittest.main()
