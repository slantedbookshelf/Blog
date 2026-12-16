---
title: "GPT-6.3 Astra 实测｜用 9 张照片还原我家"
description: "从书桌旁的耳机到床边的背包，我用两版 Blender 模型做了一次对照。把相机挪到没拍过的位置，哪些细节还经得起看？"
pubDate: 2026-12-16
category: "人工智能"
categories: ["人工智能"]
tags: ["GPT-6.3 Astra", "三维重建", "Blender", "计算机视觉"]
---

GPT-6.3 Astra 给我家建模，第一版就帮我收拾了桌子。

看床边那张矮桌。上面有一深一浅两个背包，浅色那只的肩带朝外。第一版里，两个包都正面朝外，旁边的杂物还码得整整齐齐。下面是改过的第二版，终于乱得有点眼熟了。

![第二版主室渲染，右侧床边放着两只背包，中间是晾衣架和行李箱，左侧能看到厨房里的冰箱](./gpt-6-3-astra-home-modeling-pics/room.webp)

这次测评，我给了 Astra 9 张家里的照片，四横五竖，拍到了主室、厨房和卫生间。没有户型图，也没给它任何实测尺寸。我想看它能不能把这些照片里的东西放进**同一个可以编辑的三维场景**。这样我就能走到床边，凑近看看那两只包，哪怕我当时根本没拍那张特写。

原照片里有人物和私人信息，文中所有室内画面都来自模型渲染。后面会用原片的局部取色和轮廓数据，看看它离实拍还有多远。

## 一、耳机到底挂在哪面墙上？

9 张照片里，最容易让人高估的可能是卫生间那两张。两张图里能找到几百处对应关系，可从估算的机位看，拍摄位置几乎没动，主要变化是镜头往下压了压。画面重叠很多，能用来判断远近的视差却很小。

用 COLMAP 做自动重建时，9 张照片两两配对，一共试了 36 对。三轮尝试下来，**没有一组自动重建能接上第三张照片**。就算把卫生间单独拼出来，也不知道它该接在厨房的哪一边。

最后用上的是另一套办法。Astra 把门框转角、柜门接缝、墙砖交点在各张照片里的位置写进脚本，一共 157 条手工选取的像点记录。照片里没有可用的相机参数，脚本就利用相邻墙面垂直、三扇柜门近似等宽这些条件，一起估算焦距、拍摄位置和房间形状。

算完以后，怎么知道哪些地方猜错了？有个很小的东西正好可以拿来复查。书桌上方有一副白色耳机，正面看，挂钩像是钉在电脑背后的墙上。可它也有可能挂在右手边那块白色隔板上。

先在正面照里点出挂钩，假设它贴在背墙上，就能算出它在房间里的位置。再从拍侧面照的角度看，算出来的挂钩跟实拍差了约 **58 像素**。改成贴在隔板上，用同一对照片再算一次，偏差缩到了约 **19 像素**。最终模型就把耳机挂在了隔板上。

<div class="astra-pair">
<figure class="astra-mark" style="--box: 37% 19% 50% 71%">

![精修版书桌正面，白色耳机挂在右侧电脑的上方](./gpt-6-3-astra-home-modeling-pics/desk-front.webp)

<figcaption>正看书桌，挂钩和插座看起来像在同一面墙上。</figcaption>
</figure>
<figure class="astra-mark" style="--box: 35% 66% 52% 24%">

![精修版从侧面看书桌，白色隔板把书桌和灶台隔开，耳机挂在隔板上](./gpt-6-3-astra-home-modeling-pics/desk.webp)

<figcaption>转到床边，耳机背后那块隔板旁边就是灶台。</figcaption>
</figure>
</div>

## 二、把相机搬到天花板上方

下面这个角度，9 张照片里一张也没有。临时隐藏屋顶和部分墙体，从床这头往里看，左边是衣柜和书桌，沿桌边往前走到冰箱，右转进卫生间。刚才那块白色隔板，就夹在书桌和水槽之间。

