# 官方原例与立体核验

优先在[正式发布](https://github.com/mrdoob/three.js/releases/latest)、[官网示例](https://threejs.org/examples/)与[示例模型](https://github.com/mrdoob/three.js/tree/dev/examples/models)找候选。用对象、动作及材质同义词找代码和依赖。合适时直接使用或改造；构建与导出时核对依赖和实渲效果。素材的商用、署名和改造权限逐项核实。

1. 开工前列出本轮改动。每项标明画面目标、官方原例、新增依据、源码位置、实渲帧和适配模块。已确认且不动的组件单独列为沿用。用户特许要写清对象和次数。
2. 拆到可以判断效果的程度。云雾分体积和流动，山体分山脊轮廓、岩面受光和雪线，水面分波动和倒影。地形数据用于还原地点，不能证明山体渲染来自官方。无需为了拆分把一份好原例重复跑多次。
3. 单项与组合均联网核对最新正式版和本版新增记录。组合案例只登记源码实际实现且实跑可见的部分。组合覆盖多项时可以共享一次试跑，各项分别给源码依据。欠缺的部分另找，找不到就告知用户并暂停该项。禁止以背景里出现某对象、通用调色或相邻元素的记录替代。
4. 原例、实渲帧和实现核对后，给 scripts/check-features.cjs 的 scope 登记经审核的版本、案例名、原文摘要、分项和关键实现片段。只登记已核对的功能，不得为了通过检查改名或扩大覆盖。采用前以 - 代替构建清单核对来源，采用后传真实 esbuild 清单检查接入。以工程目录为当前路径，丽江示例如下。

```powershell
$check = "$HOME/.codex/skills/threejs-living-book/scripts/check-features.cjs"
node lijiang/tools/official-run.cjs
node $check lijiang . - cloud.volume
node $check lijiang . lijiang/ink/inputs.json cloud.volume
```

在最后一个命令追加 terrain.ridge 预期失败。正式核验必须填写本轮全部待采用项。该脚本补充现有官方校验，不生成试跑凭证，不自动推断遗漏的元素。新增复用项或重构实现时需重新审阅源码与画面，文本标记和构建引用不能证明视觉质量。

5. 组合时统一世界坐标、尺度、光向与时间。锁定机位，分别开关云、山体效果和水面反射，最后一起播放。检查云移开、山脊显露、暖光落在雪峰和水中倒影的先后关系。保留局部与整页对照。

## 未获明确授权禁止贴图

景物贴图、平面代理或自建例外须逐项经用户许可。页角原照、封面、卷杆装裱和实时倒影沿用原用途。

查列车时包括 train、tram、carriage、axle、rails 和 station。核实新增 PR，运行完整原例直到对象或动作可见。缺项时说明查证结果和拟用替代。

装配结束、添加纸面遮挡前逐对象调用 [requireSolid](../scripts/solid-check.mjs)。导出前检查记录齐全，再看两侧视角，并核对着色器和依赖中的几何代理。

r187 实跑 webgpu_lights_clustered_city，PR #34978。代码覆盖 tram.body、tram.motion、tram.rails、station.platform、street.lamp。仅在当版适用且本次重新实跑有效。路灯不能代表架空电缆。西湖布篷摇橹船单项获准参考社区，自建几何和动作，不开放贴图，不纳入官方登记。
