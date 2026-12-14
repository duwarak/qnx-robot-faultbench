# Two-axis bench

The Windows supervisor samples Webots positions every 4 ms. Backward differences give velocity in rad/s. An independent MuJoCo model repeats the test using the same adapter. Both engines use two horizontal boxes (0.45 × 0.065 × 0.06 m, 1.4 kg and 0.35 × 0.055 × 0.05 m, 0.8 kg), z hinges with damping 0.16 and 0.08 N m s/rad, limits ±2.6 rad, measured speed guard ±15 rad/s and commands capped at ±9 and ±3 N m. Decorative parts have no inertia. Webots uses its default rigid-body solver and MuJoCo Euler.

A fresh C process per trial reads FB1 lines containing sequence, observation, intended apply and current simulation times (integer microseconds), mode, two angles, two velocities and frequency. It echoes command identity and returns status, limited torque, saturation mask, references, gain, rate and compute time. The adapter rechecks identity, expiry and limits before applying torque in that tick. Dropped and rejected frames dispatch zero. A blocked pipe can stall this trusted lockstep driver.

Baseline combines analytic two-link inverse dynamics and PD gains 144 and 22. The candidate increases gain with peak error, capped at 1.9, and slews reference rate toward 0.35 under large error. Only the plant knows the fault. RMSE against the original schedule pools both joints from 1.5 to 6 s per run, then averages the held-out runs.

Seeds select frequencies 2.1, 2.45 and 2.8 rad/s with joint two at 1.31 times that rate. After 375 of 1500 ticks, half and severe multiply torque by 0.5 and 0.1. Severe uses 1.7 times the frequency throughout. Matched load subtracts half each requested torque. Delay uses observations 16 ms old for 8 of 50 ticks. Dropout skips 6 of 65 ticks. Seed sets both schedules' phase.

Windows receipts include Python 3.11.9, Webots R2027a, MuJoCo 4.1.0, MSVC 19.44.35230 and qcc gcc_ntox86_64 12.2.0. Full run used bench.py webots --record, bench.py mujoco, score.py and film.py. FFmpeg 9.0.2 decoded the 21 s H.264 result. Across 72 runs, max compute time was 206 µs (excludes I/O) and one host round trip exceeded 4 ms. Simulation time freezes during waiting.

Unpack original scrubbed CSVs on a fresh clone before scoring.

    .\.venv\Scripts\python.exe -m zipfile -e results/traces.zip results
