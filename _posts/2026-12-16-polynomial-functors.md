---
layout: post
title: "多项式函子：接口的形状与反向接线"
subtitle: "从 Maybe、List 到透镜、状态机和模态词——一门跨领域的接口语言"
description: "写给软件工程师的多项式函子导论：把类型看成形状与端口，把多态函数看成反向接线，用复合、递归、求导与 coalgebra 串起容器、zipper、透镜、状态机和 CSLib 的模态逻辑，并展示不同领域如何共享一套统一的接口语言。六张可交互 SVG 图。"
date: 2026-12-16 09:00:00 +0800
categories:
  - 编程语言
tags:
  - 多项式函子
  - 容器
  - 范畴论
  - 透镜
  - 类型论
  - 模态逻辑
  - 交互
reading_time: 53
figure_count: 6
toc: true
long_title: true
math: true
cover: /images/poly-cover.svg
image: /images/poly-cover.svg
---

> 需要会读写函数；加法、乘法、指数这些类型构造会从零解释。\
> 文中的六张图都是可交互的内联 SVG：可以点形状、接端口、打洞、换颜色。每张图下面都有一句文字结论，不看图也不影响主线。\
> Haskell、Python 和 Lean 代码只作示意，跳过不影响阅读。

<details class="toc" open markdown="1">
<summary>本文目录</summary>

* TOC
{:toc}

</details>

先看两个你肯定写过的函数：

```haskell
safeHead : [a] -> Maybe a
safeHead [] = Nothing
safeHead (x : _) = Just x

singleton : Maybe a -> [a]
singleton Nothing = []
singleton (Just x) = [x]
```

它们对不同类型统一工作：不管 $a$ 是整数、字符串还是另一个列表，这两个函数的行为都一样。可它们不能偷看 $a$ 的值——既不知道 $a$ 上能不能比较大小，也不知道能不能加一。它们能做的只有两件事：看看输入的**形状**（列表多长、是 `Nothing` 还是 `Just`），决定输出的形状；再把输入字段里的数据搬到输出字段里。

`safeHead` 对非空列表选 `Just`，并把 `Just` 的唯一字段接到列表的第一个字段；`singleton` 对 `Just` 选长度为 1 的列表，并把列表的唯一字段接到 `Maybe` 的唯一字段。

这不是巧合。它背后是一个统一的模式：**形状 + 端口**，以及**形状向前、端口向后**的映射。本文把这类接口写成多项式。**多项式函子最核心的价值，是给数据类型、双向更新、状态机、模态逻辑与语法结构一套统一的接口语言**：接口怎样选形状、怎样接线、怎样组合，在哪个领域里都能用同一组规则来问。下面用六张可以动手的图，从数据类型一路讲到透镜、状态机、模态逻辑和组合式系统。

如果只带走一句话，那就是：

> **多项式函子是不同领域共享的接口语言：先按形状分支，再给形状上的端口填东西；对象之间，形状的选择向前走，端口的需求向后传。**

## 一、把形状从数据里抽出来

先用三种最基础的“造类型”操作热身。把类型想成一组可能的值；下面的 $+$、$\times$ 和指数都不是数值运算，而是把类型和值组合起来的方式。没见过代数数据类型也不影响，每一段都配了程序里的例子。

先记住两个最简单的类型：$1$ 只有一个值（空记录）；$0$ 没有值。它们看起来无聊，却让 $1+X$ 这类写法成立。

### 加法、乘法、指数

**加法：二选一。** 类型 $A+B$ 的值，要么是 $A$ 里的一个值，要么是 $B$ 里的一个值，并带一个标签说明来自哪一边。比如 `Bool` 可以写成 $1+1$：一个值要么来自左边那个 $1$（`True`），要么来自右边那个 $1$（`False`）。`Maybe a` 可以写成 $1+a$：要么是 `Nothing`（来自 $1$），要么是 `Just x`（来自 $a$）。Haskell 里 `Maybe a = Nothing | Just a` 的那根竖线 `|` 就是加法的语法。值的总数相加：$\lvert A+B\rvert=\lvert A\rvert+\lvert B\rvert$。标签很重要：$1+1$ 不是“一个空记录”，而是两个可区分的分支。

**乘法：两样一起。** 类型 $A\times B$ 的值是一对 $(a,b)$：同时包含一个 $A$ 和一个 $B$。它像结构体或记录里并列的两个字段，例如 `Pair a` 可以写成 $a\times a$：一个值就是两个 $a$ 组成的对子。值的总数相乘：$\lvert A\times B\rvert=\lvert A\rvert\cdot\lvert B\rvert$。多个因子连乘就是多个字段，所以 $X\times X\times X$ 简写成 $X^3$。

**指数：按索引填表。** 类型 $X^A$ 的值是从 $A$ 到 $X$ 的函数：对 $A$ 里的每个元素 $i$，指定一个 $X$ 值。把 $A$ 想成字段名的集合、$X$ 想成每个字段能填的类型，这个函数就是一张“以 $A$ 为字段名、每个字段填一个 $X$”的表；它不是 $X$ 和 $A$ 的乘积。若 $A$ 有 $n$ 个元素、$X$ 有 $k$ 个值，每个位置独立地选一个 $X$，共有 $k^n=\lvert X\rvert^{\lvert A\rvert}$ 张表。因此写成 $X^A$（底数是值域 $X$，指数是定义域 $A$），而不是 $A^X$。若 $A$ 有 $n$ 个元素，这张表就是 $n$ 个 $X$ 的元组，也就是 $X^n$。两个极端情形：$A=\varnothing$ 时只有一张空表，等价于 $1$；$A$ 只有一个元素时就是选一个 $X$，等价于 $X$。这里的“函数”只是查表，不需要写成或执行一段程序。

把这套写法用到类型上，就得到形状的视角。先把上面那个 `Maybe` 写成具体的数据声明，就是：

```haskell
Maybe a = Nothing | Just a
```

`Nothing` 与 `Just` 是两个构造子，也就是两种**形状**。在形状的视角下，`Nothing` 有 0 个端口，`Just` 有 1 个端口，正好对应上面 $1+a$ 的两个分支。

