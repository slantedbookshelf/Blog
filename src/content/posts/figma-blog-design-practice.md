---
title: "Figma 实战入门｜做一个能点开文章的个人博客"
description: "用个人博客练习 Figma 的 Frame、Auto layout、组件与原型，完成文章列表、详情页和返回交互，再用长标题与窄屏检验布局。"
pubDate: 2026-12-09
category: "开发工具"
categories: ["开发工具"]
tags: ["Figma", "UI 设计", "原型设计", "实战"]
---

给博客加一篇文章时，标题可能从八个字变成两行，摘要也可能多出一段。要是每次都得手动把日期和下一张卡片往下挪，改一条文案就会牵动整页。这个练习从这件小事出发，用 Figma 做一个适合手机阅读的技术博客。读者可以在首页浏览两篇文章，点进任意一篇，滚动阅读，再返回列表。

## 一、先准备页面和内容

新建一个 Figma Design 文件，在同一个 Figma Page 里用 `F` 创建两个顶层 Frame，分别命名为 `Home / Mobile` 和 `Post / CSS`。宽度设为 `390`，高度设为 `844`。详情样式调好后，再复制出第二篇文章 `Post / 部署`。最后三个 Frame 都应在左侧图层面板的同一级。 [Figma 官方文档 · Frames in Figma Design](https://help.figma.com/hc/en-us/articles/360041539473-Frames-in-Figma-Design)

首页顶部写「倾斜书架」，列表标题写「最近文章」。下面两条文案可以直接用来练习。第一篇用长标题，方便观察卡片怎样换行。

| 标题 | 摘要 |
| --- | --- |
| 为什么 CSS Flex 布局会溢出？从一个长标题说起 | 复现一张窄屏文章卡片的溢出问题，看看标题区域是怎么把日期挤出边界的。 |
| 我的博客部署笔记 | 记录从本地构建到发布的步骤，以及怎样检查上线后的文章链接。 |

## 二、用 Auto layout 做一张能撑开的文章卡片

1. 用 `T` 建三个文本图层，依次写分类与阅读时间「前端开发 · 6 分钟」、标题和摘要。从上到下排好，选中它们，按 `Shift + A`，在右侧确认布局方向为 **Vertical**。
2. 把新 Frame 命名为 `ArticleCard`。设宽度为 `350`、高度为 **Hug contents**、内边距为 `16`、子项间距为 `8`，内容靠左对齐。给卡片加白色填充和 `12` 圆角，首页背景用 `#F6F7FA`。
3. 把三个文本图层的宽度设为 **Fill container**，在布局设置中把高度设为 **Hug contents**，让文字换行后自动增高。标题用 `20 / 28`（字号 / 行高），摘要用 `14 / 22`，分类和阅读时间用 `12 / 18`。点选标题，追加几个字让它换行，观察摘要是否随之下移。

卡片内部可用宽度是 `350 − 16 × 2 = 318`。文字超出这个宽度就换行，文本层增高，卡片再根据子层高度、内边距和间距一起增高。宽度和高度可以分别设置，卡片的**宽度**有边界，**高度**跟着内容走。 [Figma 官方文档 · Guide to auto layout](https://help.figma.com/hc/en-us/articles/360040451373-Guide-to-auto-layout-in-Figma) · [Figma 官方文档 · Text properties](https://help.figma.com/hc/en-us/articles/360039956634-Explore-text-properties)

## 三、把卡片变成组件，排出首页

选中 `ArticleCard`，执行 **Create component**。把主组件留在页面 Frame 外，通过左侧 **Assets** 把组件拖进首页两次。第一张沿用组件里的文案，第二张在实例内编辑标题、摘要和元信息，换成部署笔记的内容。现在试着把主组件的圆角从 `12` 改成 `16`，两张卡片应该一起更新圆角，同时各自保留原有文案。 [Figma 官方文档 · Create and insert component instances](https://help.figma.com/hc/en-us/articles/360039150173-Create-and-insert-component-instances) · [Figma 官方文档 · Apply changes to instances](https://help.figma.com/hc/en-us/articles/360039150733-Apply-changes-to-instances)

用纵向 Auto layout 把两张卡片包成 `ArticleList`，列表间距设为 `12`。选中 `Home / Mobile`，给它加纵向 Auto layout，把站名、「最近文章」和 `ArticleList` 放进去。按下表从外到内设置尺寸，设置完可以在图层面板里检查两张卡片是否真的在列表下面。

| 图层 | 宽度 | 高度 | 间距 |
| --- | --- | --- | --- |
| `Home / Mobile` | Fixed `390` | Fixed `844` | 左右内边距 `20`、上下 `24`，子项间距 `16` |
| `ArticleList` | Fill container | Hug contents | 两张卡片间隔 `12` |
| 两张 `ArticleCard` 实例 | Fill container | Hug contents | 由主组件定义 |

把首页宽度临时从 `390` 改为 `320`。此时列表和卡片应随之缩到 `280`，卡片的正文区域应缩到 `248`。长标题可以多占一行，第二张卡片应跟着往下走。若整个列表还维持原宽度，从 `ArticleList` 到卡片逐层检查 **Fill container**。若只有文字冲出卡片，检查文字层的宽度和高度设置。检查后把首页改回 `390`。 [Figma 官方文档 · Guide to auto layout](https://help.figma.com/hc/en-us/articles/360040451373-Guide-to-auto-layout-in-Figma)

## 四、做能滚动的文章详情页

给 `Post / CSS` 加纵向 Auto layout，固定宽高为 `390 × 844`，左右内边距 `20`、上下 `24`。把 Frame 的填充设为白色，在里面放一个纵向的 `ArticleContent`。把 `ArticleContent` 设置为宽度 **Fill container**、高度 **Hug contents**、间距 `16`，从上到下放「← 返回文章列表」、文章标题、元信息和正文。标题用 `28 / 36`，正文用 `16 / 26`，两者都设为宽度 **Fill container**、高度 **Hug contents**。

第一篇正文可以分成「复现问题」「定位原因」「验证修改」三节。比如先写「把首页缩窄到 320px，换上一个很长的标题，观察摘要和第二张卡片的位置」，接着记录实测宽度、换行位置和调整办法。为了测试滚动，可以临时多复制几段正文，直到 `ArticleContent` 的底部超过外层 Frame 的下边缘。

选中外层 `Post / CSS`，在 **Design** 面板勾选 **Clip content**。切到 **Prototype**，在 **Scroll behavior** 下把 **Overflow** 设为 **Vertical**。这样，外层承担视口的角色，内部正文可以继续增长。复制详情 Frame 为 `Post / 部署`，换上第二篇的标题与正文。 [Figma 官方文档 · Prototype scroll and overflow behavior](https://help.figma.com/hc/en-us/articles/360039818734-Prototype-scroll-and-overflow-behavior)

## 五、把卡片和详情页连起来

1. 在首页选中第一张**卡片实例**，切到 **Prototype**，把卡片边缘的蓝色连接点拖到 `Post / CSS`。把触发方式设为 **On click**，动作为 **Navigate to**，动画选 **Instant**。第二张实例用同样的方法连到 `Post / 部署`。
2. 分别选中两个详情里的「← 返回文章列表」，在 **Interactions** 里点 `+`，设为 **On click → Back**。这个动作使用原型的访问历史，因此要从首页点进详情再测试返回。
3. 选中 `Home / Mobile`，确认它带有 **Flow starting point**。第一次连线一般会自动创建起点，也可以在 Prototype 面板中手动添加。点工具栏里的 **Present**，从这个起点开始测试。

把跳转放在首页的实例上，两个外观相同的卡片就能各自打开对应的文章。点到卡片空白处也应能跳转。如果只有标题能点，回到编辑器检查交互是否加在整个实例上。 [Figma 官方文档 · Connect your prototype](https://help.figma.com/hc/en-us/articles/360040315773-Connect-your-prototype) · [Figma 官方文档 · Prototype actions](https://help.figma.com/hc/en-us/articles/360040035874-Prototype-actions) · [Figma 官方文档 · Create and manage prototype flows](https://help.figma.com/hc/en-us/articles/360039823894-Create-and-manage-prototype-flows) · [Figma 官方文档 · Play your prototypes](https://help.figma.com/hc/en-us/articles/360040318013-Play-your-prototypes)

## 六、交给前端前跑一遍

- **内容变化。** 把第一篇标题加长到三行。摘要仍完整，卡片变高，列表间距保持 `12`。
- **窄屏。** 在 `320` 宽的首页里检查两张卡片的右边缘和最后一行文字，确认它们都留在各自的容器里。
- **组件同步。** 在主组件调整统一外观，再看两张实例是否同步。分别编辑实例标题，确认每张卡片保留自己的内容。
- **阅读路径。** 依次点击两张卡片，核对详情标题。滚到第一篇正文末尾，然后回到顶部点返回，确认回到了首页。

开发交接时，可以把首页的左右留白 `20`、卡片内边距 `16`、列表间距 `12`，以及「标题自动换行、卡片高度随内容增长」写在标注里。实现文章列表时，`390` 和 `844` 用来复现设计稿的测试视口，列表宽度由页面容器决定，详情正文由页面承载滚动。交接文档同时给出 `320` 和 `390` 两个检查宽度，开发者就有了可复现的验收条件。
