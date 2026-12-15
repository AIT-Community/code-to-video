# 运动中的船和水线

[6.3 成片](../../../works/sky-voyage/astra-6.3/prompt.md)沿用 F 版的船和水线。F 版使用 Three.js r187（[MIT](https://github.com/mrdoob/three.js/blob/r187/LICENSE)）。[材质原例](https://github.com/mrdoob/three.js/blob/r187/examples/webgpu_meshlets_materials.html)提供分层受光和扰动法线，[街区照明](https://github.com/mrdoob/three.js/blob/r187/examples/webgpu_lights_clustered_city.html)提供窗外偏移点光源，[调色原例](https://github.com/mrdoob/three.js/blob/r187/examples/webgpu_color_grading.html)只用于显示色彩。复用 [Boat · Poly by Google](https://poly.pizza/m/d2QPCNGeGp3)（[CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)），此前已改造舱窗，本次改造材质和灯光。导出保留署名和改动说明。

1. 在船体局部空间从索引顶点量取各段水线半宽、船头收窄位置与亮窗边界。用船体世界矩阵的逆矩阵还原浪面接触点。新船重新量取，直接套椭圆容易形成脱离船头的白圈。
2. 光源跟随窗框。将窗到相机的水平向量作为水上光带长轴，以真实波面高光、距离、风浪扰动切断光带。船身漆层和木纹跟随船体，远海雾色和天空用同一视线算。
3. 以下为 F 版的时间点。G 版在第 1 秒开始离船，按镜头事件重新取帧。F 版对照 1.25 秒闪电、5.35 秒船舷、7.25 秒背光、12.8 至 13.25 秒海天交界。3.6 秒左右偏航各 0.23 弧度查反射与白沫。
