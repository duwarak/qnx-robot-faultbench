"""Build presentation assets offline. Run from any directory with resvg-py 0.5.0."""
import csv
import io
import math
import zipfile
from pathlib import Path
from statistics import mean
from xml.sax.saxutils import escape
from itertools import groupby
import resvg_py

HERE = Path(__file__).resolve().parent
OUT = HERE / "media"
OUT.mkdir(exist_ok=True)
DATA = HERE.parent / "phantom/results"
INK, MUTED, EDGE = "#102b40", "#476174", "#cbdbe3"
TEAL, RUST, VIOLET = "#00746d", "#b34122", "#7142a0"
PAPER, ICE = "#f3f7f8", "#e3f3f1"
COLORS = [RUST, TEAL]
SEEDS = [211, 307]
CASES = ["nominal", "weak", "latency", "stale", "conflict"]
ENGINES = ["webots", "mujoco", "mujoco2"]
svg = []

def start(title, height):
    svg.clear()
    svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="{height}" viewBox="0 0 1440 {height}"><title>{escape(title)}</title>')
    svg.append(f'<rect width="1440" height="{height}" fill="{PAPER}"/><g font-family="Arial">')

def save(stem):
    path = OUT / (stem + ".svg")
    path.write_bytes(("\n".join(svg) + "\n</g></svg>\n").encode())
    path.with_suffix(".png").write_bytes(resvg_py.svg_to_bytes(svg_path=str(path)))

def text(x,y,value,size=22,color=INK,bold=False,anchor="start"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(str(value))}</text>')

def box(x,y,w,h,fill="white",edge=EDGE,r=12,dash=False):
    style = 'stroke-dasharray="10 7"' if dash else ""
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" stroke="{edge}" stroke-width="2" fill="{fill}" {style}/>')

def path(d,c=EDGE,w=2,dash=False):
    style = 'stroke-dasharray="10 7"' if dash else ""
    svg.append(f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none" {style}/>')

def dot(x,y,r,c):
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')

def check():
    # Reconstruct errors from endpoint coordinates rather than plotting the saved scores blindly.
    with (DATA/"summary.csv").open() as f:
        rows = {(r["engine"],int(r["seed"]),r["case"],int(r["mode"])):r for r in csv.DictReader(f)}
    assert len(rows)==60
    verified = {}
    with zipfile.ZipFile(DATA/"observations.zip") as z:
        for e in ENGINES:
            with io.TextIOWrapper(z.open(e+".csv")) as f:
                key = lambda r:(r["engine"],int(r["seed"]),r["case"],int(r["mode"]))
                for k,block in groupby(csv.DictReader(f),key):
                    trial = list(block)
                    assert len(trial)==1500 and k[0]==e and k not in verified
                    assert all(int(r["now_us"])==4000*i for i,r in enumerate(trial))
                    se = [sum((1000*(float(r[j])-float(r["target_"+j])))**2 for j in "xy") for r in trial[375:]]
                    rmse = round(math.sqrt(mean(se)),5)
                    inside = [float(r["y"])>.410 for r in trial]
                    episodes = sum(t and (i==0 or not inside[i-1]) for i,t in enumerate(inside))
                    expired = sum(r["status"]=="expired" for r in trial)
                    assert rmse==float(rows[k]["rmse_mm"])
                    assert episodes==int(rows[k]["episodes"]) and expired==int(rows[k]["expired"])
                    verified[k] = (rmse,episodes,expired)
    assert verified.keys()==rows.keys()
    return verified

def values(d,e,case,m,index=0):
    return [d[e,s,case,m][index] for s in SEEDS]

def table(d):
    labels=["Nominal","Half torque","8 ms latency","16 ms stale","Conflicting target"]
    lines=[]
    for name,case in zip(labels,CASES):
        numbers=[mean(values(d,e,case,m)) for e in ENGINES[:2] for m in (0,1)]
        lines.append("| "+name+" | "+" | ".join(f"{x:.3f}" for x in numbers)+" |")
    entries=[sum(values(d,"webots","conflict",m,1)) for m in (0,1)]
    expired=[sum(values(d,"webots","stale",m,2)) for m in (0,1)]
    print("\n".join(lines),"\nEntries",entries,"Expired",expired)
    return lines

def chart(d):
    start("Webots marker tracking error in millimetres",876)
    text(44,54,"WEBOTS    /    20 HELD-OUT RUNS    /    4 ms STEP",20,TEAL,True)
    text(44,109,"Where bounded control helps, and where it gives up accuracy",43,INK,True)
    text(44,154,"Marker RMSE against the original request (mm)     •     Lower is better     •     Each panel has its own scale",25,MUTED)
    labels=["Nominal","8 ms latency","16 ms stale","Half torque","Conflicting target"]
    cases=["nominal","latency","stale","weak","conflict"]
    for x,y,w,h,limit,ids in [(40,194,646,552,2.4,[0,1,2]),(710,194,690,263,12,[3]),(710,481,690,265,90,[4])]:
        box(x,y,w,h)
        left=x+40
        span=w-210
        for j in range(5):
            a=left+j*span/4
            path(f"M{a} {y+78}V{y+h-61}",EDGE,1.6)
            text(a,y+h-25,f"{j*limit/4:g}",20,MUTED,False,"middle")
        for pos,index in enumerate(ids):
            yy=y+48+pos*148
            if pos:
                box(left-10,yy-28,265,34,"white","white",0)
            text(left,yy,labels[index],27,INK,True)
            for m in [0,1]:
                vals=values(d,"webots",cases[index],m)
                avg=mean(vals)
                cy=yy+52+m*43
                px=lambda v:round(left+v*span/limit,2)
                path(f"M{left} {cy}H{px(avg)}",COLORS[m],13)
                path(f"M{px(min(vals))} {cy}H{px(max(vals))}",COLORS[m],3)
                for v in vals:
                    dot(px(v),cy,7,COLORS[m])
                    dot(px(v),cy,3.5,"white")
                text(x+w-37,cy+8,f"{avg:.3f}",26,COLORS[m],True,"end")
    for i,title in enumerate(["Baseline","Bounded"]):
        x=48+i*219
        path(f"M{x} 794h42",COLORS[i],12)
        text(x+55,802,title,23,INK,True)
    text(510,802,"Bars show the mean. Circles show individual runs for seeds 211 and 307.",23,MUTED)
    text(45,849,"The cap prevented all five boundary entries in the conflict trials. Tracking the original target became less accurate.",23,INK)
    save("tracking-error")

if __name__=="__main__":
    data=check()
    rows=table(data)
    chart(data)
    if "--check" in __import__("sys").argv:
        readme=(HERE.parent/"README.md").read_text(encoding="utf8")
        assert "\n".join(rows) in readme, "README scores differ from archive"
