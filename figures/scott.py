#!/usr/bin/env python3
"""Generate the figures for the "Scott domains" article.

Reuses the SVG helpers and palette from topology.py. Run from the repository
root:

    python3 figures/scott.py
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
    GREEN_LIGHT,
    INK,
    LINE,
    MONO,
    MUTED,
    PANEL,
    PAPER,
    RED,
    RED_DARK,
    SANS,
    SERIF,
    SVG,
    W,
    blob,
    kicker,
    panel,
    title,
)


def label(s, x, y, txt, color=INK, size=14, anchor="start", weight="600",
          family=SANS):
    s.text(x, y, txt, size=size, fill=color, anchor=anchor, weight=weight,
           family=family)


def box(s, x, y, w, h, txt, fill=PANEL, stroke=LINE, color=INK, size=13,
        family=MONO, rx=8, sw=1.4, weight="600"):
    s.rect(x, y, w, h, rx=rx, fill=fill, stroke=stroke, sw=sw)
    s.text(x + w / 2, y + h / 2 + size * 0.35, txt, size=size, fill=color,
           anchor="middle", family=family, weight=weight)


def code_box(s, x, y, w, h, txt, size=14):
    s.rect(x, y, w, h, rx=8, fill="#F3ECDF", stroke=LINE, sw=1.2)
    s.text(x + 14, y + h / 2 + size * 0.35, txt, size=size, fill=INK,
           family=MONO)


def dot(s, x, y, r=6, color=RED):
    s.circle(x, y, r + 4, fill="none", stroke=color, sw=1.2, opacity=0.35)
    s.circle(x, y, r, fill=color, stroke=PAPER, sw=1.5)


# ----------------------------------------------------------------- figure 1
def fig_two_solutions():
    h = 600
    s = SVG(W, h)
    kicker(s, "图 1 / 三个解")
    title(s, "一个方程，三个解",
          "程序的值是 ⊥；0 和 1 是方程的解，但要先知道答案")

    panel(s, 30, 150, 390, 400)
    label(s, 55, 185, "平坦域 ℕ⊥", color=GREEN, size=15, weight="700")

    bot = (225, 485)
    vals = [(95, 365, "0", AMBER), (180, 365, "1", AMBER),
            (265, 365, "2", PANEL), (350, 365, "3", PANEL)]
    for x, y, _, _ in vals:
        s.line((bot[0], bot[1] - 26), (x, y + 24), color=LINE, sw=1.6)
    s.circle(bot[0], bot[1], 28, fill=RED, stroke=RED_DARK, sw=2)
    s.text(bot[0], bot[1] + 7, "⊥", size=22, fill="#FFFFFF",
           anchor="middle", weight="700")
    for x, y, txt, col in vals:
        fill = col if col != PANEL else PANEL
        s.circle(x, y, 23, fill=fill, stroke=INK if fill == PANEL else col,
                 sw=1.8)
        s.text(x, y + 6, txt, size=18,
               fill="#FFFFFF" if fill != PANEL else INK,
               anchor="middle", weight="700")

    label(s, 40, 320, "信息更多 ↑", color=MUTED, size=11.5)
    label(s, 255, 525, "⊥ = 没有信息", color=MUTED, size=12)
    label(s, 110, 300, "也是解", color=AMBER, size=11.5)
    label(s, 300, 300, "不是解", color=MUTED, size=11.5)

    panel(s, 440, 150, 430, 400)
    code_box(s, 470, 180, 370, 54, "x = if x == 0 then 0 else 1", size=14)

    label(s, 470, 292, "x = ⊥", color=RED, size=26, family=MONO,
          weight="700")
    label(s, 575, 292, "程序实际的值（最小）", color=MUTED, size=12.5)
    label(s, 470, 366, "x = 0", color=AMBER, size=24, family=MONO,
          weight="700")
    label(s, 575, 366, "方程的解，但程序没算到", color=MUTED, size=12.5)
    label(s, 470, 440, "x = 1", color=AMBER, size=24, family=MONO,
          weight="700")
    label(s, 575, 440, "方程的解，但程序没算到", color=MUTED, size=12.5)
    label(s, 470, 505, "求值 x 需要 x；所以第一步就是 ⊥", color=INK,
          size=12.5)
    s.save("scott-01-two-solutions")


# ----------------------------------------------------------------- figure 2
def fig_three_orders():
    h = 700
    s = SVG(W, h)
    kicker(s, "图 2 / 三种序")
    title(s, "三种类型，一种序",
          "越往上信息越多；每个值都是紧元素的上确界")

    # flat naturals
    panel(s, 20, 150, 280, 480)
    label(s, 42, 185, "平坦自然数 ℕ⊥", color=GREEN, size=14, weight="700")
    label(s, 42, 225, "0、1、2 之间不可比", color=MUTED, size=11)
    bot = (160, 535)
    vals = [(105, 425, "0"), (160, 425, "1"), (215, 425, "2")]
    for x, y, _ in vals:
        s.line((bot[0], bot[1] - 24), (x, y + 22), color=LINE, sw=1.5)
    s.circle(bot[0], bot[1], 25, fill=RED, stroke=RED_DARK, sw=1.8)
    s.text(bot[0], bot[1] + 6, "⊥", size=19, fill="#FFFFFF",
           anchor="middle", weight="700")
    for x, y, txt in vals:
        s.circle(x, y, 21, fill=PANEL, stroke=INK, sw=1.6)
        s.text(x, y + 6, txt, size=16, fill=INK, anchor="middle",
               weight="700")
    label(s, 42, 590, "⊥ = 没有信息", color=MUTED, size=12)
    label(s, 42, 615, "n = 知道是 n", color=MUTED, size=12)

    # partial functions
    panel(s, 310, 150, 280, 480)
    label(s, 332, 185, "偏函数 ℕ⇀ℕ", color=GREEN, size=14, weight="700")
    boxes = [
        (470, 500, "{}"),
        (470, 420, "{0↦1}"),
        (470, 340, "{0↦1, 2↦3}"),
        (470, 260, "{0↦1, 1↦0, 2↦3}"),
    ]
    for i, (cx, cy, txt) in enumerate(boxes):
        box(s, cx - 95, cy, 190, 40, txt, size=12, rx=7)
        if i > 0:
            prev_y = boxes[i - 1][1]
            s.arrow((cx, prev_y), (cx, cy + 40), color=MUTED, sw=1.4)
    s.arrow((470, 255), (470, 218), color=GREEN, sw=1.8, dash="4 4")
    label(s, 470, 202, "全函数（极限）", color=GREEN, size=10.5,
          anchor="middle")
    label(s, 332, 590, "序 = 图包含", color=MUTED, size=12)
    label(s, 332, 615, "越往上，定义的地方越多", color=MUTED, size=11.5)

    # streams
    panel(s, 600, 150, 280, 480)
    label(s, 622, 185, "流 Stream A", color=GREEN, size=14, weight="700")
    label(s, 622, 225, "前缀越长，信息越多", color=MUTED, size=11)
    nodes = {
        "ε": (740, 535),
        "0": (700, 455), "1": (780, 455),
        "00": (660, 375), "01": (740, 375), "10": (780, 375),
        "11": (850, 375), "111": (850, 295),
    }
    edges = [("ε", "0"), ("ε", "1"), ("0", "00"), ("0", "01"),
             ("1", "10"), ("1", "11"), ("11", "111")]
    for a, b in edges:
        hot = a in ("1", "11") and b in ("11", "111")
        s.line(nodes[a], nodes[b], color=GREEN if hot else LINE,
               sw=2.4 if hot else 1.4)
    for name, (x, y) in nodes.items():
        col = GREEN if name in ("1", "11", "111") else INK
        s.circle(x, y, 17, fill=PANEL, stroke=col, sw=1.6)
        s.text(x, y + 5, name, size=10.5, fill=col, anchor="middle",
               family=MONO, weight="700")
    s.arrow((850, 278), (850, 230), color=GREEN, sw=2, dash="4 4")
    label(s, 850, 215, "极限", color=GREEN, size=12, anchor="middle")
    label(s, 622, 590, "序 = 前缀", color=MUTED, size=12)
    label(s, 622, 615, "无限流是所有有限前缀的极限", color=MUTED, size=11)
    s.save("scott-02-three-orders")


# ----------------------------------------------------------------- figure 3
def fig_ideal():
    h = 540
    s = SVG(W, h)
    kicker(s, "图 3 / 理想")
    title(s, "值是一个理想",
          "类型 = 有限事实的偏序；值 = 相容事实的理想（也是它们的并）")

    panel(s, 30, 150, 420, 340)
    label(s, 55, 185, "有限事实的偏序", color=GREEN, size=14, weight="700")
    blob(s, 240, 348, 155, 132, fill=GREEN, stroke=GREEN, sw=1.2,
         dash="5 5", opacity=0.10, wob=0.03, seed=3)
    nodes = {
        "{}": (240, 430),
        "{0↦1}": (155, 350),
        "{2↦3}": (325, 350),
        "{0↦1, 2↦3}": (240, 270),
    }
    edges = [("{}", "{0↦1}"), ("{}", "{2↦3}"),
             ("{0↦1}", "{0↦1, 2↦3}"), ("{2↦3}", "{0↦1, 2↦3}")]
    for a, b in edges:
        s.line(nodes[a], nodes[b], color=LINE, sw=1.5)
    for txt, (x, y) in nodes.items():
        box(s, x - 82, y - 20, 164, 40, txt, size=11.5, rx=7)
    label(s, 386, 300, "I", color=GREEN, size=16, weight="700")
    label(s, 240, 242, "x = ⊔I", color=GREEN, size=14, anchor="middle",
          family=MONO, weight="700")
    label(s, 55, 468, "I 是下闭、有向的：我知道的事实，以及比它们更弱的事实",
          color=MUTED, size=11.5)

    panel(s, 480, 150, 390, 340)
    label(s, 505, 185, "值 = 偏函数", color=GREEN, size=14, weight="700")
    xs = [530, 610, 690, 770]
    for i, x in enumerate(xs):
        s.rect(x, 220, 68, 42, rx=6, fill="#F3ECDF", stroke=LINE, sw=1)
        s.text(x + 34, 246, str(i), size=14, fill=MUTED, anchor="middle",
               family=MONO)
    vals = ["1", "⊥", "3", "⊥"]
    for x, v in zip(xs, vals):
        col = GREEN if v != "⊥" else MUTED
        s.rect(x, 262, 68, 52, rx=6, fill=GREEN if v != "⊥" else PANEL,
               opacity=0.14 if v != "⊥" else 1, stroke=col, sw=1.2)
        s.text(x + 34, 296, v, size=18, fill=col, anchor="middle",
               family=MONO, weight="700")
    label(s, 505, 350, "定义域 = 理想里出现过的输入", color=INK, size=12)
    label(s, 505, 378, "没出现的输入 = 未定义", color=MUTED, size=12)
    label(s, 505, 406, "理想不是“完整的表”，", color=MUTED, size=11.5)
    label(s, 505, 428, "是“我知道的那部分表”", color=MUTED, size=11.5)
    s.save("scott-03-ideal")


# ----------------------------------------------------------------- figure 4
def fig_open():
    h = 620
    s = SVG(W, h)
    kicker(s, "图 4 / 开集")
    title(s, "开集：有限信息能确认",
          "极限在开集里，就有一站先进去")

    panel(s, 30, 150, 400, 420)
    label(s, 55, 185, "ℕ⊥：单点开集", color=GREEN, size=14, weight="700")
    s.rect(50, 215, 360, 320, rx=12, fill="none", stroke=GREEN, sw=1.2,
           dash="6 6")
    label(s, 330, 240, "整个空间 = ↑⊥", color=GREEN, size=10.5,
          anchor="middle")
    bot = (230, 485)
    vals = [(140, 370, "0"), (230, 370, "1"), (320, 370, "2")]
    for x, y, _ in vals:
        s.line((bot[0], bot[1] - 24), (x, y + 22), color=LINE, sw=1.5)
    s.circle(bot[0], bot[1], 25, fill=RED, stroke=RED_DARK, sw=1.8)
    s.text(bot[0], bot[1] + 6, "⊥", size=19, fill="#FFFFFF",
           anchor="middle", weight="700")
    for x, y, txt in vals:
        s.circle(x, y, 21, fill=PANEL, stroke=INK, sw=1.6)
        s.text(x, y + 6, txt, size=16, fill=INK, anchor="middle",
               weight="700")
    s.circle(320, 370, 38, fill="none", stroke=GREEN, sw=2.4)
    label(s, 320, 330, "↑2 = {2}", color=GREEN, size=12, anchor="middle",
          family=MONO, weight="700")
    label(s, 55, 555, "{⊥} 不是开集：⊥ ⊑ 0，但 0 ∉ {⊥}（不上闭）",
          color=RED, size=11.5)

    panel(s, 450, 150, 420, 420)
    label(s, 475, 185, "偏函数域：有限表", color=GREEN, size=14,
          weight="700")
    blob(s, 660, 350, 170, 150, fill=GREEN, stroke=GREEN, sw=1.2,
         dash="5 5", opacity=0.09, wob=0.03, seed=5)
    p = "{0↦1, 2↦3}"
    t = "{0↦1, 1↦0, 2↦3, 3↦7}"
    box(s, 560, 430, 200, 46, p, size=11.5)
    box(s, 550, 270, 220, 46, t, size=11.5)
    s.arrow((660, 430), (660, 322), color=INK, sw=1.8)
    label(s, 675, 390, "扩展", color=MUTED, size=11.5)
    label(s, 470, 245, "↑p：所有扩展 p 的函数", color=GREEN, size=11.5)
    label(s, 475, 510, "任何基本开集 ↑p 都含 p；p 是有限图，", color=INK,
          size=11.5)
    label(s, 475, 532, "不是全函数——所以 ↑p 装不下“全函数”。",
          color=MUTED, size=11)
    label(s, 475, 554, "开集都是基本开集的并——所以“全函数”不是开集。",
          color=MUTED, size=10.5)
    s.save("scott-04-open")


# ----------------------------------------------------------------- figure 5
def fig_step():
    h = 560
    s = SVG(W, h)
    kicker(s, "图 5 / 阶梯")
    title(s, "连续函数是阶梯的极限",
          "函数类型里的有限信息 = 有限个输入块上的有限个输出")

    x0, x1 = 90, 810
    y0, y1 = 470, 190
    s.arrow((x0, y0), (x1, y0), color=INK, sw=1.4)
    s.arrow((x0, y0), (x0, y1), color=INK, sw=1.4)
    label(s, x1 - 10, y0 + 28, "输入", color=MUTED, size=11.5,
          anchor="end")
    label(s, x0 - 12, y1 + 8, "输出", color=MUTED, size=11.5, anchor="end")

    def fx(t):
        return 0.5 + 0.28 * math.sin(2.2 * t) + 0.10 * math.sin(5.0 * t)

    def px(t):
        return x0 + (x1 - x0) * t

    def py(v):
        return y0 - (v * (y0 - y1 - 20) + 20)

    # finite input-output boxes: an interval extension of f
    for n, col, sw, op, dash in [(4, BLUE, 2.2, 0.06, "6 4"),
                                 (10, GREEN, 1.6, 0.10, None)]:
        for i in range(n):
            a = i / n
            b = (i + 1) / n
            vals = [fx(a + (b - a) * j / 20) for j in range(21)]
            lo, hi = min(vals), max(vals)
            pad = 0.015
            xa, xb = px(a), px(b)
            ya, yb = py(hi + pad), py(lo - pad)
            s.rect(xa + 1, ya, max(2, xb - xa - 2), yb - ya, rx=3,
                   fill=col, stroke="none", opacity=op)
            s.rect(xa + 1, ya, max(2, xb - xa - 2), yb - ya, rx=3,
                   fill="none", stroke=col, sw=sw, dash=dash)

    # the function
    pts = [(px(i / 200), py(fx(i / 200))) for i in range(201)]
    s.poly(pts, color=RED, sw=2.4, dash="7 5")
    label(s, 760, py(fx(0.82)) - 14, "f", color=RED, size=15,
          family=SERIF, weight="700")

    label(s, 110, 205, "每个盒子 = 一块有限信息", color=GREEN, size=12,
          weight="700")
    label(s, 110, 228, "块越细，盒子越小，极限是 f", color=MUTED,
          size=11.5)
    s.rect(640, 200, 20, 13, rx=2, fill=BLUE, stroke=BLUE, sw=2.2,
           opacity=0.16, dash="4 3")
    label(s, 668, 212, "4 块（粗）", color=BLUE, size=11)
    s.rect(640, 225, 20, 13, rx=2, fill=GREEN, stroke=GREEN, sw=1.6,
           opacity=0.22)
    label(s, 668, 237, "10 块（细）", color=GREEN, size=11)
    label(s, 110, 520, "每个盒子是一块有限信息；盒子越小，信息越多",
          color=MUTED, size=11)
    s.save("scott-05-step")


# ----------------------------------------------------------------- figure 6
def fig_factorial():
    h = 620
    s = SVG(W, h)
    kicker(s, "图 6 / 展开")
    title(s, "factorial 的第 k 次展开",
          "每一行只知道前 k 个输入；极限是整张表")

    import math as _m
    x0, y0 = 180, 515
    cw, ch, gx, gy = 72, 46, 78, 58
    ncol = 6
    for n in range(ncol):
        s.text(x0 + n * gx + cw / 2, 165, str(n), size=13, fill=MUTED,
               anchor="middle", family=MONO)
    label(s, x0 + ncol * gx / 2, 140, "输入 n", color=MUTED, size=11.5,
          anchor="middle")

    facts = [1, 1, 2, 6, 24, 120]
    for k in range(1, 7):
        y = y0 - (k - 1) * gy
        sup = "⁰¹²³⁴⁵⁶⁷⁸⁹"
        label(s, x0 - 18, y + ch / 2 + 4, f"F{sup[k]}(⊥)", color=MUTED,
              size=10.5, anchor="end", family=MONO)
        for n in range(ncol):
            x = x0 + n * gx
            if n < k:
                s.rect(x, y, cw, ch, rx=6, fill=GREEN, opacity=0.16,
                       stroke=GREEN, sw=1.1)
                s.text(x + cw / 2, y + ch / 2 + 5, str(facts[n]), size=14,
                       fill=GREEN, anchor="middle", family=MONO,
                       weight="700")
            else:
                s.rect(x, y, cw, ch, rx=6, fill=PANEL, stroke=LINE, sw=1)
                s.text(x + cw / 2, y + ch / 2 + 5, "⊥", size=13,
                       fill=MUTED, anchor="middle", family=MONO)

    s.text(x0 + ncol * gx + 18, 165, "…", size=18, fill=MUTED,
           anchor="middle")
    label(s, 180, 585, "第 k 行：前 k 个输入有定义；极限 = 整张表",
          color=INK, size=11.5)
    s.save("scott-06-factorial")


# ----------------------------------------------------------------- figure 7
def fig_stream():
    h = 520
    s = SVG(W, h)
    kicker(s, "图 7 / 惰性")
    title(s, "惰性流：按需取极限",
          "消费者的需求是一条链；生产者的回答是这条链的极限")

    x0, y0 = 120, 245
    cw, gap = 60, 12
    for i in range(8):
        x = x0 + i * (cw + gap)
        s.rect(x, y0, cw, 60, rx=8, fill=GREEN, opacity=0.14,
               stroke=GREEN, sw=1.2)
        s.text(x + cw / 2, y0 + 38, "1", size=20, fill=GREEN,
               anchor="middle", family=MONO, weight="700")
    label(s, 120, 215, "无限流：每个格子都是 1", color=MUTED, size=11.5)
    label(s, 720, 285, "…", color=MUTED, size=18)

    def bracket(n, y, txt, color):
        xa = x0
        xb = x0 + n * (cw + gap) - gap
        s.path(f"M {xa} {y} L {xa} {y+12} L {xb} {y+12} L {xb} {y}",
               stroke=color, sw=1.6)
        label(s, xb + 16, y + 16, txt, color=color, size=11.5,
              family=MONO)

    bracket(1, 355, "take 1 = [1]", BLUE)
    bracket(2, 395, "take 2 = [1,1]", GREEN)
    bracket(3, 435, "take 3 = [1,1,1]", AMBER)
    label(s, 120, 495, "每个 take n 都在有限步停止；整个流是这些有限前缀的极限",
          color=MUTED, size=11)
    s.save("scott-07-stream")


# ----------------------------------------------------------------- figure 8
def fig_tower():
    h = 600
    s = SVG(W, h)
    kicker(s, "图 8 / 类型")
    title(s, "类型也是极限",
          "递归类型方程的解，是一串有限展开的极限")

    panel(s, 20, 150, 470, 420)
    label(s, 45, 185, "D∞：函数空间的极限", color=GREEN, size=14,
          weight="700")
    boxes = [
        (70, 480, "D₀"),
        (165, 410, "D₁"),
        (260, 340, "D₂"),
        (355, 270, "D₃"),
    ]
    for x, y, txt in boxes:
        box(s, x, y, 80, 40, txt, size=13, rx=8)
    for i in range(3):
        x1, y1, _ = boxes[i]
        x2, y2, _ = boxes[i + 1]
        s.arrow((x1 + 80, y1 + 20), (x2, y2 + 20), color=MUTED, sw=1.4)
    s.arrow((415, 270), (415, 240), color=GREEN, sw=2)
    box(s, 350, 198, 130, 42, "D∞", fill=GREEN, stroke=GREEN,
        color="#FFFFFF", size=15, rx=8)
    label(s, 45, 540, "D_{n+1} = [D_n → D_n]", color=MUTED, size=11.5,
          family=MONO)
    label(s, 45, 562, "D∞ ≅ [D∞→D∞]", color=GREEN, size=11.5,
          family=MONO, weight="700")

    panel(s, 510, 150, 370, 420)
    label(s, 535, 185, "List：最小与最大", color=GREEN, size=14,
          weight="700")
    items = ["[]", "[a]", "[a,a]", "[a,a,a]"]
    ys = [480, 420, 360, 300]
    for y, txt in zip(ys, items):
        box(s, 600, y, 110, 38, txt, size=12, rx=7)
    for i in range(3):
        s.arrow((655, ys[i]), (655, ys[i + 1] + 38), color=MUTED, sw=1.3)
    s.arrow((655, 300), (655, 245), color=GREEN, sw=1.8, dash="4 4")
    label(s, 655, 230, "无限表", color=GREEN, size=11.5, anchor="middle")
    s.path("M 575 480 L 575 518 L 585 518", stroke=BLUE, sw=1.4)
    label(s, 590, 520, "最小解：有限表", color=BLUE, size=10.5)
    s.path("M 740 480 L 740 250 L 730 250", stroke=GREEN, sw=1.4)
    label(s, 745, 250, "最大解：连极限", color=GREEN, size=10.5)
    label(s, 535, 550, "data = 最小解；codata = 最大解", color=MUTED,
          size=11)
    s.save("scott-08-tower")


# ------------------------------------------------------------------ cover
def cover():
    h = 500
    s = SVG(W, h)
    s.text(60, 54, "观察的逻辑 02", size=13, fill=GREEN, spacing=2.6,
           weight="700")
    s.text(60, 160, "Scott 域", size=58, fill=INK, weight="700")
    s.text(60, 226, "程序是信息的极限", size=42, fill=INK, weight="700")
    s.line((60, 258), (400, 258), color=GREEN, sw=3)
    s.text(60, 296, "从 ⊥ 到不动点，类型如何长出计算", size=16,
           fill=MUTED)
    s.text(60, 326, "类型 = 有限信息的偏序", size=15, fill=MUTED)
    s.text(60, 354, "程序 = Scott 连续函数", size=15, fill=MUTED)
    s.text(60, 382, "递归 = 最小不动点", size=15, fill=MUTED)
    s.text(60, 468, "一次讲一个定理，讲到能上手", size=12.5, fill=MUTED)

    # flat domain on the right
    cx, cy = 690, 335
    bot = (cx, cy + 80)
    vals = [(cx - 75, cy, "0"), (cx, cy, "1"), (cx + 75, cy, "2")]
    for x, y, _ in vals:
        s.line((bot[0], bot[1] - 22), (x, y + 20), color=LINE, sw=1.4)
    s.circle(bot[0], bot[1], 24, fill=RED, stroke=RED_DARK, sw=1.8)
    s.text(bot[0], bot[1] + 6, "⊥", size=18, fill="#FFFFFF",
           anchor="middle", weight="700")
    for x, y, txt in vals:
        s.circle(x, y, 20, fill=PANEL, stroke=INK, sw=1.5)
        s.text(x, y + 6, txt, size=15, fill=INK, anchor="middle",
               weight="700")
    s.arrow((cx, cy - 30), (cx, cy - 90), color=GREEN, sw=2, dash="4 4")
    s.text(cx, cy - 107, "极限", size=13, fill=GREEN, anchor="middle",
           weight="700")
    s.save("scott-cover")


def card_cover():
    subprocess.run([
        "magick", "images/scott-cover.png",
        "-crop", "1778x1000+11+0", "+repage",
        "-resize", "1200x675", "images/scott-cover-card.png",
    ], check=True)
    print("wrote scott-cover-card")


if __name__ == "__main__":
    fig_two_solutions()
    fig_three_orders()
    fig_ideal()
    fig_open()
    fig_step()
    fig_factorial()
    fig_stream()
    fig_tower()
    cover()
    card_cover()
