# -*- coding: utf-8 -*-
import re, json, os, html, io, urllib.parse, urllib.request, csv, time
from PIL import Image

OUT = "参考图"
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
      "Accept-Language": "zh-CN,zh;q=0.9"}

queries = [
    ("01砖雕", "陈家祠 砖雕"),
    ("02灰塑", "陈家祠 灰塑 屋脊"),
    ("03木雕", "陈家祠 木雕"),
    ("04石狮", "陈家祠 石狮子"),
    ("05广州塔", "广州塔 夜景"),
    ("06CBD", "广州珠江新城 夜景 鸟瞰"),
]

def bing_images(q):
    url = "https://cn.bing.com/images/search?" + urllib.parse.urlencode(
        {"q": q, "first": "1", "mkt": "zh-CN", "setlang": "zh-Hans",
         "qft": "+filterui:photo-photo", "form": "IRFLTR"})
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=45) as r:
        page = r.read().decode("utf-8", "replace")
    out = []
    for m in re.finditer(r'class="iusc"[^>]*?\sm="([^"]+)"', page):
        try:
            obj = json.loads(html.unescape(m.group(1)))
        except Exception:
            continue
        if obj.get("murl"):
            out.append(obj)
    return out

rows = []
for tag, q in queries:
    try:
        res = bing_images(q)
    except Exception as e:
        print(tag, "search fail", str(e)[:100]); continue
    print(tag, q, "->", len(res))
    got = 0
    for obj in res:
        if got >= 4:
            break
        u = obj.get("turl") or obj.get("murl")
        try:
            req = urllib.request.Request(u, headers={**UA, "Referer": "https://cn.bing.com/"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read()
            im = Image.open(io.BytesIO(data))
            if min(im.size) < 320:
                continue
            fn = "%s_%d.jpg" % (tag, got + 1)
            if im.mode not in ("RGB",):
                im = im.convert("RGB")
            im.save(os.path.join(OUT, fn), quality=88)
            rows.append({"file": fn, "tag": tag, "query": q, "w": im.size[0], "h": im.size[1],
                         "page": obj.get("purl", ""), "src": obj.get("murl", "")})
            got += 1
            print("   ", fn, im.size, obj.get("purl", "")[:70])
        except Exception:
            continue
    time.sleep(0.4)

with open(os.path.join(OUT, "_manifest.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["file", "tag", "query", "w", "h", "page", "src"])
    w.writeheader(); w.writerows(rows)
print("TOTAL", len(rows))
