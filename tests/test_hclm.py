import unittest
from hclm import *
class Mechanism(unittest.TestCase):
    def test_derivatives(self):
        for j in range(2):
            shift=[0.,0.]; shift[j]=1e-6
            plus,minus=state(add(INITIAL,shift)),state(sub(INITIAL,shift))
            for val,grad in [("loss","g"),("entropy","h"),("risk","k")]:
                self.assertAlmostEqual((plus[val]-minus[val])/2e-6,state(INITIAL)[grad][j],places=7)
    def test_disk_projection(self):
        self.assertAlmostEqual(project((2.,0.),[],1)[0],1)
        self.assertEqual(project((0.,0.),[((1.,0.),-2.,"a")],1),None)
        u=project((2.,2.),[((1.,0.),.25,"a"),((0.,1.),.3,"b")],1)
        self.assertAlmostEqual(u[0],.25)
        self.assertAlmostEqual(u[1],.3)
    def test_observable_conflict(self):
        self.assertEqual(scalar_interval((1,0),(-1,2),(-1,2),.5,0,1),(.2,.5,True))
        self.assertEqual(scalar_interval((1,0),(-1,2),(-1,0),.5,0,1),(1.,.5,False))
    def test_accepted_updates(self):
        s=Spec()
        prev=INITIAL
        accepted=0
        for _ in range(60):
            e=advance(prev,s)
            if e["status"]=="accepted":
                accepted+=1
                self.assertGreaterEqual(min(e["slack"].values()),-1e-9)
                self.assertLessEqual(e["risk"],s.cap+1e-9)
                self.assertLessEqual(e["loss"],state(prev)["loss"]+1e-9)
                self.assertLessEqual(e["entropy"],state(prev)["entropy"]+1e-9)
                self.assertLessEqual(norm(e["u"]),s.budget+1e-9)
            else: self.assertEqual(e["theta"],prev)
            prev=e["theta"]
        self.assertGreater(accepted,0)
    def test_pause(self):
        self.assertEqual(advance(INITIAL,Spec(authorized=False))["theta"],INITIAL)
    def test_axis(self):
        u=project((.5,.5),[((1.,1.),.2,"row")],1,"y")
        self.assertEqual(u,(0.,.2))
    def test_initial_risk(self):
        self.assertEqual(advance(INITIAL,Spec(cap=.001))["status"],"initial risk exceeds cap")
if __name__=="__main__": unittest.main()
