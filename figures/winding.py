#!/usr/bin/env python3
"""Generate the figures for the winding-number article.

Reuses the SVG helpers and palette from topology.py so the series looks
like one book. Run from the repository root:

    python3 figures/winding.py
"""
import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from topology import (  # noqa: E402
    AMBER,
    BLUE,
    GREEN,
    INK,
    LINE,
    MONO,
    MUTED,
    PANEL,
    PAPER,
    RED,
    SANS,
    SERIF,
    SVG,
    W,
    kicker,
    panel,
    title,
)


# ----------------------------------------------------------------- helpers
def dot(s, x, y, color=RED, r=7):
    s.circle(x, y, r + 4, fill="none", stroke=color, sw=1.2, opacity=0.45)
    s.circle(x, y, r, fill=color, stroke=PAPER, sw=1.6)


def arrowhead(s, p, q, color=INK, size=9):
    """A filled triangle at p pointing away from q."""
    dx, dy = p[0] - q[0], p[1] - q[1]
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    ax, ay = p[0] - ux * size, p[1] - uy * size
    bx, by = ax + nx * size * 0.55, ay + ny * size * 0.55
    cx, cy = ax - nx * size * 0.55, ay - ny * size * 0.55
    s.path(f"M {p[0]:.1f} {p[1]:.1f} L {bx:.1f} {by:.1f} L {cx:.1f} {cy:.1f} Z",
           fill=color, stroke=color, sw=0.4)


def arrow_on(s, pts, idx, color=INK, size=9):
    n = len(pts)
    arrowhead(s, pts[idx % n], pts[(idx - 3) % n], color, size)


def circle_pts(cx, cy, r, start=0.0, turns=1.0, n=240):
    out = []
    for i in range(n + 1):
        a = start + 2 * math.pi * turns * i / n
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def wiggle_pts(cx, cy, r, amp, k, phase=0.0, n=320):
    out = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        rr = r + amp * math.sin(k * a + phase)
        out.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return out


def spiral_pts(cx, cy, r0, r1, turns, n=320):
    out = []
    for i in range(n + 1):
        f = i / n
        a = 2 * math.pi * turns * f
        rr = r0 + (r1 - r0) * f
        out.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    out.append(out[0])
    return out


def curve(s, pts, color=INK, sw=2.4, dash=None, fill="none"):
    s.poly(pts, color=color, sw=sw, dash=dash, fill=fill)


def label(s, x, y, txt, color=INK, size=15, anchor="start", weight="600",
          family=SANS):
    s.text(x, y, txt, size=size, fill=color, anchor=anchor, weight=weight,
           family=family)


# ----------------------------------------------------------------- figure 1
def fig_zoo():
    h = 700
    s = SVG(W, h)
    kicker(s, "图 1 / WHAT THE INTEGER COUNTS")
    title(s, "同一个洞，四种绕法",
          "绕数不关心绳子的形状，只关心绕了几圈 —— 而且圈数只能是整数")

    def box(x, y, w, hh, head, sub, color):
        panel(s, x, y, w, hh)
        label(s, x + 20, y + 30, head, color=color, size=15, weight="700",
              family=MONO)
        s.text(x + 20, y + 52, sub, size=11.8, fill=MUTED)

    # w = 0 : the loop misses the hole
    x, y = 40, 150
    box(x, y, 400, 226, "w = 0", "环路没有围住洞", MUTED)
    cx, cy = x + 200, y + 128
    dot(s, cx, cy, RED)
    pts = circle_pts(cx + 92, cy, 46)
    curve(s, pts, GREEN, 2.6)
    arrow_on(s, pts, 60, GREEN)
    s.text(cx + 150, cy + 6, "洞在外面", size=11.5, fill=MUTED)

    # w = +1
    x, y = 460, 150
    box(x, y, 400, 226, "w = +1", "逆时针绕一圈", GREEN)
    cx, cy = x + 200, y + 128
    pts = wiggle_pts(cx, cy, 58, 7, 3)
    dot(s, cx, cy, RED)
    curve(s, pts, GREEN, 2.6)
    arrow_on(s, pts, 40, GREEN)
    arrow_on(s, pts, 200, GREEN)

    # w = -1
    x, y = 40, 400
    box(x, y, 400, 226, "w = −1", "顺时针绕一圈", BLUE)
    cx, cy = x + 200, y + 128
    pts = wiggle_pts(cx, cy, 58, 7, 3)[::-1]
    dot(s, cx, cy, RED)
    curve(s, pts, BLUE, 2.6)
    arrow_on(s, pts, 40, BLUE)
    arrow_on(s, pts, 200, BLUE)

    # w = +2
    x, y = 460, 400
    box(x, y, 400, 226, "w = +2", "同一个方向绕两圈", AMBER)
    cx, cy = x + 200, y + 128
    pts = spiral_pts(cx, cy, 30, 66, 2)
    dot(s, cx, cy, RED)
    curve(s, pts, AMBER, 2.6)
    arrow_on(s, pts, 50, AMBER)
    arrow_on(s, pts, 210, AMBER)
    s.text(cx + 72, cy + 4, "收口", size=10.5, fill=AMBER)

    s.text(40, 660, "把绳子拉紧、抖松、甚至绕着洞甩来甩去，只要不穿过洞，这个整数就不变。",
           size=14, fill=INK)
    s.text(40, 686, "它会变的方式只有一种：让绳子从洞里穿过去 —— 但那时它已经不是洞外面的环路了。",
           size=13.2, fill=MUTED)
    s.save("wind-01-zoo")


