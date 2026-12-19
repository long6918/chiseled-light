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


# 1) 轮廓更“人”：头略大，肩略窄
rep('''      if (y < 88) {                       // 头：椭圆，在第 88 行截断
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
      return 86 - (y - 152) / 114 * 6;    // 身''',
    '''      if (y < 90) {                       // 头：椭圆，在第 90 行截断
        var dy = (y - 55) / 35;
        return 36 * Math.sqrt(Math.max(0, 1 - dy * dy));
      }
      if (y < 110) {                      // 颈：收细
        var k = (y - 90) / 20;
        return 19 - k * 6;
      }
      if (y < 152) {                      // 肩
        return 13 + 63 * Math.pow((y - 110) / 42, 0.55);
      }
      return 76 - (y - 152) / 114 * 5;    // 身''')

# 2) 先铺一层实心剪影，再撒碎片
rep('''    for (var y = 26; y < 266; y += 9) {''',
    '''    // ① 半透明实心底：让形状先立住
    var left = [], right = [];
    for (var yy = 20; yy <= 266; yy += 4) {
      var hwv = halfW(yy);
      if (hwv < 1) continue;
      left.push([120 - hwv, yy]);
      right.push([120 + hwv, yy]);
    }
    if (left.length) {
      var dstr = left.map(function (p, i) { return (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1); }).join(" ");
      for (var r2 = right.length - 1; r2 >= 0; r2--) {
        dstr += " L" + right[r2][0].toFixed(1) + " " + right[r2][1].toFixed(1);
      }
      dstr += " Z";
      svg.appendChild(make("path", { d: dstr, fill: "#1b1916", opacity: "0.30" }));
    }

    // ② 碎片：瓦片质
    for (var y = 26; y < 266; y += 9) {''')

# 3) 嘴的基准高度大一点，闭合时仍可见一道线
rep('''      cx: 120, cy: 72, rx: 8.2, ry: 4.8, fill: "#f6efe0", opacity: "0.94"''',
    '''      cx: 120, cy: 73, rx: 8.6, ry: 5.6, fill: "#f6efe0", opacity: "0.95"''')

# 4) 眼位随头上移
rep('''      cx: 108, cy: 50, rx: 4.0, ry: 2.4, fill: "#f6efe0", opacity: "0.92"''',
    '''      cx: 107, cy: 47, rx: 4.2, ry: 2.6, fill: "#f6efe0", opacity: "0.93"''')

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("js patched", n)
