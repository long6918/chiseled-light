# -*- coding: utf-8 -*-
import io

p = r"05_H5演示/app.js"
t = io.open(p, encoding="utf-8").read()
n = 0


def rep(a, b):
    global t, n
    assert a in t, "NOT FOUND: " + a[:70]
    t = t.replace(a, b)
    n += 1


# 轮廓：头大一点、颈短一点、肩窄一点
rep('''    function halfW(y) {
      if (y < 30) return 0;
      if (y < 102) { var dy = (y - 66) / 36; return 30 * Math.sqrt(Math.max(0, 1 - dy * dy)); }
      if (y < 116) return 15;
      if (y < 152) return 15 + 77 * Math.pow((y - 116) / 36, 0.62);
      return 92 - (y - 152) / 116 * 8;
    }''',
    '''    function halfW(y) {
      if (y < 24) return 0;
      if (y < 100) { var dy = (y - 62) / 38; return 34 * Math.sqrt(Math.max(0, 1 - dy * dy)); }
      if (y < 112) return 17;
      if (y < 150) return 17 + 69 * Math.pow((y - 112) / 38, 0.60);
      return 86 - (y - 150) / 116 * 6;
    }''')

# 瓦片更细、更透、留孔
rep('''      for (var x = -hw + 4; x < hw - 4; x += 11) {
        var px = 120 + x + (rnd() - 0.5) * 5;
        var py = y + (rnd() - 0.5) * 5;
        var w = 8 + rnd() * 4.5;
        var hgt = 6 + rnd() * 3.5;
        var rot = (rnd() - 0.5) * 16;
        var r = rnd();
        var tile = make("rect", {
          x: (px - w / 2).toFixed(1), y: (py - hgt / 2).toFixed(1),
          width: w.toFixed(1), height: hgt.toFixed(1),
          fill: r > 0.962 ? "#be3a2b" : "#1b1916",
          opacity: (0.52 + rnd() * 0.44).toFixed(2),
          transform: "rotate(" + rot.toFixed(1) + " " + px.toFixed(1) + " " + py.toFixed(1) + ")"
        }, "frag");''',
    '''      for (var x = -hw + 3; x < hw - 3; x += 9) {
        var px = 120 + x + (rnd() - 0.5) * 4;
        var py = y + (rnd() - 0.5) * 4;
        var w = 6.4 + rnd() * 3.2;
        var hgt = 5.2 + rnd() * 2.8;
        var rot = (rnd() - 0.5) * 22;
        var r = rnd();
        if (rnd() < 0.09) continue;                       // 留孔：让屋脊透过来
        var tile = make("rect", {
          x: (px - w / 2).toFixed(1), y: (py - hgt / 2).toFixed(1),
          width: w.toFixed(1), height: hgt.toFixed(1),
          fill: r > 0.985 ? "#be3a2b" : "#1b1916",
          opacity: (0.26 + rnd() * 0.46).toFixed(2),
          transform: "rotate(" + rot.toFixed(1) + " " + px.toFixed(1) + " " + py.toFixed(1) + ")"
        }, "frag");''')

# 一眼一口，放大一点
rep('''    svg.appendChild(make("ellipse", {
      cx: 107, cy: 62, rx: 3.4, ry: 2.1, fill: "#f6efe0", opacity: "0.72"
    }));''',
    '''    svg.appendChild(make("ellipse", {
      cx: 105, cy: 58, rx: 4.2, ry: 2.6, fill: "#f6efe0", opacity: "0.9"
    }));''')

rep('''    var mouth = make("ellipse", {
      cx: 120, cy: 86, rx: 7.6, ry: 4.3, fill: "#f6efe0", opacity: "0.86"
    }, "mouth");''',
    '''    var mouth = make("ellipse", {
      cx: 120, cy: 84, rx: 8.6, ry: 5.0, fill: "#f6efe0", opacity: "0.94"
    }, "mouth");''')

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("js patched", n)

p = r"05_H5演示/style.css"
c = io.open(p, encoding="utf-8").read()
c = c.replace(".shade-svg{height:88%;width:auto;max-width:90%;overflow:visible}",
              ".shade-svg{height:76%;width:auto;max-width:86%;overflow:visible}")
io.open(p, "w", encoding="utf-8", newline="\n").write(c)
print("css ok")
