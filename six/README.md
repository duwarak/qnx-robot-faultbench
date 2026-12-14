# Six-axis transfer checkpoint

## Physical measurements

Eight complete left-arm recordings from [Valencia-Vidal et al., Baxter robot dataset for learning dynamic models](https://doi.org/10.5281/zenodo.17035193), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [acquisition paper](https://digibug.ugr.es/handle/10481/106390) and [file checksums and split](manifest.json). Source files remain outside Git.

Six trajectories trained a shared ridge predictor for joint angle five samples ahead (nominally 10 ms at 500 Hz). Both complete p60_t140 trajectories were held out. Across 41,650 seven-joint scalar predictions, pooled RMSE was 5.376 mrad for holding the last angle, 1.153 for linear extrapolation and 1.074 for ridge. [Per-recording scores](results/measurements.csv) and [weights](results/predictor.json).

## Separate simulated integration test

[MuJoCo seed 7](results/mujoco-integration.csv) completed three inert token transfers. Tool path RMSE was 5.0656 mm baseline, 4.4022 mm predictor-only and 3.3518 mm with bounded adaptation. The six-axis model uses synthetic independent drive dynamics, prescribed joint positions in MuJoCo and geometric attachment between pickup and release. No physical grasp, fault or clinical measurements are implied.

From the repository root use the configured Python environment and run python six/fetch.py, python six/train.py and python six/trial.py mujoco --test in order. The measured-data files download into build/six.

This is a single integration seed. The full randomized evaluation, six-axis Webots recording, Isaac Lab execution and QNX guest execution remain unverified. Windows memory exhaustion interrupted simulator setup. Earlier two-axis results are separate.
