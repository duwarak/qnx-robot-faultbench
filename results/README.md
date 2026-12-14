# Held-out results

Mean of the two per-run RMSEs, in radians. Counts cover both seeds. Each count pair is baseline / bounded. Positive change means lower error. See [all runs](summary.csv) for individual results.

|Engine|Case|Baseline|Bounded|Reduction|Saturated|Rejected|Dropped|Compute misses|RTT >4 ms|Motion violations|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|webots|healthy|0.000884|0.000884|+0.0%|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|
|webots|half|0.049418|0.014642|+70.4%|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|
|webots|severe|0.711593|0.806019|-13.3%|2015 / 2150|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|
|webots|load|0.049418|0.014642|+70.4%|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|
|webots|delay|0.009943|0.004932|+50.4%|0 / 0|367 / 367|0 / 0|0 / 0|0 / 0|0 / 0|
|webots|dropout|0.005459|0.003561|+34.8%|0 / 0|0 / 0|209 / 209|0 / 0|0 / 0|0 / 0|
|mujoco|healthy|0.000883|0.000883|+0.0%|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|
|mujoco|half|0.049404|0.014643|+70.4%|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|
|mujoco|severe|0.712251|0.807086|-13.3%|2014 / 2149|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|
|mujoco|load|0.049404|0.014643|+70.4%|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|
|mujoco|delay|0.009935|0.004932|+50.4%|0 / 0|367 / 367|0 / 0|0 / 0|0 / 1|0 / 0|
|mujoco|dropout|0.005453|0.003558|+34.8%|0 / 0|0 / 0|209 / 209|0 / 0|0 / 0|0 / 0|
