# -*- coding: utf-8 -*-
"""《凿光·第九次显影》配乐生成器（程序化作曲 / 非神经模型）。

D 羽调式（D F G A C），慢速、稀疏、无鼓点：
  · 底噪：低通后的雨声床
  · 持续低音：D2 / A2 / D3 微失谐正弦，极缓的振幅起伏
  · 拨弦：加性合成（谐波随次数衰减）+ 一点失谐，模拟古琴散音
  · 石磬：非谐分音的长衰减，全曲四次
  · 混响：与合成脉冲响应做 FFT 卷积
输出 96 秒无缝循环的 mp3。
"""
import os
import numpy as np

SR = 44100
DUR = 100.0                      # 多写 4 秒，末段与开头交叉淡化
XF = 4.0
N = int(SR * DUR)
rng = np.random.default_rng(20261203)
t = np.arange(N) / SR

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "05_H5演示", "audio", "bgm.mp3")


def fftconv(x, h):
    n = len(x) + len(h) - 1
    size = 1 << (n - 1).bit_length()
    X = np.fft.rfft(x, size)
    H = np.fft.rfft(h, size)
    y = np.fft.irfft(X * H, size)[:len(x)]
    return y


def lowpass(x, hz):
    k = max(3, int(SR / hz))
    kern = np.hanning(k)
    kern /= kern.sum()
    return fftconv(x, kern)[:len(x)]


def add(buf, sig, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    m = min(len(sig), len(buf) - i)
    buf[i:i + m] += sig[:m]


# ---------------------------------------------------------------- 雨声床
noise = rng.normal(0, 1, N)
noise = lowpass(noise, 1400)
noise = lowpass(noise, 2600)
noise *= 0.55 + 0.45 * np.sin(2 * np.pi * t / 37.0 + 0.7)
noise *= 0.030

# ---------------------------------------------------------------- 持续低音
drone = np.zeros(N)
for f, a in [(73.416, 0.52), (110.000, 0.30), (146.832, 0.16)]:
    for det in (-0.13, 0.13):
        drone += a * np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6.28))
drone = lowpass(drone, 900)
lfo = 0.80 + 0.20 * np.sin(2 * np.pi * t / 23.0 - 1.1)
drone *= lfo * 0.085

# ---------------------------------------------------------------- 拨弦
def pluck(freq, dur=3.4, bright=0.46):
    m = int(SR * dur)
    tt = np.arange(m) / SR
    out = np.zeros(m)
    for k in range(1, 7):
        f = freq * k * (1 + 0.00055 * k * k)
        if f > SR * 0.45:
            break
        dec = np.exp(-tt * (1.25 + 0.62 * k))
        out += (bright ** (k - 1)) / k * dec * np.sin(2 * np.pi * f * tt + rng.uniform(0, 6.28))
    a = min(240, m)
    out[:a] *= np.linspace(0, 1, a)
    out[a:a + 120] *= np.linspace(1, 0.92, 120)
    return out * 0.16


PENTA = [146.83, 174.61, 196.00, 220.00, 261.63, 293.66, 349.23, 392.00, 440.00]
plucks = np.zeros(N)
tt = 7.0
while tt < DUR - 4:
    # 越往后越稀，留白
    gap = rng.uniform(1.6, 4.6) * (1.0 + max(0, (tt - 60) / 55.0))
    f = PENTA[rng.integers(0, len(PENTA))]
    add(plucks, pluck(f), tt)
    if rng.random() < 0.30:                     # 偶尔一对
        add(plucks, pluck(PENTA[max(0, PENTA.index(f) - 2)], 3.0, 0.4), tt + rng.uniform(0.35, 0.8))
    tt += gap


# ---------------------------------------------------------------- 石磬
def chime(freq=587.33):
    m = int(SR * 7)
    tt2 = np.arange(m) / SR
    out = np.zeros(m)
    for ratio, amp, dec in [(1.0, 1.00, 0.85), (2.76, 0.42, 1.9), (5.40, 0.20, 3.2), (8.93, 0.09, 5.0)]:
        out += amp * np.exp(-tt2 * dec) * np.sin(2 * np.pi * freq * ratio * tt2)
    return out * 0.085


bells = np.zeros(N)
for at, f in [(8.0, 587.33), (33.5, 440.00), (61.0, 523.25), (84.0, 392.00)]:
    add(bells, chime(f), at)

# ---------------------------------------------------------------- 混响
dry = noise + drone + plucks + bells
ir_len = int(SR * 1.7)
ir = rng.normal(0, 1, ir_len) * np.exp(-np.arange(ir_len) / (SR * 0.45))
ir = lowpass(ir, 1800)
ir[:int(SR * 0.02)] *= np.linspace(0, 1, int(SR * 0.02))
ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9

wet = fftconv(dry, ir)[:N]
mix = dry * 0.62 + wet * 0.55

# ---------------------------------------------------------------- 无缝循环
xf = int(XF * SR)
body = mix[:-xf].copy()
tail = mix[-xf:]
body[:xf] = body[:xf] * np.linspace(0, 1, xf) + tail * np.linspace(1, 0, xf)

# 首尾各留一点静默淡入淡出，避免接缝处的电平跳变
f = int(0.8 * SR)
body[:f] *= np.linspace(0, 1, f)
body[-f:] *= np.linspace(1, 0, f)

peak = np.max(np.abs(body)) + 1e-9
body = body / peak * 0.62
pcm = np.clip(body * 32767, -32768, 32767).astype(np.int16)

print("dur=%.1fs  peak_after=%.2f  rms=%.4f" % (len(body) / SR, 0.62, float(np.sqrt(np.mean(body ** 2)))))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
try:
    import lameenc
    enc = lameenc.Encoder()
    enc.set_bit_rate(96)
    enc.set_in_sample_rate(SR)
    enc.set_channels(1)
    enc.set_quality(3)
    mp3 = enc.encode(pcm.tobytes())
    mp3 += enc.flush()
    open(OUT, "wb").write(bytes(mp3))
    print("mp3", os.path.getsize(OUT) // 1024, "KB ->", OUT)
except Exception as e:
    wav = OUT.replace(".mp3", ".wav")
    import wave
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("mp3 failed (%s), wrote wav" % e, os.path.getsize(wav) // 1024, "KB")
