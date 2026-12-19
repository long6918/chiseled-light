# -*- coding: utf-8 -*-
"""离线校验 mp3：找帧同步、估算时长与码率。"""
import os, sys, glob
sys.stdout.reconfigure(encoding="utf-8")

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "05_H5演示", "audio")
BR = {  # kbps
    0b0001: 32, 0b0010: 40, 0b0011: 48, 0b0100: 56, 0b0101: 64, 0b0110: 80,
    0b0111: 96, 0b1000: 112, 0b1001: 128, 0b1010: 160, 0b1011: 192,
    0b1100: 224, 0b1101: 256, 0b1110: 320,
}
SR = {0: 44100, 1: 48000, 2: 32000}

ok = bad = 0
total = 0.0
rows = []
for f in sorted(glob.glob(os.path.join(D, "*.mp3"))):
    data = open(f, "rb").read()
    i = 0
    if data[:3] == b"ID3":
        sz = (data[6] << 21) | (data[7] << 14) | (data[8] << 7) | data[9]
        i = 10 + sz
    sync = None
    for j in range(i, min(len(data) - 4, i + 8192)):
        if data[j] == 0xFF and (data[j + 1] & 0xE0) == 0xE0:
            sync = j
            break
    if sync is None:
        bad += 1
        rows.append((os.path.basename(f), "NO FRAME", 0, 0))
        continue
    h = data[sync:sync + 4]
    br_i = (h[2] >> 4) & 0x0F
    sr_i = (h[2] >> 2) & 0x03
    kbps = BR.get(br_i)
    srate = SR.get(sr_i)
    dur = len(data) * 8 / (kbps * 1000) if kbps else 0
    ok += 1
    total += dur
    rows.append((os.path.basename(f), "%d kbps / %d Hz" % (kbps or 0, srate or 0), dur, len(data)))

print("ok=%d bad=%d total=%.1fs" % (ok, bad, total))
for r in rows[:6] + rows[-4:]:
    print("  %-14s %-16s %5.2fs  %6dB" % r)