# ----------------------------------------------------------------- figure 2
def fig_lift():
    h = 650
    s = SVG(W, h)
    kicker(s, "图 2 / THE LIFT")
    title(s, "方向角，提升成一条直线",
          "方向是一个圆；把角度一位一位地记下来，就得到一条直线上的路径")

    # left: the direction circle
    cx, cy, r = 245, 370, 104
    s.circle(cx, cy, r, stroke=INK, sw=2.2)
    s.text(cx, cy - r - 24, "方向空间 S¹", size=13, fill=MUTED, anchor="middle")
    pts = circle_pts(cx, cy, r, start=-math.pi / 2)
    curve(s, pts, GREEN, 2.2)
    arrow_on(s, pts, 50, GREEN, 8)
    dot(s, cx + r, cy, INK, 4.5)
    s.text(cx + r + 14, cy + 5, "1", size=14, fill=INK, family=MONO)
    s.text(cx, cy + 4, "绕两圈", size=16, fill=INK, anchor="middle", weight="700")
    s.text(cx, cy + 28, "= 把这个圆走两遍", size=11.8, fill=MUTED,
           anchor="middle")

    s.arrow((395, 350), (495, 350), color=INK, sw=2.2)
    label(s, 445, 330, "提升", color=INK, size=13, anchor="middle")
    label(s, 445, 376, "mod 2π", color=MUTED, size=11.5, anchor="middle")

    # right: the lift
    x0, x1 = 545, 850
    y0, y1 = 510, 230
    for k, lab in [(0, "0"), (1, "2π"), (2, "4π")]:
        yy = y0 - (y0 - y1) * k / 2
        s.line((x0, yy), (x1, yy), color=LINE, sw=1.1, dash="5 6")
        s.text(x0 - 12, yy + 5, lab, size=12, fill=MUTED, anchor="end",
               family=MONO)
    s.line((x0, y0 - 6), (x0, y1), color=INK, sw=1.4)
    s.line((x0, y0), (x1, y0), color=INK, sw=1.4)
    s.text(x1, y0 + 24, "t", size=14, fill=INK, anchor="middle", style="italic",
           family=SERIF)
    s.text(x0 - 14, y1 - 8, "θ", size=14, fill=INK, anchor="end", style="italic",
           family=SERIF)

    pts = []
    for i in range(241):
        t = i / 240
        th = 4 * math.pi * t + 0.5 * math.sin(4 * math.pi * t)
        pts.append((x0 + (x1 - x0) * t, y0 - (y0 - y1) * th / (4 * math.pi)))
    curve(s, pts, RED, 2.6)
    for f in [0.0, 0.25, 0.5, 0.75, 1.0]:
        i = int(f * 240)
        s.circle(pts[i][0], pts[i][1], 4.4, fill=RED, stroke=PAPER, sw=1.2)
    s.text(pts[0][0] + 8, pts[0][1] + 20, "t=0", size=11, fill=RED,
           family=MONO)
    s.text(pts[-1][0] - 6, pts[-1][1] - 12, "t=1", size=11, fill=RED,
           anchor="end", family=MONO)
    s.text(792, 258, "θ(t)", size=13, fill=RED, family=MONO, weight="600")

    s.text(x0 + 10, 556, "Δθ = θ(1) − θ(0) = 2πw", size=13, fill=INK,
           family=MONO, weight="600")
    s.text(40, 602, "t=0 与 t=1 在圆上是同一个方向，但在直线上差了一个 2π 的整数倍。",
           size=14, fill=INK)
    s.text(40, 628, "这个差就是绕数：w = (θ(1) − θ(0)) / 2π。",
           size=13.5, fill=MUTED)
    s.save("wind-02-lift")


