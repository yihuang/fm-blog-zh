---
layout: post
title: "从 PFunctor 开始：形状、程序与证明"
subtitle: "把前篇的形状和端口写进 Lean，再让它长成数据、程序、协议和证明"
description: "写给软件工程师的 Lean 形式化导读：从 Mathlib 的 PFunctor 定义、Obj/map、W/M，到 CSLib 的 FreeM 与模态逻辑、PolyFun 的 Lens/Handler/协议/程序逻辑，以及 VCVio 的密码学证明——看同一套形状/端口如何在不同层上生长。"
date: 2026-12-17 09:00:00 +0800
categories:
  - 形式化验证
  - 编程语言
tags:
  - 多项式函子
  - Lean4
  - 形式化验证
  - 类型论
  - PolyFun
  - 容器
reading_time: 30
figure_count: 1
toc: true
long_title: true
math: true
cover: /images/pfunctor-lean-cover.svg
image: /images/pfunctor-lean-cover.svg
---

> 这是《[多项式函子：接口的形状与反向接线]({{ site.baseurl }}{% post_url 2026-12-16-polynomial-functors %})》的续篇。\
> 前篇用六张图讲形状、端口、反向接线、不动点、求导、lens 和状态机；这一篇把它们写进 Lean，再沿着 Mathlib → CSLib → PolyFun → VCVio，看同一个底座怎样长成数据、程序、协议和证明。\
> 需要会读一点函数式代码；Lean 和 PolyFun 的 API 出现时会先解释。代码是窗口，不是门槛——跳过代码，只读表格和每节结论，也能跟上主线。

> 代码为阅读而做了节选：省略了部分 universe 参数、`open` 与命名空间；精确版本以文末链接的源文件为准。

<details class="toc" open markdown="1">
<summary>本文目录</summary>

* TOC
{:toc}

</details>

![一个 PFunctor，四种用法]({{ '/images/pfunctor-lean-layers.svg' | relative_url }})
{: .post-figure}

*图 1：同一条 PFunctor 在四个库/层次中的用法。Mathlib 给形状、端口和不动点；CSLib 给 FreeM 和可复用的逻辑；PolyFun 给程序、协议、开放系统与程序逻辑；VCVio 把它用于密码学证明。这不是一张严格的依赖图，而是同一底座上的四种读法。*
{: .caption}

四个名字先交代清楚：

- **Mathlib** 是 Lean 的数学库，提供 `PFunctor`、`Obj`、`map`、`W`、`M` 这些基础。
- **CSLib** 是 Lean Computer Science Library，提供 `PFunctor.FreeM`、通用模态逻辑和 HML。
- **PolyFun** 是在 Mathlib 和 CSLib 上搭建的交互系统库，提供 `Lens`、`Handler`、`ITree`、`TypeTree`、`OpenTheory`、程序逻辑与可实现性。
- **VCVio** 是 Lean 的密码学证明库，用 `PFunctor.FreeM` 和 `Handler` 表示 oracle 计算与解释器。

前篇的结尾说：**这里的形状是什么，端口又在哪里？** 这一篇换一种方式回答：把这句话直接交给 Lean 检查。

如果只记住一句话，那就是：

> Mathlib 的 `PFunctor` 只定义“形状 + 端口”这个底座。CSLib 和 PolyFun 在上面逐层加上程序、逻辑、协议和证明；应用不是另一个世界，而是同一套接口语法长出了不同的行为。

## 一、一个非常小的底座

