# -*- coding: utf-8 -*-
"""导出机器可读剧情图 story_graph.json。"""
import os, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from nine_data import *  # noqa

sys.stdout.reconfigure(encoding="utf-8")

graph = {
    "schema": "chiseled-light/story-graph/1.0",
    "meta": META,
    "logline": LOGLINE,
    "vars": {
        "lumen": {"label": "光", "min": 0, "max": 100, "init": 62},
        "form": {"label": "纹", "min": -100, "max": 100, "init": 0},
        "voice": {"label": "声", "min": 0, "max": 100, "init": 12},
        "trace": {"label": "凿痕", "type": "set", "init": []},
    },
    "start": "N00",
    "nodes": [],
    "endings": [],
    "decision": [],
    "ai_points": [{k: v for k, v in zip(
        ["id", "name", "at", "output", "tools", "role"], p)} for p in AI_POINTS],
}

for n in NODES:
    choices = []
    for c in n["choices"]:
        m = c.get("mod") or {}
        choices.append({
            "key": c["k"],
            "label": c["label"],
            "cost_text": c["cost"],
            "delta": {"lumen": m.get("lumen", 0),
                      "form": m.get("form", 0),
                      "voice": m.get("voice", 0)},
            "trace": c.get("trace", ""),
            "result": c["result"],
            "next": c["to"],
            "branch": c.get("branch"),
            "item": c.get("item"),
            "ai": c.get("ai"),
        })
    graph["nodes"].append({
        "id": n["id"], "act": n["act"], "title": n["title"],
        "clock": n["clock"], "duration_s": n["dur"],
        "place": n["place"], "asset": n["asset"],
        "picture": n["picture"], "sound": n["sound"], "ui": n["ui"],
        "narration": n["mono"],
        "dialogue": [{"who": w, "line": l} for w, l in n["dial"]],
        "choices": choices,
        "generates": n.get("ai"),
        "note": n["note"],
    })

for e in ENDINGS:
    graph["endings"].append({
        "id": e["id"], "name": e["name"], "en": e["en"],
        "condition": e["cond"], "tone": e["tone"],
        "paragraphs": e["text"], "last_line": e["last"],
        "image_prompt": e["gen"],
    })

graph["decision"] = [{"step": d[0], "condition": d[1], "threshold": d[2],
                      "ending": d[3], "note": d[4]} for d in DECISION]

graph["rules"] = {
    "lumen_zero": "immediate E4, skip N10",
    "e3_unlock": {"voice": 55},
    "timeout_s": 60,
    "timeout_action": "choose N10 option 1 -> E1",
    "ai_timeout_s": 6,
    "fallback": "preset_text_by_trace_hash",
}

out = os.path.join(ROOT, "03_文档", "story_graph.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(graph, f, ensure_ascii=False, indent=2)

print("saved", out, os.path.getsize(out) // 1024, "KB",
      "| nodes:", len(graph["nodes"]), "endings:", len(graph["endings"]),
      "choices:", sum(len(n["choices"]) for n in graph["nodes"]))
