"""Side-by-side actual Webots exports with a synchronized clearance trace."""
import csv
import subprocess
from statistics import mean
import imageio_ffmpeg as ff
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from trial import ROOT, Path

OUT=Path("phantom/results")
navy="#102338"
slate="#495f71"
warm="#b23e25"
cool="#007767"
paper="#f5f7f7"
colors=[warm,cool]
with (ROOT/"webots.csv").open() as f:
    rows=[[],[]]
    for r in csv.DictReader(f):
        if r["seed"]=="211" and r["case"]=="conflict":
            rows[int(r["mode"])].append(float(r["clearance_mm"]))
assert all(len(g)==1500 for g in rows)
with (OUT/"summary.csv").open() as f:
    summary=[r for r in csv.DictReader(f) if r["engine"]=="webots"]

def pair(case,key,avg=True):
    return [(mean if avg else sum)(float(r[key]) for r in summary if r["case"]==case and int(r["mode"])==m)
            for m in (0,1)]

@lru_cache(None)
def font(n,b):
    return ImageFont.truetype("arialbd.ttf" if b else "arial.ttf",n)
def txt(x,y,s,n=20,c=navy,b=False):
    d.text((x,y),s,font=font(n,b),fill=c)

def canvas():
    global pic,d
    pic=Image.new("RGB",(1280,800),paper)
    d=ImageDraw.Draw(pic)
    txt(40,24,"MARKER BENCH     /     WEBOTS    +    WINDOWS     /     NON-CLINICAL SIMULATION",17,slate,True)

def frame(i):
    canvas()
    txt(40,58,"What if the target crosses the red boundary?",37,navy,True)
    txt(1030,63,f"t = {i*.004:.2f} s",27,navy,True)
    txt(40,112,"Green ring = request      /      Yellow tip = marker      /      Red strip = exclusion zone",21,slate)
    txt(1000,114,"Seed 211   /   Half speed",18,slate)
    for m in [0,1]:
        x=40+m*610
        with Image.open(ROOT/f"{m}-{i:04}.png") as raw:
            w,h=raw.size
            a=round(.625*h)
            view=raw.crop((w//2-a,round(.16*h),w//2+a,round(.985*h))).resize((590,389),Image.Resampling.LANCZOS)
        pic.paste(view,(x,153))
        txt(x+10,162,["Baseline","Bounded travel"][m],22,"white",True)
        gap=rows[m][i]
        txt(x,556,("Inside zone" if gap<0 else "Clearance")+f"    {abs(gap):.1f} mm",23,colors[m],True)
    txt(40,608,"Marker clearance (mm)",19,navy,True)
    txt(830,608,"Baseline",19,warm,True)
    txt(1010,608,"Bounded travel",19,cool,True)
    def gy(g):
        return 742-g*.22
    d.rectangle((95,644,1230,742),fill="#e2ebef")
    d.rectangle((95,742,1230,760),fill="#ffdcd8")
    d.line((95,742,1230,742),fill=warm,width=1)
    for g in [400,0]:
        txt(42,gy(g)-10,str(g),16,slate)
    for m in [0,1]:
        if i:
            d.line([(95+j*1135/1500,gy(rows[m][j])) for j in range(i+1)],fill=colors[m],width=3)
    for j in range(7):
        txt(90+188*j,768,f"{j} s",15,slate)

def end():
    canvas()
    txt(40,72,"The cap trades tracking accuracy for clearance",40,navy,True)
    txt(40,142,"Held-out Webots runs    /    Seeds 211 and 307    /    4 ms per sample",23,slate)
    for x,label,col in [(42,"Metric",navy),(700,"Baseline",warm),(935,"Bounded",cool)]:
        txt(x,216,label,24,col,True)
    metrics=[("Half torque   /   RMSE (mm)","weak","rmse_mm"),("Conflicting request   /   incursions","conflict","episodes"),
             ("Conflicting request   /   RMSE (mm)","conflict","rmse_mm"),("Expired frames rejected","stale","expired")]
    for j,(label,case,key) in enumerate(metrics):
        y=280+80*j
        d.line((40,y-14,1230,y-14),fill="#c3d0d9",width=2)
        txt(42,y,label,26)
        avg=key=="rmse_mm"
        for m,val in enumerate(pair(case,key,avg)):
            txt(700+m*235,y,f"{val:.2f}" if avg else str(int(val)),29,colors[m],True)
    txt(42,616,"The red strip is a geometric rule. No tissue or contact force is simulated.",25,navy,True)
    txt(42,679,"MuJoCo repeated the trajectories with 4 ms and 2 ms physics steps.",21,slate)
    txt(42,727,"QNX x86-64 cross-build verified. Guest execution and hardware timing remain untested.",21,slate)

def main():
    p=subprocess.Popen([ff.get_ffmpeg_exe(),"-v","error","-y","-f","rawvideo","-pixel_format","rgb24",
                        "-video_size","1280x800","-framerate","25","-i","-","-an","-threads","2",
                        "-c:v","libx264","-pix_fmt","yuv420p","-crf","17","-movflags","+faststart",
                        str(OUT/"marker-bench.mp4")],stdin=subprocess.PIPE)
    def hold(n):
        data=pic.tobytes()
        for _ in range(n):
            p.stdin.write(data)
    frame(0)
    hold(50)
    for i in range(0,1500,10):
        frame(i)
        hold(2)
        if i==320:
            pic.save(OUT/"crossing.png")
        if i==1490:
            pic.save(OUT/"clearance.png")
    end()
    pic.save(OUT/"outcomes.png")
    hold(175)
    p.stdin.close()
    assert p.wait()==0
    stream=ff.read_frames(str(OUT/"marker-bench.mp4"))
    meta=next(stream)
    print(meta)
    assert sum(1 for _ in stream)==525
if __name__=="__main__":
    main()
