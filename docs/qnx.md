# What QNX would control

**Verified on 15 December 2026** · The two-axis controller and timing probe cross-built on Windows for QNX 8 x86-64. VirtualBox reached image loading. No guest identification or application output arrived. Wake jitter, guest execution time, misses, idle/load comparisons and guest-to-simulator operation remain **unmeasured**.

The [two-axis controller](../src/servo.c) is the QNX target. The [six-axis transfer](../six/README.md) is a separate Python model on Windows. Its 10 ms sample clock and scores do not measure the QNX target.

## Deadlines and bad data are different failures

| Mechanism | Implementation and test boundary |
|---|---|
| Periodic scheduling | [probe.c](../src/probe.c) requests 250 absolute monotonic releases spaced 4 ms apart. The next release stays tied to the original epoch, even after a late wake. It can catch up immediately after a stall. The regular simulator uses external request/response steps. |
| Freshness | The FB1 parser requires increasing sequence and logical time, observation ≤ apply ≤ now, observation age ≤ 8 ms and application lateness ≤ 4 ms. Time fields are integer microseconds. An expired observation can arrive during a perfectly punctual tick. |
| Bounded response | The two-axis adaptive gain is clamped to 1–1.9. Large error slows reference phase to as little as 35% speed. The marker build also caps extended travel in its guarded mode. Torque stays inside ±9 and ±3 N·m. Tracking alone cannot distinguish a weak motor from an opposing load. |
| Deadline handling | The stream checks a 4 ms compute budget after reading a complete frame. The probe checks completion against **scheduled release + 4 ms**, including wake lateness. A failed check dispatches zero and discards the pending state update. Zero torque still permits coasting. |
| Timing evidence | The QNX branch converts [ClockCycles](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/c/clockcycles.html) with the system page frequency. Probe rows hold release lateness and parser/controller time separately. Preallocated rows are printed after the loop. Output, network time and physical actuation are outside this measurement. |
| Fault isolation | The Windows runner and C servo use separate processes. The [adapter](../bench.py) checks the reply before use. A blocked pipe can still stall the runner. A future QNX service could separate a periodic consumer from input and logging workers, bound the mailbox to the latest valid frame and have a supervisor observe heartbeat loss. Restart policy and scheduling priorities need independent tests. |

For a 4 ms release, a 3.5 ms late wake plus 0.8 ms of computation would miss the deadline even with fresh input. This is a worked example. The probe uses fixed simulated timestamps and a stationary joint fixture, so it cannot diagnose live transport delay. Review [QNX clocks and timers](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.sys_arch/topic/kernel_CLOCKANDTIMER.html) and [message priority inheritance](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.sys_arch/topic/ipc_Priority_inheritance_messages.html) before assigning priorities. A high-priority request can change the scheduling of the receiving thread.

## Local receipt

Run these commands from the repository root with a licensed QNX SDP 8 environment. Set `SDP` to its root if needed.

```powershell
.\run.cmd test
.\run.cmd qnx
.\phantom.cmd qnx
.\probe.cmd
```

The VS Code default test used MSVC 19.44.35230, passed three protocol tests and one paired integration test on seed 101. The cross-build used `qcc -Vgcc_ntox86_64 -O2 -Wall -Wextra -Werror` (GCC 12.2), then `ntox86_64-readelf`. Both the original stream executable and the probe identified as ELF64 x86-64. The stream interpreter is `/usr/lib/ldqnx-64.so.2`. Local SHA-256 fingerprints identify this build only.

| Output under build/ | SHA-256 |
|---|---|
| servo.elf | b4f6b0f848cd6cf72678d9b79e267a23a5405728605450bb6d7e951a220ac2ca |
| probe.elf | de519e9891e679f073f0fc66e220e46bced3f50deeac1acb430ef2ff553a6376 |

[probe.cmd](../probe.cmd) also runs `mkifs probe.build build/probe.ifs`. The [buildfile](../probe.build) describes a minimal multiboot image with a serial console. For the temporary VirtualBox 7.2.8 tests, local builds selected `x86_64,bios` or `x86_64,uefi` in place of multiboot. EFI used `startup-x86 -D8250..115200 -zz -v` and an EFI system partition containing `EFI/BOOT/BOOTx64.EFI`. The disposable VM had one virtual CPU, 512 MiB RAM, no network and a file-backed COM1. It was powered off and unregistered. SDK files, disk images and target binaries stay local.

- BIOS displayed `QNX v1.2d Boot Loader` and `qnx_sdp.ifs` with no serial output during the brief check.
- EFI logged a load at `0x1400000` about 6.9 seconds after start. After 90 seconds the display still showed firmware and COM1 contained only terminal control characters. No `uname`, `FB1 qnx` or `BENCH_DONE` appeared. These observations do not establish a root cause.
- No working QEMU executable was available. The [QNX image support matrix](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkqnximage.html) lists Windows for VirtualBox and Ubuntu for QEMU. The [official QEMU lab](https://qnx.github.io/codelabs/setup-qsti-qemu-on-ubuntu/index.html) describes that alternative. Host networking and security settings were left unchanged.

## Shortest remaining test

Use an already booted, authorized QNX 8 x86-64 guest. Copy `build/probe.elf` to an unused path in its working directory and run `uname -a`, `chmod 700 ./probe.elf` and `./probe.elf` in the guest shell. This tests the periodic controller without the simulator or a new network. If an existing loopback SSH forward on port 2222 already has verified keys, these equivalent Windows commands also save a receipt.

```powershell
scp -P 2222 -o StrictHostKeyChecking=yes build/probe.elf 127.0.0.1:./probe.elf
ssh -p 2222 -o StrictHostKeyChecking=yes 127.0.0.1 "uname -a && chmod 700 ./probe.elf && ./probe.elf" | Set-Content -Encoding ascii build/guest.txt
```

Require a QNX identity, 250 consecutive rows and the completion footer. Report median, p99 and maximum `wake_late_ns` and `compute_ns` separately. Compute inter-release jitter from consecutive differences of wake lateness. Count `deadline` rows directly. Five stale observations and five duplicate sequences are injected. Without deadline interference expect five `expired` and five `sequence` rows. A deadline can mask a rejection or prevent a sequence update. Never count a missing log as zero misses.

Only after the stand-alone test, the existing stream adapter can exercise the original two-axis plant over that same preconfigured forward.

```powershell
scp -P 2222 -o StrictHostKeyChecking=yes build/servo.elf 127.0.0.1:./servo.elf
ssh -p 2222 -o StrictHostKeyChecking=yes 127.0.0.1 "chmod 700 ./servo.elf"
.\.venv\Scripts\python.exe bench.py webots --guest 2222 --smoke
```

The runner requires the `FB1 qnx` handshake and writes `build/webots-guest.csv`. Simulation time pauses during I/O. Guest timing depends on host scheduling and virtualization. This project provides no hardware deadline guarantee or safety certification.
