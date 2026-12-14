"""Pair Webots exports on simulation time. Only the 3D viewport is captured."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import csv
import math
import subprocess
import imageio_ffmpeg as ff
from functools import lru_cache
from statistics import mean

ink="#102030"
paper="#f2f6f7"
muted="#50677a"
teal="#007670"
orange="#b94719"
colors=[orange,teal]
names=["Baseline PD","Bounded adaptation"]
@lru_cache(None)
def font(size,bold):
    return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf",size)

def label(x,y,t,size=22,color=ink,bold=False):
    draw.text((x,y),t,font=font(size,bold),fill=color)

def canvas():
    global img,draw
    img=Image.new("RGB",(1280,800),paper)
    draw=ImageDraw.Draw(img)

with open("results/summary.csv") as f:
    summary=[r for r in csv.DictReader(f) if r["split"]=="held" and r["engine"]=="webots"]

def scores(case,seed=None):
    return [mean(float(r["rmse_rad"]) for r in summary if r["case"]==case and
                 (not seed or r["seed"]==seed) and r["mode"]==m) for m in ["baseline","bounded"]]

with open("results/webots.csv") as f:
    trace=[[],[]]
    for r in csv.DictReader(f):
        if r["seed"]=="211" and r["case"]=="half":
            trace[int(r["mode"])].append(math.sqrt(mean((float(r["q"+j])-float(r["r"+j]))**2 for j in "12")))
assert all(len(r)==1500 for r in trace)

def graph(x,y,w,h,i):
    draw.rectangle((x,y,x+w,y+h),fill="#e4ebee")
    draw.line((x+w//4,y,x+w//4,y+h),fill=muted,width=2)
    for mode in range(2):
        pts=[(x+j*w/1500,y+h-h*trace[mode][j]/.1) for j in range(i+1)]
        if len(pts)>1:
            draw.line(pts,fill=colors[mode],width=4)
    label(x-49,y-8,"0.10",17,muted)
    label(x-21,y+h-13,"0",17,muted)
    label(x+w//4-35,y+h+6,"1.5 s",17,muted)
    label(x+w-27,y+h+6,"6 s",17,muted)

def frame(i):
    canvas()
    label(40,23,"FAULTBENCH     /     WEBOTS     /     WINDOWS HOST     /     SEED 211",18,muted,True)
    label(40,57,"Can feedback recover tracking at half strength?",39,ink,True)
    label(1030,62,f"t = {i*.004:.2f} s",29,ink,True)
    label(40,115,"Both joints at full strength" if i<375 else "Both joints at 50% effectiveness",
          24,muted if i<375 else orange,True)
    label(817,117,"Half-speed playback    /    4 ms simulation step",20,muted)
    for m in [0,1]:
        x=40+m*610
        with Image.open(f"build/{m}-{i:04}.png") as raw:
            side=raw.height
            left=(raw.width-side)//2
            view=raw.crop((left,0,left+side,side)).resize((380,380),Image.Resampling.LANCZOS)
        draw.rectangle((x,161,x+589,540),fill=view.getpixel((2,2)))
        img.paste(view,(x+105,161))
        label(x+18,177,names[m],22,"white",True)
        label(x+18,501,f"Joint RMS error    {trace[m][i]:.4f} rad",21,"white")
    label(40,560,"Joint RMS error (rad)",22,ink,True)
    label(832,560,names[0],21,orange,True)
    label(1013,560,names[1],21,teal,True)
    graph(94,605,1134,135,i)

def panel():
    canvas()
    label(55,40,"FAULTBENCH    /    WEBOTS    /    HELD-OUT SEEDS 211 AND 307",19,muted,True)
    label(55,84,"Less error at half strength. More in the severe case.",41,ink,True)
    label(55,150,"Mean post-fault joint RMSE in radians against the original schedule. Each panel has its own scale.",23,muted)
    for idx,case in enumerate(["half","severe"]):
        x=55+idx*600
        a,b=scores(case)
        label(x,218,["50% strength","10% strength at 1.7× speed"][idx],28,ink,True)
        for m,v in enumerate([a,b]):
            y=281+m*86
            label(x,y,names[m],20,colors[m],True)
            draw.rectangle((x,y+32,x+380*v/max(a,b),y+56),fill=colors[m])
            label(x+397,y+24,f"{v:.5f}",24,ink,True)
        label(x,475,f"{abs(100*(1-b/a)):.1f}% "+("less error" if b<a else "more error"),32,teal if b<a else orange,True)
    draw.line((55,556,1225,556),fill="#bccbd1",width=2)
    label(55,589,"An opposing load produced identical motion to the half-strength fault.",28,ink,True)
    label(55,642,"Kinematics alone cannot distinguish these causes. The severe run also hit torque limits more often.",23,muted)
    label(55,725,"QNX x86-64 cross-build verified. No guest timing or hardware validation.",22,muted,True)

def main():
    panel()
    img.save("results/compare.png")
    frame(1490)
    img.save("results/tracking.png")
    p=subprocess.Popen([ff.get_ffmpeg_exe(),"-v","error","-y","-f","rawvideo","-pixel_format","rgb24",
                        "-video_size","1280x800","-framerate","25","-i","-","-an","-threads","2",
                        "-c:v","libx264","-pix_fmt","yuv420p","-crf","17","-movflags","+faststart",
                        "results/webots.mp4"],stdin=subprocess.PIPE)
    def hold(n):
        data=img.tobytes()
        for _ in range(n):
            p.stdin.write(data)
    frame(0)
    hold(50)
    for i in range(0,1500,10):
        frame(i)
        hold(2)
    panel()
    hold(175)
    p.stdin.close()
    assert p.wait()==0
    subprocess.run([ff.get_ffmpeg_exe(),"-v","error","-xerror","-i","results/webots.mp4","-f","null","-"],check=True)

if __name__=="__main__":
    main()
