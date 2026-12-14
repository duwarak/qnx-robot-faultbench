# Local execution receipts

Windows x64, Python 3.11.9, VS Code 1.149.0, MSVC 19.44.35230, Webots R2027a, MuJoCo 4.1.0 and imageio-ffmpeg 0.8.2 with FFmpeg 9.0.2. Packages for running the experiments are pinned in requirements.txt. All published traces came from Windows.

|Command|Observed result|
|---|---|
|phantom.cmd test|30 integration trials across Webots, MuJoCo and MuJoCo with 2 ms substeps|
|cmd.exe /d /c phantom.cmd run|Exit 0, 60 held-out trials and 90,000 measured samples. No computation or pipe round trip exceeded 4 ms on the archived run.|
|phantom.cmd qnx|qcc -Vgcc_ntox86_64 -DPHANTOM produced ELF64 x86-64 requesting /usr/lib/ldqnx-64.so.2|
|cmd.exe /d /c run.cmd test|Exit 0, three protocol tests and a paired plant test passed after marker changes|
|Video decode in phantom/video.py|525 H.264 frames, 1280 × 800, 25 fps, 21 s|

Local marker ELF SHA-256 was 407ccaa3ba3fb6b3da5723b5847eda20361363187681de9fd56f5f1fb371c799. The executable is intentionally excluded. VS Code task commands were exercised through cmd.exe. No GUI task click is claimed.
