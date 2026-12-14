import subprocess
import unittest

class Protocol(unittest.TestCase):
    def check_frames(self, frames, expected):
        out = subprocess.check_output(["build/servo.exe"], input="".join(frames), text=True)
        hello, *rows = out.splitlines()
        self.assertEqual(hello,"FB1 windows")
        self.assertEqual([r.split()[0] for r in rows],expected)
        for row in rows:
            status,seq,obs,apply,a,b,sat,*rest=row.split()
            self.assertLessEqual(abs(float(a)),9)
            self.assertLessEqual(abs(float(b)),3)
            if status != "ok":
                self.assertEqual((float(a),float(b)),(0,0))
        return rows

    def test_parser(self):
        base="FB1 1 0 0 0 1 0 0 0 0 2"
        self.check_frames([s+"\n" for s in ["",base+" extra",base[:-1]+"nan",base[:-1]+"1e999",
            base+"\0",base+" "*300,base.replace("FB1","FB2"),base[:-1],"FB1 2.5 0 0 0 1 0 0 0 0 2"]]+[base],
            ["format"]*10)

    def test_age_and_order(self):
        frames=["1 0 4000 8000","1 8000 8000 12000","2 0 9000 12000","2 10000 11000 16000",
                "2 17000 16000 16000","2 16000 17000 16000","2 16000 16000 16000"]
        self.check_frames(["FB1 "+x+" 0 0 0 0 0 2\n" for x in frames],
            ["ok","sequence","expired","expired","future","future","ok"])

    def test_bounds(self):
        rows=self.check_frames(["FB1 1 0 0 0 0 "+x+" 2\n" for x in ["3 0 0 0","0 0 0 16","-2 -2 -14 -14"]],
                               ["range","range","ok"])
        self.assertNotEqual(rows[-1].split()[6],"0")

if __name__=="__main__":
    unittest.main()
