"""Run from the repository root using phantom.cmd."""
import csv
import math
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bench import DT, N, ON, SEEDS, Webots, Mujoco, exchange

CASES=["nominal","weak","latency","stale","conflict"]
ROOT=Path("build/phantom")
FIELDS=("engine seed case mode seq obs_us apply_us now_us status compute_us rtt_us sat gain rate "
        "q1 q2 v1 v2 u1 u2 tau1 tau2 target_x target_y x y fk_delta_mm clearance_mm error_mm").split()

def xy(a,b):
    return (.45*math.cos(a)+.35*math.cos(a+b),.45*math.sin(a)+.35*math.sin(a+b))

def aim(w,i,conflict):
    k=(1-math.cos(w*i*DT))*(4/3 if conflict else 1)
    return xy(.42*k,-.36*k)

class Board(Webots):
    def __init__(self):
        super().__init__("worlds/phantom.wbt")
        self.goal=self.r.getFromDef("TARGET").getField("translation")
        self.b=self.r.getFromDef("B")

    def endpoint(self):
        p=self.b.getPosition()
        a=self.b.getOrientation()
        return (p[0]+.35*a[0],p[1]+.35*a[3])

class Check(Mujoco):
    def endpoint(self):
        self.mj.mj_kinematics(self.m,self.d)
        p=self.d.body("B")
        return (float(p.xpos[0]+.35*p.xmat[0]),float(p.xpos[1]+.35*p.xmat[3]))

def run(sim,engine,writer,seed,case,mode,test):
    sim.reset()
    history=[]
    conflict=case=="conflict"
    w=SEEDS[seed]
    if engine=="webots":
        sim.goal.setSFVec3f([.8,0,.03])
    with subprocess.Popen(["build/marker.exe"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p:
        assert p.stdout.readline().strip()=="FB1 windows"
        for i in range(N):
            now=i*4000
            q=sim.read()
            prev=history[-1][0] if history else q
            v=[(a-b)/DT for a,b in zip(q,prev)]
            history.append((q,v))
            x,y=sim.endpoint()
            delta=1000*math.dist(xy(*q),(x,y))
            assert delta<1,(engine,i,q,x,y,delta)
            target=aim(w,i,conflict)
            err=1000*math.dist(target,(x,y))
            gap=410-1000*y
            lag={"latency":2,"stale":4}.get(case,0) if i>=ON and (i+seed)%50<8 else 0
            obs=now-lag*4000
            pose,vel=history[i-lag]
            msg=" ".join(map(str,["FB1",i,obs,now,now,mode+2*int(conflict),*pose,*vel,w]))
            status,us,rtt,sat,gain,rate,_,u=exchange(p,msg,i,obs,now,now)
            assert status=="ok" or u==[0.,0.]
            tau=[a*(.5 if case=="weak" and i>=ON else 1) for a in u]
            writer.writerow([engine,seed,case,mode,i,obs,now,now,status,us,rtt,sat,gain,rate,
                             *q,*v,*u,*tau,*target,x,y,delta,gap,err])
            if engine=="webots":
                if conflict and seed==(101 if test else 211) and i%10==0 and (not test or i in (0,750)):
                    sim.r.exportImage(str((ROOT/f"{mode}-{i:04}.png").resolve()),100)
                sim.goal.setSFVec3f([*aim(w,i+1,conflict),.03])
            sim.advance(tau)
            if engine=="mujoco2":
                sim.advance(tau)
        p.stdin.close()
        assert p.wait(timeout=5)==0

def main():
    test="--test" in sys.argv
    engines=["webots"] if sys.argv[1]=="webots" else ["mujoco","mujoco2"]
    for e in engines:
        sim=Board() if e=="webots" else Check()
        if e=="mujoco2":
            sim.m.opt.timestep=.002
        try:
            file=ROOT/(e+("-test" if test else "")+".csv")
            with file.open("w",newline="") as f:
                writer=csv.writer(f)
                writer.writerow(FIELDS)
                for seed in ([101] if test else [211,307]):
                    for case in CASES:
                        for mode in (0,1):
                            print(e,seed,case,mode,flush=True)
                            run(sim,e,writer,seed,case,mode,test)
        finally:
            sim.close()
if __name__=="__main__":
    main()
