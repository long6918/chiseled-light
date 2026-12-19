# -*- coding: utf-8 -*-
import urllib.request, time

hosts = [
    "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0a/Chen_Clan_Academy.jpg/800px-Chen_Clan_Academy.jpg",
    "https://zh.wikipedia.org/wiki/%E9%99%88%E5%AE%B6%E7%A5%A0",
    "https://baike.baidu.com/item/%E9%99%88%E5%AE%B6%E7%A5%A0",
    "https://cn.bing.com/images/search?q=%E9%99%88%E5%AE%B6%E7%A5%A0",
    "https://www.pexels.com",
    "https://pypi.org/simple/",
]
for h in hosts:
    t0 = time.time()
    try:
        req = urllib.request.Request(h, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            n = len(r.read(4096))
        print("OK  %-70s %4d bytes %.1fs" % (h[:70], n, time.time() - t0))
    except Exception as e:
        print("ERR %-70s %s %.1fs" % (h[:70], type(e).__name__ + ":" + str(e)[:60], time.time() - t0))
