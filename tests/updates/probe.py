#!/usr/bin/python3
# UPD1 probe: every 100 ms, scheduler jitter of a 50 ms sleep + latency of a 4 KB write+fdatasync (like an app saving config);
# every 1 s: PSI some/full avg10 for io/cpu/memory (system). Writes TSV to argv[1] until argv[2] seconds pass.
import os, sys, time
out = open(sys.argv[1], 'w', buffering=1); end = time.time() + float(sys.argv[2])
f = os.open(sys.argv[1] + '.fsync.bin', os.O_WRONLY | os.O_CREAT, 0o600)
def psi(k):
    l = open('/proc/pressure/' + k).read().split('\n')
    g = lambda s: float(s.split('avg10=')[1].split()[0])
    return g(l[0]), (g(l[1]) if len(l) > 1 and l[1] else 0.0)
out.write('t\tjitter_ms\tfsync_ms\tio_some\tio_full\tcpu_some\tmem_some\n'); last = 0
while time.time() < end:
    t0 = time.monotonic(); time.sleep(0.05); j = (time.monotonic() - t0 - 0.05) * 1000
    t1 = time.monotonic(); os.pwrite(f, os.urandom(4096), 0); os.fdatasync(f); fs = (time.monotonic() - t1) * 1000
    row = [f'{time.time():.1f}', f'{j:.1f}', f'{fs:.1f}']
    if time.time() - last >= 1:
        last = time.time(); io = psi('io'); row += [f'{io[0]}', f'{io[1]}', f'{psi("cpu")[0]}', f'{psi("memory")[0]}']
    out.write('\t'.join(row) + '\n'); time.sleep(0.05)
