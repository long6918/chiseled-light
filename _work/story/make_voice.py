# -*- coding: utf-8 -*-
"""用 edge-tts 生成全部角色语音，并写出 H5 用的 audio.js 清单。

九叔：zh-CN-YunyeNeural（低沉、克制）· 语速 −14% · 音高 −4Hz
阿光：zh-CN-YunxiNeural（年轻、偏快）· 语速 +4% · 音高 +3Hz
旁白：zh-CN-YunyangNeural（中性播报）· 语速 −8%
"""
import asyncio, io, os, sys, json
import edge_tts

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8")
from nine_data import NODES, ENDINGS  # noqa

OUTDIR = os.path.join(ROOT, "05_H5演示", "audio")
os.makedirs(OUTDIR, exist_ok=True)

VOICE = {
    "九叔": ("zh-CN-YunjianNeural", "-20%", "-6Hz"),
    "阿光": ("zh-CN-YunxiNeural", "+4%", "+3Hz"),
    "旁白": ("zh-CN-YunyangNeural", "-8%", "-1Hz"),
}

jobs = []          # (key, text, who)

# 对白
for n in NODES:
    di = 0
    for who, line in n["dial"]:
        if who not in ("九叔", "阿光"):
            continue
        jobs.append(("%s:d%d" % (n["id"], di), line, who))
        di += 1

# 序章旁白
for i, line in enumerate(next(n for n in NODES if n["id"] == "N00")["mono"]):
    jobs.append(("N00:n%d" % i, line, "旁白"))

# 结局末句
for e in ENDINGS:
    jobs.append(("%s:last" % e["id"], e["last"], "九叔" if e["id"] == "E3" else "旁白"))

sem = asyncio.Semaphore(3)
done, failed = [], []


async def one(key, text, who):
    v, rate, pitch = VOICE[who]
    path = os.path.join(OUTDIR, key.replace(":", "_") + ".mp3")
    if os.path.exists(path) and os.path.getsize(path) > 1200:
        done.append((key, path, os.path.getsize(path)))
        return
    async with sem:
        for attempt in range(3):
            try:
                c = edge_tts.Communicate(text, v, rate=rate, pitch=pitch)
                await c.save(path)
                if os.path.getsize(path) < 1200:
                    raise ValueError("too small")
                done.append((key, path, os.path.getsize(path)))
                return
            except Exception as ex:
                if attempt == 2:
                    failed.append((key, str(ex)[:80]))
                    return
                await asyncio.sleep(2 + attempt * 3)


async def main():
    await asyncio.gather(*[one(k, t, w) for k, t, w in jobs])
    manifest = {}
    for key, path, _ in done:
        manifest[key] = "audio/" + os.path.basename(path)
    js = "window.VOICE = " + json.dumps(manifest, ensure_ascii=False, indent=1) + ";\n"
    io.open(os.path.join(ROOT, "05_H5演示", "audio.js"), "w", encoding="utf-8", newline="\n").write(js)
    total = sum(s for _, _, s in done)
    print("ok %d / %d   total %.1f MB" % (len(done), len(jobs), total / 1048576))
    for k, e in failed:
        print("FAIL", k, e)


asyncio.run(main())
