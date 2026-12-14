# Transfer test

Fit one four-tap ridge predictor to six complete physical Baxter trajectories, then test on a different workspace with a full circle and square recording. Pool the scalar prediction errors over all seven joints within each trajectory. Compare against holding the previous measurement and a one-interval linear extrapolation. No holdout tuning.

For a separate, original tabletop arm the six independent simulated drives share that predictor for delayed observations. Use a parallel gripper and a blue token. A geometric attachment requires proximity and closure, followed by release above a destination. Score task success within 25 mm and the tool path error against the same clock. Report misses even if average tracking improves. Use seed 7 for integration and 31, 47, 73 for evaluation. Pair baseline and candidate with identical initial conditions and random streams. Test nominal, disturbance and severe conditions with synthetic payload, damping, authority, encoder noise, delay and drops. Use the learned term alone as an ablation in addition to the full bounded variant.

These physical recordings contain no measurements of this virtual arm, gripper, object or injected faults. No patient, clinical task or robot interface is involved.
