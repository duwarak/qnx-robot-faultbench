"""Side-by-side playback of Webots exports. Actual simulated tick time drives the overlays."""
import csv
import io
import subprocess
import zipfile
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from imageio_ffmpeg import get_ffmpeg_exe, read_frames
from model import ROOT

OUT = Path("six/results")
MOVIE = OUT/"transfer.mp4"
NAVY = "#081320"
TEXT = "#ecf6ff"
SOFT = "#b3c7db"
GOLD = "#ffbe5f"
MINT = "#54e2cc"
PAIRS = [("baseline","Baseline",GOLD), ("bounded","Predictor + bounded gain",MINT)]


@lru_cache
def font(size, bold):
    return ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf",size)


def label(d,xy,value,size,color=TEXT,bold=False,anchor="lt"):
    d.text(xy,value,font=font(size,bold),fill=color,anchor=anchor)


with zipfile.ZipFile(OUT/"traces.zip") as z:
    raw = z.read("webots.csv")
assert raw == (ROOT/"webots.csv").read_bytes(), "Regenerate the report for this run"
rows = [r for r in csv.DictReader(io.StringIO(raw.decode())) if r["seed"]=="31" and r["case"]=="disturbed"]
runs = {mode:[r for r in rows if r["mode"]==mode] for mode,_,_ in PAIRS}
with (OUT/"webots-scores.csv").open() as stream:
    scores = {r["mode"]:r for r in csv.DictReader(stream) if r["seed"]=="31" and r["case"]=="disturbed"}
top = max(float(r["error_mm"]) for r in rows)
scale = int(top//5+1)*5


def frame(i):
    canvas = Image.new("RGB",(1280,800),NAVY)
    d = ImageDraw.Draw(canvas)
    label(d,(36,22),"SIX-AXIS TRANSFER    /    WEBOTS",18,MINT,True)
    label(d,(36,52),"Can the arm follow the same path with 40% drive authority?",31,TEXT,True)
    label(d,(1242,26),"SEED 31    /    0.5x",17,SOFT,True,"rt")
    label(d,(1242,55),f"{i/100:.2f} s",29,TEXT,True,"rt")
    for j,(mode,title,color) in enumerate(PAIRS):
        x = 36+j*616
        d.rounded_rectangle((x,108,x+592,693),12,fill="#102337")
        label(d,(x+18,124),title,24,color,True)
        label(d,(x+573,128),f'{float(scores[mode]["rmse_mm"]):.2f} mm RMSE',20,TEXT,True,"rt")
        with Image.open(ROOT/f"{mode}-{i:03}.png") as im:
            w,h = im.size
            # Centre crop to fill the panel, keeping the arm and table in frame.
            cw = min(w,round(h*592/370))
            crop = im.crop(((w-cw)//2,0,(w+cw)//2,h))
            canvas.paste(crop.resize((592,370),Image.Resampling.LANCZOS),(x,166))
        series = runs[mode]
        label(d,(x+20,550),"Tip error",18,SOFT)
        label(d,(x+571,549),f'{float(series[i]["error_mm"]):.2f} mm',20,color,True,"rt")
        for n in (0,1,2):
            y = 588+n*34
            d.line((x+53,y,x+570,y),fill="#32485c",width=1)
            label(d,(x+41,y),f"{scale*(2-n)/2:g}",14,SOFT,False,"rm")
        pts = [(x+53+517*t/699,656-68*float(r["error_mm"])/scale) for t,r in enumerate(series)]
        d.line(pts,fill="#445a70",width=2)
        if i: d.line(pts[:i+1],fill=color,width=3)
        xx,yy = pts[i]
        d.ellipse((xx-5,yy-5,xx+5,yy+5),fill=color)
        label(d,(x+53,662),"0 s",14,SOFT)
        label(d,(x+570,662),"7 s",14,SOFT,False,"rt")
    label(d,(36,714),"Synthetic faults on axes 1–3   /   10 ms sensor delay   /   29 stale samples rejected per run",21,TEXT,True)
    label(d,(36,753),"Geometric grasp can intersect the table. Both final positions pass the 25 mm test. Windows simulation only.",18,SOFT)
    return canvas


cmd = [get_ffmpeg_exe(),"-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24",
       "-s","1280x800","-r","10","-i","-","-an","-c:v","libx264","-threads","2","-crf","17",
       "-pix_fmt","yuv420p","-movflags","+faststart",str(MOVIE)]
with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
    for i in range(0,700,5):
        img = frame(i)
        if i == 350: img.save(OUT/"transfer.png")
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    assert proc.wait()==0
frames = read_frames(str(MOVIE))
meta = next(frames)
assert meta["size"]==(1280,800) and meta["fps"]==10 and sum(1 for _ in frames)==140
print("Verified 140 frames at 10 fps", MOVIE.stat().st_size, "bytes")