# ----------------------------------------------------------------- figure 3
def fig_local():
    h = 590
    s = SVG(W, h)
    kicker(s, "图 3 / LOCAL ANGLES, GLOBAL OBSTRUCTION")
    title(s, "局部总有角度，整体差一个整数",
          "arg 不是一个整体函数：绕一圈回来，它换了一层")

    # left: a loop that does not enclose the hole
    panel(s, 40, 145, 400, 340)
    label(s, 64, 180, "不围住洞：角度回到原值", color=GREEN, size=13.5,
          weight="700")
    hx, hy = 245, 345
    dot(s, hx, hy, RED, 6)
    s.text(hx - 12, hy + 24, "洞", size=11, fill=RED, anchor="end")
    s.line((hx, hy - 6), (hx, 200), color=AMBER, sw=1.4, dash="6 6")
    s.text(hx + 8, 214, "割线", size=10.5, fill=AMBER)
    pts = circle_pts(318, 325, 58)
    curve(s, pts, INK, 2.4)
    arrow_on(s, pts, 55, INK)
    s.text(318, 252, "环路", size=11.5, fill=MUTED, anchor="middle")
    s.text(64, 450, "arg 在这条环路外可以连续选；", size=11.8, fill=MUTED)
    s.text(64, 470, "绕一圈回来，θ 回到原值。", size=11.8, fill=MUTED)

    # right: a loop that encloses the hole
    panel(s, 460, 145, 400, 340)
    label(s, 484, 180, "围住洞：角度多 2π", color=AMBER, size=13.5, weight="700")
    hx2, hy2 = 660, 345
    dot(s, hx2, hy2, RED, 6)
    s.line((hx2, hy2 - 6), (hx2, 200), color=AMBER, sw=1.4, dash="6 6")
    s.text(hx2 - 10, 246, "θ = 0", size=10.5, fill=MUTED, anchor="end",
           family=MONO)
    s.text(hx2 + 10, 246, "θ = 2π", size=10.5, fill=MUTED, family=MONO)
    pts = circle_pts(hx2, hy2, 84)
    curve(s, pts, INK, 2.4)
    arrow_on(s, pts, 55, INK)
    s.text(484, 450, "绕一圈回来，角度多了 2π；", size=11.8, fill=MUTED)
    s.text(484, 470, "绕数就是“差了几个 2π”。", size=11.8, fill=MUTED)

    s.text(40, 530, "这不是缺陷，而是绕数的来源：局部平凡的东西，整体上可以差一个整数。",
           size=14.2, fill=INK)
    s.text(40, 556, "整数的这个“差”，在物理里叫单值化（monodromy），在复分析里叫分支，在拓扑里叫绕数。",
           size=13, fill=MUTED)
    s.save("wind-03-local")


