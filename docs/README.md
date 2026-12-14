# Rebuild the README from local evidence

The presentation uses files already in the repository. No GitHub token, simulation launch or external rendering service is required. Start in the repository root with the [project environment](../README.md) installed. Only documentation rendering needs the additional SVG renderer.

```powershell
.\.venv\Scripts\python.exe -m pip install resvg-py==0.5.0
.\.venv\Scripts\python.exe docs\figures.py --check
.\.venv\Scripts\python.exe docs\system.py
.\.venv\Scripts\python.exe docs\preview.py
```

- [figures.py](figures.py) reads all three CSVs inside the [marker archive](../phantom/results/observations.zip). It reconstructs squared planar distances in millimetres from the recorded target and endpoint coordinates, averages the final 1,125 samples of each run and takes the square root. It checks all 60 scores at the stored precision, recounts boundary entries and expired frames, and compares against the [summary](../phantom/results/summary.csv). The optional check verifies the README table. The means use two seeds per condition and controller. The individual dots indicate observed values, with no statistical interval implied.
- [system.py](system.py) draws the implemented Windows data flow and proposed QNX target with editable SVG primitives. Both scripts render PNGs with resvg. They use Arial on Windows. The signed clearance in the score equals 424 mm minus the 14 mm marker radius minus the endpoint y coordinate in millimetres.
- [preview.py](preview.py) decodes the [original MP4](../phantom/results/marker-bench.mp4) and uses FFmpeg in two passes to convert seconds 2–14 into a looping 800 × 500 preview. It checks all 525 source frames and 120 preview frames. The click-through recording includes both the initial hold and the closing results card.

The commands write only to [media](media). The held-out traces, controller and original recordings are inputs. See [execution receipts](../phantom/receipts.md) for simulation versions.
