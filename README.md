# QNX Robot Faultbench

**New experiment** — [Non-clinical marker bench](phantom/README.md) · [Webots movie](phantom/results/marker-bench.mp4) · [Control diagram](phantom/architecture.svg) · [Execution receipts](phantom/receipts.md)

## Original joint-space study

A simulation-only two-joint arm experiment for Webots with a MuJoCo cross-check. The C controller builds for QNX SDP 8 x86-64. The included measurements and recording are from the Windows build.

[Watch the 21-second Webots recording](results/webots.mp4) Â· [Review every case](results/README.md) Â· [See the evaluation plan](docs/protocol.md)

![Webots held-out results](results/compare.png)

## Run on Windows

Use Python 3.11 x64, VS 2022 with C++ tools and Webots R2027a. From a fresh clone in PowerShell, set WEBOTS_HOME to the Webots installation folder if it differs from the default in bench.py. Set VCENV to the path of vcvars64.bat if using another Visual Studio edition.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
code -n .
.\run.cmd test
.\run.cmd qnx
.\run.cmd experiment
```

In VS Code use **Tasks: Run Test Task** for the default test. This recompiles the host servo, runs protocol tests and exercises both engines on seed 101. Test output stays in build/. The QNX task needs a licensed local installation with qnxsdp-env.bat under %USERPROFILE%\qnx800 or the SDP directory override. It leaves the ELF in build/ for local use only.

The experiment task runs all 72 cases, replaces results, exports 300 frames to build/ and encodes the film. Keep Webots visible with rendering enabled and leave its camera unchanged. Use a free local port 12874. Run one suite at a time. Unpack results/traces.zip as described in docs/design.md before offline scoring. The score task recomputes metrics from the CSVs without opening Webots. See [architecture and evidence](docs/design.md) and the [guest procedure](docs/qnx.md).

## Interpretation

On held-out trajectories 211 and 307 the bounded controller passed the 20% half-strength improvement criterion in both engines. Its Webots error fell by 70.4% on average. Healthy accuracy was unchanged. In severe stress, it lost 13.3% against the original schedule while spending more cycles at the torque limit. Slowing the internal reference trades punctuality for recovery. A useful next comparison is an explicit abort or replan policy with a separate completion-time objective.

![Seed 211 tracking traces with actual Webots frames](results/tracking.png)

The matched load and half-strength traces coincide exactly. Extra sensing or a different disturbance model would be needed for diagnosis. The paired runs share the same controller, model assumptions and fault injector. Engine agreement checks implementation consistency and does not establish real-world accuracy.

This is AI-assisted experimental code. No production controller, hardware validation, safety claim, contest submission or public license is implied. Review authorship, dependency rights and contest requirements before any public release.