<figure class="astra-compare" aria-label="全屋剖切" data-left="线框" data-right="渲染">

![全屋剖切线框，床铺和衣物的网格比地砖密集](./gpt-6-3-astra-home-modeling-pics/wireframe.webp)
![相同角度的彩色鸟瞰，能看到床、书桌、厨房和卫生间的位置关系](./gpt-6-3-astra-home-modeling-pics/aerial.webp)

<figcaption>同一台相机下的线框与渲染。留意床上的褶皱。</figcaption>
</figure>

线框里，地砖上稀稀落落就几条边，被子上却密得发黑。把被面上的颜色拿掉，斜着翻起来的那一层还在。换个角度看，它仍然会挡住底下的床单。

这一步靠的是 Astra 写的建模脚本。它按前面估出来的位置，在 Blender 里搭墙、拼柜子、用曲面做被子、沿曲线铺花洒软管。木纹、帘布等材质从照片局部取样，再校正透视、减弱原来的明暗。

最后的 `.blend` 工程有 **108 个物件组、2,392 个子件**。我比较在意这些分组能拿来做什么。比如第一版把两只包放在同一组，第二版把浅色那只单独拆了出来。我可以选中它，连同拉链和肩带一起转个身，旁边的深色包留在原地。

## 三、再走近一点，看两只背包

开头那张图里，两个包加在一起也只占画面一小块。现在把虚拟相机放到矮桌前，两版模型各拍一次。

<figure class="astra-compare" aria-label="床边的背包" data-left="初版" data-right="精修">

![初版两只背包形状相近，浅色包正面朝外，桌上物品码成几摞](./gpt-6-3-astra-home-modeling-pics/bags-v1.webp)
![精修版浅色背包露出肩带和带扣，桌面有散页、线缆和收纳包](./gpt-6-3-astra-home-modeling-pics/bags-v2.webp)

<figcaption>两版共用的特写机位。看右边那只包，尤其是两根肩带。</figcaption>
</figure>

浅色包转了个身，深色包的前袋也鼓了出来。最让我觉得像我家的，是右下角那个小收纳包。它压着几张纸，旁边还绕着线。第一版里，这一堆东西像几本摞好的书。

不过，把镜头凑近也会暴露问题。床上那道斜着翻过来的被边，第一版做成了两根并排的长卷。第二版用床头和床尾两个方向的照片定位折痕，改成一整片连续的翻折。第四轮试渲染又冒出了尖峰，到第五轮才把短褶压低。现在看，被子的起伏还是有点太规律。

<div class="astra-pair">
<figure class="astra-compare" aria-label="床头" data-left="初版" data-right="精修">

![初版床铺，被子上有两条并排的卷状隆起](./gpt-6-3-astra-home-modeling-pics/bed-v1.webp)
![精修版床铺，被缘斜翻到枕头附近，床尾露出格纹床单](./gpt-6-3-astra-home-modeling-pics/bed-v2.webp)

<figcaption>床头。沿着白枕下方的被边往床尾看。</figcaption>
</figure>
<figure class="astra-compare" aria-label="卫生间" data-left="初版" data-right="精修">

![初版卫生间，右侧玻璃门发白，花洒软管形状简单](./gpt-6-3-astra-home-modeling-pics/bath-v1.webp)
![精修版卫生间，后墙有面灯亮斑，右边玻璃门中出现马桶的倒影](./gpt-6-3-astra-home-modeling-pics/bath-v2.webp)

<figcaption>卫生间。看右侧玻璃里多出来的半个马桶。</figcaption>
</figure>
</div>

卫生间有个相反的难题。照片里看着像有两个马桶，模型里只该放一个。第二版调整了门玻璃的材质，右边的倒影就跟着出现了。再看墙上的那块白色亮斑，也能在头顶找到对应的面灯。

## 四、墙砖调准了，柜门却偏得更远

