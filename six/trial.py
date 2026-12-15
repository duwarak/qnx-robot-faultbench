"""No device drivers. A shared six-drive simulation with engine-specific pose and token dynamics."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import csv,json,math,random,sys,subprocess,time
from math import cos,sin,atan2,acos,hypot,dist
from pathlib import Path
from model import ROOT,PICK,GOAL,generate
DT=.01
N=700
WEIGHTS=json.loads(Path("six/results/predictor.json").read_text())["weights"]
LIMITS=[6,9,5,1.2,1,.6]
INERTIA=[.21,.28,.14,.035,.032,.018]
def clamp(x,c):
    return max(-c,min(c,x))

def path(i):
    # Millisecond-aligned quintic segments. Wrist roll returns to zero for pickup and placement.
    knots=[(0,-.16,.17),(55,-.16,.17),(155,-.16,.023),(220,-.16,.023),
           (315,-.16,.17),(465,.16,.17),(565,.16,.023),(625,.16,.023),(699,.16,.14)]
    for (a,y0,z0),(b,y1,z1) in zip(knots,knots[1:]):
        if i<=b:
            u=(i-a)/(b-a)
            k=u**3*(10+u*(-15+6*u))
            y=y0+k*(y1-y0)
            z=z0+k*(z1-z0)
            break
    r=hypot(.435,y)
    d=.435-(z+.18)
    yaw=atan2(y,.435)
    elbow=acos((r*r+d*d-.34**2-.30**2)/(2*.34*.30))
    shoulder=atan2(d,r)-atan2(.30*sin(elbow),.34+.30*cos(elbow))
    roll=.10*sin(math.pi*(i-315)/150)**2 if 315<i<465 else 0
    return [yaw,shoulder,elbow,roll,-shoulder-elbow,-yaw]

def tip(q):
    a,b,c,d,e,f=q
    h=b+c
    r=.34*cos(b)+.30*cos(h)-.18*(cos(h)*sin(e)+sin(h)*cos(d)*cos(e))
    y=.18*sin(d)*cos(e)
    return (r*cos(a)-y*sin(a),r*sin(a)+y*cos(a),
            .435-.34*sin(b)-.30*sin(h)-.18*(-sin(h)*sin(e)+cos(h)*cos(d)*cos(e)))

class MJ:
    def __init__(self):
        import mujoco as m
        self.m=m
        self.model=m.MjModel.from_xml_path(str(ROOT/"transfer.xml"))
        self.data=m.MjData(self.model)
    def reset(self):
        self.m.mj_resetData(self.model,self.data)
    def step(self,q,gap):
        d=self.data
        for _ in range(5):
            d.qpos[:8]=q+[gap,gap]
            d.qvel[:8]=0
            self.m.mj_step(self.model,d)
        d.qpos[:8]=q+[gap,gap]
        d.qvel[:8]=0
        self.m.mj_forward(self.model,d)
        return tuple(d.site("tcp").xpos),tuple(d.qpos[8:11]),gap
    def hold(self,x):
        self.data.qpos[8:11]=x
        self.data.qvel[8:]=0
    def close(self):pass

class WB:
    def __init__(self):
        w=Path(os.getenv("WEBOTS_HOME",Path.home()/"Webots-Industrial-Cell/Webots"))
        os.environ["WEBOTS_HOME"]=str(w)
        os.environ["WEBOTS_CONTROLLER_URL"]="tcp://127.0.0.1:12879/faultbench"
        b=w/"msys64/ucrt64/bin"
        os.environ["PATH"]=str(b)+os.pathsep+os.environ["PATH"]
        sys.path.insert(0,str(w/"lib/controller/python"))
        self.dll=os.add_dll_directory(str(b))
        from controller import Supervisor
        self.proc=subprocess.Popen([b/"webots.exe","--mode=fast","--batch","--port=12879",(ROOT/"transfer.wbt").resolve()])
        time.sleep(3)
        if self.proc.poll() is not None:raise RuntimeError("Webots launch failed")
        self.r=Supervisor()
        self.m=[self.r.getFromDef(f"HINGE{i}") for i in range(6)]
        self.f=[self.r.getFromDef(f"SLIDE{i}") for i in range(2)]
        self.g=self.r.getDevice("gap0")
        self.g.enable(10)
        self.end=self.r.getFromDef("L5")
        self.token=self.r.getFromDef("TOKEN")
    def reset(self):
        self.token.getField("rotation").setSFRotation([0.,0.,1.,0.])
        self.hold([.435,-.16,.020])
        for _ in range(4): self.step(path(0),.017)
    def hold(self,x):
        self.token.getField("translation").setSFVec3f(list(x))
        self.token.resetPhysics()
    def step(self,q,gap):
        for m,v in zip(self.m,q): m.setJointPosition(float(v))
        for m in self.f:m.setJointPosition(gap)
        if self.r.step(10)<0:raise RuntimeError("Webots stopped")
        p=self.end.getPosition()
        a=self.end.getOrientation()
        return tuple(p[j]-.18*a[j*3+2] for j in range(3)),tuple(self.token.getPosition()),self.g.getValue()
    def close(self):self.r.simulationQuit(0)

def config(seed,case):
    rng=random.Random(seed)
    if case=="nominal":return (1.,.04,.08,0.,0,0.)
    h=case=="severe"
    return (rng.uniform(.10,.22) if h else rng.uniform(.4,.75),rng.uniform(.08,.24),
            rng.uniform(.12,.42),rng.uniform(.0002,.0012),2 if h else 1,.16 if h else .04)

def run(plant,engine,seed,case,mode,writer,film=False):
    plant.reset()
    rng=random.Random(seed+100)
    strength,payload,friction,noise,lag,pdrop=config(seed,case)
    q=path(0)
    v=[0.]*6
    obs=[]
    gain=1.
    carrying=picked=released=False
    release=[0.,0.,0.]
    errors=[]
    rejected=clips=0
    fk=0.
    for i in range(N):
        ref=path(i)
        old=path(max(0,i-1))
        obs.append([x+rng.gauss(0,noise) for x in q])
        drop=rng.random()<pdrop
        age=4 if drop else min(i,lag)
        j=max(0,i-age)
        pred=obs[j].copy()
        if mode!="baseline" and age==1 and j>=4:
            for k in range(6):
                pred[k]+=clamp(sum(w*(obs[j][k]-obs[j-l-1][k]) for l,w in enumerate(WEIGHTS)),.045)
        e=[a-b for a,b in zip(ref,pred)]
        if mode=="bounded" and age<=2:
            gain=min(1.85,max(1,gain+DT*(20*max(0,max(map(abs,e))-.006)-.3*(gain-1))))
        u=[]
        rejected+=age>2
        for k in range(6):
            # Commanded torque in an uncoupled, gravity-compensated drive model.
            acc=256*e[k]+28*((ref[k]-old[k])/DT-v[k])
            torque=0. if age>2 else gain*INERTIA[k]*acc
            u.append(clamp(torque,LIMITS[k]))
            clips+=u[-1]!=torque
            actual=u[-1]*(strength if k in (0,1,2) else 1)
            mass=INERTIA[k]+(payload*(.22 if k<3 else .007) if carrying else 0)
            v[k]=clamp(v[k]+DT*(actual-friction*v[k])/mass,3.)
            q[k]+=v[k]*DT
        gap=.017*(1-min(1,max(0,(i-165)/25))+min(1,max(0,(i-575)/25)))
        xyz,token,jaw=plant.step(q,gap)
        fk=max(fk,dist(xyz,tip(q)))
        if 180<=i<=212 and not picked and jaw<.002 and dist(xyz,token)<.016:
            picked=carrying=True
        if carrying:
            plant.hold(xyz)
            token=xyz
            if i>=580 and jaw>.007:
                release=list(xyz)
                carrying=False
                released=True
        errors.append(1000*dist(xyz,tip(ref)))
        if film and i%5==0:
            plant.r.exportImage(str((ROOT/f"{mode}-{i:03}.png").resolve()),100)
        writer.writerow([engine,seed,case,mode,i,age*10,int(age>2),gain,*q,*u,jaw,*xyz,*token,int(carrying),errors[-1]])
    miss=1000*hypot(token[0]-GOAL[0],token[1]-GOAL[1])
    return dict(engine=engine,seed=seed,case=case,mode=mode,authority=strength,payload_kg=payload,
        damping=friction,noise_rad=noise,lag_ms=lag*10,p_drop=pdrop,rejected=rejected,clipped_axes=clips,
        picked=int(picked),released=int(released),success=int(released and miss<=25 and abs(token[2]-.018)<.01),
        miss_mm=round(miss,4),rmse_mm=round(math.sqrt(sum(x*x for x in errors)/N),4),
        fk_max_mm=round(fk*1000,4),release_x=release[0],release_y=release[1],release_z=release[2])

def main():
    generate()
    engine=sys.argv[1]
    assert engine in ("webots","mujoco")
    quick="--test" in sys.argv
    plant=WB() if engine=="webots" else MJ()
    try:
        with (ROOT/(engine+".csv")).open("w",newline="") as f:
            writer=csv.writer(f)
            writer.writerow("engine seed case mode tick age_ms rejected gain q0 q1 q2 q3 q4 q5 u0 u1 u2 u3 u4 u5 jaw x y z ox oy oz held error_mm".split())
            results=[]
            for seed in ([7] if quick else [31,47,73]):
                for case in (["disturbed"] if quick else ["nominal","disturbed","severe"]):
                    for mode in ["baseline","predict","bounded"]:
                        capture=engine=="webots" and seed in (7,31) and case=="disturbed" and mode!="predict"
                        r=run(plant,engine,seed,case,mode,writer,capture)
                        print(engine,seed,case,mode,r["success"],r["rmse_mm"],r["miss_mm"],r["fk_max_mm"],flush=True)
                        results.append(r)
        with (ROOT/(engine+"-scores.csv")).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=results[0].keys())
            w.writeheader()
            w.writerows(results)
    finally:plant.close()
if __name__=="__main__":main()