# ----------------------------------------------------------------- figure 4
def fig_crossing():
    h = 650
    s = SVG(W, h)
    kicker(s, "图 4 / COUNTING CROSSINGS")
    title(s, "穿越数：数穿过射线的次数",
          "每穿过一次记 +1 或 −1；总和与射线的方向无关")

    # left: a pentagram, wound twice around its centre
    panel(s, 30, 145, 520, 390)
    cx, cy = 290, 340
    r, off = 132, 0.9
    pent = [(cx + r * math.cos(2 * math.pi * k / 5 + math.pi / 2 + off),
             cy - r * math.sin(2 * math.pi * k / 5 + math.pi / 2 + off))
            for k in range(5)]
    poly = [pent[i] for i in [0, 2, 4, 1, 3]][::-1]
    qx, qy = cx, cy
    dot(s, qx, qy, RED, 6.5)
    s.text(qx + 10, qy + 24, "q", size=12.5, fill=RED, family=MONO)
    s.line((qx, qy), (525, qy), color=RED, sw=1.4, dash="7 6")
    s.text(518, qy - 10, "射线", size=11.5, fill=RED, anchor="end")
    curve(s, poly + [poly[0]], INK, 2.4)
    for i in (0, 2, 4):
        arrow_on(s, poly, i, INK, 7)

    # crossings of the rightward ray y = qy, x > qx
    hits = []
    for i in range(5):
        a, b = poly[i], poly[(i + 1) % 5]
        if (a[1] <= qy) != (b[1] <= qy):
            t = (qy - a[1]) / (b[1] - a[1])
            x = a[0] + t * (b[0] - a[0])
            if x > qx:
                sign = 1 if b[1] > a[1] else -1
                hits.append((x, sign))
    hits.sort()
    wn = 0
    for x, sign in hits:
        wn += sign
        col = GREEN if sign > 0 else BLUE
        s.circle(x, qy, 6.5, fill=col, stroke=PAPER, sw=1.6)
        s.text(x, qy - 13 if x > 370 else qy + 24,
               ("+1" if sign > 0 else "−1"), size=12.5,
               fill=col, anchor="middle", family=MONO, weight="700")
    label(s, 60, 500, "w = %+d" % wn, color=INK, size=17, family=MONO)
    s.text(60, 522, "每次向上穿过 +1，向下穿过 −1。", size=11.8, fill=MUTED)

    # right: the half-open rule
    panel(s, 570, 145, 300, 390)
    label(s, 592, 180, "半开规则", color=AMBER, size=14, weight="700")
    s.line((596, 300), (840, 300), color=AMBER, sw=1.4, dash="6 6")
    s.text(600, 288, "射线 y = q.y", size=10.5, fill=AMBER, family=MONO)
    # the two branches
    s.arrow((650, 230), (740, 370), color=GREEN, sw=2.4)
    s.arrow((650, 370), (740, 230), color=BLUE, sw=2.4)
    s.text(752, 330, "算 +1", size=12, fill=GREEN, weight="700")
    s.text(752, 250, "算 −1", size=12, fill=BLUE, weight="700")
    s.text(592, 430, "每条边只属于一个分支；", size=11.2, fill=INK)
    s.text(592, 452, "顶点被两条相邻边共享，", size=11.2, fill=INK)
    s.text(592, 474, "两条边一进一出，正好算一次。", size=11.2, fill=INK)
    s.text(592, 510, "a.y ≤ q.y < b.y  →  +1", size=10.5, fill=MUTED,
           family=MONO)
    s.text(592, 530, "b.y ≤ q.y < a.y  →  −1", size=10.5, fill=MUTED,
           family=MONO)

    s.text(40, 590, "这条射线可以随便换方向：只要不经过顶点，总和就不变。",
           size=14, fill=INK)
    s.text(40, 616, "为什么？因为“穿过射线”就是角度 θ(t) 穿过某个固定值的次数。",
           size=13, fill=MUTED)
    s.save("wind-04-crossing")


# ----------------------------------------------------------------- figure 5
def fig_rule():
    h = 620
    s = SVG(W, h)
    kicker(s, "图 5 / THE NONZERO WINDING RULE")
    title(s, "字体渲染里的绕数",
          "TrueType 和 PostScript 决定一个像素填不填，用的就是 w ≠ 0")

    ax, ay, r = 320, 300, 105
    bx, by = 460, 300
    for cx, cy in [(ax, ay), (bx, by)]:
        s.circle(cx, cy, r, fill=GREEN, stroke="none", opacity=0.07)
        s.circle(cx, cy, r, stroke=INK, sw=2.2)
    a1 = circle_pts(ax, ay, r)
    b1 = circle_pts(bx, by, r)
    for pts in (a1, b1):
        arrow_on(s, pts, 70, GREEN)
        arrow_on(s, pts, 210, GREEN)

    label(s, 252, 300, "w = 1", color=GREEN, size=14, anchor="middle",
          family=MONO)
    label(s, 390, 300, "w = 2", color=AMBER, size=14, anchor="middle",
          family=MONO)
    label(s, 528, 300, "w = 1", color=GREEN, size=14, anchor="middle",
          family=MONO)
    label(s, 730, 190, "w = 0", color=MUTED, size=14, family=MONO)

    # table
    rows = [
        ("外部", "0", "不填", "不填", MUTED),
        ("左瓣", "1", "填", "填", GREEN),
        ("重叠", "2", "填", "不填", AMBER),
        ("右瓣", "1", "填", "填", GREEN),
    ]
    x0, y0 = 610, 250
    s.line((x0, y0), (860, y0), color=LINE, sw=1.2)
    headings = ["区域", "w", "非零", "奇偶"]
    xs = [x0, x0 + 58, x0 + 118, x0 + 180]
    for x, htxt in zip(xs, headings):
        s.text(x, y0 - 12, htxt, size=11, fill=MUTED, weight="700")
    for i, (name, wv, nz, eo, col) in enumerate(rows):
        y = y0 + 30 + i * 34
        s.text(xs[0], y, name, size=12, fill=INK)
        s.text(xs[1], y, wv, size=12, fill=col, family=MONO, weight="700")
        s.text(xs[2], y, nz, size=12, fill=INK)
        s.text(xs[3], y, eo, size=12, fill=INK)
        s.line((x0, y + 12), (860, y + 12), color="#EDE5D8", sw=1)

    s.text(40, 496, "非零规则：w ≠ 0 就填，所以重叠区（w = 2）也填。", size=13.2,
           fill=INK)
    s.text(40, 522, "奇偶规则只看 w 的奇偶，重叠区反而不填。", size=13.2, fill=INK)
    s.text(40, 552, "同一个字形轮廓、两种填充结果，差别只是一个整数。", size=12.8,
           fill=MUTED)
    s.save("wind-05-rule")


