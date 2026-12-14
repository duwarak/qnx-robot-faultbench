# QNX target status

run.cmd qnx invokes qcc -Vgcc_ntox86_64 on src/servo.c under Windows QNX SDP 8. ntox86_64-readelf identified ELF64 x86-64 with interpreter /usr/lib/ldqnx-64.so.2. The local ELF SHA-256 was c3983623f5faa108ee7844d1ae4920ccd39dab819720df7af32c7de0bd7dbe39. Neither the SDK nor the executable is distributed.

## Proposed guest procedure

Use an authorized QNX 8 x86-64 VM with a preconfigured loopback-only SSH forward, verified host key and login configured for 127.0.0.1. The [QNX support matrix](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkqnximage.html) lists Ubuntu for QEMU. See the [official QEMU lab](https://qnx.github.io/codelabs/setup-qsti-qemu-on-ubuntu/index.html). This Windows setup has no verified QEMU path. These commands assume an existing local port 2222 and unused guest filename.

    scp -P 2222 -o StrictHostKeyChecking=yes build/servo.elf 127.0.0.1:./servo.elf
    ssh -p 2222 -o StrictHostKeyChecking=yes 127.0.0.1 "uname -a && chmod 700 ./servo.elf"
    .\.venv\Scripts\python.exe bench.py webots --guest 2222 --smoke

The guest must announce FB1 qnx. It handles parsing, stale and sequence checks, control, torque clipping and compute-budget rejection. QNX ClockCycles and the syspage clock frequency replace Windows performance counters. Inspect build/webots-guest.csv separately. Guest mode has not run. A future periodic loop needs an independent timer, bounded I/O, missed-release logging and load tests. The present loop is externally stepped. Emulated guest timing cannot establish a hardware deadline guarantee.
