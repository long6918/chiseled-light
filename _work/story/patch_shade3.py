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


# 头在第 88 行收住（此时半宽约 17.7），再收到颈 16，避免“葫芦口”
rep('''    function halfW(y) {
      if (y < 24) return 0;
      if (y < 100) { var dy = (y - 62) / 38; return 34 * Math.sqrt(Math.max(0, 1 - dy * dy)); }
      if (y < 112) return 17;
      if (y < 150) return 17 + 69 * Math.pow((y - 112) / 38, 0.60);
      return 86 - (y - 150) / 116 * 6;
    }''',
    '''    function halfW(y) {
      if (y < 20) return 0;
      if (y < 88) {                       // 头：椭圆，在第 88 行截断
        var dy = (y - 56) / 34;
        return 33 * Math.sqrt(Math.max(0, 1 - dy * dy));
      }
      if (y < 110) {                      // 颈：轻微收细
        var k = (y - 88) / 22;
        return 17.4 - k * 1.4;
      }
      if (y < 152) {                      // 肩：快速外张
        return 16 + 70 * Math.pow((y - 110) / 42, 0.55);
      }
      return 86 - (y - 152) / 114 * 6;    // 身
    }''')

# 眼与嘴回到脸的范围
rep('''    svg.appendChild(make("ellipse", {
      cx: 105, cy: 58, rx: 4.2, ry: 2.6, fill: "#f6efe0", opacity: "0.9"
    }));''',
    '''    svg.appendChild(make("ellipse", {
      cx: 108, cy: 50, rx: 4.0, ry: 2.4, fill: "#f6efe0", opacity: "0.92"
    }));''')

rep('''    var mouth = make("ellipse", {
      cx: 120, cy: 84, rx: 8.6, ry: 5.0, fill: "#f6efe0", opacity: "0.94"
    }, "mouth");''',
    '''    var mouth = make("ellipse", {
      cx: 120, cy: 72, rx: 8.2, ry: 4.8, fill: "#f6efe0", opacity: "0.94"
    }, "mouth");''')

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("js patched", n)