再看 `[a]`。一个列表的“外形”是一个数字——长度；其余的东西是这 $n$ 个位置上的 $a$。所以 `List a` 的形状是自然数 $n$，形状 $n$ 有 $n$ 个端口。`Pair a = (a, a)` 只有一个形状，带 2 个端口。`Bool` 有两个形状，都没有端口。

把这件事写成公式：

$$
P(X) = \sum_{s \in S} X^{A_s}
$$

这里最容易误读的是 $\Sigma$。它和数值求和共用一个符号，但在这里是**类型层面的求和**：把一族类型按标签拼成一个“带标签联合”（tagged union），也叫不交并（coproduct）。它的值是“先选一个标签 $s$，再带一个属于第 $s$ 个分支的值”。类型论里把这个运算写成 $\sum_{s\in S}$，还有一个更显眼的写法是 $\coprod_{s\in S}$；本文用 $\Sigma$，是为了跟 $1+X$、$X^2$ 这种多项式的写法保持一致。**只有当你把所有类型换成它们的元素个数时，类型层面的和才变回普通加法。**

这也解释了它为什么叫“多项式”：经典多项式里的一项 $aX^n$ 由系数和指数组成，这里换成了一个形状 $s$ 和它的端口集 $A_s$；加法换成了带标签联合，乘法换成了笛卡尔积，指数换成了函数空间。数元素个数时，它们又分别回到普通的加法、乘法和乘方。

具体拆开读：

- $S$ 是**形状**（shape）的集合；每个形状 $s$ 是一个标签。
- 每个形状 $s$ 有一个**端口**（port）集合 $A_s$。形状不同，端口数可以不同。
- $X^{A_s}$ 就是上面的“指数”：把端口集 $A_s$ 当作索引集，给每个端口填一个 $X$；如果 $A_s$ 有 $n$ 个端口，就是 $X^n$。

端口集合也可以是无限的，比如 `Stream(X)` 的一个形状有端口集合 $\mathbb{N}$，填表就是一个无限序列。于是 $\operatorname{Maybe}(X)=1+X$、$\operatorname{Pair}(X)=X^2$、$\operatorname{List}(X)=\sum_{n\ge 0} X^n$ 都能这样读：`Maybe` 的 `Nothing` 有 0 个端口、`Just` 有 1 个；`List` 的形状是长度 $n$、带 $n$ 个端口。

现在回到 $P(X)$ 的一个值。因为 $P(X)$ 是带标签联合，每个值总可以写成

$$
(s,\varphi) \qquad s \in S,\quad \varphi : A_s \to X.
$$

也就是“标签 $s$ + 这个标签下的填表 $\varphi$”。这不是说“多项式整体是一个乘积”，而是说**和类型的每个值**都由一个标签和一份载荷组成。在程序里它看起来是：

- `Maybe`：`Nothing` 是标签 `Nothing` 加空载荷；`Just(x)` 是标签 `Just` 加一个 $X$ 值。
- `Pair`：标签只有 `Pair`，载荷是一对值 $(x_1,x_2)$。
- `List`：标签是长度 $n$，载荷是长度 $n$ 的元组。

实现上，语言不必真的多存一个标签字段（编译器可以做优化）；但逻辑上，每个值都由“选了哪个分支”和“该分支的载荷”两部分决定。

类型论里把这种“标签 + 依赖标签的载荷”叫**依赖对**（dependent pair），$\Sigma$ 正是它的记号；这就是为什么同一个符号既出现在多项式里，也出现在类型论里。类型论里的 $\sum_{s\in S} X^{A_s}$ 读作“存在一个 $s$，并给出一个 $X^{A_s}$ 的值”；每一项的载荷类型都可以依赖标签。

**一个元素就是一个形状，外加端口上的一张填表。** 形状决定“这次有哪些字段”；$X$ 只是**填充类型**，决定“字段里装什么”，不决定这个标签长什么样。

把 $S$ 和 $A_s$ 填进具体例子里，就是：

| 构造子 | 多项式写法 | 形状集 $S$ | 每个形状的端口集 $A_s$ |
|---|---|---|---|
| `Maybe` | $1 + X$ | $\lbrace\mathrm{Nothing},\mathrm{Just}\rbrace$ | $A_{\mathrm{Nothing}}=\varnothing$，$A_{\mathrm{Just}}=\lbrace\ast\rbrace$ |
| `Pair` | $X^2$ | $\lbrace\mathrm{Pair}\rbrace$ | $A_{\mathrm{Pair}}=\lbrace 0,1\rbrace$ |
| `List` | $\sum_{n\ge 0} X^n$ | $\mathbb{N}$（形状是长度 $n$） | $A_n=\lbrace 0,\ldots,n-1\rbrace$ |
| `Bool` | $1 + 1$ | $\lbrace\mathrm{True},\mathrm{False}\rbrace$ | $A_{\mathrm{True}}=A_{\mathrm{False}}=\varnothing$ |
| `Stream` | $X^{\mathbb{N}}$ | $\lbrace\ast\rbrace$（只有一种形状） | $A_{\ast}=\mathbb{N}$ |

其中 $\ast$ 是“只有一个元素的形状或端口集合”的占位记号。`Maybe` 的两个形状有不同的端口数；`List` 的形状标签就是长度 $n$，而长度为 $n$ 的形状恰有端口 $0,\ldots,n-1$；`Stream` 只有一个形状，但它的端口集是无限的 $\mathbb{N}$。

$X$ 不是数值变量，而是任意类型（可以把它想成“填充类型”）。$P$ 也不是普通数值函数，而是“先选形状，再填端口”的**类型构造子**。一个**函子**还会对每个函数 $h : X \to Y$ 给出一个函数 $P(h) : P(X) \to P(Y)$：把每个端口里的值从 $x$ 改成 $h(x)$，形状不变。它还必须满足两条恒等式：