两版对比能看出东西变多了，可第二版到底有没有更像原照？我挑了厨房里变化方向相反的两处，把取到的颜色直接摆在一起。

<div class="astra-pair">
<figure class="astra-mark" style="--box: 37.63% 55.55% 56.45% 31.02%">

![正对灶台的第二版渲染，抽油烟机下方是灰色墙砖](./gpt-6-3-astra-home-modeling-pics/kitchen.webp)

<figcaption>正看灶台，取油烟机左下方的一小块墙砖。</figcaption>
</figure>
<figure class="astra-mark" style="--box: 18.87% 90.23% 71.57% 5.23%">

![斜看冰箱的第二版渲染，画面左上角露出木色柜门](./gpt-6-3-astra-home-modeling-pics/cabinets.webp)

<figcaption>转向冰箱，取画面左上角的木色柜门。</figcaption>
</figure>
</div>

<table class="astra-colors">
  <caption>同一区域的取色与色差 ΔE76，数值越小越接近实拍</caption>
  <thead><tr><th scope="col">取样处</th><th scope="col">实拍</th><th scope="col">初版</th><th scope="col">精修</th></tr></thead>
  <tbody>
    <tr><th scope="row">墙砖</th><td><i style="background:rgb(142 143 137)"></i>基准</td><td><i style="background:rgb(87 83 76)"></i>23.92</td><td><i style="background:rgb(146 145 143)"></i>2.60</td></tr>
    <tr><th scope="row">柜门</th><td><i style="background:rgb(75 54 34)"></i>基准</td><td><i style="background:rgb(141 102 49)"></i>29.21</td><td><i style="background:rgb(142 110 49)"></i>32.39</td></tr>
  </tbody>
</table>

第一版的墙砖像蒙了一层灰，第二版把亮度提了回来。柜门就麻烦了。斜着拍的时候，实物落在暗处，照片里是深棕色，两版渲染都偏亮，第二版还更黄了一点。

再看全部 9 个机位的两项对照结果。

- **颜色。** 在实拍和两版渲染的相同位置取 38 块样本，每块取红、绿、蓝三个通道各自的中位数，再算色差。32 处更接近原片，平均色差从 **9.91 降到 5.89**。
- **轮廓。** 大致遮去人物区域后，在照片和渲染图里分别找边缘。照片里的一条边，在渲染图的 6 像素范围内能找到对应吗？反过来也查一次，把两个方向的命中率合成 F1 分数。9 张图的平均分从 **0.4848 升到 0.5215**。床头那张进步最大，入口那张只提高了 0.001。

这里有个容易高估结果的地方。调材质、改灯光时已经看过这些照片，最后打分用的还是它们。分数能帮我找出哪块柜门值得再改，没法告诉我换一张新照片会有多像，更不能把 0.5215 读成「还原了 52.15% 的家」。

## 五、我会照着它买家具吗？

要是想看看把书桌挪到床边是什么感觉，我愿意先在这个模型里试。要是想知道新桌子能不能刚好塞进去，我还得去拿卷尺。

整个房间的比例，起点是一个猜测。厨房背墙的两列砖加起来算 **1.20 米**。假如实际只有 1.14 米，单是这个比例就差了 5%。一张在模型里长 2 米的桌子，按同样比例缩放就会短 10 厘米。照片里的边缘依然可以对得很齐。

这次 Astra 最打动我的地方，是自动拼接走不通之后，它还能利用照片之间的线索，写脚本搭出一套能修改、能换机位复查的模型。黑门外通向哪里，窗帘后面的窗开多大，现有照片回答不了，模型也就停在门和窗帘这里。

下次再测，我会多做两件事。量两段长度，给 Astra 一段用来定比例，另一段留着验收。再从矮桌前拍一张背包特写，先藏起来。等它把模型交出来，就把虚拟相机放到同一个地方。到那时，连那两根肩带的位置都能拿实拍核对了。

