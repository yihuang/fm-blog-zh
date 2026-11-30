# AGENTS.md

本仓库是 Jekyll 博客「形式化笔记」。给写文章、改站点的 agent 的简短约定。

## 定位

- 读者：有工程经验、想理解更高级概念的软件工程师；不是数学系学生。
- 主题落在形式化验证 / 编程语言 / 软件工程附近；拓扑、逻辑、可计算性是工具。
- 主系列「观察的逻辑」：开集 = 可确认性质 → 点 = 模型 → 连续 = 信息保持 → 可计算 = 有效连续。
- 绕数篇是支线，在 `_hidden/`：页面可访问，但不进任何列表。

## 写作

- 一篇一个话题；一节只引入一个新对象。
- 先写数学家的困惑，再写定义；读者要先分享这个困惑。
- 主题锚在 CS 词上（不变量、证书、抽象、可计算、表示），不要用“局部/整体”这类哲学词当标题。
- 证明要有一个画面；应用要有一个故事；边界要有一个反例。
- 不追求讲全：先砍应用、再砍证明、再砍例子；**覆盖焦虑是主要失败模式**。
- 口号与定理分开：标题可以口号，正文给精确版本、反例、边界。例：“连续=可计算”写成“可计算=连续+有效”，并说明连续函数不可数、可计算可数。
- 结尾只收一次；地图/计划/延伸阅读放附录。
- 少用“这不是 X，是 Y”“你会发现”“一句话”；术语第一次出现给一句人话。
- Lean/Python 是侧栏；图注加信息；格式照现有文章（front matter、`{: .post-figure}`、`relative_url`）。
- 参考：`_posts/2026-10-25-topology-for-computer-scientists.md`（密度上限）与 `_posts/2026-11-30-continuous-is-computable.md`（慢讲）。
- 图：`figures/<slug>.py` → `images/`，复用 `figures/topology.py`；README 登记命令。

## 构建

- Jekyll 3.10（GitHub Pages）；用仓库 bundle，不要用 Nix 自带 jekyll 4.x。
- `nix develop` 后 `bundle exec jekyll serve` → <http://127.0.0.1:4000/fm-blog-zh/>
- 构建后查：首页篇数、目标页、feed、sitemap、tags、`_site/images/`。
- Kramdown GFM：正文 `|` 会被当表格分隔符；代码块/表格外写成 `\|`；检查表数量与 IAL / `{%` 泄漏。

## 隐藏存稿

- `collections.hidden.output: true`；`_hidden/*.md` 不属于 `site.posts`，不进首页/标签/feed/sitemap/pager。
- 页面按 front matter `permalink` 构建；配 `sitemap: false`。
- 不在正文引用隐藏文章而不给链接。

## 当前

- 下一篇候选：Scott 域、formal topology / 构造性 locale、抽象解释的拓扑。
