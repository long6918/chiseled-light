# -*- coding: utf-8 -*-
import io

# 作品介绍：视频已完成
p = r"_work\story\build_intro_doc.py"
t = io.open(p, encoding="utf-8").read()
old = '''       ["在线访问", "需部署后提供链接"],
       ["展示视频", "脚本已完成（叙事脚本第十章），待录制"]],'''
assert old in t, "video row"
t = t.replace(old, '''       ["在线访问", "需部署后提供链接"],
       ["展示视频", "已完成：1920×1080 / 30fps / AAC 立体声 / 3 分 51 秒 / 37 MB"]],''')

old2 = '''       ["展示视频", "MP4 1920×1080，≤5 分钟", "赛事「展示视频」"]],'''
assert old2 in t, "video row 2"
t = t.replace(old2, '''       ["凿光·第九次显影_展示视频.mp4", "1920×1080 / 30fps / 3:51 / 37 MB", "赛事「展示视频」"]],''')
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("intro doc patched")

# README
p = r"README_交付说明.md"
r = io.open(p, encoding="utf-8").read()
old3 = "1. **展示视频（≤5 分钟）**：分镜脚本见叙事脚本第十章。录屏而非实拍；第 0 秒起要有\"AI 生成\"标识并持续 ≥2 秒。"
assert old3 in r, "readme video"
r = r.replace(old3, "1. ~~展示视频~~ 已生成：`03_文档/凿光·第九次显影_展示视频.mp4`，1920×1080 / 30fps / 3 分 51 秒 / 37 MB。"
                   "做法是逐镜采集真实界面后按剧本剪辑，音轨由 31 段语音与配乐合成；第 0 秒起为全屏「AI生成」标识，持续 2.6 秒。")
io.open(p, "w", encoding="utf-8", newline="\n").write(r)
print("readme patched")
