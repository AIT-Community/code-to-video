---
name: threejs-living-book
description: 《潮起云航》用到的三维实体检查、案例分项核验与场景几何工具。用于检查风景模型的体积、用材和工程依赖。
---

# 三维场景核验

本目录是原技能的风景制作子集。书页模板、旅行相册、客户照片和配乐素材不在本包内。请单独使用本目录，保留本地已有的完整版。

先选一个主景，再定近景引导、中景动作、远层轮廓。冻结镜头做小样，分别看几组对象的尺度、明暗和细节密度。主景轮廓需要高出或错开邻近物体。

1. 按[分项核验](references/component-review.md)分别记录案例来源、版本、许可、实跑结果和使用位置。运行 `node scripts/test-features.cjs` 可检查匹配器。该测试使用合成数据，实际工程需另传自己的来源记录和构建清单。
2. 需要复用几何时，依次查看 [model.js](assets/travel/src/model.js)、[craft.js](assets/travel/src/craft.js)、[plants.js](assets/travel/src/plants.js)。它们使用 Three.js 的 ES 模块及 addons，原作使用 r187。树冠另见 [threejs-breeze-trees](../threejs-breeze-trees/SKILL.md)。
3. 将 [requireSolid](scripts/solid-check.mjs) 用于可检查的网格组，记录网格数、三角形数和包围盒。该脚本会拒绝着色器材质、节点材质和贴图。使用自定义材质时，另行审读其依赖与采样来源，分别验证几何和实渲结果。
4. 在主体左右两侧各拍一帧，再核对最终机位。观察舷窗、拱廊、树冠和水线的视差。查看连接处与背面，排除穿透、悬空和单面代理。
