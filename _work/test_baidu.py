# -*- coding: utf-8 -*-
import urllib.parse, urllib.request, json, io

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
      "Accept-Language": "zh-CN,zh;q=0.9"}

def baidu(word, n=10):
    params = {"tn": "resultjson_com", "ipn": "rj", "ct": "201326592", "is": "", "fp": "result",
              "fr": "", "word": word, "queryWord": word, "cl": "2", "lm": "-1", "ie": "utf-8",
              "oe": "utf-8", "st": "-1", "z": "", "ic": "", "hd": "", "latest": "", "copyright": "",
              "s": "", "se": "", "tab": "", "width": "", "height": "", "face": "0", "istype": "2",
              "qc": "", "nc": "1", "expermode": "", "nojc": "", "isAsync": "", "pn": "0",
              "rn": str(n), "gsm": "1e"}
    url = "https://image.baidu.com/search/acjson?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={**UA, "Referer": "https://image.baidu.com/"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read().decode("utf-8", "replace")
    data = json.loads(raw)
    out = []
    for item in data.get("data") or []:
        if not item:
            continue
        out.append({
            "thumb": item.get("thumbURL"), "mid": item.get("middleURL"),
            "from": item.get("fromPageTitleEnc"), "w": item.get("width"), "h": item.get("height"),
        })
    return out

for w in ["陈家祠 砖雕", "陈家祠 灰塑 屋脊"]:
    try:
        r = baidu(w)
        print("BAIDU", w, "->", len(r))
        for x in r[:5]:
            print("   ", x["w"], x["h"], str(x["from"])[:50], str(x["thumb"])[:80])
    except Exception as e:
        print("BAIDU fail", w, type(e).__name__, str(e)[:120])