$$
\begin{aligned}
P(\mathrm{id}_X) &= \mathrm{id}_{P(X)},\\
P(g \circ h) &= P(g) \circ P(h).
\end{aligned}
$$

这就是函子性；后面只会用到这一层。换填充类型或换填充函数时，形状一直不动。

这里有一个立即可用的检查：$P(1)$ 就是形状的个数，因为每个端口只有一种填法。$\operatorname{Maybe}(1)$ 有两个元素，`Nothing` 和 `Just(唯一的那个值)`；$\operatorname{List}(1)$ 有可数多个元素，对应每个长度；$\operatorname{Pair}(1)$ 只有一个元素。$P(1)$ 只数形状；$P(X)$ 的大小还要把每个形状的端口填法数算进去。

{% include poly-figure.html id="shapes" number="1" caption="形状与端口。选一个类型，再选一个形状；端口里的 A/B/C 是 X 的值。改变 X 的大小只会改变填法的数量，不会改变形状本身。List 这里只画了长度 0–5。" %}

图 1 就是一台“模板机器”。把它停在 `Maybe`、形状 `Just`：无论 $X$ 有几个值，形状始终是 `Just`，端口数始终是 1；改变的只是这一个端口能填多少种值。切到 `List`，形状本身变成“长度”，于是端口的数量跟着长度变；但在选定长度之后，填法数又只是 $\lvert X\rvert$ 的端口数次方。

> **和论文里的记号对一下。** 在 Niu–Spivak 的书里，多项式函子写成
>
> $p : E \to B$，$P(X) = \sum_{b \in B} X^{p^{-1}(b)}$。
>
> $B$ 叫 **position**，$p^{-1}(b)$ 叫 **direction**。本文的“形状”对应 position，“端口”对应 direction；容器（container）文献则常直接把形状叫 shape、把端口叫 position。名字换一下，图景是同一个。

不是每个类型构造子都能这样拆。比如 $X \mapsto X^X$（从 $X$ 到 $X$ 的所有函数）：如果它有一个与 $X$ 无关的形状，这个形状的端口数就得固定，可 $X^X$ 的“参数个数”随 $X$ 变化。幂集、`IO` 这些也不在这张图里。本文研究的是形状集合 $S$ 与每个形状的端口集合 $A_s$ 都不依赖 $X$ 的那类接口；“固定”只表示不随 $X$ 变，并不要求形状或端口有限。允许无限多个形状或无限多个端口不会破坏公式，但会让后面的求和、求导多出一些技术条件。

## 二、多态函数：形状向前，端口向后

现在回到开头的两个函数。一个对所有 $X$ 都工作的映射

$$
\alpha_X : P(X) \to Q(X)
$$

还要和“换填充”兼容：对任意函数 $h : X \to Y$，下面这张图的两条路径必须相等：

$$
\begin{array}{ccc}
P(X) & \xrightarrow{P(h)} & P(Y)\\
{\scriptstyle \alpha_X}\Big\downarrow & & \Big\downarrow{\scriptstyle \alpha_Y}\\
Q(X) & \xrightarrow{Q(h)} & Q(Y)
\end{array}
$$

也就是

$$
\alpha_Y \circ P(h) = Q(h) \circ \alpha_X.
$$

这里要把 $h$、$P(h)$、$Q(h)$ 分清楚。$h : X \to Y$ 是作用在“端口里的填充值”上的函数。$P$ 和 $Q$ 是类型构造子；作为函子，它们也把 $h$ 变成一个“容器之间”的函数：$P(h) : P(X) \to P(Y)$ 保持每个形状不变，把该形状所有端口里的 $X$ 值逐个用 $h$ 变成 $Y$ 值；$Q(h)$ 同理。用程序员的说法，$P(h)$ 就是 `map h`：对 `List` 是 `map h`，对 `Maybe` 是“`Nothing` 不变、`Just x` 变 `Just (h x)`”，对 `Pair` 是两个字段都应用 $h$。所以 $P(h)$ 和 $Q(h)$ 不是把 $h$ 当数据塞进某个端口；它们是由类型构造子和 $h$ 唯一确定的“改填充”操作。

换句话说，从左上角到右下角有两条路：一条先沿上边做 $P(h)$，再向下做 $\alpha_Y$；另一条先向下做 $\alpha_X$，再沿下边做 $Q(h)$。两条路必须到达同一个 $Q(Y)$ 元素。满足这个条件的映射叫**自然变换**。这条兼容条件正是开头“不能偷看 $a$ 的值”的正式版本。

拿开头的 `safeHead` 试一下：$P = \operatorname{List}$，$Q = \operatorname{Maybe}$，$h$ 是“把整数变成字符串”，输入列表 `[1,2]`。走第一条路：先把列表里的每个数变成字符串，得到 `["1","2"]`，再 `safeHead` 得 `Just "1"`；走第二条路：先 `safeHead` 得 `Just 1`，再把里面那个数变成字符串，也得到 `Just "1"`。空列表两条路都得到 `Nothing`。结果一致。

为什么？取 $Y = 1$（只有一个值的类型），用 $h : X \to 1$ 把 $X$ 的所有值压成同一个值。$P(h)$ 不改源形状，只把端口里的填充都改成那个唯一值；$Q(h)$ 也不改目标形状。自然性说，先压值再映射、先映射再压值，结果有相同的目标形状。左边只依赖源形状 $s$，所以右边的目标形状也不能依赖端口里原来的填充：**目标形状只能由源形状决定。**

同样的论证也适用于端口：取 $X = A_s$，把每个源端口填成它自己的编号；目标端口上的值必须来自某个源端口。换回任意填充类型，自然性说这个“读哪个源端口”的选择不能随 $X$ 变。所以每个目标端口只是挑了某个源端口——可以重复挑同一个，也可以有些源端口始终没被挑中。

于是 $\alpha$ 只能做两件事：

1. 对每个源形状 $s$，选一个目标形状 $t = \operatorname{shapeOf}(s)$；
2. 对目标形状 $t$ 的每个端口 $\beta$，选一个源端口 $g_s(\beta)$，让 $\beta$ 去读那个源端口里的数据。

