---
name: threejs-breeze-trees
description: 使用 Three.js 官方 TreeGenerator 制作微缩风景中的垂柳、阔叶树和行道树。用于修复树冠像色块、枝条僵硬、树影脱节或远景看不出微风，并复用独立树模型和离线预览。
---

# 微风中的树

新改动按[分项核验](../threejs-living-book/references/component-review.md)执行官方原例实跑与立体验证。

交付时在对应 Skill 记录来源链接、版本、许可、改动和目标机位的验收方法。

## 已选方案

[官方 TreeGenerator](https://threejs.org/docs/pages/TreeGenerator.html) 生成渐细、弯曲、分叉的枝干。这里固定 [Three.js 源码版本](https://github.com/mrdoob/three.js/tree/0e5031993fafa522200cfee7dc6a177009c96198)，在 WebGL r182 传入标准材质，增加枝层标记和几何烘焙前的回调。附加代码沿真实枝条长出叶柄、折叶和垂梢，用统一时钟驱动枝叶、方向光阴影与倒影。复用时保留 assets/tree/LICENSE 和源码版权声明。

## 接入

1. 双击 assets/preview.html 离线看固定镜头。单击换树，空格暂停。预览无声。
2. 将 assets/tree 整个目录拷入项目，与项目共用 three@0.182.0。把 root 放在地表，立体书用所属岸坡的翻折节点作父级。
3. 用下面的代码建一次树。每帧先更新时间，再绘制倒影与主视图。

```js
import { createTree } from './tree/canopy.js';
const updateTree = createTree(root, {
  species: 'willow', height: 1.05, spread: .79, lean: .21,
  seed: 2903, detail: 'full'
});
updateTree(seconds, 1);
```

height 是名义树高，spread 是名义冠半径，lean 是沿局部 X 轴的偏移量。阔叶树用 broadleaf，远处的树群用 far，逐株更换 seed。树群可以传共享的 clock = {treeTime:{value:0}, treeWind:{value:1}}，每帧统一更新秒数和风力。单株风力从 0.6 到 1 试调。风动周期 16 秒，保持根部固定，以枝端延迟和叶尖微颤显出风向。

## 验收

固定交付机位，对比 1 秒和 4 秒。用 updateTree.probe(camera) 抽样检查根与梢的投影，注意这是计算位置，不能代替看片。用原速检查树冠疏密、叶缘闪烁、枝梢回落、倒影跟随和地标遮挡。先调轮廓与背景反差，再调风力。

阔叶主树可传 `mature: true`，用五级分枝和更细的折叶撑开宽冠。坡地同时传 `groundAt(dx,dz)`，参数是相对树根的水平偏移，返回该点相对树根的地面高差，三者使用同一场景单位。让板根顺坡伸展，再从屋檐高度检查主干、分叉和树冠的尺度。

WebGPU 接入已有阔叶树时，保留 `createTree` 生成的分枝、折叶和逐顶点 `flex`，将风位移接到 TSL 的 `positionNode`。阵风按树的世界坐标到达，固定相机时也要推进风的时钟并刷新阴影。云脊山城用同一机位的树冠、草地和静止房屋检查可见运动。
