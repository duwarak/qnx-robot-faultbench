# Protocol fixed before evaluating the marker bench

This non-clinical exercise uses a two-axis arm to move a passive 14 mm radius round marker above a flat training board. The moving green beacon is the requested position. A red band starts at y = 424 mm. The marker infringes when its outside edge exceeds this boundary. This is a virtual exclusion zone. It exerts no reaction force. There is no model of tissue, anatomy, a procedure or human use.

Pair seed 101 for integration and 211 and 307 for evaluation. Use the same seeds and trial length in each simulator and controller. Test nominal, half torque after 1.5 s, latency of two 4 ms frames, stale bursts of four frames of age, and a deliberately conflicting target. Delay bursts occupy 8 ticks in 50 after 1.5 s. In conflict, the request is enlarged throughout and deliberately enters the red strip. The bounded variant caps its amplitude while the baseline follows it. Both always validate message age. No fault label reaches the servo. The conflict selector encodes the reference size only.

Predictions for each held-out pair in each engine

- Reduce post-onset half-torque marker RMSE at least 20% against the unmodified request.
- Within 1 mm nominal RMSE regression. No incursions under the guarded conflicting request, with positive baseline incursions. Report the tracking penalty.
- Reject every observation older than 8 ms and dispatch zero on rejection. Accept in-budget 8 ms latency. Log all torque clipping, computation overruns and motion limit excursions separately.
- Check measured endpoint against kinematics within 1 mm, compare matched RMSE across engines within 2 mm and repeat MuJoCo with two 2 ms physics substeps per 4 ms command. Report failed thresholds. Also score virtual boundaries shifted by ±5 mm without altering physics.

Count incursions per 4 ms sample over the full 6 s and report both episodes and maximum penetration. RMSE is the square root of mean squared planar distance to the original request during the final 4.5 s. Zero dispatched torque is only a simulation fallback. No clinical or safety inference follows.