# ----------------------------------------------------------------- figure 6
def fig_grid():
    h = 700
    s = SVG(W, h)
    kicker(s, "图 6 / HOMOTOPY INVARIANCE, CELL BY CELL")
    title(s, "同伦不变：把形变切成小格",
          "每一小格的像都落在一个不含洞的圆盘里，所以每格的绕数是 0")

    # left: parameter square with grid
    x0, y0, side = 110, 190, 290
    s.rect(x0, y0, side, side, fill=PANEL, stroke=INK, sw=2)
    n = 6
    for i in range(1, n):
        s.line((x0 + side * i / n, y0), (x0 + side * i / n, y0 + side),
               color=LINE, sw=1)
        s.line((x0, y0 + side * i / n), (x0 + side, y0 + side * i / n),
               color=LINE, sw=1)
    s.rect(x0 + side * 2 / n, y0 + side * 3 / n, side / n, side / n,
           fill=AMBER, opacity=0.18, stroke=AMBER, sw=1.4, dash="4 4")
    s.arrow((x0, y0 + side + 30), (x0 + side, y0 + side + 30), color=INK, sw=2)
    s.text(x0 + side / 2, y0 + side + 54, "s", size=13, fill=INK,
           anchor="middle", style="italic", family=SERIF)
    s.arrow((x0 - 30, y0 + side), (x0 - 30, y0), color=INK, sw=2)
    s.text(x0 - 48, y0 + side / 2, "t", size=13, fill=INK, anchor="middle",
           style="italic", family=SERIF)
    s.text(x0 + 8, y0 + side - 8, "γ₀", size=13, fill=GREEN, family=MONO)
    s.text(x0 + 8, y0 + 18, "γ₁", size=13, fill=BLUE, family=MONO)
    s.text(x0 + side / 2, y0 + 16, "H(s,t)", size=12, fill=MUTED,
           anchor="middle", family=MONO)

    # right: a small cell mapped into a disk, hole outside
    cx, cy = 640, 320
    s.circle(cx, cy, 100, fill=GREEN, stroke=GREEN, opacity=0.07, sw=1.6,
             dash="5 6")
    s.circle(cx, cy, 100, stroke=GREEN, sw=1.4, dash="5 6")
    s.text(cx, cy + 4, "D", size=22, fill=GREEN, anchor="middle", weight="700",
           family=SERIF)
    dot(s, cx + 155, cy - 62, RED, 7)
    s.text(cx + 155, cy - 86, "洞 a", size=12, fill=RED, anchor="middle")
    s.rect(cx - 26, cy - 26, 52, 52, fill=AMBER, opacity=0.2, stroke=AMBER,
           sw=1.6, dash="4 4")
    s.text(cx, cy + 52, "H(Q)", size=12, fill=AMBER, anchor="middle",
           family=MONO)

    s.text(40, 550, "把整个同伦看成一族环路：s 从 0 走到 1，γ₀ 连续变到 γ₁。", size=13.6,
           fill=INK)
    s.text(40, 576, "网格取得足够细，每一格的像都缩在一个不含 a 的圆盘里；它的边界绕数是 0。", size=13.2,
           fill=MUTED)
    s.text(40, 602, "把所有小格的边界加起来，中间每条边被正反各走一次、互相抵消，只剩大正方形的边界 γ₁ − γ₀。", size=13.2,
           fill=MUTED)
    s.text(40, 628, "于是 w(γ₁) − w(γ₀) = 0：绕数在形变下不变。", size=13.6, fill=GREEN,
           weight="600")
    s.save("wind-06-grid")