合起来，$\alpha$ 在形状和端口上的全部信息就是：

$$
\begin{aligned}
\operatorname{shapeOf} &: \mathrm{Shape}_P \to \mathrm{Shape}_Q,\\
\operatorname{portOf} &: (s : \mathrm{Shape}_P) \to \operatorname{PortOf}(\operatorname{shapeOf} s) \to \operatorname{PortOf} s.
\end{aligned}
$$

这个 `portOf` 的方向是反的：**目标**的每个端口，要到**源**里找一个端口作为来源。`Poly` 这个范畴（对象是接口，态射是接线）里的态射就是这种形态。本文把它叫“多项式映射”或“反向接线”。

几个要点：

- 目标端口的连线可以依赖源形状 $s$。比如 `reverse` 让长度为 $n$ 的列表的目标端口 $i$ 去读源端口 $n-1-i$。
- 同一个源端口可以服务多个目标端口——填充值可以被复制。比如 $\operatorname{List} a \to \operatorname{List} a$：空表选长度 0；非空选长度 2，并让两个目标端口都读源端口 0。空表变空表，非空表 $[x_1, \ldots, x_n]$ 变成 $[x_1, x_1]$。
- 源端口可以不被任何目标端口读取——填充值可以被丢弃。`safeHead` 丢掉列表的尾部。
- 无论怎么接，都不能凭空造出一个 $X$ 值。要接一个新端口，必须从源端口里读。

把 `safeHead` 写成这样：源形状是 `List` 的长度 $n$，目标形状取 `Nothing` 或 `Just`。若 $n = 0$，选 `Nothing`，没有目标端口需要接；若 $n > 0$，选 `Just`，它的唯一端口接到源端口 `0`。`singleton` 走相反方向：`Nothing` 选长度为 0 的列表，`Just` 选长度为 1 的列表，并把长度 1 列表的端口 `0` 接到源端口 `0`。

{% include poly-figure.html id="wiring" number="2" caption="反向接线。先为源形状选目标形状，再把目标端口接回源端口。safeHead、singleton 可以；? : Maybe→Pair 在 Nothing 时无解。点下方 P 的端口可以改数据，接线本身不变。" %}

图 2 的第三个例子值得多看两秒：从 `Maybe` 到 `Pair` 的多项式映射**不存在**。`Pair` 只有一个形状，带两个端口；而源形状 `Nothing` 一个端口也没有。对 `Nothing`，目标的两个端口找不到任何来源，所以无论怎么选都接不出来。`Just` 分支倒是可以接：把 `Pair` 的两个端口都接到 `Maybe` 的唯一端口 `0`，得到 $(x, x)$。但一个映射必须对所有源形状都成立，`Nothing` 破坏了它。

还可以用更短的办法看出它不可能：取 $X$ 为空集 $\varnothing$。$\operatorname{Maybe}(\varnothing)$ 有一个元素 `Nothing`，而 $\operatorname{Pair}(\varnothing) = \varnothing \times \varnothing$ 没有元素，所以不存在函数 $\operatorname{Maybe}(\varnothing) \to \operatorname{Pair}(\varnothing)$。这个反例和“形状/端口”的解释说的是同一件事，只是从数据那一侧看。

最后要说明一个边界：这里说的是**不带额外约束**的多态映射。例如用 `Eq a` 可以写一个函数：非空且所有元素都等于表头时返回 `Just` 表头，否则返回 `Nothing`。同样是长度 3，换一组元素，目标形状就可能从 `Just` 变成 `Nothing`；它不再由源形状唯一决定。多项式函子刻画的是那种最纯粹的多态性。

## 三、复合：把接口插进接口

形状可以选，端口可以接。下一步是更常见的组合：**把 $Q$ 插进 $P$ 的每一个端口。**

下面沿用 $P$ 的形状集 $S_P$ 和形状 $s$ 的端口集 $A_s$；记 $Q$ 的形状集为 $S_Q$，$Q$ 的形状 $t$ 的端口集为 $B_t$。最后一行的 $\varphi$ 是一个函数 $A_s \to S_Q$：对 $P$ 的每个端口，它指定一个 $Q$ 形状。

$$
\begin{aligned}
(P \circ Q)(X) &= P(Q(X))\\
&= \sum_{s \in S_P} Q(X)^{A_s}\\
&= \sum_{s \in S_P} \left(\sum_{t \in S_Q} X^{B_t}\right)^{A_s}\\
&= \sum_{s \in S_P} \sum_{\varphi : A_s \to S_Q} X^{\sum_{p \in A_s} B_{\varphi(p)}}.
\end{aligned}
$$

从第三行到第四行只是把这个选择重新分组。最后一行看起来吓人，其实只有三个选择：

1. 先选一个外层 $P$ 的形状 $s$；
2. 对 $s$ 的每个端口 $p$，选一个内层 $Q$ 的形状 $\varphi(p)$；
3. 把每个内层形状的端口**带标签地收集**起来：端口记作 $(p,b)$，其中 $p$ 是外层端口，$b$ 是内层端口。总数是这些内层形状端口数之和。

或者用本文的语言：

> **复合形状 = 外层形状 + 每个外层端口上的一个内层形状。**
> **复合端口 = 所有内层端口带标签的不交并：每个端口写成 $(p,b)$。**

这里只是在收集端口、构造一个新的接口；复合接口之间的映射仍然要另外按第 2 节来选。

看 $\operatorname{List} \circ \operatorname{Maybe}$：

$$
\operatorname{List}(\operatorname{Maybe}(X)) = \sum_{n \ge 0} (1 + X)^n
$$

外层是 `List`，长度是 $n$；每个槽位上的元素不是直接的数据，而是一个 `Maybe`：它可能是 `Nothing`，也可能是含一个 $X$ 的 `Just`。所以一个复合形状包括：

- `List` 的长度 $n$；
- 每个槽位各自选 `Nothing` 或 `Just`；
- 总共的 $X$ 端口数 = `Just` 的个数。

