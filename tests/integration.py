import unittest
import math
import csv

class TestPlant(unittest.TestCase):
    def test_smoke(self):
        engines=[]
        for e in ["webots","mujoco"]:
            with open(f"build/{e}.csv") as f:
                data=list(csv.DictReader(f))
            self.assertEqual(len(data),3000)
            self.assertTrue(all(r["status"]=="ok" for r in data))
            errors=[]
            for mode in [0,1]:
                block=[r for r in data if int(r["mode"])==mode and int(r["seq"])>=375]
                self.assertEqual(len(block),1125)
                self.assertTrue(all(abs(float(r["u1"]))<=9 and abs(float(r["u2"]))<=3 for r in block))
                errors.append(math.sqrt(sum((float(r["r"+j])-float(r["q"+j]))**2
                                            for r in block for j in "12")/2250))
            self.assertLess(errors[1],.8*errors[0])
            print(e,errors)
            engines.append(errors)
        for a,b in zip(*engines):
            self.assertLess(abs(a-b),.001)

if __name__=="__main__":
    unittest.main()
