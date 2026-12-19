# -*- coding: utf-8 -*-
import urllib.parse, urllib.request, re

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
      "Accept-Language": "zh-CN,zh;q=0.9"}
q = "陈家祠 砖雕"
url = "https://cn.bing.com/images/search?" + urllib.parse.urlencode({"q": q, "first": "1", "count": "30"})
req = urllib.request.Request(url, headers=UA)
with urllib.request.urlopen(req, timeout=45) as r:
    page = r.read().decode("utf-8", "replace")
open("_work/bing_dump.html", "w", encoding="utf-8").write(page)
print("len", len(page))
print("iusc count", page.count("iusc"))
print("murl count", page.count("murl"))
i = page.find("murl")
print(page[max(0, i - 600): i + 300].replace("\n", " ")[:900])
