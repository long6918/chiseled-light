# -*- coding: utf-8 -*-
import io

p = r"_work\story\film_build.py"
t = io.open(p, encoding="utf-8").read()

# 1) 恢复 n09b，指向 n09 的底图，但用推近裁切做区分
old = '''    ("n09", 21.0, ["N09:d9", "N09:d10", "N09:d11", "N09:d12"],
     "N09 · 九叔｜你看见我了吗"),'''
if old not in t:
    old2 = '''    ("MISSING_N09B", 21.0,'''
    # 用行定位替换
    lines = t.split("\n")
    out = []
    for ln in lines:
        if "n09b" in ln or ("21.0" in ln and "N09" in ln and "d9" in ln):
            continue
        out.append(ln)
    t = "\n".join(out)

# 插入新的 n09b 条目（在 n10 之前）
anchor = '''    ("n10", 10.0, [], "N10 · 第九刀｜三个动作，一个隐藏"),'''
assert anchor in t, "n10 anchor"
new_entry = '''    ("n09b", 21.0, ["N09:d9", "N09:d10", "N09:d11", "N09:d12"],
     "N09 · 九叔｜你看见我了吗"),
'''
t = t.replace(anchor, new_entry + anchor)

# 2) 渲染时支持：n09b 用 n09 图，放大裁切
old_render = '''        src = os.path.join(FILM, name + ".png")
        if not os.path.exists(src):
            print("MISSING frame", name)
            continue
        frame_phone(src, label, "STEP").save(png)'''
assert old_render in t, "render anchor"
new_render = '''        base_name = "n09" if name == "n09b" else name
        src = os.path.join(FILM, base_name + ".png")
        if not os.path.exists(src):
            print("MISSING frame", name)
            continue
        card = frame_phone(src, label, "STEP")
        if name == "n09b":                     # 推近：裁中间再放大回去
            cw, ch = 1400, 788
            card = card.crop(((W - cw) // 2 + 60, (H - ch) // 2 - 20,
                              (W + cw) // 2 + 60, (H + ch) // 2 - 20)).resize((W, H), Image.LANCZOS)
        card.save(png)'''
t = t.replace(old_render, new_render)

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("patched")