固定长度 $n$，有 $2^n$ 个复合形状：每个槽位二选一。总端口数不固定，取决于选了多少个 `Just`。这正是“列表的每个元素变成了一个可选值”在形状层面的样子。

{% include poly-figure.html id="compose" number="3" caption="复合 List∘Maybe。外层 List 有 n 个槽；每个槽由一个 Maybe 形状填入：Nothing 封住，Just 多出一个 X 端口。一个复合形状 = 外层形状 + 每个端口上的内层形状；总端口数相加。" %}

图 3 里，点一个 $Q$ 模块就在 `Nothing` 与 `Just` 之间切换。注意两件事：外层 `List` 的长度决定有多少个槽；每个槽里的 `Maybe` 选择决定总端口数。图下方的“形状数 2ⁿ”和“端口数 = Just 的个数”是两个不同的计数：前者数有多少种复合形状，后者数一个形状有多少个 $X$ 端口。

反过来，$\operatorname{Maybe} \circ \operatorname{List}$ 的公式是 $1 + \sum_{n \ge 0} X^n$：外层 `Maybe` 要么是 `Nothing`（没有端口），要么是 `Just`，其唯一端口里放一个 `List` 形状，于是总端口数就是那个列表的长度。

复合有单位元：恒等接口 `Id`（一个形状、一个端口；它把每个类型 $X$ 映回 $X$）。复合也满足结合律：把三层接口按不同方式加括号，只差端口和形状标签的重新排列。因此，接口可以放心地一层层套下去——这正是“组合式”在数学上的基础。

## 四、递归：最小不动点长成一棵树

现在让一个变量 $Y$ 出现在模板的端口里，得到递归方程。需要时，我们也可以另带一个参数 $X$；先看没有参数的最简单情形。代数数据类型里最常见的递归定义是二叉树：

```haskell
Tree = Leaf | Node Tree Tree
```

它的一层模式是：

$$
P(Y) = 1 + Y^2
$$

常数 $1$ 是叶子形状，$Y^2$ 是带两个子树端口的节点形状。把 $Y$ 换成 `Tree`，就得到方程：

$$
\mathrm{Tree} = 1 + \mathrm{Tree}^2
$$

这个方程的解不唯一：有限的树、允许无限延伸的树，甚至别的自相似集合都可以满足它。程序语言里的数据类型取的是**最小不动点**：从空集开始，反复把 $P$ 作用上去，只收集有限次构造出来的东西。

$$
T_0 = \varnothing,\qquad
T_1 = 1 + T_0^2,\qquad
T_2 = 1 + T_1^2,\qquad
T_3 = 1 + T_2^2,\qquad \ldots,\qquad
T = \bigcup_{n \ge 0} T_n.
$$

数量长得很快：

$$
\lvert T_1\rvert = 1,\quad \lvert T_2\rvert = 2,\quad \lvert T_3\rvert = 5,\quad \lvert T_4\rvert = 26,\quad \lvert T_5\rvert = 677.
$$

为什么是 1、2、5、26、677？因为每层都把所有“已有树的有序对”装进 `Node`，再加上叶子。第 $n$ 层包含的是高度小于 $n$ 的所有树。每棵树都是有限的，所以它一定在某一层出现；反过来，这条链只收集有限构造的树。这就是“最小”的含义。

{% include poly-figure.html id="fixpoint" number="4" caption="P(Y)=1+Y² 的最小不动点。默认展开到第 4 层（26 棵树），红色是这一层新出现的树，灰色是之前的树；点 T1–T3 可以看它怎样一层层长出来。任何有限树都会在某个有限层出现。" %}

图 4 默认停在第 4 层，点 `T1`、`T2`、`T3` 可以倒着看它怎样长出来。红色是本层新增的树，灰色是上一层已有的。再下一层有 677 棵，这就是 1、2、5、26、677 的来源：每一层再做一次“取一对”，数量是 $1 + \lvert T_{n-1}\rvert^2$。

最小不动点还有一条送给工程的性质：**折叠（fold）**。给定叶子值 `leaf : A` 和节点合并函数 `node : A → A → A`，有唯一一个从树到 $A$ 的结构递归函数：

```haskell
foldTree : A -> (A -> A -> A) -> Tree -> A
foldTree leaf node Leaf = leaf
foldTree leaf node (Node l r) = node (foldTree leaf node l) (foldTree leaf node r)
```

这不是又一条巧合，而是最小不动点作为**初始代数**（initial algebra）的普遍性质：`Tree` 正是“由 `Leaf` 和 `Node` 生成的最自由的结构”，所以从它出发到任何满足同样构造子的 $A$ 的映射，唯一的自由就是选 `leaf` 和 `node` 怎么实现。这个视角在泛型编程里对应“递归方案”（recursion schemes）：你写一次 fold，就得到了所有折叠式结构递归。

同样的操作也可以带参数。固定参数 $X$ 后，$P_X(Y) = 1 + X \times Y$ 仍然是关于递归变量 $Y$ 的多项式；方程 $L = 1 + X \times L$ 的最小不动点 $L$ 正是以 $X$ 为元素的有限列表。这里 $Y$ 是递归变量，$X$ 是固定在旁边的参数，而 $L$ 是解。第 1 节的“变量”在这里换成了 $Y$：固定 $X$ 后，$P_X$ 作为 $Y$ 的多项式，形状不依赖 $Y$。等解出 $L$，再把 $L$ 看成参数 $X$ 的类型构造子，它就是平时写的 $\operatorname{List}(X)$；这时第 1 节的形状是长度，不依赖 $X$。

如果取的是最大不动点，得到的就是允许无限观察的对象（无限树、无限流）；同一个接口，最小解描述“有限次构造的数据”，最大解描述“可以无限观察的系统”。本文的类型取最小解，第 6 节的系统取 coalgebra，方向正好相反。

## 五、求导：给一个端口打个洞

现在把公式里的“端口数”当成指数，对它做形式求导：

$$
(X^n)' = n \cdot X^{n-1}
$$