[Mathlib](https://github.com/leanprover-community/mathlib4/blob/master/Mathlib/Data/PFunctor/Univariate/Basic.lean) 里的核心定义只有两个字段：

```lean
structure PFunctor.{uA, uB} where
  A : Type uA
  B : A → Type uB

def PFunctor.Obj (P : PFunctor.{uA, uB}) (α : Type v) :
    Type (max v uA uB) :=
  Σ a : P.A, P.B a → α

def PFunctor.map (P : PFunctor.{uA, uB}) (f : α → β) :
    P.Obj α → P.Obj β :=
  fun x => PFunctor.Obj.mk x.1 (f ∘ x.2)
```

`{uA, uB}` 是 universe 参数；第一遍读可以先忽略。其余部分跟前篇的记号逐项对应：

- `P.A` 是**形状**（shape）的集合。
- `P.B a` 是形状 `a` 的**端口**（port）集合。
- `P.Obj α` 是 `Σ a : P.A, P.B a → α`，也就是“选一个形状，再给每个端口填一个 `α` 值”。这正是前篇的
  $$
  P(X)=\sum_{a:P.A} X^{P.B a}.
  $$
- 一个 `x : P.Obj α` 有两个投影：`x.1 : P.A` 是形状，`x.2 : P.B x.1 → α` 是填表。前篇的 $(s,\varphi)$ 在这里就是 `(x.1, x.2)`。
- `P.map f` 保持形状 `x.1` 不变，把每个端口里的值从 `α` 改成 `f` 的结果：`P.map f x = ⟨x.1, f ∘ x.2⟩`。它对应前篇的 $P(h)$。

把这两个例子写成 Lean，就是：

```lean
def MaybeP : PFunctor where
  A := Bool
  B := fun b => if b then Unit else Empty

def ListP : PFunctor := ⟨Nat, Fin⟩
```

- `MaybeP.Obj X` 对应 `1 + X`：`false` 分支的端口集是 `Empty`，只有一张空表；`true` 分支的端口集是 `Unit`，只能填一个 `X`。
- `ListP.Obj X` 是 `Σ n : Nat, Fin n → X`：形状是长度 `n`，端口是 `Fin n`；这正是一个长度为 `n` 的列表。

Mathlib 还提供两个不动点：

- `PFunctor.W P` 是 `P` 的初始代数（well-founded tree / W-type）；
- `PFunctor.M P` 是 `P` 的终余代数（可能无限的 tree / M-type）。

前篇第 4 节的树、`T = 1 + T²` 和流，第 6 节的 coalgebra，在这个语言里就有了类型级的名字。`W` 和 `M` 不是两个“额外的应用”，而是同一个 `PFunctor` 的两个固定点读法。

一张对照表：

| 前篇 | Mathlib / Lean |
|---|---|
| 形状集 $S$ | `P.A` |
| 端口集 $A_s$ | `P.B a` |
| $P(X)$ | `P.Obj X` |
| 元素 $(s,\varphi)$ | `x.1`, `x.2` |
| 换填充 $P(h)$ | `P.map h` |
| 最小不动点 | `PFunctor.W P` |
| 最大不动点 | `PFunctor.M P` |

**注意：** Mathlib 的 `PFunctor` 不包含“反向接线”。`P.map` 是在同一形状上换填充；前篇说的 lens/多项式映射，是另一个层。这就引出了下一节。

## 二、反向接线是一次 Lens

前篇的多项式映射是：源形状选一个目标形状，目标端口反向选一个源端口。[PolyFun](https://github.com/Verified-zkEVM/PolyFun/blob/main/PolyFun/PFunctor/Basic.lean) 把它写成一个结构：

```lean
structure PFunctor.Lens (P Q : PFunctor) where
  toFunA : P.A → Q.A
  toFunB : ∀ a, Q.B (toFunA a) → P.B a
```

两个字段分别是：

- `toFunA`：从源形状 `P.A` 到目标形状 `Q.A`，**向前**；
- `toFunB`：给定源形状 `a`，从目标形状 `toFunA a` 的每个端口，回到源形状 `a` 的端口，**向后**。

对程序员来说，`toFunA` 是“这次接口选哪个形状”，`toFunB` 是“目标要求这些字段时，数据从源里的哪个字段取”。前篇的 `safeHead`、`reverse`、以及“目标端口可以重复读同一个源端口”，都是这个结构的不同实例。

`Lens.mapObj` 会把它提升成对象层级的映射：

```text
P.Obj X  →  Q.Obj X
```

形状按 `toFunA` 走，目标端口的填充按 `toFunB` 从源端口拉回来。这也就是前篇的自然变换 $\alpha_X:P(X)\to Q(X)$。

Mathlib 没有定义这个 `Lens`；它在 PolyFun 的 `PolyFun/PFunctor/Basic.lean` 里。这里也能顺便看清前篇的两个“lens”：

- **Poly 的 lens / dependent lens**：这里这个结构，是接口之间的映射；
- **编程里的 lens**：某个接口上的 coalgebra，是状态与视图的分离。

两者都共享“形状向前、端口向后”的结构，但不是同一个类型。

一次 lens 只调用目标一次。如果程序可以调用目标零次、一次或多次，还能根据响应决定下一次调用，我们就需要 Free 单子。

## 三、程序是一棵请求树

[CSLib](https://github.com/leanprover/cslib/blob/main/Cslib/Foundations/Data/PFunctor/Free.lean) 定义了多项式函子的自由单子。下面是构造子的示意签名（省略 universe 参数和具体参数顺序）：

```lean
inductive PFunctor.FreeM (P : PFunctor) (α : Type) where
  | pure (a : α)
  | liftBind (a : P.A) (cont : P.B a → FreeM P α)
```

这里的“自由”（free）不是没有约束，而是：`FreeM` 只记录请求树本身，不提供任何默认回答；回答由 `Handler` 给出。这棵树的 monad 结构负责顺序组合，但还没有任何执行语义。

`FreeM P α` 是前篇“树”的又一种读法：

- 一个 `pure a` 是叶子，返回 `a : α`；
- 一个 `liftBind a k` 是一个内部节点：以形状 `a : P.A` 发起请求，得到响应 `b : P.B a` 后，继续执行 `k b`。

`P.A` 是这次程序能发起的请求形状（positions），`P.B a` 是这次请求可能的回答类型（directions）。因为这是一个归纳定义的树，程序是**良基**的：每个分支最终到达一个 `pure`。

用前篇的形式写，“用 `q` 实现 `p` 的模块”就是：

$$
(a:p.A)\to \operatorname{FreeM} q\,(p.B\,a).
$$

也就是：对 `p` 的每个请求 `a : p.A`，程序返回一棵 `FreeM q (p.B a)` 树，最终产生 `p` 的回答 `p.B a`。前一篇的 lens 是这里只调用 `q` 一次的退化情形。

PolyFun 的 `Handler` 给这棵树一个解释：

```lean
structure PFunctor.Handler (m : Type → Type) (q : PFunctor) where
  toFun : (a : q.A) → m (q.B a)
```

把它读成一句话：对于接口 `q` 的每个请求 `a`，handler 返回一个在 monad `m` 中的响应计算。`m := Id` 就是纯回答；`m := StateT S Id` 可以带状态；`m := FreeM Q` 可以把一个接口翻译成另一个接口。`PFunctor.FreeM.liftM` 把 handler 沿整棵树折叠，得到一个解释器。

PolyFun 的 `Requests` 教程里有一个完整的小例子：

```lean
import PolyFun.PFunctor.Free.Basic
import PolyFun.PFunctor.Handler

abbrev Request : PFunctor := ⟨Nat, fun _ => Nat⟩

/-- 第一次回答决定第二次请求。 -/
def twoRequests : PFunctor.FreeM Request (Nat × Nat) := do
  let first ← PFunctor.FreeM.lift (P := Request) 3
  let second ← PFunctor.FreeM.lift (P := Request) first
  return (first, second)

def increment : PFunctor.Handler Id Request where
  toFun n := n + 1

def double : PFunctor.Handler Id Request where
  toFun n := 2 * n

example : twoRequests.liftM increment = (4, 5) := rfl
theorem twoRequests_double : twoRequests.liftM double = (6, 12) := rfl
```

这段代码里有三件事：

1. `Request` 是一个 `PFunctor`：请求是自然数，回答也是自然数。
2. `twoRequests` 是程序，它请求 `3`，再请求第一次得到的 `first`，然后返回两个回答。第二个请求依赖第一个回答，所以它是一棵树，不是一张静态的表。
3. `increment` 和 `double` 是同一个程序的两个 handler。换 handler，程序不用改，但第一次回答改变，第二次请求也跟着改变：`(4,5)` 变成 `(6,12)`。

`rfl` 不是测试，而是 Lean 的证明：它按定义展开程序与 handler，检查结果确实相等。这里“程序的实现”和“接口的回答”第一次被分开了：**程序只决定问什么，handler 决定怎么答。**

到这里，我们已经能用 `PFunctor` 写出前篇的 lens 和程序。接下来是更上面的一层。

## 四、PolyFun：从程序到交互系统

`FreeM` 和 `Handler` 只够回答“请求树怎么被解释”。再往上，PolyFun 加的东西很多；先不急着记名字，先看一个真正跑起来的状态机。

### 一个真正跑起来的例子：counter

[`Examples/Tutorials/Machines.lean`](https://github.com/Verified-zkEVM/PolyFun/blob/main/Examples/Tutorials/Machines.lean) 里有一个很小的例子：

```lean
import PolyFun.PFunctor.Dynamical.Run

open PFunctor

namespace PolyFunExamples.Machines

/-- 状态、输出、输入都是 Nat；输出是当前累计值。 -/
def counter : MooreMachine Nat Nat Nat :=
  id ⇆ fun (total : Nat) (input : Nat) => total + input

example : counter.run 0 [1, 2, 3] = 6 := rfl

theorem counter_run_append (initial : Nat) (first second : List Nat) :
    counter.run initial (first ++ second) =
      counter.run (counter.run initial first) second :=
  counter.run_append initial first second

end PolyFunExamples.Machines
```

这里的 `MooreMachine Nat Nat Nat` 是前篇第 6 节那个 Moore 机的显式状态版本：`⇆` 左边是输出函数，右边是 `状态 → 输入 → 状态` 的更新函数。程序 `counter.run 0 [1,2,3]` 得到 `6`；`counter_run_append` 则是一个真正的组合定理：先跑第一段再跑第二段，等于把两段接起来跑。

这个例子很小，却把文章的主线接上了：**同一个 `PFunctor` 底座，状态和输入端口仍然在，只是现在它们被显式地放进了一个状态机。** 程序、状态、协议、观测和证明各占一层；上一层只增加行为，不重写形状/端口。

### 再往上：一张地图

| 想知道 | 主要对象 | 它补了什么 |
|---|---|---|
| 程序如何处理无限交互和显式状态 | `Resumption`、`ITree`、`DynSystem`、`DynComputation` | 余归纳交互树、状态机 |
| 多方协议与开放系统如何组合 | `TypeTree`、`OpenTheory` | 依赖前一步的协议形状、上下文封闭 |
| 程序是否安全、有界、可实现 | `wpFold`、`OpSpec`、`IsRealizableBy` | 程序逻辑、预算与可实现性 |

`Examples` 里还有 `VersionedRequests`（版本化 cell 与竞态）、`FairWorkQueues`（弱公平调度）、`SequentialGames`（子博弈完美均衡）、`Parliament`（可执行、可重放的议事模型）等；它们不是这里的教程，而是同一张地图上的不同落点。

### 密码学：`FreeM` 的另一个下游

[VCVio](https://github.com/Verified-zkEVM/VCVio) 是一个用 Lean 写机器检查密码学证明的库。它的 `OracleComp` 不是另起炉灶的语法，而是用 `PFunctor.FreeM` 定义的；`QueryImpl` 就对应一个 `Handler`。于是：

- 一个 oracle computation 是一棵请求树；
- 每个 oracle 查询的位置和回答类型由 `PFunctor` 给出；
- 一个 `QueryImpl` 决定如何回答；
- 概率、安全游戏、归约和不可区分性在 VCVio 的下游定义。

VCVio 把这条线推到具体密码学（包括 ML-DSA、ML-KEM、Falcon、SLH-DSA 等），说明 `FreeM`/`Handler` 不只是教学模型。也要注意边界：PolyFun 的 open-systems 层对 UC 的比较是静态/简化片段，文档里明确列出了一些尚未完成的定理；“密码学证明”属于 VCVio 下游，不应把 PolyFun 的所有层都当成已经端到端验证了密码学。

## 五、另一条线：把算子当形状

模态逻辑在一个关系结构上解释命题：世界集合、每个算子的可达关系、原子命题在各个世界上的 valuation；`□φ` 和 `◇φ` 分别对所有/某些可达世界量化。[前篇]({{ site.baseurl }}{% post_url 2026-12-16-polynomial-functors %})只给了这个直觉；这里看它怎样落成代码。

`PFunctor` 不只服务程序。[CSLib 的通用模态逻辑](https://github.com/leanprover/cslib/tree/main/Cslib/Logics/Modal)也直接用它：一个模态算子签名 `τ` 就是一个 `PFunctor`，`τ.A` 是算子（形状），`τ.B op` 是该算子的论证位置（端口）。

```lean
inductive Proposition (τ : PFunctor) (Atom : Type u) where
  | atom (p : Atom)
  | false
  | not (φ : Proposition τ Atom)
  | or (φ₁ φ₂ : Proposition τ Atom)
  | triangle (op : τ.A) (φs : τ.B op → Proposition τ Atom)

structure Frame (World : Type u) (τ : PFunctor) where
  r : (op : τ.A) → World → (τ.B op → World) → Prop
```

`triangle op φs` 是一次模态词的运用：形状是 `op`，每个论证端口 `i : τ.B op` 装一个子公式 `φs i`。在模型 `M` 的世界 `w` 上，它表示：存在一个把论证位置映射到后继世界 `ws` 的映射，满足 `M.r op w ws`，且每个端口对应的子公式在后继世界成立。

这是前篇“模态词是形状，论证是端口”的代码版本，也是为什么 CSLib 可以把“任意 arity”作为自然结果，而不需要为二元、三元算子各写一套语法。

这条线的复用数字也有意思：CSLib 原有 HML 实现有 686 行逻辑专用代码，公开的通用模态层重建后是 224 行，减少了约 67%；HML 还加上了原子命题和 valuation。不过要公平看这个数字：这是对比 CSLib 旧的、没有原子命题的 HML 实现，属于同一个仓库的演进，不是跨团队的独立基准确认。它和 PolyFun 的主线（程序、协议、验证）方向不同，是同一 `PFunctor` 的另一种应用。

## 六、边界、层与阅读路线

把前几节压成一张表：

| 层 | 谁提供 | 主要对象 | 它不负责什么 |
|---|---|---|---|
| 形状 + 端口 + 不动点 | Mathlib | `PFunctor`、`Obj`、`map`、`W`、`M` | lens、程序、handler |
| 程序 + 逻辑库 | CSLib | `PFunctor.FreeM`、`Modal`、`HML` | 一般的协议/开放系统验证 |
| 交互系统 + 验证 | PolyFun | `Lens`、`Handler`、`ITree`、`TypeTree`、`OpenTheory`、`WP` | 具体密码学安全定义 |
| 密码学证明 | VCVio | `OracleComp`、`QueryImpl`、安全游戏 | 自动生成证明或全自动策略 |

几个必须说清楚的边界：

- **`PFunctor` 本身不是“程序库”。** 它只描述形状和端口；lens、FreeM、Handler、ITree 都是在它上面增加的结构。文章里说“用 PFunctor 编程”时，实际用的是这些上层。
- **不是所有类型构造子都是多项式。** `X ↦ X^X`、幂集、`IO`、一般递归类型并不都写成 `Σ a, B a → X`。多项式函子只管那些“形状不依赖填充类型”的接口。
- **`W`/`M` 也不是所有递归类型自动可得。** 它们需要给定一个多项式，合法性与终止性条件仍要证明。
- **Lean 代码会变。** 本文代码取自 2026 年末的 Mathlib、CSLib、PolyFun 源码；这些库都在活跃演化，复制时请以链接中的当前文件为准。
- **PolyFun 是研究代码，不是稳定的工业 API。** 它的例子和定理能说明结构，但版本之间不保证兼容；VCVio 是更具体的下游，安全结论要回到底层定义和假设。

如果你想直接读源码，我建议这个顺序：

1. [Mathlib `PFunctor` basics](https://github.com/leanprover-community/mathlib4/blob/master/Mathlib/Data/PFunctor/Univariate/Basic.lean) 和 [M-types](https://github.com/leanprover-community/mathlib4/blob/master/Mathlib/Data/PFunctor/Univariate/M.lean)：最薄的一层，几十行就能看完。
2. [PolyFun README](https://github.com/Verified-zkEVM/PolyFun) 的 “A program, a handler, and a proof”，以及 [`Requests.lean`](https://github.com/Verified-zkEVM/PolyFun/blob/main/Examples/Tutorials/Requests.lean)：对应本节的 FreeM/Handler 例子。
3. [PolyFun 计算模型指南](https://github.com/Verified-zkEVM/PolyFun/blob/main/docs/guides/computation-models.md)：看清楚 FreeM、Resumption、ITree、DynSystem 各自保留了什么信息。
4. [CSLib 模态逻辑](https://github.com/leanprover/cslib/tree/main/Cslib/Logics/Modal) 与 [*Library-Grade Modal Logic*](https://arxiv.org/abs/2610.04511)：看 `PFunctor` 作为算子签名的另一面。
5. [VCVio](https://github.com/Verified-zkEVM/VCVio)：看同一个 `FreeM`/Handler 如何落到真实的密码学库。
6. 如果还不满足，[Aberlé 2026](https://arxiv.org/abs/2604.01303) 给出下一层：依赖多项式作为前后条件规范，`FreeDep`/`DepMealy` 作为带证明的程序和交互系统。

最后回到前篇的那个问题：**形状是什么，端口在哪里？** 在 Lean 里，这个问题有了一个可检查的回答：

```text
PFunctor (A, B)
  └─ Obj X = Σ a, B a → X
       ├─ W / M：最小/最大不动点
       ├─ Lens：形状向前，端口向后
       └─ FreeM / Handler：请求树与解释器
            └─ ITree / TypeTree / OpenTheory：交互、协议、组合
                 └─ WP / Realizability / VCVio：验证与证明
```

它不是“所有东西都变成多项式”，而是：**一旦对象真由形状和端口构成，后面的程序、逻辑和证明就可以围绕同一套接口语法继续往上搭。** 这大概就是前篇说的“统一接口语言”在 Lean 里最具体的样子。
