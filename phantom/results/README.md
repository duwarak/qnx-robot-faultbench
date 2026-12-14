# Held-out marker trials

Mean run RMSE across seeds 211 and 307. Counts are summed across both seeds. Mode 0 follows the raw request. Mode 1 enables the cap and gain schedule. MuJoCo2 halves only the physics step.

|Engine|Case|RMSE 0 / 1 (mm)|Incursion samples 0 / 1|Expired 0 / 1|Saturated 0 / 1|
|---|---|---:|---:|---:|---:|
|webots|nominal|0.353 / 0.353|0 / 0|0 / 0|0 / 0|
|webots|weak|10.031 / 2.619|0 / 0|0 / 0|0 / 0|
|webots|latency|0.814 / 0.823|0 / 0|0 / 0|0 / 0|
|webots|stale|1.785 / 1.029|0 / 0|367 / 367|0 / 0|
|webots|conflict|0.459 / 79.713|780 / 0|0 / 0|0 / 0|
|mujoco|nominal|0.355 / 0.355|0 / 0|0 / 0|0 / 0|
|mujoco|weak|10.031 / 2.616|0 / 0|0 / 0|0 / 0|
|mujoco|latency|0.816 / 0.825|0 / 0|0 / 0|0 / 0|
|mujoco|stale|1.785 / 1.028|0 / 0|367 / 367|0 / 0|
|mujoco|conflict|0.461 / 79.714|780 / 0|0 / 0|0 / 0|
|mujoco2|nominal|0.355 / 0.355|0 / 0|0 / 0|0 / 0|
|mujoco2|weak|10.052 / 2.638|0 / 0|0 / 0|0 / 0|
|mujoco2|latency|0.827 / 0.836|0 / 0|0 / 0|0 / 0|
|mujoco2|stale|1.772 / 1.036|0 / 0|367 / 367|0 / 0|
|mujoco2|conflict|0.462 / 79.710|780 / 0|0 / 0|0 / 0|

Maximum matched RMSE difference across engines was 0.0028 mm. Maximum MuJoCo step sensitivity was 0.0259 mm.
Across 60 trials, 0 computations and 0 pipe round trips exceeded 4 ms. Maximum forward kinematics discrepancy was 0.0449018 mm.

Failed checks under [the protocol](../PLAN.md) — none. See [per-trial measurements](summary.csv) for boundary sensitivity, episodes, depth and endpoint coordinates.
