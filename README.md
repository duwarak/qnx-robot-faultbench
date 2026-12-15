# QNX Robot Faultbench

**New six-axis study** · [Watch the Webots transfer](six/results/transfer.mp4) · [Physical Baxter holdout and 54 simulated trials](six/README.md) · [QNX timing probe and guest status](docs/qnx.md)

[![Six-axis Webots recording with synchronized baseline and bounded controller error traces](six/results/transfer.png)](six/results/transfer.mp4)

In severe synthetic stress, bounded gain reduced mean tip RMSE from **30.165 to 21.034 mm** in each simulator. Torque clipping rose from 141 to 538 axis samples. Every severe release intersected the tabletop, so final placement alone overstates success. [Scores and geometry checks](six/results/scores.md)

## Two-axis marker experiment

A two-joint arm follows a green target. What should it do when the motors lose half their torque, or when following the target would take the marker into the red strip?

**At half torque, bounded control cut Webots tracking error from 10.031 to 2.619 mm.** In a separate test, the travel cap reduced exclusion-zone entries **from 5 to 0**. The cost of staying outside was higher tracking error, from 0.459 to 79.713 mm.

[![Play the Webots comparison. The baseline marker crosses into the red strip while the bounded marker stops short.](docs/media/marker-preview.gif)](phantom/results/marker-bench.mp4)

**[Watch the 21-second MP4](phantom/results/marker-bench.mp4)** · [Still at 1.28 s](phantom/results/crossing.png) · [Clearance trace](phantom/results/clearance.png) · [Experiment report](phantom/README.md)

The preview pairs two Webots runs on Windows at half speed, synchronized by simulation time. Both follow seed 211. The yellow tip marks the tool, the green ring shows the request, and the red strip marks the exclusion zone. The scene shows the conflicting target test.

## What the local runs measured

Each cell is the mean of two run-level marker errors in **millimetres**, one for each held-out trajectory (211 and 307). Each run lasts 6 seconds. We calculate root mean square error (RMSE) over the last 4.5 seconds against the original request, even when the controller limits travel.

| Condition | Webots baseline | Webots bounded | MuJoCo baseline | MuJoCo bounded |
|---|---:|---:|---:|---:|
| Nominal | 0.353 | 0.353 | 0.355 | 0.355 |
| Half torque | 10.031 | 2.619 | 10.031 | 2.616 |
| 8 ms latency | 0.814 | 0.823 | 0.816 | 0.825 |
| 16 ms stale | 1.785 | 1.029 | 1.785 | 1.028 |
| Conflicting target | 0.459 | 79.713 | 0.461 | 79.714 |

[![Webots marker RMSE by condition, with a dot for each held-out seed and a bar for their mean](docs/media/tracking-error.png)](docs/media/tracking-error.svg)

- **Motor loss.** Both motors delivered half the commanded torque after 1.5 seconds. The bounded controller reduced Webots RMSE by **73.9%** without receiving a fault label.
- **Delayed feedback.** Both modes accepted observations at the 8 ms limit, where bounded control did slightly worse. Each rejected all 367 expired Webots observations in the 16 ms trials and dispatched zero torque. The arm could still coast.
- **Conflicting request.** Five baseline entries spanned 780 samples across two Webots runs. The capped marker kept at least 33.34 mm of clearance. Its higher error reflects a deliberate limit on travel. The cap is specific to this board.

**Evidence.** The archive contains 20 Webots runs, 20 matched MuJoCo runs and 20 MuJoCo sensitivity runs. The largest paired RMSE difference between engines was 0.0028 mm. Halving MuJoCo's physics step from 4 to 2 ms changed RMSE by at most 0.0259 mm. Both engines share a controller and model assumptions. Agreement checks consistency within the simulation.

[Protocol](phantom/PLAN.md) · [60 run scores](phantom/results/summary.csv) · [90,000 observations](phantom/results/observations.zip) · [Local versions and commands](phantom/receipts.md) · [Regenerate the chart](docs/README.md)

## How the control loop works

[![Verified Windows feedback loop with a separate, proposed QNX guest path](docs/media/system.png)](docs/media/system.svg)

On each 4 ms simulation step, the [Python runner](phantom/trial.py) sends a timestamped observation to a [C controller](src/servo.c) over a local pipe. The baseline uses inverse dynamics and PD feedback. The bounded mode adds gain adaptation, a phase governor and a travel cap. The [adapter](bench.py) rechecks the reply before applying torque. The red strip scores geometric incursions and exerts no force.

**QNX status.** The same C source cross-compiled with QNX SDP 8 for x86-64. The target build uses `ClockCycles()` for computation timing. The measured runs used Windows. The separate 4 ms timing probe cross-built. VirtualBox reached image loading without producing guest measurements. QEMU remains unverified. Simulation time pauses during host I/O, so the traces cannot establish a real-time guarantee.

[Editable system diagram](docs/media/system.svg) · [Diagram source](docs/system.py) · [QNX scheduling, freshness checks and boot evidence](docs/qnx.md)

## Run from VS Code

Use Windows x64, Python 3.11, Visual Studio 2022 C++ tools and Webots R2027a. Set `WEBOTS_HOME` to the Webots installation folder if it differs from the [default](bench.py). Set `VCENV` to your `vcvars64.bat` path for other Visual Studio editions.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
code -n .
```

Open **Tasks → Run Task** and choose **Marker bench / test** for seed 101 or **Marker bench / run** to record the held-out suite. Keep Webots visible, leave the camera unchanged and keep local port 12874 free. Run one suite at a time. The full run replaces the marker results and recording.

| Goal | Command from the repository root |
|---|---|
| Recompute the marker scores from the archive without Webots | `.\.venv\Scripts\python.exe phantom\report.py --replay` |
| Run the integration seed in both engines | `.\phantom.cmd test` |
| Record and score the full marker suite | `.\phantom.cmd run` |
| Cross-build with a licensed local SDP 8 installation | `.\phantom.cmd qnx` |
| Run the original default VS Code test task | `.\run.cmd test` |

The cross-build expects `qnxsdp-env.bat` under `%USERPROFILE%\qnx800` or the folder given by `SDP`. The executable stays in `build/`.

## Earlier study · 72 joint-space runs

The original bench measured **joint angles in radians**. Bounded control reduced error by 70.4% at half strength. At 10% strength and 1.7× speed, it increased error by 13.3%. A matched opposing load produced the same motion as motor weakness, so tracking improvement alone cannot identify the cause.

[Original MP4](results/webots.mp4) · [Results](results/README.md) · [Test plan](docs/protocol.md) · [Model and trace extraction](docs/design.md) · [Run scores](results/summary.csv) · [Raw archive](results/traces.zip)

Reproduce that separate study with `.\run.cmd experiment`. It replaces the original outputs. For offline scoring, unpack the original archive as described in the model notes and run `.\run.cmd score`.

This AI-assisted project is a non-clinical simulation. It has no tissue model, physical robot interface or safety certification.