# ----------------------------------------------------------------- figure 7
def fig_fta():
    h = 620
    s = SVG(W, h)
    kicker(s, "图 7 / THE FUNDAMENTAL THEOREM OF ALGEBRA")
    title(s, "一个多项式，两个半径，两种绕数",
          "如果 p 没有零点，它的像永远绕不开 0 —— 可小圆绕 0 次，大圆绕 n 次")

    # panel 1: z-plane
    panel(s, 30, 145, 270, 370)
    zx, zy = 165, 330
    s.circle(zx, zy, 105, stroke=LINE, sw=1.2, dash="4 6")
    s.circle(zx, zy, 105, stroke=GREEN, sw=2.2)
    s.circle(zx, zy, 38, stroke=BLUE, sw=2.2)
    dot(s, zx, zy, INK, 4)
    s.text(zx + 112, zy, "R", size=13, fill=GREEN, family=MONO)
    s.text(zx + 44, zy + 6, "r", size=13, fill=BLUE, family=MONO)
    label(s, 54, 180, "z 平面", color=MUTED, size=13)
    s.text(54, 480, "半径 r 很小；半径 R 很大。", size=11.5, fill=MUTED)

    # panel 2: image of the small circle
    panel(s, 315, 145, 270, 370)
    label(s, 339, 180, "小圆的像", color=BLUE, size=13)
    ox, oy = 380, 350
    dot(s, ox, oy, RED, 5)
    s.text(ox - 12, oy + 22, "0", size=12, fill=RED, family=MONO, anchor="end")
    one = (ox + 92, oy - 20)
    dot(s, one[0], one[1], INK, 3)
    s.text(one[0], one[1] - 30, "1", size=12, fill=INK, family=MONO,
           anchor="middle")
    small = []
    for i in range(181):
        a = 2 * math.pi * i / 180
        z = complex(0.2 * math.cos(a), 0.2 * math.sin(a))
        p = z ** 3 + 0.9 * z + 1.0
        small.append((one[0] + (p.real - 1) * 120, one[1] - p.imag * 120))
    curve(s, small, BLUE, 2.2)
    s.text(339, 480, "绕 0 零次", size=12, fill=BLUE, weight="700")

    # panel 3: image of the large circle
    panel(s, 600, 145, 270, 370)
    label(s, 624, 180, "大圆的像", color=GREEN, size=13)
    ox2, oy2 = 735, 350
    dot(s, ox2, oy2, RED, 5)
    s.text(ox2 - 12, oy2 + 22, "0", size=12, fill=RED, family=MONO, anchor="end")
    big = []
    for i in range(721):
        a = 2 * math.pi * i / 720
        z = complex(1.8 * math.cos(a), 1.8 * math.sin(a))
        p = z ** 3 + 0.9 * z + 1.0
        big.append((ox2 + p.real * 11, oy2 - p.imag * 11))
    curve(s, big, GREEN, 2.2)
    for idx in (80, 320, 560):
        arrowhead(s, big[idx], big[idx - 4], GREEN, 8)
    s.text(624, 480, "绕 0 三次", size=12, fill=GREEN, weight="700")

    s.text(40, 560, "小圆上的像缩在 1 附近，绕 0 零次；大圆上的像绕 0 三次。", size=13.6,
           fill=INK)
    s.text(40, 586, "如果 p 处处不为零，R 从 r 变到 R 时像就一直在 ℂ∖{0} 里连续形变 —— 绕数不能从 0 跳到 3。", size=12.6,
           fill=MUTED)
    s.save("wind-07-fta")


