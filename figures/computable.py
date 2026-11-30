#!/usr/bin/env python3
"""Generate the figures for the "continuous is computable" article.

Reuses the SVG helpers and palette from topology.py. Run from the repository
root:

    python3 figures/computable.py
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
    SANS,
    SERIF,
    SVG,
    W,
    blob_pts,
    kicker,
    panel,
    smooth_closed,
    title,
)


def dot(s, x, y, color=RED, r=6):
    s.circle(x, y, r + 4, fill="none", stroke=color, sw=1.2, opacity=0.4)
    s.circle(x, y, r, fill=color, stroke=PAPER, sw=1.5)


def label(s, x, y, txt, color=INK, size=14, anchor="start", weight="600",
          family=SANS):
    s.text(x, y, txt, size=size, fill=color, anchor=anchor, weight=weight,
           family=family)


def curve(s, pts, color=INK, sw=2.2, dash=None, fill="none"):
    s.poly(pts, color=color, sw=sw, dash=dash, fill=fill)


def axes(s, x0, y0, x1, y1, color=INK):
    s.arrow((x0, y0), (x1, y0), color=color, sw=1.4)
    s.arrow((x0, y0), (x0, y1), color=color, sw=1.4)


# ----------------------------------------------------------------- figure 1
def fig_prefix():
    h = 720
    s = SVG(W, h)
    kicker(s, "图 1 / REFINEMENT")
    title(s, "相等：每一层都重叠；不等：总有一层分开",
          "读得越细，区间越窄；相等时两个区间永远重叠，不等时迟早分开")

    # left: x = y, every level overlaps
    panel(s, 30, 145, 400, 480)
    label(s, 54, 180, "相等：每一层都重叠", color=GREEN, size=15, weight="700")
    ax, ay, ex = 90, 560, 400
    s.line((ax, ay), (ex, ay), color=INK, sw=2)
    cx = ax + 160
    s.line((cx, 205), (cx, ay), color=GREEN, sw=1, dash="4 5", opacity=0.3)
    for i, (yy, half) in enumerate([(220, 100), (320, 60), (420, 30)]):
        s.rect(cx - half, yy, 2 * half, 24, rx=12, fill=GREEN, opacity=0.16,
               stroke=GREEN, sw=1.2)
        s.rect(cx - half, yy + 30, 2 * half, 24, rx=12, fill=BLUE,
               opacity=0.16, stroke=BLUE, sw=1.2)
        s.text(54, yy + 18, ("n", "n+1", "n+2")[i], size=11, fill=MUTED,
               family=MONO)
    s.circle(cx, ay, 5.5, fill=GREEN, stroke=PAPER, sw=1.4)
    s.text(cx, ay + 24, "x = y", size=12, fill=GREEN, anchor="middle",
           family=MONO)
    s.text(54, 610, "所有层都重叠：没有“不等”的有限信息。", size=11.5,
           fill=MUTED)

    # right: x != y, coarse levels overlap, fine level separates
    panel(s, 470, 145, 400, 480)
    label(s, 494, 180, "不等：总有一层分开", color=AMBER, size=15,
          weight="700")
    ax, ay, ex = 530, 560, 840
    s.line((ax, ay), (ex, ay), color=INK, sw=2)
    x1, x2 = ax + 120, ax + 200
    s.line((x1, 205), (x1, ay), color=GREEN, sw=1, dash="4 5", opacity=0.3)
    s.line((x2, 205), (x2, ay), color=BLUE, sw=1, dash="4 5", opacity=0.3)
    for i, (yy, half) in enumerate([(220, 120), (320, 70), (420, 30)]):
        s.rect(x1 - half, yy, 2 * half, 24, rx=12, fill=GREEN, opacity=0.16,
               stroke=GREEN, sw=1.2)
        s.rect(x2 - half, yy + 30, 2 * half, 24, rx=12, fill=BLUE,
               opacity=0.16, stroke=BLUE, sw=1.2)
        s.text(494, yy + 18, ("n", "n+1", "n+2")[i], size=11, fill=MUTED,
               family=MONO)
    s.circle(x1, ay, 5.5, fill=GREEN, stroke=PAPER, sw=1.4)
    s.circle(x2, ay, 5.5, fill=BLUE, stroke=PAPER, sw=1.4)
    s.text(x1, ay + 24, "x", size=12, fill=GREEN, anchor="middle",
           family=MONO)
    s.text(x2, ay + 24, "y", size=12, fill=BLUE, anchor="middle",
           family=MONO)
    s.text(494, 610, "读到 n+2：区间分开，确认 x ≠ y。", size=11.5,
           fill=MUTED)

    s.text(40, 660, "相等：所有层都重叠；程序只能一直读。", size=13.2,
           fill=INK)
    s.text(40, 686, "不等：总有一层分开；那是“不等”的有限信息。", size=12.4,
           fill=MUTED)
    s.save("comp-01-prefix")


# ----------------------------------------------------------------- figure 2
def fig_epsilon_delta():
    h = 600
    s = SVG(W, h)
    kicker(s, "图 3 / EPSILON-DELTA")
    title(s, "连续：ε-带能拉回 δ-带",
          "对每个输出误差 ε，找一个输入精度 δ；阶梯函数在 0 处找不到")

    # left: x^2
    panel(s, 30, 145, 400, 380)
    label(s, 120, 170, "连续：f(x) = x²", color=GREEN, size=15, weight="700")
    ax, ay, ex, ey = 90, 480, 400, 190
    xmin, xmax = -0.1, 1.8
    ymin, ymax = -0.15, 3.2

    def X(x):
        return ax + (x - xmin) / (xmax - xmin) * (ex - ax)

    def Y(y):
        return ay - (y - ymin) / (ymax - ymin) * (ay - ey)

    s.arrow((ax, Y(0)), (ex + 8, Y(0)), color=INK, sw=1.6)
    s.arrow((X(0), ay), (X(0), ey - 8), color=INK, sw=1.6)
    s.text(ex + 10, Y(0) + 4, "x", size=11, fill=INK, style="italic", family=SERIF)
    s.text(X(0) - 12, ey - 6, "y", size=11, fill=INK, style="italic", family=SERIF)

    pts = []
    for i in range(201):
        x = 0.0 + 1.8 * i / 200
        pts.append((X(x), Y(x * x)))
    curve(s, pts, GREEN, 2.2)

    x0, f0, eps, delta = 1.2, 1.44, 0.6, 0.2
    s.rect(ax, Y(f0 + eps), ex - ax, Y(f0 - eps) - Y(f0 + eps),
           fill=AMBER, opacity=0.10, stroke="none")
    s.rect(X(x0 - delta), ey, X(x0 + delta) - X(x0 - delta), ay - ey,
           fill=GREEN, opacity=0.08, stroke="none")
    for yv, lab in [(f0 - eps, "f(x₀)−ε"), (f0, "f(x₀)"), (f0 + eps, "f(x₀)+ε")]:
        s.line((ax, Y(yv)), (ex, Y(yv)), color=AMBER, sw=1, dash="4 5")
        s.text(ax - 8, Y(yv) + 4, lab, size=10, fill=AMBER, anchor="end",
               family=MONO)
    for xv, lab in [(x0 - delta, "x₀−δ"), (x0, "x₀"), (x0 + delta, "x₀+δ")]:
        s.line((X(xv), ay), (X(xv), ey), color=GREEN, sw=1, dash="4 5")
        s.text(X(xv), ay + 18, lab, size=10, fill=GREEN, anchor="middle",
               family=MONO)
    s.circle(X(x0), Y(f0), 5, fill=RED, stroke=PAPER, sw=1.4)
    s.text(54, 516, "δ-带里的曲线整个落在 ε-带里：找得到 δ。", size=11.2,
           fill=MUTED)

    # right: step function
    panel(s, 470, 145, 400, 380)
    label(s, 480, 170, "不连续：阶梯函数", color=RED, size=14, weight="700")
    ax, ay, ex, ey = 530, 480, 840, 190
    xmin, xmax = -1.0, 1.0
    ymin, ymax = -0.2, 1.6

    def X2(x):
        return ax + (x - xmin) / (xmax - xmin) * (ex - ax)

    def Y2(y):
        return ay - (y - ymin) / (ymax - ymin) * (ay - ey)

    s.arrow((ax, Y2(0)), (ex + 8, Y2(0)), color=INK, sw=1.6)
    s.arrow((X2(0), ay), (X2(0), ey - 8), color=INK, sw=1.6)
    s.text(ex + 10, Y2(0) + 4, "x", size=11, fill=INK, style="italic", family=SERIF)
    s.text(X2(0) + 8, ey - 6, "y", size=11, fill=INK, style="italic", family=SERIF, anchor="start")

    xm = X2(0)
    s.line((ax, Y2(0)), (xm, Y2(0)), color=RED, sw=2.6)
    s.line((xm, Y2(1)), (ex, Y2(1)), color=RED, sw=2.6)
    s.line((xm, Y2(0)), (xm, Y2(1)), color=RED, sw=1, dash="4 5")
    s.circle(xm, Y2(1), 4, fill=RED, stroke=PAPER, sw=1.4)
    s.circle(xm, Y2(0), 4, fill=PAPER, stroke=RED, sw=1.4)
    s.text(xm, ay + 20, "0", size=10, fill=MUTED, anchor="middle", family=MONO)

    eps2 = 0.5
    s.rect(ax, Y2(1 + eps2), ex - ax, Y2(1 - eps2) - Y2(1 + eps2),
           fill=AMBER, opacity=0.10, stroke="none")
    for yv, lab in [(1 - eps2, "f(0)−ε"), (1, "f(0)"), (1 + eps2, "f(0)+ε")]:
        s.line((ax, Y2(yv)), (ex, Y2(yv)), color=AMBER, sw=1, dash="4 5")
        s.text(ax - 8, Y2(yv) + 4, lab, size=10, fill=AMBER, anchor="end",
               family=MONO)
    delta2 = 0.3
    s.rect(X2(-delta2), ey, X2(delta2) - X2(-delta2), ay - ey,
           fill=GREEN, opacity=0.07, stroke=GREEN, sw=1, dash="4 5")
    s.text(X2(-delta2), ay + 18, "−δ", size=10, fill=GREEN, anchor="middle",
           family=MONO)
    s.text(X2(delta2), ay + 18, "δ", size=10, fill=GREEN, anchor="middle",
           family=MONO)
    s.text(494, 516, "δ 再小，带里也有 x<0，函数值 0 在 ε-带外。", size=11.2,
           fill=MUTED)

    s.text(40, 545, "这就是“开集原像是开集”的 ε-δ 版本：输出的 ε-带，拉回输入的 δ-带。",
           size=13.0, fill=INK)
    s.text(40, 575, "不连续的点，就是拉不回去的地方。", size=12.2, fill=MUTED)
    s.save("comp-03-epsilon-delta")


def fig_square():
    h = 540
    s = SVG(W, h)
    kicker(s, "图 2 / THE REALIZER SQUARE")
    title(s, "程序写的是名字，不是空间",
          "f 是空间层面的函数；F 是它在表示层面的实现；δ 是表示")

    l, r, t, b = 300, 600, 175, 400
    s.rect(l, t, r - l, b - t, rx=6, fill=PANEL, stroke=LINE, sw=1)
    s.text((l + r) / 2, t - 44, "ℚ^ℕ（名字空间）", size=13, fill=MUTED,
           anchor="middle")
    s.text((l + r) / 2, b + 28, "X（空间）", size=13, fill=MUTED,
           anchor="middle")

    s.arrow((l, t), (r, t), color=INK, sw=2)
    s.text((l + r) / 2, t - 16, "F（程序）", size=14, fill=GREEN,
           anchor="middle", weight="700")
    s.arrow((r, t), (r, b), color=INK, sw=2)
    s.text(r + 20, (t + b) / 2, "δ_Y", size=13, fill=INK, family=MONO)
    s.arrow((r, b), (l, b), color=INK, sw=2)
    s.text((l + r) / 2, b - 14, "f（函数）", size=14, fill=INK,
           anchor="middle", weight="700")
    s.arrow((l, b), (l, t), color=INK, sw=2)
    s.text(l - 34, (t + b) / 2, "δ_X", size=13, fill=INK, family=MONO)

    s.text(l + 12, b - 12, "X", size=12, fill=INK, family=MONO, weight="700")
    s.text(r - 12, b - 12, "Y", size=12, fill=INK, family=MONO, weight="700",
           anchor="end")
    s.text(l + 10, t + 26, "输入名字 p", size=11, fill=MUTED, family=MONO)
    s.text(r - 10, t + 26, "输出名字 F(p)", size=11, fill=MUTED,
           anchor="end", family=MONO)

    s.text(80, 480, "交换图：先表示再 f，等于先 F 再表示。δ_Y(F(p)) = f(δ_X(p))。",
           size=13.2, fill=INK)
    s.text(80, 508, "F 必须是连续的：输出的有限前缀，只能依赖输入的有限前缀。",
           size=12.4, fill=MUTED)
    s.save("comp-02-square")


# ----------------------------------------------------------------- figure 3
def fig_continuity():
    h = 620
    s = SVG(W, h)
    kicker(s, "图 4 / CONTINUOUS OR NOT")
    title(s, "连续与不连续：看原像是不是开集",
          "要确认 f(x) ∈ V，只需要确认 x ∈ f⁻¹(V)；连续性保证后者是开集")

    # left: x^2
    panel(s, 30, 145, 400, 380)
    label(s, 120, 170, "连续：f(x) = x²", color=GREEN, size=15, weight="700")
    ax, ay = 90, 470
    ex, ey = 400, 210
    axes(s, ax, ay, ex, ey)
    s.text(ex + 12, ay + 4, "x", size=12, fill=INK, style="italic", family=SERIF)
    s.text(ax - 14, ey - 6, "y", size=12, fill=INK, style="italic", family=SERIF)

    def f(x):
        return x * x

    pts = []
    for i in range(201):
        x = -2.0 + 4.0 * i / 200
        px = ax + (x + 2) / 4 * 300
        py = ay - f(x) / 4 * 240
        pts.append((px, py))
    curve(s, pts, GREEN, 2.4)

    # V = (1/4, 9/4), preimage = (-3/2, -1/2) ∪ (1/2, 3/2)
    for yv, lab in [(0.25, "1/4"), (2.25, "9/4")]:
        yy = ay - yv / 4 * 240
        s.line((ax, yy), (ex, yy), color=AMBER, sw=1, dash="4 5")
        s.text(ax - 8, yy + 4, lab, size=10.5, fill=AMBER, anchor="end",
               family=MONO)
    s.rect(ax, ay - 2.25 / 4 * 240, 300, (2.25 - 0.25) / 4 * 240,
           fill=AMBER, opacity=0.08, stroke="none")
    xlabels = {0.5: "1/2", 1.5: "3/2", -1.5: "-3/2", -0.5: "-1/2"}
    for xv in [-1.5, -0.5, 0.5, 1.5]:
        xx = ax + (xv + 2) / 4 * 300
        s.line((xx, ay), (xx, ey), color=AMBER, sw=1, dash="4 5")
        s.text(xx, ay + 18, xlabels[xv], size=10.5,
               fill=AMBER, anchor="middle", family=MONO)
    for xa, xb in [(-1.5, -0.5), (0.5, 1.5)]:
        s.line((ax + (xa + 2) / 4 * 300, ay),
               (ax + (xb + 2) / 4 * 300, ay), color=GREEN,
               sw=4, opacity=0.5)
    s.text(54, 500, "V 的原像是两段开区间：f 连续。", size=11.5, fill=MUTED)

    # right: step function
    panel(s, 470, 145, 400, 380)
    label(s, 480, 170, "不连续：阶梯函数", color=RED, size=14, weight="700")
    ax, ay = 530, 470
    ex, ey = 840, 210
    axes(s, ax, ay, ex, ey)
    s.text(ex + 12, ay + 4, "x", size=12, fill=INK, style="italic", family=SERIF)
    s.text(ax - 14, ey - 6, "y", size=12, fill=INK, style="italic", family=SERIF)

    xm = ax + 180
    s.line((ax, ay - 60), (xm, ay - 60), color=RED, sw=2.6)
    s.line((xm, ay - 150), (ex, ay - 150), color=RED, sw=2.6)
    s.line((xm, ay - 60), (xm, ay - 150), color=RED, sw=1.2, dash="4 5")
    s.circle(xm, ay - 60, 4, fill=PAPER, stroke=RED, sw=1.5)
    s.circle(xm, ay - 150, 4, fill=RED, stroke=RED, sw=1.5)
    s.text(xm, ay + 20, "0", size=11, fill=MUTED, anchor="middle", family=MONO)

    s.line((ax, ay - 120), (ex, ay - 120), color=AMBER, sw=1, dash="4 5")
    s.text(ax - 8, ay - 120, "1/2", size=10.5, fill=AMBER, anchor="end",
           family=MONO)
    s.line((ax, ay - 180), (ex, ay - 180), color=AMBER, sw=1, dash="4 5")
    s.text(ax - 8, ay - 180, "3/2", size=10.5, fill=AMBER, anchor="end",
           family=MONO)
    s.rect(ax, ay - 180, 310, 60, fill=AMBER, opacity=0.08, stroke="none")
    s.line((xm, ay), (ex, ay), color=GREEN, sw=3.5, opacity=0.45)
    s.text(xm, ay - 8, "原像是 [0, ∞)", size=10.5, fill=GREEN, anchor="middle")
    s.text(494, 500, "原像在 0 处不是开集：f 不连续。", size=11.5, fill=MUTED)

    s.text(40, 566, "“确认 f(x) ∈ V”被翻译成“确认 x ∈ f⁻¹(V)”；连续性保证这个翻译还是有限的。",
           size=13.2, fill=INK)
    s.text(40, 592, "不连续的点，就是翻译需要无限信息的地方。", size=12.4, fill=MUTED)
    s.save("comp-04-continuity")


# ----------------------------------------------------------------- figure 4
def fig_diagonal():
    h = 560
    s = SVG(W, h)
    kicker(s, "图 5 / THE DIAGONAL IS CLOSED, NOT OPEN")
    title(s, "相等为什么不能被确认",
          "任何有限精度的盒子，都同时包含对角线上的点和不在对角线上的点")

    panel(s, 90, 145, 720, 330)
    x0, y0 = 150, 440
    s.line((x0, y0), (760, y0), color=INK, sw=1.4)
    s.line((x0, y0), (x0, 180), color=INK, sw=1.4)
    s.text(770, y0 + 4, "x", size=12, fill=INK, style="italic", family=SERIF)
    s.text(x0 - 12, 174, "y", size=12, fill=INK, style="italic", family=SERIF)

    s.line((x0, y0), (760, 180), color=INK, sw=2)
    s.text(690, 232, "y = x", size=12, fill=INK, family=MONO)

    px, py = 430, 300
    dot(s, px, py, GREEN, 5)
    s.text(px + 10, py - 12, "(x, x)", size=11.5, fill=GREEN, family=MONO)
    s.rect(px - 62, py - 62, 124, 124, fill=GREEN, opacity=0.08, stroke=GREEN,
           sw=1.4, dash="5 5")
    dot(s, px + 34, py - 34, RED, 5)
    s.text(px + 44, py - 40, "(x, x + ε)", size=11, fill=RED, family=MONO)
    s.text(px - 100, py - 80, "有限精度的盒子", size=11.5, fill=GREEN,
           anchor="end")
    s.text(px - 100, py - 60, "同时包含两边", size=11.5, fill=MUTED,
           anchor="end")

    s.text(120, 510, "对角线 { (x, x) } 是闭集：它的补集是开集。但它不是开集：",
           size=13.6, fill=INK)
    s.text(120, 536, "没有任何有限的盒子能确认“这两个数相等”——盒子外面总还有不相等的一对。",
           size=12.6, fill=MUTED)
    s.save("comp-05-equality")


# ----------------------------------------------------------------- figure 5
def fig_hierarchy():
    h = 580
    s = SVG(W, h)
    kicker(s, "图 6 / ALL FUNCTIONS ⊃ CONTINUOUS ⊃ COMPUTABLE")
    title(s, "连续已经很多，可计算只是其中可数的一小撮",
          "“连续 = 可计算”说的是结构，不是数量")

    cx, cy = 460, 320
    s.ellipse(cx, cy, 370, 210, fill="#F1E5D3", stroke=AMBER, sw=2)
    s.ellipse(cx, cy, 255, 145, fill=GREEN, stroke=GREEN, sw=2, opacity=0.08)
    s.ellipse(cx, cy, 255, 145, fill="none", stroke=GREEN, sw=2)
    s.ellipse(cx, cy, 128, 78, fill=BLUE, stroke=BLUE, sw=2, opacity=0.10)
    s.ellipse(cx, cy, 128, 78, fill="none", stroke=BLUE, sw=2)

    s.text(cx, cy + 6, "可计算", size=17, fill=BLUE, anchor="middle",
           weight="700")
    s.text(cx, cy + 26, "可数", size=11, fill=BLUE, anchor="middle")
    s.text(cx, cy - 118, "连续", size=17, fill=GREEN, anchor="middle",
           weight="700")
    s.text(cx, cy - 98, "不可数", size=11, fill=GREEN, anchor="middle")
    s.text(cx, 130, "所有函数", size=17, fill=AMBER, anchor="middle",
           weight="700")
    s.text(cx, 150, "不可数", size=11, fill=AMBER, anchor="middle")

    s.text(cx - 290, cy + 10, "相等测试", size=11.5, fill=AMBER,
           anchor="end")
    s.text(cx - 290, cy + 30, "停机问题", size=11.5, fill=AMBER,
           anchor="end")
    s.text(cx - 170, cy - 52, "编码停机的连续函数", size=11, fill=GREEN,
           anchor="middle")
    s.text(cx, cy - 20, "x², +, ×", size=11.5, fill=BLUE, anchor="middle")
    s.text(cx + 300, cy + 10, "lim", size=12, fill=AMBER, anchor="start")

    s.text(40, 540, "连续函数有不可数多个，程序只有可数多个；所以不可能每个连续函数都可计算。",
           size=13.2, fill=INK)
    s.text(40, 566, "可计算 = 连续 + 有效：形状由拓扑决定，内容由 realizer 是不是程序决定。",
           size=12.4, fill=MUTED)
    s.save("comp-06-hierarchy")


# ----------------------------------------------------------------- figure 6
def fig_pipeline():
    h = 440
    s = SVG(W, h)
    kicker(s, "图 7 / THE INFORMATION PIPELINE")
    title(s, "从数据类型到可计算性",
          "每一步都在丢掉一些东西，留下的正好是“有限信息能确认的结构”")

    boxes = [
        ("数据类型", "集合 + 信息结构"),
        ("表示", "δ : ⊆ ℚ^ℕ → X"),
        ("诱导拓扑", "开集 = 有限前缀"),
        ("连续", "原像仍是开集"),
        ("可计算", "realizer 是程序"),
    ]
    w, gap = 150, 24
    x = 40
    y = 210
    colors = [AMBER, GREEN, GREEN, INK, BLUE]
    for i, (head, sub) in enumerate(boxes):
        s.rect(x, y, w, 96, rx=12, fill=PANEL, stroke=colors[i], sw=1.8)
        s.text(x + w / 2, y + 34, head, size=14.5, fill=colors[i],
               anchor="middle", weight="700")
        s.text(x + w / 2, y + 58, sub, size=10.2, fill=MUTED,
               anchor="middle", family=MONO)
        if i < len(boxes) - 1:
            s.arrow((x + w + 3, y + 48), (x + w + gap - 3, y + 48),
                    color=MUTED, sw=1.6)
        x += w + gap

    s.text(40, 370, "表示不是编码细节，它决定了诱导拓扑；拓扑决定了什么性质能被有限信息确认；",
           size=12.8, fill=INK)
    s.text(40, 396, "连续性决定了哪些函数能被连续地实现；有效性决定了哪些 realizer 能被算法算出。",
           size=12.8, fill=INK)
    s.save("comp-07-pipeline")


# ----------------------------------------------------------------- cover
def cover():
    h = 500
    s = SVG(W, h)
    s.text(60, 54, "观察的逻辑 01", size=13, fill=GREEN, spacing=2.6,
           weight="700")
    s.text(60, 160, "连续", size=64, fill=INK, weight="700")
    s.text(60, 226, "就是可计算", size=52, fill=INK, weight="700")
    s.line((60, 258), (360, 258), color=GREEN, sw=3)
    s.text(60, 296, "从实数表示到 Type-Two Effectivity", size=16, fill=MUTED)
    s.text(60, 326, "开集 = 有限信息能确认的性质", size=15, fill=MUTED)
    s.text(60, 354, "连续 = 有限输出只需有限输入", size=15, fill=MUTED)
    s.text(60, 382, "可计算 = 连续 + 有效", size=15, fill=MUTED)
    s.text(60, 468, "一次讲一个定理，讲到能上手", size=12.5, fill=MUTED)

    # small commuting square on the right
    l, r, t, b = 600, 810, 180, 330
    s.arrow((l, t), (r, t), color=GREEN, sw=2.4)
    s.arrow((r, t), (r, b), color=INK, sw=1.8)
    s.arrow((r, b), (l, b), color=INK, sw=1.8)
    s.arrow((l, b), (l, t), color=INK, sw=1.8)
    s.text((l + r) / 2, t - 14, "F", size=18, fill=GREEN, anchor="middle",
           family=MONO, weight="700")
    s.text((l + r) / 2, b + 30, "f", size=18, fill=INK, anchor="middle",
           family=MONO, weight="700")
    s.text(l + 10, b - 12, "X", size=13, fill=INK, family=MONO, weight="700")
    s.text(r - 10, b - 12, "Y", size=13, fill=INK, family=MONO, weight="700",
           anchor="end")
    s.text(l - 18, (t + b) / 2 + 5, "δ", size=16, fill=INK, anchor="end",
           family=MONO)
    s.text(r + 18, (t + b) / 2 + 5, "δ", size=16, fill=INK, family=MONO)

    # nested intervals under the square
    yy = 410
    s.line((600, yy), (810, yy), color=INK, sw=2)
    for half, alpha in [(70, 0.12), (42, 0.18), (20, 0.26)]:
        s.rect(705 - half, yy - 34 - alpha * 80, 2 * half, 26, rx=6,
               fill=GREEN, opacity=alpha, stroke=GREEN, sw=1)
    s.text(705, yy + 22, "读得越多，区间越窄", size=10.5, fill=MUTED,
           anchor="middle")
    s.save("comp-cover")


def card_cover():
    subprocess.run([
        "magick", "images/comp-cover.png",
        "-crop", "1778x1000+11+0", "+repage",
        "-resize", "1200x675", "images/comp-cover-card.png",
    ], check=True)
    print("wrote comp-cover-card")


if __name__ == "__main__":
    fig_prefix()
    fig_epsilon_delta()
    fig_square()
    fig_continuity()
    fig_diagonal()
    fig_hierarchy()
    fig_pipeline()
    cover()
    card_cover()
