# Evaluation plan

Before scoring, use seed 101 for integration and hold out 211 and 307. Compare paired controllers on the same world and clock. For each held-out half-strength trajectory in both engines, predict at least 20% lower post-onset joint RMSE against the original schedule, with no torque or sampled motion limit violations. Allow healthy regression up to 0.005 rad. No improvement criterion for severe or transport stress. Report every case, including negative changes. An identical matched-load response should falsify diagnosis from kinematics alone.

Use a 4 ms cycle and computation budget, 8 ms maximum state age and 4 ms maximum lateness. Reject older inputs, future times, replayed sequences, invalid measurements and malformed frames. Require zero dispatched torque on refusal. Log wall round trips separately. No wall-time claims from lockstep execution.
