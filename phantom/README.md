# Marker bench | Non-clinical training phantom

[Watch the 21 s comparison](results/marker-bench.mp4) · [Protocol](PLAN.md) · [All measurements](results/README.md) · [Editable architecture](architecture.svg)

The question is whether one controller can improve tracking under limited motor authority and still respect a travel rule when the request itself is wrong. The task moves a simulated yellow marker toward a green target. A red strip excludes the marker's footprint. A requested position can be invalid even when the packet is fresh.

![Recorded Webots frames at 1.28 s](results/crossing.png)

## Findings

The held-out set contains 20 Webots trials, 20 matched MuJoCo trials and 20 MuJoCo sensitivity trials. These runs are separate from the 72 original joint-space runs. Integration seed 101 is excluded from this table. Each pair below is a mean over two held-out deterministic trajectories, not a confidence interval.

|Webots treatment|Baseline RMSE|Bounded RMSE|Interpretation|
|---|---:|---:|---|
|Nominal|0.353 mm|0.353 mm|No detectable regression at this precision|
|Half torque|10.031 mm|2.619 mm|73.9% less error|
|8 ms latency bursts|0.814 mm|0.823 mm|A small regression at the acceptance boundary|
|16 ms stale bursts|1.785 mm|1.029 mm|Both modes rejected 367 of 367 stale observations and applied zero torque|
|Conflicting request|0.459 mm|79.713 mm|The cap deliberately departs from the requested trajectory|

The baseline entered the strip five times, spanning 780 samples or 3.12 simulated seconds across the two conflict runs. The bounded mode stayed outside with a minimum gap of 33.34 mm. Moving the scoring edge inward by 5 mm increased baseline incursion samples to 814. Moving it outward reduced that count to 740. Both shifts left the bounded count at zero. This is a fixed reference cap for one known board geometry. It cannot guarantee avoidance for arbitrary targets, disturbances or obstacles. A useful next test would vary the geometry on unseen trajectories and compare cap-only and gain-only variants against the combined mode.

![Clearance history](results/clearance.png)

## How the experiment works

![Host and proposed guest control paths](architecture.png)

The two rigid links, inertia, damping, actuator limits and nominal physics step follow the [arm model](../docs/design.md). The simulated tool and board are visual geometry. The tool has no added mass. The virtual boundary applies no forces, so a contact force or tissue response cannot be inferred. Marker position comes from the distal link transform plus a 0.35 m offset. The clearance calculation subtracts its 14 mm radius from the distance to y = 424 mm. Negative samples indicate incursion. Link collisions and between-sample crossings are outside scope.

The trial commands joint angles (0.42, −0.36) × (1 − cos(ωt)) radians. Seeds 211 and 307 select ω = 2.45 and 2.8 rad/s. The conflicting request scales both angles by 4/3. In the marker build of [the C servo](../src/servo.c), the upper mode bit requests the extended motion and the lower bit enables both the cap and bounded gain adaptation. The cap limits that scale to one. The same original target is scored for both modes. The common error-dependent phase governor remains available. In the conflict test, the cap is what limits travel.

The host supplies observations over a local pipe. Delayed observations carry their actual old timestamp and current intended application time. The shared validator rejects over-age samples, future times, non-monotonic frames and invalid ranges. A zero command on a rejected frame still allows coasting. Raw logs include requested torque, actual torque, timing, target and measured endpoints. Motion and saturation metrics use the entire run. Neither an externally stepped pipe nor unpaced simulation measures scheduling jitter on a target OS.

The maximum difference in matching Webots and MuJoCo RMSE was 0.0028 mm. Two 2 ms MuJoCo physics steps per sample instead of one 4 ms step changed RMSE by up to 0.0259 mm. Geometric forward kinematics agreed with measured endpoints within 0.045 mm. These checks use a shared rigid-body model. They cannot establish physical or clinical accuracy.

## Reproduce

Follow the [Windows setup](../README.md), then use the VS Code **Marker bench** tasks or the same commands from the repository root.

```powershell
.\phantom.cmd test
.\phantom.cmd run
.\phantom.cmd qnx
.\.venv\Scripts\python.exe phantom\report.py --replay
```

Test uses seed 101. Run regenerates the board, evaluates both held-out seeds, records two sequential Webots runs aligned by simulation time, replaces the archive and renders the movie. Leave the Webots window visible and its viewpoint unchanged. The 25 fps video shows 150 paired samples at half speed plus opening and closing holds. Replay scores the archived [CSV files](results/observations.zip) without a new simulation. [Summary columns](results/summary.csv) use metres for endpoint coordinates, millimetres for error and gap, and microseconds for clock fields. The SVG can be edited directly. The PNG was rendered with resvg-py 0.5.0.

The QNX task only cross-builds build/marker.elf. The trial driver currently launches the Windows marker process. A QEMU release loop remains proposed. See [guest prerequisites and scope](../docs/qnx.md). The baseline guest adapter would need the marker executable and marker inputs for this variant. No hardware output, actual guest evidence or real-time guarantee is claimed.

## Design references and limits

- The [primary NVIDIA Developer video](https://www.youtube.com/watch?v=0_BffzKum14) was identifiable by title and publisher. Its full transcript was unavailable. The [NVIDIA medical physics article](https://developer.nvidia.com/blog/developing-healthcare-robotics-with-gpu-native-medical-physics-simulation/) discusses deformable models and feedback. This project isolates rigid positioning and does not attempt that fidelity.
- For the [second video](https://www.youtube.com/watch?v=z1b8DRFwWgo), the [official NVIDIA GTC session transcript](https://www.nvidia.com/gtc/session-catalog/sessions/gtc26-s81742/) at 17:18–17:56 distinguishes endpoint processing from propagation delay. That motivated separate observation-age, compute-time and pipe round-trip fields. The 4, 8 and 16 ms settings are experiment choices, not clinical limits or NVIDIA recommendations.
- The supplied 5:28 architecture reference informed only the left-to-right organization. This diagram uses original vector shapes and bench-specific data. No source frame or third-party media is included. Webots and MuJoCo already support the required rigid-body test. The C implementation has a verified target build, so the project stays with C.
