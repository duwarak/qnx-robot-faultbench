# Six-axis evaluation

Mean of three 7 s trajectory RMSEs per cell. Counts sum over those runs. Nominal repeats are identical. Rejections count stale ticks and clipping counts individual axes at their command bound.

The final placement criterion allows table penetration earlier in the run. The last two columns add post-hoc geometry checks. Clear means the token centre was at least 18 mm above the table at release or throughout attachment including release. These checks assume an upright token and do not test finger contact.

| Engine | Stress | Mode | RMSE (mm) | Placed / 3 | Rejected | Clipped | Clear release / 3 | Clear carry / 3 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| webots | nominal | baseline | 2.191 | 3 | 0 | 0 | 3 | 3 |
| webots | nominal | predict | 2.191 | 3 | 0 | 0 | 3 | 3 |
| webots | nominal | bounded | 2.104 | 3 | 0 | 0 | 3 | 3 |
| webots | disturbed | baseline | 5.710 | 3 | 88 | 0 | 3 | 0 |
| webots | disturbed | predict | 5.003 | 3 | 88 | 0 | 3 | 0 |
| webots | disturbed | bounded | 3.754 | 3 | 88 | 0 | 3 | 2 |
| webots | severe | baseline | 30.165 | 2 | 376 | 141 | 0 | 0 |
| webots | severe | predict | 30.165 | 2 | 376 | 141 | 0 | 0 |
| webots | severe | bounded | 21.034 | 3 | 376 | 538 | 0 | 0 |
| mujoco | nominal | baseline | 2.191 | 3 | 0 | 0 | 3 | 3 |
| mujoco | nominal | predict | 2.191 | 3 | 0 | 0 | 3 | 3 |
| mujoco | nominal | bounded | 2.104 | 3 | 0 | 0 | 3 | 3 |
| mujoco | disturbed | baseline | 5.710 | 3 | 88 | 0 | 3 | 0 |
| mujoco | disturbed | predict | 5.003 | 3 | 88 | 0 | 3 | 0 |
| mujoco | disturbed | bounded | 3.754 | 3 | 88 | 0 | 3 | 2 |
| mujoco | severe | baseline | 30.165 | 2 | 376 | 141 | 0 | 0 |
| mujoco | severe | predict | 30.165 | 2 | 376 | 141 | 0 | 0 |
| mujoco | severe | bounded | 21.034 | 3 | 376 | 538 | 0 | 0 |