# ----------------------------------------------------------------- figure 8
def fig_commutator():
    h = 600
    s = SVG(W, h)
    kicker(s, "图 8 / WHAT THE INTEGER CANNOT SEE")
    title(s, "绕数看不见顺序",
          "两个洞上各绕一圈再各倒退一圈：绕数全是 0，环路却缩不回去")

    ax, ay, bx, by = 300, 310, 600, 310
    dot(s, ax, ay, RED, 7)
    dot(s, bx, by, RED, 7)
    s.text(ax, ay - 20, "A", size=15, fill=RED, anchor="middle", family=MONO,
           weight="700")
    s.text(bx, by - 20, "B", size=15, fill=RED, anchor="middle", family=MONO,
           weight="700")

    oa = circle_pts(ax, ay, 78)
    ob = circle_pts(bx, by, 78)
    curve(s, oa, GREEN, 2.4)
    curve(s, ob, GREEN, 2.4)
    arrow_on(s, oa, 40, GREEN, 8)
    arrow_on(s, ob, 40, GREEN, 8)
    s.text(ax, ay - 96, "① +1", size=12, fill=GREEN, anchor="middle",
           family=MONO, weight="700")
    s.text(bx, by - 96, "② +1", size=12, fill=GREEN, anchor="middle",
           family=MONO, weight="700")

    ia = circle_pts(ax, ay, 52)[::-1]
    ib = circle_pts(bx, by, 52)[::-1]
    curve(s, ia, BLUE, 2.0, dash="7 6")
    curve(s, ib, BLUE, 2.0, dash="7 6")
    arrow_on(s, ia, 40, BLUE, 8)
    arrow_on(s, ib, 40, BLUE, 8)
    s.text(ax, ay + 108, "③ −1", size=12, fill=BLUE, anchor="middle",
           family=MONO, weight="700")
    s.text(bx, by + 108, "④ −1", size=12, fill=BLUE, anchor="middle",
           family=MONO, weight="700")

    # schematic connectors
    s.arrow((ax + 78, ay), (bx - 78, by), color=MUTED, sw=1.2, dash="4 6",
            curve=-30)
    s.arrow((bx - 52, by), (ax + 52, ay), color=MUTED, sw=1.2, dash="4 6",
            curve=30)
    s.text(450, 236, "接起来", size=11, fill=MUTED, anchor="middle")

    s.text(40, 520, "w(γ, A) = (+1) + (−1) = 0，w(γ, B) = (+1) + (−1) = 0。", size=13.6,
           fill=INK)
    s.text(40, 546, "但 π₁(ℂ∖{A,B}) 是自由群 F₂；交换子 aba⁻¹b⁻¹ 不是单位元。绕数是交换化之后的信息。", size=12.4,
           fill=MUTED)
    s.text(40, 572, "要看见“先绕谁、后绕谁”，需要非交换的基本群 —— 那是下一篇的事。", size=12.8,
           fill=MUTED)
    s.save("wind-08-commutator")


# ----------------------------------------------------------------- cover
def cover():
    h = 500
    s = SVG(W, h)
    s.text(60, 54, "拓扑学 · 慢讲 01", size=13, fill=GREEN, spacing=2.6,
           weight="700")
    s.text(60, 160, "绕数", size=68, fill=INK, weight="700")
    s.text(60, 228, "为什么绕几圈", size=40, fill=INK, weight="700")
    s.text(60, 282, "必须是个整数", size=40, fill=INK, weight="700")
    s.line((60, 312), (330, 312), color=GREEN, sw=3)
    s.text(60, 350, "一根绳子，一个洞", size=16.5, fill=MUTED)
    s.text(60, 378, "三种定义，同一个整数", size=16.5, fill=MUTED)
    s.text(60, 406, "从代数基本定理到 Nyquist", size=16.5, fill=MUTED)
    s.text(60, 468, "不需要复分析；只需要愿意数一数", size=12.5, fill=MUTED)

    cx, cy = 690, 250
    dot(s, cx, cy, RED, 8)
    pts = spiral_pts(cx, cy, 36, 92, 2)
    curve(s, pts, GREEN, 3.0)
    arrow_on(s, pts, 70, GREEN, 10)
    arrow_on(s, pts, 250, GREEN, 10)
    s.text(cx, cy + 136, "w = 2", size=17, fill=MUTED, anchor="middle",
           family=MONO)
    s.save("wind-cover")


def card_cover():
    subprocess.run([
        "magick", "images/wind-cover.png",
        "-crop", "1778x1000+11+0", "+repage",
        "-resize", "1200x675", "images/wind-cover-card.png",
    ], check=True)
    print("wrote wind-cover-card")


if __name__ == "__main__":
    fig_zoo()
    fig_lift()
    fig_local()
    fig_crossing()
    fig_rule()
    fig_grid()
    fig_fta()
    fig_commutator()
    cover()
    card_cover()
