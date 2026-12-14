"""Recompute from raw observations, independent of the control implementation."""
import csv
import math
from pathlib import Path
from itertools import groupby
from statistics import mean
from bench import N, ON, SEEDS, CASES

def summarize(engine):
    prev={}
    count=0
    with open(f"results/{engine}.csv") as f:
        for (seed,case,mode), group in groupby(csv.DictReader(f),lambda r:(int(r["seed"]),r["case"],int(r["mode"]))):
            rows=list(group)
            count+=1
            assert len(rows)==N and all(int(r["now_us"])==4000*i and int(r["seq"])==i for i,r in enumerate(rows))
            rmse=math.sqrt(mean((float(r["q"+j])-float(r["r"+j]))**2 for r in rows[ON:] for j in "12"))
            bad=0
            for r in rows:
                u,v=map(float,[r["u1"],r["u2"]])
                assert abs(u)<=9 and abs(v)<=3
                assert r["status"]=="ok" or u==v==0
                bad+=any(abs(float(r["q"+j]))>2.6 or abs(float(r["v"+j]))>15 for j in "12")
            if case=="half":
                prev[seed,mode]=[(r["q1"],r["q2"]) for r in rows]
            if case=="load":
                delta=max(abs(float(x)-float(y)) for r,p in zip(rows,prev[seed,mode])
                          for x,y in zip((r["q1"],r["q2"]),p))
                print(engine,seed,mode,"load vs half max rad",delta)
            timing=sorted(float(r["compute_us"]) for r in rows if r["status"]!="drop")
            yield dict(engine=engine,seed=seed,split="dev" if seed==101 else "held",case=case,
                       mode=["baseline","bounded"][mode],rmse_rad=round(rmse,8),
                       compute_miss=sum(r["status"]=="deadline" for r in rows),
                       rtt_over_4ms=sum(float(r["rtt_us"])>4000 for r in rows),
                       expired=sum(r["status"]=="expired" for r in rows),
                       rejected=sum(r["status"] not in ("drop","ok") for r in rows),
                       dropped=sum(r["status"]=="drop" for r in rows),
                       saturated=sum(int(r["sat"])!=0 for r in rows),motion_out=bad,
                       p99_compute_us=timing[math.ceil(.99*len(timing))-1],max_compute_us=max(timing),
                       min_rate=min(float(r["rate"]) for r in rows if r["status"]=="ok"))
    assert count==len(SEEDS)*len(CASES)*2

def main():
    data=[r for e in ["webots","mujoco"] for r in summarize(e)]
    with open("results/summary.csv","w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=data[0].keys())
        w.writeheader()
        w.writerows(data)
    lines=["# Held-out results","",
           "Mean of the two per-run RMSEs, in radians. Counts cover both seeds. Each count pair is baseline / bounded. Positive change means lower error. See [all runs](summary.csv) for individual results.","",
           "|Engine|Case|Baseline|Bounded|Reduction|Saturated|Rejected|Dropped|Compute misses|RTT >4 ms|Motion violations|",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for e in ["webots","mujoco"]:
        for case in CASES:
            pair=[[r for r in data if r["split"]=="held" and r["engine"]==e and r["case"]==case and r["mode"]==m]
                  for m in ["baseline","bounded"]]
            assert all(len(p)==2 for p in pair)
            a,b=[mean(r["rmse_rad"] for r in p) for p in pair]
            counts=[" / ".join(str(sum(r[k] for r in p)) for p in pair) for k in
                    ["saturated","rejected","dropped","compute_miss","rtt_over_4ms","motion_out"]]
            lines.append(f"|{e}|{case}|{a:.6f}|{b:.6f}|{100*(1-b/a):+.1f}%|"+"|".join(counts)+"|")
    Path("results/README.md").write_text("\n".join(lines)+"\n",encoding="utf8")
    print("\n".join(lines))
if __name__=="__main__":
    main()
