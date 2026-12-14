"""Render the GitHub preview from the tracked Webots recording. No simulator needed."""
from pathlib import Path
import subprocess
import imageio_ffmpeg as ff
from PIL import Image

root = Path(__file__).resolve().parents[1]
video = root / "phantom/results/marker-bench.mp4"
output = root / "docs/media"
output.mkdir(exist_ok=True)
stream = ff.read_frames(str(video))
meta = next(stream)
assert meta["size"] == (1280, 800) and meta["fps"] == 25
assert sum(1 for _ in stream) == 525
# Skip the opening hold, retain the paired six-second trajectory at half speed.
# A global palette makes the static text and thin plot lines stable.
import tempfile
with tempfile.TemporaryDirectory(dir=output) as temp:
    palette = str(Path(temp) / "palette.png")
    args = [ff.get_ffmpeg_exe(), "-v", "error", "-y", "-threads", "2",
            "-filter_threads", "1", "-filter_complex_threads", "1",
            "-ss", "2", "-t", "12", "-i", str(video)]
    filters = "fps=10,scale=800:500:flags=lanczos"
    subprocess.run(args + ["-vf", filters + ",palettegen=max_colors=224",
                           "-frames:v", "1", palette], check=True)
    subprocess.run(args + ["-i", palette, "-filter_complex", "[0:v]" + filters +
                           "[v];[v][1:v]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle",
                           "-loop", "0", str(output / "marker-preview.gif")], check=True)
with Image.open(output / "marker-preview.gif") as gif:
    assert gif.n_frames == 120
    for i in range(120):
        gif.seek(i)
        gif.load()
print("Verified 525 MP4 frames and 120 GIF frames")