别急着套微积分公式，先看它的组合意义：从 $n$ 个端口里选一个作为**洞**，剩下 $n-1$ 个端口仍然要填数据。系数 $n$ 不是凭空来的，而是“洞可以放在哪个端口”的选择数。

对一般多项式：

$$
P(X) = \sum_s X^{A_s}
\quad\Longrightarrow\quad
P'(X) = \sum_s \sum_{p \in A_s} X^{A_s \setminus \lbrace p\rbrace}.
$$

一个元素是一个形状 $s$、一个被选作洞的端口 $p$，以及其余端口上的 $X$ 填充。**$P'(X)$ 是“带一个洞的 $P$ 形状”的类型。**

对列表：

$$
\begin{aligned}
\operatorname{List}(X) &= \sum_{n \ge 0} X^n,\\
\operatorname{List}'(X) &= \sum_{n \ge 1} n \cdot X^{n-1}.
\end{aligned}
$$

长度为 $n$ 的列表有 $n$ 个洞的位置。挖掉位置 $i$ 的元素，剩下的东西正好可以拆成左边的列表和右边的列表。对列表的一孔上下文有 $\operatorname{List}'(X) \cong \operatorname{List}(X) \times \operatorname{List}(X)$：左边一个列表，右边一个列表。因此

$$
\operatorname{Zipper}(X) = X \times \operatorname{List}'(X)
\;\cong\;
\operatorname{List}(X) \times X \times \operatorname{List}(X).
$$

这里的 $\cong$ 表示同构：两边可以一一对应，并且对应关系保持形状和填充。这就是 **zipper**：把焦点从数据结构里单独拿出来，左右各保存一份上下文。拿到这个 zipper 之后，移动一步、改当前焦点是 O(1)；从普通列表构造 zipper 或还原回列表仍然要 O(n)。它同时也是“知道洞在哪里”的另一种说法：洞的位置本身就是上下文的一部分。

{% include poly-figure.html id="hole" number="5" caption="List 的一孔上下文。长度为 n 的列表有 n 个洞的位置；把洞里的 X 拿掉，剩左上下文 L 和右上下文 R。公式 n·Xⁿ⁻¹ 里的 n 就是洞的位置数。点击任意格子移动洞。" %}

图 5 里点击任意格子，洞就移过去。图 5 上方的 $\operatorname{List}'(X)$ 不是把 $X$ 删掉，而是“少了一个 $X$ 的形状”：左、右上下文仍然带着其余的数据。把洞里的 $X$ 放回去，就恢复原列表；把上下文和焦点拼起来，就是 zipper。

这条线在数学上也走得很远：在端口有限的模型上，导数对加法、乘法和复合都有与微积分同形的法则，每一条都有“洞在哪个和项、哪个因子、哪个外层端口”的组合解释。Abbott、Altenkirch、McBride、Ghani 把这套结构用容器和单孔上下文写清楚；Huet 更早就给出了 zipper。这不是“用微积分的词来讲数据类型”，而是一个真正的等式：**求导 = 单孔上下文**。

## 六、让接口动起来：coalgebra

到目前为止，$X$ 都是外来的数据，$P(X)$ 是静态的类型模板。现在换一个读法：让 $X$ 成为系统自己的状态空间。

一个多项式函子 $P$ 的 **coalgebra**（余代数）是一个函数

$$
c : X \to P(X).
$$

对每个状态 $x \in X$，$c(x)$ 给出两样东西：

1. 一个形状 $t$；
2. 把 $t$ 的每个端口填成**下一个状态**。

换句话说，一个有状态的系统不是“一个装着数据的 $P$ 值”，而是“从当前状态出发，选一个形状，并为每个可能的输入/视图准备好下一个状态”。这正好是第 1 节的模板机器倒过来用：端口里填的不再是外部数据，而是系统自己的后继状态。

### 透镜

最简单的例子是编程里的 **lens**。一个从状态 $A$ 到视图 $B$ 的 lens 由两个函数组成：

$$
\begin{aligned}
\operatorname{get} &: A \to B,\\
\operatorname{put} &: A \times B \to A.
\end{aligned}
$$

$\operatorname{get}(a)$ 把状态投影成一个视图；$\operatorname{put}(a,b')$ 在保持状态其余部分的情况下，把视图改成 $b'$。把 `put` 柯里化，就得到：

$$
a \mapsto \bigl(\operatorname{get}(a),\, b' \mapsto \operatorname{put}(a,b')\bigr).
$$

这正是一个 coalgebra：

$$
A \to B \times A^B.
$$

接口是 $P_B(X) = B \times X^B$：形状集合是 $B$，每个形状的端口集合也是 $B$。形状由 $\operatorname{get}(a)$ 选出；端口 $b'$ 里填的是新状态 $\operatorname{put}(a,b')$。

{% include poly-figure.html id="lens" number="6" caption="透镜作为 coalgebra。T 恤的状态 = 颜色 + 尺寸；get 返回当前尺寸（形状）；put 为每个可能的新尺寸给出新状态（端口）。点击端口执行一次 put，切换颜色只改状态、不改视图。" %}

图 6 用一件 T 恤做例子。状态是（颜色，尺寸）；`get` 返回尺寸，`put` 改尺寸并保留颜色。右侧三个端口 $S$、$M$、$L$ 分别装着“如果尺寸改成这个值，下一个状态是什么”。点击一个端口，就是执行一次 `put`。真正的 lens 还要满足三条律：

