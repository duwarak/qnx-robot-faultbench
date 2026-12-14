"""Archive only numeric traces with fixed categorical fields. Fail visibly on incomplete data."""
import csv
import io
import math
import sys
import zipfile
from itertools import groupby
from statistics import mean
from trial import CASES, ROOT, N, ON, FIELDS, Path
OUT=Path("phantom/results")
ENGINES=("webots","mujoco","mujoco2")

def groups(file,engine):
    reader=csv.DictReader(file)
    assert reader.fieldnames==FIELDS
    for (seed,case,mode),rows in groupby(reader,lambda r:(int(r["seed"]),r["case"],int(r["mode"]))):
        d=list(rows)
        assert len(d)==N
        for i,r in enumerate(d):
            assert r["engine"]==engine and int(r["seq"])==i and int(r["now_us"])==i*4000
            assert r["status"] in ("expired","ok","deadline","sequence","adapter","range","future","format")
            assert all(math.isfinite(float(v)) for k,v in r.items() if k not in ["engine","case","status"])
            assert abs(float(r["u1"]))<=9 and abs(float(r["u2"]))<=3
            assert r["status"]=="ok" or float(r["tau1"])==float(r["tau2"])==0
        gaps=[float(r["clearance_mm"]) for r in d]
        count=lambda key:sum(bool(key(r)) for r in d)
        yield dict(engine=engine,seed=seed,case=case,mode=mode,
            rmse_mm=round(math.sqrt(mean(float(r["error_mm"])**2 for r in d[ON:])),5),
            incursions=sum(x<0 for x in gaps),episodes=sum(x<0 and (i==0 or gaps[i-1]>=0) for i,x in enumerate(gaps)),
            peak_depth_mm=round(max(0,-min(gaps)),4),minimum_gap_mm=round(min(gaps),4),
            band_minus5=sum(x<5 for x in gaps),band_plus5=sum(x<-5 for x in gaps),
            rejected=count(lambda r:r["status"]!="ok"),expired=count(lambda r:r["status"]=="expired"),
            bad_age=count(lambda r:(int(r["now_us"])-int(r["obs_us"])>8000)!=(r["status"]=="expired")),
            compute_miss=count(lambda r:r["status"]=="deadline"),rtt_miss=count(lambda r:float(r["rtt_us"])>4000),
            saturation=count(lambda r:int(r["sat"])),motion_out=count(lambda r:any(
                abs(float(r["q"+j]))>2.6 or abs(float(r["v"+j]))>15 for j in "12")),
            max_fk_delta_mm=max(float(r["fk_delta_mm"]) for r in d),end_x=float(d[-1]["x"]),end_y=float(d[-1]["y"]))

def main():
    archive=OUT/"observations.zip"
    replay="--replay" in sys.argv
    if not replay:
        with zipfile.ZipFile(ROOT/"observations.zip","w",zipfile.ZIP_DEFLATED) as z:
            for e in ENGINES:
                z.write(ROOT/(e+".csv"),e+".csv")
    rows={}
    with zipfile.ZipFile(archive if replay else ROOT/"observations.zip") as z:
        assert z.testzip() is None
        for e in ENGINES:
            with io.TextIOWrapper(z.open(e+".csv")) as f:
                for r in groups(f,e):
                    key=(e,r["seed"],r["case"],r["mode"])
                    assert key not in rows
                    rows[key]=r
    assert len(rows)==60
    failed=[]
    gaps=[0.,0.]
    for seed in [211,307]:
        for case in CASES:
            for mode in [0,1]:
                a,b,c=[rows[e,seed,case,mode]["rmse_mm"] for e in ENGINES]
                gaps=[max(gaps[0],abs(a-b)),max(gaps[1],abs(c-b))]
            for e in ENGINES:
                a,b=[rows[e,seed,case,m] for m in [0,1]]
                if (case=="weak" and b["rmse_mm"]>.8*a["rmse_mm"] or
                    case=="nominal" and b["rmse_mm"]>a["rmse_mm"]+1 or
                    case=="conflict" and (a["incursions"]==0 or b["incursions"]!=0) or
                    any(r["bad_age"] or r["expired"]!=r["rejected"] or r["motion_out"] or
                        r["max_fk_delta_mm"]>=1 for r in [a,b])):
                    failed.append((e,seed,case))
    if max(gaps)>2:
        failed.append("solver agreement")
    if not replay:
        (ROOT/"observations.zip").replace(archive)
    with (OUT/"summary.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=next(iter(rows.values())).keys())
        writer.writeheader()
        writer.writerows(rows.values())
    note=["# Held-out marker trials","",
          "Mean run RMSE across seeds 211 and 307. Counts are summed across both seeds. Mode 0 follows the raw request. Mode 1 enables the cap and gain schedule. MuJoCo2 halves only the physics step.","",
          "|Engine|Case|RMSE 0 / 1 (mm)|Incursion samples 0 / 1|Expired 0 / 1|Saturated 0 / 1|",
          "|---|---|---:|---:|---:|---:|"]
    for e in ENGINES:
        for case in CASES:
            d=[[rows[e,s,case,m] for s in (211,307)] for m in (0,1)]
            metrics=[" / ".join(f"{mean(r['rmse_mm'] for r in p):.3f}" for p in d)]
            metrics+=[" / ".join(str(sum(r[k] for r in p)) for p in d) for k in ["incursions","expired","saturation"]]
            note.append(f"|{e}|{case}|"+"|".join(metrics)+"|")
    note+=["",f"Maximum matched RMSE difference across engines was {gaps[0]:.4f} mm. Maximum MuJoCo step sensitivity was {gaps[1]:.4f} mm.",
           f"Across 60 trials, {sum(r['compute_miss'] for r in rows.values())} computations and {sum(r['rtt_miss'] for r in rows.values())} pipe round trips exceeded 4 ms. Maximum forward kinematics discrepancy was {max(r['max_fk_delta_mm'] for r in rows.values()):.6g} mm.",
           "",f"Failed checks under [the protocol](../PLAN.md) — {failed or 'none'}. See [per-trial measurements](summary.csv) for boundary sensitivity, episodes, depth and endpoint coordinates."]
    (OUT/"README.md").write_text("\n".join(note)+"\n",encoding="utf8")
    print("\n".join(note))

if __name__=="__main__":
    main()
