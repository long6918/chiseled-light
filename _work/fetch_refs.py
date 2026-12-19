# -*- coding: utf-8 -*-
import json, os, urllib.parse, urllib.request, csv, time

OUT = "参考图"
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (research; contact: local)"}

def api(params):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))

cats = [
    "Category:Chen Clan Ancestral Hall",
    "Category:Guangdong Folk Art Museum",
]

rows = []
seen = set()
for cat in cats:
    try:
        data = api({
            "action": "query", "format": "json", "generator": "categorymembers",
            "gcmtitle": cat, "gcmtype": "file", "gcmlimit": "60",
            "prop": "imageinfo", "iiprop": "url|extmetadata|size",
            "iiurlwidth": "1400",
        })
    except Exception as e:
        print("cat fail", cat, e)
        continue
    pages = (data.get("query") or {}).get("pages") or {}
    print(cat, "->", len(pages), "files")
    for pid, p in pages.items():
        title = p.get("title", "")
        if title in seen:
            continue
        seen.add(title)
        info = (p.get("imageinfo") or [{}])[0]
        if not info:
            continue
        meta = info.get("extmetadata") or {}
        rows.append({
            "title": title,
            "thumb": info.get("thumburl") or info.get("url"),
            "page": info.get("descriptionurl"),
            "w": info.get("width"), "h": info.get("height"),
            "artist": (meta.get("Artist", {}) or {}).get("value", ""),
            "license": (meta.get("LicenseShortName", {}) or {}).get("value", ""),
            "desc": (meta.get("ImageDescription", {}) or {}).get("value", ""),
        })

print("total unique:", len(rows))
with open(os.path.join(OUT, "_commons_raw.json"), "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)

ok = 0
manifest = []
for i, r in enumerate(rows[:40]):
    url = r["thumb"]
    if not url:
        continue
    ext = ".jpg"
    name = "ref_%02d%s" % (i + 1, ext)
    path = os.path.join(OUT, name)
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = resp.read()
        if len(data) < 20000:
            continue
        open(path, "wb").write(data)
        ok += 1
        r2 = dict(r)
        r2["local"] = name
        manifest.append(r2)
        print("saved", name, len(data) // 1024, "KB", r["title"][:70])
    except Exception as e:
        print("dl fail", name, str(e)[:120])

with open(os.path.join(OUT, "_manifest.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["local", "title", "page", "artist", "license", "w", "h"])
    w.writeheader()
    for r in manifest:
        w.writerow({k: r.get(k, "") for k in w.fieldnames})
print("downloaded:", ok)
