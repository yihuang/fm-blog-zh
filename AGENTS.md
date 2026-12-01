# AGENTS.md

本仓库是 Jekyll 博客「形式化笔记」。

## 定位

- 读者：有工程经验、想理解更高级概念的软件工程师；不是数学系学生。
- 主题落在形式化验证 / 编程语言 / 软件工程附近；拓扑、逻辑、可计算性是工具。

## 写作

- 一篇一个核心话题；一节只引入一个新对象。
- 技术科普写作风格，先给读者一个困惑，再给定义/定理/例子；先给读者一个故事，再给应用/证明/边界。
- 新概念使用前一定要先介绍，否则就想办法用更简单的概念进行替代。
- 可以使用Lean/Python/伪代码辅助。
- 可视化很重要，一图胜千言。可以使用预制位图或者svg。动画更佳。

## 自检

总结经验教训，让写作少返工。写作前、修改后、提交前逐条过。

### 写之前

- 先规划内容，从听众角度思考哪些是核心的有趣的点。
- 再思考讲解的步骤，引子要抓到用户的痛点或者最吸引人的核心点，举例要恰到好处，规划哪些关键点需要可视化。

### 写之后

- 避免自身盲点，应使用subagent做独立review，从读者的角度出发，检查写作质量，以及逻辑跳步和未解释的概念。
- reviewer应该分段阅读，逐段提出问题和建议，避免一次性给出大量修改意见。
- reviewer应记录自己上次review的位置，从前往后逐步推进。
- review应交互式地进行多轮：
  - reviewer提出建议。
  - 作者修改后反馈reviewer。
  - reviewer再进行下一轮review。

## 构建

- Jekyll 3.10（GitHub Pages）；用仓库 bundle，不要用 Nix 自带 jekyll 4.x。
- `nix develop` 后 `bundle exec jekyll serve` → <http://127.0.0.1:4000/fm-blog-zh/>
- 构建后查：首页篇数、目标页、feed、sitemap、tags、`_site/images/`。

## 隐藏存稿

- `collections.hidden.output: true`；`_hidden/*.md` 不属于 `site.posts`，不进首页/标签/feed/sitemap/pager。
- 页面按 front matter `permalink` 构建；配 `sitemap: false`。
- 不在正文引用隐藏文章而不给链接。

## 当前

- 下一篇候选：Scott 域、formal topology / 构造性 locale、抽象解释的拓扑。
