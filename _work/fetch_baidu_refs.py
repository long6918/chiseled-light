# -*- coding: utf-8 -*-
import sys, io, os, csv, json, time, urllib.parse, urllib.request
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
      "Accept-Language": "zh-CN,zh;q=0.9"}
OUT = "参考图"
os.makedirs(OUT, exist_ok=True)

def baidu(word, n=30):
    params = {"tn": "resultjson_com", "ipn": "rj", "ct": "201326592", "is": "", "fp": "result",
              "fr": "", "word": word, "queryWord": word, "cl": "2", "lm": "-1", "ie": "utf-8",
              "oe": "utf-8", "st": "-1", "z": "", "ic": "", "hd": "", "latest": "", "copyright": "",
              "s": "", "se": "", "tab": "", "width": "", "height": "", "face": "0", "istype": "2",
              "qc": "", "nc": "1", "expermode": "", "nojc": "", "isAsync": "", "pn": "0",
              "rn": str(n), "gsm": "1e"}
    url = "https://image.baidu.com/search/acjson?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={**UA, "Referer": "https://image.baidu.com/"})
    with urllib.request.urlopen(req, timeout=40) as r:
        data = json.loads(r.read().decode("utf-8", "replace"))
    return [i for i in (data.get("data") or []) if i]

queries = [
    ("01_brick", "陈家祠 砖雕"),
    ("02_grey", "陈家祠 灰塑"),
    ("03_wood", "陈家祠 木雕"),
    ("04_lion", "陈家祠 石狮"),
    ("05_ridge", "陈家祠 屋脊 陶塑"),
    ("06_tower", "广州塔 夜景"),
    ("07_cbd", "广州珠江新城 夜景 航拍"),
]

rows = []
for tag, q in queries:
    try:
        items = baidu(q)
    except Exception as e:
        print(tag, "search-fail", type(e).__name__); continue
    print(tag, "results", len(items))
    got = 0
    for it in items:
        if got >= 3:
            break
        u = it.get("middleURL") or it.get("thumbURL")
        if not u:
            continue
        try:
            req = urllib.request.Request(u, headers={**UA, "Referer": "https://image.baidu.com/"})
            with urllib.request.urlopen(req, timeout=35) as resp:
                data = resp.read()
            im = Image.open(io.BytesIO(data))
            im.load()
            if min(im.size) < 600:
                continue
            im = im.convert("RGB")
            fn = "%s_%d.jpg" % (tag, got + 1)
            im.save(os.path.join(OUT, fn), quality=90)
            rows.append({"file": fn, "tag": tag, "query": q, "w": im.size[0], "h": im.size[1],
                         "title": (it.get("fromPageTitleEnc") or "")[:60], "src": u})
            got += 1
            print("   ok", fn, im.size)
        except Exception:
            continue
    time.sleep(0.3)

with open(os.path.join(OUT, "_manifest.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["file", "tag", "query", "w", "h", "title", "src"])
    w.writeheader(); w.writerows(rows)
print("TOTAL", len(rows))
