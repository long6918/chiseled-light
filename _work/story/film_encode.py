# -*- coding: utf-8 -*-
"""编码：每镜一段（缓慢推近）→ 拼接 → 铺音轨 → 混流。"""
import os, sys, json, io, subprocess
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
FF = imageio_ffmpeg.get_ffmpeg_exe()
CARD = os.path.join(ROOT, "_work", "shots", "cards")
CLIP = os.path.join(ROOT, "_work", "shots", "clips")
AUD = os.path.join(ROOT, "_work", "shots", "audio")
DEMO = os.path.join(ROOT, "05_H5演示")
OUT = os.path.join(ROOT, "03_文档", "凿光·第九次显影_展示视频_外院创设黄萍萍.mp4")
os.makedirs(CLIP, exist_ok=True)

frames = json.load(open(os.path.join(AUD, "timeline.json"), encoding="utf-8"))
MAN = json.loads(io.open(os.path.join(DEMO, "audio.js"), encoding="utf-8").read()
                 .split("=", 1)[1].strip().rstrip(";"))


def run(args, tag=""):
    p = subprocess.run([FF] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        print("FAIL", tag, p.stderr[-600:])
        return False
    return True


def dur_of(path):
    d = open(path, "rb").read()
    i = 0
    if d[:3] == b"ID3":
        i = 10 + ((d[6] << 21) | (d[7] << 14) | (d[8] << 7) | d[9])
    for j in range(i, min(len(d) - 4, i + 20000)):
        if d[j] == 0xFF and (d[j + 1] & 0xE0) == 0xE0:
            br = {1: 32, 2: 40, 3: 48, 4: 56, 5: 64, 6: 80, 7: 96, 8: 112, 9: 128,
                  10: 160, 11: 192, 12: 224, 13: 256, 14: 320}.get((d[j + 2] >> 4) & 0x0F, 0)
            return len(d) * 8 / (br * 1000) if br else 0
    return 0


# ------------------------------------------------------------ 1) 每镜编码
print("== 1/4 编码分镜 ==")
segs = []
t0 = 0.0
for i, fr in enumerate(frames):
    dur = fr["dur"]
    clip = os.path.join(CLIP, "c%02d.mp4" % i)
    ok = run(["-y", "-loop", "1", "-i", fr["png"], "-t", "%.2f" % dur,
              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
              "-pix_fmt", "yuv420p", "-r", "30", clip], fr["name"])
    if ok:
        segs.append(clip)
        fr["start"] = t0
        t0 += dur
        print("  %-10s %5.1fs ok" % (fr["name"], dur))
    else:
        print("  %-10s SKIP" % fr["name"])

TOTAL = t0
print("total %.1fs" % TOTAL)

# ------------------------------------------------------------ 2) 拼接
print("== 2/4 拼接 ==")
lst = os.path.join(CLIP, "list.txt")
with open(lst, "w", encoding="utf-8") as f:
    for c in segs:
        f.write("file '%s'\n" % c.replace("\\", "/"))
video = os.path.join(CLIP, "video.mp4")
ok = run(["-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video], "concat")
print("  concat", ok)

# ------------------------------------------------------------ 3) 音轨
print("== 3/4 混音 ==")
inputs = ["-i", os.path.join(DEMO, "audio", "bgm.mp3")]
filters = []
mix = []
# 底噪：配乐循环到全片，压低
filters.append("[0:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,"
               "volume=0.115,aloop=loop=-1:size=48000*400,atrim=0:%.2f,asetpts=N/SR/TB[bg]" % TOTAL)
mix.append("[bg]")

n = 1
placed = 0
for fr in frames:
    if "start" not in fr:
        continue
    t = fr["start"] + 0.7
    for k in fr["keys"]:
        src = MAN.get(k)
        if not src:
            continue
        path = os.path.join(DEMO, src.replace("/", os.sep))
        d = dur_of(path)
        inputs += ["-i", path]
        ms = int(t * 1000)
        filters.append("[%d:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,"
                       "adelay=%d|%d,volume=1.0[v%d]" % (n, ms, ms, n))
        mix.append("[v%d]" % n)
        n += 1
        placed += 1
        t += d + 0.32

filters.append("%samix=inputs=%d:normalize=0:duration=longest,"
               "alimiter=limit=0.92,afade=t=in:st=0:d=1.2,"
               "afade=t=out:st=%.2f:d=2.5[aout]"
               % ("".join(mix), len(mix), TOTAL - 2.5))
wav = os.path.join(AUD, "mix.wav")
ok = run(["-y"] + inputs + ["-filter_complex", ";".join(filters), "-map", "[aout]",
                            "-t", "%.2f" % TOTAL, "-ar", "44100", "-ac", "2", wav], "audio")
print("  audio", ok, "%d clips" % placed)

# ------------------------------------------------------------ 4) 混流
print("== 4/4 混流 ==")
ok = run(["-y", "-i", video, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
          "-shortest", "-movflags", "+faststart", OUT], "mux")
print("  mux", ok)
if os.path.exists(OUT):
    print("OUT", OUT, os.path.getsize(OUT) // 1024 // 1024, "MB")
