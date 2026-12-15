"""Check each held-out row before publishing derived evidence. Run from repository root."""
import csv
import io
import math
import statistics
import sys
import zipfile
from pathlib import Path
from model import GOAL, ROOT
from trial import LIMITS, N, config, path, tip

OUT = Path("six/results")
ENGINES = ("webots", "mujoco")
MODES = ("baseline", "predict", "bounded")
CASES = ("nominal", "disturbed", "severe")
REPLAY = "--replay" in sys.argv
ARCHIVE = OUT / "traces.zip"


def check(engine, stream, scores, ages):
    data = csv.DictReader(stream)
    keys = [(str(seed), case, mode) for seed in (31, 47, 73) for case in CASES for mode in MODES]
    assert [(s["seed"], s["case"], s["mode"]) for s in scores] == keys
    for s in scores:
        seed, case, mode = s["seed"], s["case"], s["mode"]
        assert s["engine"] == engine
        a, b, c, d, lag, drop = config(int(seed), case)
        assert [float(s[k]) for k in "authority payload_kg damping noise_rad lag_ms p_drop".split()] == [a,b,c,d,10*lag,drop]
        trace, errors, held = [], [], []
        rejects = clips = 0
        fk = 0
        release = None
        for i in range(N):
            r = next(data)
            assert [r[k] for k in "engine seed case mode tick".split()] == [engine,seed,case,mode,str(i)]
            age = int(r["age_ms"])
            trace.append(age)
            assert age in (10*min(i,lag),40)
            assert int(r["rejected"]) == (age > 20)
            rejects += age > 20
            assert 1 <= float(r["gain"]) <= (1.85 if mode == "bounded" else 1.)
            for k, limit in enumerate(LIMITS):
                u = abs(float(r[f"u{k}"]))
                assert u <= limit and (age <= 20 or u == 0)
                clips += u == limit
            xyz = tuple(float(r[k]) for k in "xyz")
            token = tuple(float(r["o"+k]) for k in "xyz")
            fk = max(fk, 1000*math.dist(xyz, tip([float(r[f"q{k}"]) for k in range(6)])))
            errors.append(1000*math.dist(xyz, tip(path(i))))
            assert abs(errors[-1]-float(r["error_mm"])) < 1e-6
            if int(r["held"]):
                assert release is None and token == xyz
                held.append(token[2])
            elif held and release is None:
                release = token
        assert trace == ages.setdefault((seed,case), trace)
        assert rejects == int(s["rejected"]) and clips == int(s["clipped_axes"])
        assert round(fk,4) == float(s["fk_max_mm"]) and fk < .01
        assert round(math.sqrt(statistics.mean(x*x for x in errors)),4) == float(s["rmse_mm"])
        miss = math.dist(token[:2],GOAL[:2])*1000
        assert round(miss,4) == float(s["miss_mm"])
        assert bool(held) == bool(int(s["picked"]))
        assert bool(release) == bool(int(s["released"]))
        if release:
            assert release == tuple(float(s["release_"+k]) for k in "xyz")
        assert int(s["success"]) == int(bool(release) and miss <= 25 and abs(token[2]-.018)<.01)
        s["release_clear"] = int(bool(release) and release[2] >= .018)
        s["carry_clear"] = int(bool(held) and min(held+[release[2] if release else -1]) >= .018)
    assert next(data,None) is None
    print(engine, len(scores)*N, "ticks checked")


def main():
    assert __debug__, "Run without -O"
    rows, ages = [], {}
    for engine in ENGINES:
        name = engine+"-scores.csv"
        with ((OUT if REPLAY else ROOT)/name).open(newline="") as f:
            scores = list(csv.DictReader(f))
        if REPLAY:
            with zipfile.ZipFile(ARCHIVE) as z, z.open(engine+".csv") as data:
                check(engine, io.TextIOWrapper(data,newline=""), scores, ages)
        else:
            with (ROOT/(engine+".csv")).open(newline="") as f:
                check(engine, f, scores, ages)
        rows.extend(scores)
    if not REPLAY:
        with zipfile.ZipFile(ARCHIVE,"w") as z:
            for engine in ENGINES:
                name = engine+".csv"
                z.writestr(zipfile.ZipInfo(name), (ROOT/name).read_bytes(), zipfile.ZIP_DEFLATED)
                name = engine+"-scores.csv"
                (OUT/name).write_bytes((ROOT/name).read_bytes())
    lines = ["# Six-axis evaluation", "",
             "Mean of three 7 s trajectory RMSEs per cell. Counts sum over those runs. Nominal repeats are identical. Rejections count stale ticks and clipping counts individual axes at their command bound.",
             "", "The final placement criterion allows table penetration earlier in the run. The last two columns add post-hoc geometry checks. Clear means the token centre was at least 18 mm above the table at release or throughout attachment including release. These checks assume an upright token and do not test finger contact.",
             "", "| Engine | Stress | Mode | RMSE (mm) | Placed / 3 | Rejected | Clipped | Clear release / 3 | Clear carry / 3 |",
             "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for engine in ENGINES:
        for case in CASES:
            for mode in MODES:
                group = [r for r in rows if (r["engine"],r["case"],r["mode"]) == (engine,case,mode)]
                avg = statistics.mean(float(r["rmse_mm"]) for r in group)
                counts = [sum(int(r[k]) for r in group) for k in ("success","rejected","clipped_axes","release_clear","carry_clear")]
                lines.append(f"| {engine} | {case} | {mode} | {avg:.3f} | " + " | ".join(map(str,counts)) + " |")
    report = "\n".join(lines)+"\n"
    if REPLAY:
        assert (OUT/"scores.md").read_text(encoding="utf-8") == report
    else:
        (OUT/"scores.md").write_text(report,encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