<style>
  .article:has(.astra-compare) .article-header h1 { max-width: none; text-wrap: balance; line-height: 1.18; }
  .astra-pair { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr)); gap: 1rem; }
  .astra-pair figure, .astra-pair p, .astra-compare p { margin: 0; }
  .astra-mark p { position: relative; }
  .astra-mark p::after { content: ""; position: absolute; inset: var(--box); border: 2px solid #fff; box-shadow: 0 0 0 1px #16261ebb; border-radius: 3px; }
  .astra-compare { display: grid; grid-template-columns: 1fr auto 1fr; max-width: 760px; margin-inline: auto; }
  .astra-compare[data-left="线框"] { max-width: 600px; }
  .astra-compare > p { grid-area: 1 / 1 / 2 / -1; position: relative; display: flex; border-radius: var(--radius); overflow: hidden; }
  .astra-compare img { width: 50%; height: auto; max-height: none; border: none; }
  .astra-compare .split img { width: 100%; }
  .astra-compare .split img:first-child { position: absolute; inset: 0; clip-path: inset(0 calc(100% - var(--cut)) 0 0); }
  .astra-compare input { position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: ew-resize; touch-action: pan-y; }
  .astra-compare .split:has(:focus-visible) { outline: 3px solid var(--accent); outline-offset: 3px; }
  .astra-compare .split::before, .astra-compare .split::after {
    position: absolute; left: var(--cut); z-index: 1; pointer-events: none;
    background: #fff; box-shadow: 0 1px 6px #0005; transform: translateX(-50%);
  }
  .astra-compare .split::before { content: ""; width: 2px; height: 100%; }
  .astra-compare .split::after {
    content: "↔"; top: calc(50% - 17px); left: clamp(17px, var(--cut), 100% - 17px);
    width: 34px; border-radius: 50%; text-align: center; color: #20251f; font: 22px/34px system-ui;
  }
  .astra-compare::before, .astra-compare::after, .astra-compare small {
    grid-row: 2; color: var(--muted); font-size: .8rem; line-height: 2.3;
  }
  .astra-compare::before { content: attr(data-left); grid-column: 1; }
  .astra-compare::after { content: attr(data-right); grid-column: 3; text-align: right; }
  .astra-compare small { grid-column: 2; color: var(--accent); }
  .astra-compare figcaption, .astra-pair figcaption, .astra-colors caption {
    grid-column: 1 / -1; color: var(--muted); text-align: center; font-size: .88rem; line-height: 1.6;
  }
  .astra-pair figure:not(.astra-compare) figcaption { margin-top: .5rem; }
  .prose .astra-colors { display: table; table-layout: fixed; font-variant-numeric: tabular-nums; }
  .astra-colors caption { padding-block: .5rem; }
  .prose .astra-colors :is(th,td) { min-width: 0; padding: .55em .3em; text-align: center; vertical-align: middle; }
  .astra-colors i { display: block; height: 2.2em; max-width: 9rem; margin: 0 auto .25em; border-radius: var(--radius); }
</style>

<script>
  for (const figure of document.querySelectorAll('.astra-compare')) {
    const frame = figure.querySelector('p');
    if (frame?.querySelectorAll('img').length !== 2) continue;
    const { left, right } = figure.dataset;
    const slider = document.createElement('input');
    slider.type = 'range';
    slider.value = '40';
    slider.setAttribute('aria-label', figure.getAttribute('aria-label') + '，调整左侧' + left + '的显示比例');
    function update() {
      frame.style.setProperty('--cut', slider.value + '%');
      slider.setAttribute('aria-valuetext', left + ' ' + slider.value + '%，' + right + ' ' + (100 - slider.valueAsNumber) + '%');
    }
    slider.addEventListener('input', update);
    frame.append(slider);
    update();
    frame.classList.add('split');
    const hint = document.createElement('small');
    hint.textContent = '左右拖动对比';
    frame.after(hint);
  }
</script>
