# Six-axis tabletop transfer

[![Two Webots runs with synchronized error traces](results/transfer.png)](results/transfer.mp4)

[14-second Webots recording](results/transfer.mp4) · [Plan](PLAN.md) · [All scores](results/scores.md) · [Webots CSV](results/webots-scores.csv) · [MuJoCo CSV](results/mujoco-scores.csv) · [37,800 simulated samples](results/traces.zip)

In the recording, axes 1–3 retain 40.43% of commanded torque. Two runs use the same disturbed seed 31. Webots exported a frame every 50 ms of simulation time. Playback runs at half speed with full-run RMSE and instantaneous tip error. Both endpoints pass. The largest differences are easier to see in the traces than in the final positions.

## Does prediction help on physical recordings?

Eight complete left-arm recordings come from [Valencia-Vidal et al., Baxter robot dataset for learning dynamic models](https://doi.org/10.5281/zenodo.17035193), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [acquisition paper](https://digibug.ugr.es/handle/10481/106390) and [file checksums and split](manifest.json). The original data stay outside Git.

Six whole trajectories trained a joint-shared four-tap ridge predictor for angles five samples ahead (nominally 10 ms at 500 Hz). The circle and square at p60_t140 stayed out of training. Across 41,650 held-out scalar predictions from seven joints, pooled error was **5.376 mrad** for holding the last angle, **1.153 mrad** for linear extrapolation and **1.074 mrad** for ridge. The observations within a recording are correlated. [Training code](train.py) · [Per-recording scores](results/measurements.csv) · [Weights](results/predictor.json)

This evaluates short-horizon angle prediction on Baxter. The recordings provide no measurements of the simulated arm, token, gripper or faults. Only the fitted coefficients transfer to the simulation.

## Does the simulated arm reach the target?

Each cell is the mean of three 7 s path RMSEs in millimetres for seeds 31, 47 and 73. Each engine ran 27 trials. The nominal repeats are identical. The [integration seed 7](results/mujoco-integration.csv) stays outside the table.

| Engine | Stress | Baseline | Predictor | Predictor + bounded gain | Final placements by mode |
|---|---|---:|---:|---:|---|
| Webots | Nominal | 2.191 | 2.191 | 2.104 | 3 / 3 / 3 |
| Webots | Disturbed | 5.710 | 5.003 | 3.754 | 3 / 3 / 3 |
| Webots | Severe | 30.165 | 30.165 | 21.034 | 2 / 2 / 3 |
| MuJoCo | Nominal | 2.191 | 2.191 | 2.104 | 3 / 3 / 3 |
| MuJoCo | Disturbed | 5.710 | 5.003 | 3.754 | 3 / 3 / 3 |
| MuJoCo | Severe | 30.165 | 30.165 | 21.034 | 2 / 2 / 3 |

**The severe runs expose a failure of the model.** The final score requires release, horizontal error ≤ 25 mm and final height within 10 mm of 18 mm. Seed 31 missed by 28.63 mm in baseline and predictor mode. The bounded version finished 17.06 mm from the target. Yet the lower face of the token was below the tabletop at release in **every severe run**, including the ones that passed. A post-hoc geometry check also finds just two of three disturbed bounded transfers per engine kept the token clear throughout attachment. The original endpoint score overstates physical feasibility.

Each engine rejected 88 disturbed and 376 severe ticks per mode. In severe runs the bounded controller clipped 538 axis commands versus 141 for baseline. Better tracking cost more saturation. The next experiment should enforce nonpenetration during carrying and use contact-based pickup before drawing conclusions about grasp quality.

## What the engines check

- [Model](model.py) and [experiment](trial.py) use a 100 Hz Python drive model, six rotary axes, two translating fingers, a 34 × 34 × 36 mm token of mass 40 g and a 320 mm transfer. Geometric attachment requires separation under 16 mm and a finger displacement under 2 mm in the pickup window. Release follows reopening.
- Joint positions are prescribed in both engines. The first Webots integration attempt allowed internal motor response to contaminate the reset. Direct supervisor positioning removed this extra lag before evaluation. Webots steps at 10 ms. MuJoCo takes five 2 ms substeps. Both check tip geometry and simulate the free token. Shared drive equations explain the matching path errors. The engines provide no independent validation of motor dynamics. Arm and finger contact, tissue, force sensing and clinical procedures are outside this model.
- In disturbed and severe cases the first three axes retain 40–75% or 10–22% authority. Each seed also selects a synthetic effective payload of 0.08–0.24 kg, damping of 0.12–0.42 N·m·s/rad and encoder noise of 0.2–1.2 mrad standard deviation. This load changes the drive inertia during carrying. The engine token mass stays fixed.
- Simulated delay is 10 or 20 ms. A 4% or 16% random dropout substitutes a 40 ms age flag. All modes send zero torque above 20 ms. The predictor applies only to 10 ms old samples with sufficient history. This explains its identical severe and baseline scores. Bounded gain ranges from 1 to 1.85. Six-axis commands are limited to ±[6, 9, 5, 1.2, 1, 0.6] N·m with a 3 rad/s speed cap. The six-axis controller uses a separate clock and code from the [QNX experiment](../docs/qnx.md).

## Reproduce on Windows

Use the [root setup](../README.md#run-from-vs-code). The recorded run used Windows 11, Python 3.11.9, Webots R2027a and MuJoCo 4.1.0. From the repository root, verify the packaged data without running a simulator.

```powershell
.\.venv\Scripts\python.exe six\report.py --replay
```

To regenerate, use the corresponding **Six axes** tasks in VS Code or run these in order. Training is optional with the committed weights. The learn task contacts Zenodo. To retrain from the eight already cached files, run `.\.venv\Scripts\python.exe six\train.py`. Leave local port 12879 available and the Webots camera unchanged. The final two steps replace the six-axis archive and movie.

```powershell
.\six.cmd learn
.\six.cmd mujoco
.\six.cmd webots
.\six.cmd report
.\six.cmd video
```

Append `--test` to an engine command for seed 7 only. This replaces its working CSV and any captured frames, so rerun that full engine before reporting. The [validator](report.py) checks trial identities, tick counts, paired ages, command limits, rejection behavior, simulated geometry, path error and endpoint scores. The [encoder](video.py) verifies a full 140-frame decode.

**Isaac Lab remains untested.** The laptop has about 24 GB RAM and 8 GB GPU memory, below the [Isaac Sim 6 requirements](https://docs.isaacsim.omniverse.nvidia.com/6.0.0/installation/requirements.html). A separate [Isaac Lab setup](https://isaac-sim.github.io/IsaacLab/main/source/isaaclab/installation.html) targeting Newton previously exhausted Windows resources during dependency extraction (error 1450). The environment is incomplete. Neither Isaac Lab nor a standalone Newton run contributed results.