$$
\begin{aligned}
\operatorname{put}(a,\operatorname{get}(a)) &= a && \text{(get-put)},\\
\operatorname{get}(\operatorname{put}(a,b')) &= b' && \text{(put-get)},\\
\operatorname{put}(\operatorname{put}(a,b'),b'') &= \operatorname{put}(a,b'') && \text{(put-put)}.
\end{aligned}
$$

图 6 的例子里三条都成立：把尺寸设成当前值不变，设成什么就返回什么，连续设置只看最后一次。更一般地，coalgebra 不要求这三条律；加上它们，才得到程序员所说的那个“很守规矩”的 lens。

### 状态机

同样的形状也可以描述自动机。一个 Moore 机（输出只依赖当前状态的机器）有状态集 $M$、输入集 $I$、输出集 $O$，以及

$$
\begin{aligned}
\operatorname{output} &: M \to O,\\
\operatorname{update} &: M \times I \to M.
\end{aligned}
$$

把 `update` 柯里化：

$$
M \to O \times M^I.
$$

接口是 $P(X) = O \times X^I$：形状是**输出**，端口是**输入**，每个输入端口里放的是“收到这个输入后去哪个状态”。同一个模式，从 lens 换成了状态机：

```python
# lens：状态 a，视图 b
def lens_coalgebra(a):
    return (get(a), lambda b: put(a, b))

# Moore 机：状态 s，输入 i，输出 o
def machine_coalgebra(s):
    return (output(s), lambda i: update(s, i))
```

在 Poly 的文献里，$y$ 是恒等函子（$y(X)=X$）。一个状态集为 $M$、输入集为 $I$、输出集为 $O$ 的 Moore 机可以写成 dependent lens $M y^M \to O y^I$：定义域的位置和方向都是状态集 $M$，值域的位置是输出、方向是输入。这和这里的 $M \to O \times M^I$ 是同一组数据的两种排版。而一个普通的 lens 则是接口 $B \times X^B$ 上满足 lens 律的 coalgebra。两处都出现了 “lens” 这个词：**Poly 里的 dependent lens 就是第 2 节那种接口之间的映射，编程里的 lens 是接口上的 coalgebra（这一节）**；它们共享“形状向前、端口向后”的直觉，但不是同一个定义。

这一节把前面的静态图景翻了过来：

- **代数（algebra）**把形状组合成数据：一个 $P$-代数是一个函数 $P(A) \to A$，树是它的初始代数。
- **coalgebra** 把状态展开成形状和下一步：一个 $P$-coalgebra 是一个函数 $X \to P(X)$，自动机是它的例子。

数据是“构造”；系统是“观察”。同一个多项式 $P$，两边的箭头方向相反，但形状与端口还是那两样东西。

## 七、工程地图与边界

把这条线放到工程里，会看到几块相邻的地图。它们的研究对象不同，共享的却是同一套语法。

**数据类型、容器与泛型编程。** 用形状和端口描述数据类型，就是容器（container）的观点。它把“类型构造子的形状”和“形状依赖的端口”分开，泛型函数、递归方案、单孔上下文都可以在这上面定义。`safeHead`、`singleton` 这样的自然变换，在容器上就是“选形状 + 反向接线”；一个参数化类型的所有多态函数，常常可以由这一小组数据完全描述。

**双向变换与 optics。** 编程里的 lens（以及 prism、traversal 等变体，统称 optics）正是第 6 节的形状/端口读法；Poly 的 dependent lens 则把“协议”也写成这种形状—端口结构：位置向前、方向向后，一次交互的接口就由这些选择确定。这两类“lens”名字相近，但在不同层次上工作，读文献时值得分清。

**自动机、开放系统与组合。** 一个 Moore 机可以看成接口 $O \times X^I$ 上的 coalgebra；多个系统通过共享端口组合起来，就是把 coalgebra 和多项式的复合结构接在一起。Niu 和 Spivak 的书把这条路走到“依赖动态系统”、复合乘积（composition product）和交互协议；David Spivak 更早的 `Poly` 笔记则把“随模式变化的动态系统”放进这个范畴里。对工程读者，关键不是这些范畴论构造的名字，而是：**接口可以被组合，系统也可以被组合，而且两者的规则对齐。**

**模态逻辑与证明助手。** 模态逻辑用“世界”之间的可达关系谈可能与必然：$\Diamond\varphi$ 说存在一个可达世界使 $\varphi$ 成立，$\Box\varphi$ 说所有可达世界都使 $\varphi$ 成立。模态词不必只是一元：一个算子可以要求多个子公式，参数位置的类型和数量也可以不同。把算子当形状、论证位置当端口，它正好对应一个多项式函子。CSLib（Lean Computer Science Library）的通用模态逻辑框架直接使用 Mathlib 的 `PFunctor` 来写这层语义；`Frame`、HML 和复用数字的细节放到续篇《[从 PFunctor 开始：形状、程序与证明]({{ site.baseurl }}{% post_url 2026-12-17-pfunctor-lean %})》，这里只留下形状/端口的读法。

**逻辑、组合数学与类型论。** 多项式函子的不动点给出多项式单子（polynomial monad，可以把它想成“把一层构造反复叠加”所得的语法结构）；它和 operad（描述“带多个输入的操作”的结构）一起，刻画树、项与语法。Joyal 的物种（species）则从组合计数的方向处理同一类“形状 + 标签”的结构。Gambino–Kock 和 Kock 的工作把这些联系系统地展开。这部分更数学，但它解释了为什么同一个“形状 + 端口”能同时出现在语法树、组合计数和交互协议里。

**机器学习。** 参数化的 lens 在学习理论里有一个很近的亲戚：一个 learner 可以看成参数化的、会接收反馈并更新的接口。Fong、Spivak 和 Tuyéras 把反向传播组织成函子；Spivak 后来的 *Learners' Languages* 把“更新”和“反向传播”放进参数化透镜的结构里。这里的启发是：训练不只是一个优化循环，也是一个接口组合问题——每一层的形状、输入端口和反馈端口怎样接，决定了组合后的系统。

也要说清楚边界：

- 不是所有类型构造子都是多项式函子。$X \mapsto X^X$、幂集、`IO` 等都有各自的结构，不能强行塞进“固定形状 + 固定端口”的框架。
- 这里的“不能检查数据”说的是不带约束的自然变换；一旦有了 `Eq a`、`Ord a` 或 `unsafePerformIO`，游戏规则就变了。
- 无限端口、无限多形状，以及在更一般的数学结构上定义的多项式函子，会带来新的现象和定理；本文只用了有限端口的图形和最日常的集合直觉。
- 多项式函子是一套接口的结构理论，不是类型检查器、程序语义或性能优化的替代品。它最擅长的，是告诉你“这个系统由哪些接口组成，它们怎样接线”。

> **Lean 旁注。** 上面的抽象概念在 Lean/Mathlib 里有一张很薄的底座：`PFunctor` 的 `(A, B)` 就是形状与端口，`P.Obj X` 就是 $\Sigma a : P.A, P.B\,a \to X$，`P.map` 就是 $P(h)$，`PFunctor.W` / `PFunctor.M` 是最小/最大不动点。`FreeM` 在 CSLib，lens、`Handler` 和协议/证明层在 PolyFun，密码学证明在 VCVio。下一站《[从 PFunctor 开始：形状、程序与证明]({{ site.baseurl }}{% post_url 2026-12-17-pfunctor-lean %})》把这张表展开，并沿着 PolyFun 看它怎样长成程序、协议和证明。

## 八、带走

回到开头。`safeHead` 和 `singleton` 之所以能被一句话描述，是因为它们只做两件事：**选形状，接端口**。把这件小事推广开，就是一门跨领域的接口语言：

1. **类型 = 形状 + 端口。** $P(X) = \sum_s X^{A_s}$；一个元素是 $(s,\varphi)$，其中 $\varphi$ 给 $A_s$ 的每个端口填一个 $X$。形状不依赖 $X$。
2. **映射 = 形状向前，端口向后。** 每个源形状选目标形状，每个目标端口选一个源端口。可以丢弃、复制、重排，不能凭空造数据。
3. **复合 = 把内层接口插进外层端口。** 形状嵌套，端口相加；$\operatorname{List} \circ \operatorname{Maybe}$ 是 $\sum_n (1+X)^n$。
4. **递归 = 最小不动点。** $T = 1 + T^2$；从空集开始，从 $\bigcup_n T_n$ 得到所有有限树。
5. **求导 = 打洞。** $P'(X)$ 是单孔上下文；$X \times P'(X)$ 是 zipper。
6. **系统 = coalgebra。** 状态选形状，端口装后继状态；lens 是接口 $B \times X^B$，Moore 机是接口 $O \times X^I$。

对工程师，这里有一个很实用的检查表：

- 看到一个新的类型构造子：它的形状是什么？每个形状有几个端口？
- 看到一个新的多态函数：每个源形状选什么目标形状？每个目标端口读哪个源端口？
- 看到递归：它是哪个多项式的初始代数？它是在收集有限构造，还是允许无限观察？
- 看到局部更新或双向接口：洞在哪里？`get` 选了什么形状？`put` 为哪些端口准备了下一个状态？
- 看到模态词或算子：形状是哪个算子？它要求的论证位置是哪些端口？
- 看到“可以组合”的声明：形状选择和端口接线，在组合之后还对吗？

数学家可以在这些形状和端口上继续搭建更精细的结构。工程师也可以先从这张图出发：下次写一个 `safeHead`，或者设计一个带“模式”的接口，不妨先问一句——**这里的形状是什么，端口又在哪里？**

如果只记住一个更大的判断：**多项式函子的核心价值，是给不同领域一套统一的接口语言。** 它不把一切都变成多项式；它做的，是让那些确实由“形状 + 端口”构成的对象，可以用同一套语法来描述、组合、迁移与证明。

## 延伸阅读

- Nelson Niu, David I. Spivak. *Polynomial Functors: A Mathematical Theory of Interaction*. Cambridge University Press, 2025. DOI: [10.1017/9781009576734](https://doi.org/10.1017/9781009576734)；作者开放的版本在 [arXiv:2312.00990](https://arxiv.org/abs/2312.00990)。这是本文“位置/方向、dependent lens、动态系统”主线的主要参考。
- David I. Spivak. “Poly: An abundant categorical setting for mode-dependent dynamics.” [arXiv:2005.01894](https://arxiv.org/abs/2005.01894).
- CSLib: the Lean Computer Science Library. [GitHub](https://github.com/leanprover/cslib)；[modal frame API](https://api.cslib.io/docs/Cslib/Foundations/Semantics/Frame/Basic.html).
- Marianna Girlando, Fabrizio Montesi. “Library-Grade Modal Logic.” arXiv:2610.04511, 2026. [arXiv:2610.04511](https://arxiv.org/abs/2610.04511).
- Michael Abbott, Thorsten Altenkirch, Conor McBride, Neil Ghani. “∂ for Data: Differentiating Data Structures.” *Fundamenta Informaticae* 65(1–2), 2005, pp. 1–28. [论文页面](https://publications.diamond.ac.uk/pubman/viewpublication?publicationId=1255).
- Gérard Huet. “The Zipper.” *Journal of Functional Programming* 7(5), 1997, pp. 549–554. DOI: [10.1017/S0956796897002864](https://doi.org/10.1017/S0956796897002864).
- Nicola Gambino, Joachim Kock. “Polynomial functors and polynomial monads.” *Mathematical Proceedings of the Cambridge Philosophical Society* 154(1), 2013, pp. 153–192. [arXiv:0906.4931](https://arxiv.org/abs/0906.4931).
- Joachim Kock. “Polynomial functors and trees.” [arXiv:0807.2874](https://arxiv.org/abs/0807.2874).
- André Joyal. “Une théorie combinatoire des séries formelles.” *Advances in Mathematics* 42(1), 1981, pp. 1–82. DOI: [10.1016/0001-8708(81)90052-9](https://doi.org/10.1016/0001-8708(81)90052-9).
- Brendan Fong, David I. Spivak, Rémy Tuyéras. “Backprop as functor: A compositional perspective on supervised learning.” LICS 2019. [arXiv:1711.10455](https://arxiv.org/abs/1711.10455).
- David I. Spivak. “Learners' Languages.” [arXiv:2103.01189](https://arxiv.org/abs/2103.01189).
- 课程笔记：*Containers and their applications in computer science*，[课程页面](https://project.inria.fr/lfpsi27/containers-and-their-applications-in-logic-and-programming-languages/)。

<script src="{{ '/assets/js/polynomial.js' | relative_url }}" defer></script>
