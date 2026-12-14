"""Lockstep simulation. The plant alone knows the fault."""
import argparse
import csv
import math
import os
import subprocess
import sys
import time
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"]="1"
DT=.004
N=1500
ON=375
SEEDS={101:2.1,211:2.45,307:2.8}
CASES=("healthy","half","severe","load","delay","dropout")
FIELDS=("seed case mode seq obs_us apply_us now_us status compute_us rtt_us sat gain rate "
        "q1 q2 v1 v2 r1 r2 g1 g2 u1 u2 plant1 plant2").split()

class Webots:
    def __init__(self,world="worlds/arm.wbt"):
        w=Path(os.getenv("WEBOTS_HOME",Path.home()/"Webots-Industrial-Cell/Webots"))
        os.environ["WEBOTS_HOME"]=str(w)
        os.environ["WEBOTS_CONTROLLER_URL"]="tcp://127.0.0.1:12874/faultbench"
        binpath=w/"msys64/ucrt64/bin"
        os.environ["PATH"]=str(binpath)+os.pathsep+os.environ["PATH"]
        sys.path.insert(0,str(w/"lib/controller/python"))
        self.dll=os.add_dll_directory(str(binpath))
        from controller import Supervisor
        self.p=subprocess.Popen([binpath/"webots.exe","--batch","--mode=fast","--port=12874",
                                 Path(world).resolve()])
        time.sleep(2)
        if self.p.poll() is not None:
            raise RuntimeError("Webots exited on launch")
        self.r=Supervisor()
        self.s=[self.r.getDevice(x) for x in ("q1","q2")]
        self.m=[self.r.getDevice(x) for x in ("m1","m2")]
        for s in self.s:
            s.enable(4)
        self.advance([0,0])

    def reset(self):
        for name in "AB":
            self.r.getFromDef(name).getParentNode().setJointPosition(0.0)
        self.r.simulationResetPhysics()
        for _ in range(3):
            self.advance([0,0])
        assert max(map(abs,self.read()))<1e-5, self.read()

    def advance(self,u):
        for m,x in zip(self.m,u):
            m.setTorque(float(x))
        if self.r.step(4)<0:
            raise RuntimeError("Simulation stopped")

    def read(self):
        return [x.getValue() for x in self.s]

    def close(self):
        self.r.simulationQuit(0)

class Mujoco:
    def __init__(self):
        import mujoco
        self.mj=mujoco
        self.m=mujoco.MjModel.from_xml_path("worlds/arm.xml")
        self.d=mujoco.MjData(self.m)

    def reset(self):
        self.mj.mj_resetData(self.m,self.d)

    def advance(self,u):
        self.d.ctrl[:]=u
        self.mj.mj_step(self.m,self.d)

    def read(self):
        return self.d.qpos.tolist()

    def close(self):
        pass

def reference(w,t):
    return [.54*(1-math.cos(w*t)),-.69*(1-math.cos(1.31*w*t))]

def exchange(p,msg,seq,obs,apply,now):
    start=time.perf_counter_ns()
    p.stdin.write(msg+"\n")
    p.stdin.flush()
    row=p.stdout.readline().split()
    rtt=(time.perf_counter_ns()-start)/1000
    status,s,o,a,x,y,sat,r1,r2,gain,rate,us=row
    u=[float(x),float(y)]
    if status=="ok" and ((int(s),int(o),int(a))!=(seq,obs,apply)
                         or not obs<=apply<=now or now-obs>8000 or now-apply>4000
                         or not 0<=float(us)<=4000 or not abs(u[0])<=9 or not abs(u[1])<=3):
        status="adapter"
    if status!="ok":
        u=[0.,0.]
    return status,float(us),rtt,int(sat),float(gain),float(rate),[float(r1),float(r2)],u

def run(sim,writer,seed,case,mode,args):
    sim.reset()
    speed=SEEDS[seed]*(1.7 if case=="severe" else 1)
    cmd=["build/servo.exe"] if not args.guest else [
        "ssh","-T","-o","BatchMode=yes","-o","StrictHostKeyChecking=yes",
        "-p",str(args.guest),"127.0.0.1","./servo.elf"]
    history=[]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p:
        hello=p.stdout.readline().strip()
        assert hello==("FB1 qnx" if args.guest else "FB1 windows"), hello
        for i in range(N):
            now=i*4000
            q=sim.read()
            prev=history[-1][0] if history else q
            v=[(a-b)/DT for a,b in zip(q,prev)]
            history.append((q,v))
            fault=i>=ON
            lag=4 if fault and case=="delay" and (i+seed)%50<8 else 0
            obs=now-lag*4000
            apply=obs
            if fault and case=="dropout" and (i+seed)%65<6:
                status,us,rtt,sat,gain,rate,g,u="drop",0,0,0,0,0,[0,0],[0,0]
            else:
                pose,vel=history[i-lag]
                msg=" ".join(map(str,["FB1",i,obs,apply,now,mode,*pose,*vel,speed]))
                status,us,rtt,sat,gain,rate,g,u=exchange(p,msg,i,obs,apply,now)
            plant=u.copy()
            if fault:
                if case=="half":
                    plant=[.5*x for x in u]
                if case=="load":
                    plant=[x-.5*x for x in u]
                if case=="severe":
                    plant=[.1*x for x in u]
            writer.writerow([seed,case,mode,i,obs,apply,now,status,us,rtt,sat,gain,rate,
                             *q,*v,*reference(speed,i*DT),*g,*u,*plant])
            if args.record and case=="half" and seed==211 and i%10==0:
                sim.r.exportImage(str(Path(f"build/{mode}-{i:04}.png").resolve()),100)
            sim.advance(plant)
        p.stdin.close()
        if p.wait(timeout=5):
            raise RuntimeError("Servo exit failure")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("engine",choices=["webots","mujoco"])
    parser.add_argument("--smoke",action="store_true")
    parser.add_argument("--record",action="store_true")
    parser.add_argument("--guest",type=int,help="Existing local SSH forward to QNX guest")
    a=parser.parse_args()
    if a.record and (a.engine!="webots" or a.smoke or a.guest):
        parser.error("record the full Windows Webots suite only")
    suffix="-guest" if a.guest else ""
    out=Path("build" if a.smoke else "results")/(a.engine+suffix+".csv")
    sim=Webots() if a.engine=="webots" else Mujoco()
    try:
        with out.with_suffix(".tmp").open("w",newline="") as f:
            writer=csv.writer(f)
            writer.writerow(FIELDS)
            for seed in ([101] if a.smoke else SEEDS):
                for case in (["half"] if a.smoke else CASES):
                    for mode in [0,1]:
                        print(a.engine,seed,case,mode,flush=True)
                        run(sim,writer,seed,case,mode,a)
        out.with_suffix(".tmp").replace(out)
    finally:
        sim.close()

if __name__=="__main__":
    main()
