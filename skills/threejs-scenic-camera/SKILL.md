---
name: threejs-scenic-camera
description: 为 Three.js 风景安排定心短弧、左至右的定焦远景横移、360° 环绕影片、定心弧线 V 形推进、固定全景和转场，检查构图、视差、主体出入画与循环。其他机位轨道仅在明确要求时采用。
---

# 风景镜头

新改动按[分项核验](../threejs-living-book/references/component-review.md)执行官方原例实跑与立体验证。

交付时在对应 Skill 记录来源链接、版本、许可、改动和目标机位的验收方法。

## 场景应用

旅行相册统一沿用已确认的第一幅海岛页 V 字运镜。开书结束后，从左 17° 沿弧线向书心靠近一次，中段稳住距离，走向右 17° 时退回。每页只按自身时长映射进度。镜头参数取自同一条轨迹，不按地标另设推近或追踪。翻页时才返回下一页的左侧起点。 使用 threejs-living-book 的 assets/travel/src/album-camera.js，运行 node tools/verify-arc.mjs 和 node tools/verify-camera.cjs。

单页风景默认用远景从左到右看一遍，保留整幅景色和书角。相机不推近、不拉远、不追动物，不反向扫回。换题材先找左中右三个值得停看的地方。先改遮挡、景物比例和光色，再定轨道。不为看清一次动作破坏整段节奏。

## 单向横移

[slide.mjs](assets/slide.mjs) 的 sidePass 接收配置并返回相位采样函数。y 向上，正 z 朝观众，世界 x 增大对应画面向右。检查工程坐标方向。eye、look、focus 都相对同一滑轨中心，横移时三点加上相同的 x，景深与视角始终固定。from 小于 to。start、end 是归一化起止时刻，fade 是两端过渡时长。

```js
import {sidePass} from './slide.mjs';
const route=sidePass({
  from:-1.54,to:1.61,eye:[0,5.83,10.6],look:[0,.685,0],focus:[0,.73,.04],
  fov:31.15,blur:2.2,anchorDepth:13.78,start:.065,end:.80,holdUntil:.965,fade:.03375
});
const shot=route(q);
camera.position.fromArray(shot.eye);
camera.lookAt(...shot.look);
camera.fov=shot.fov;
camera.filmOffset=camera.getFilmWidth()*shot.shift;
camera.updateProjectionMatrix();
camera.updateMatrixWorld();
```

anchorDepth 是相机空间中横向投影保持不动的深度，省略时不补偿。样例把这一深度设在后山附近，利用水平移轴保留书角，前景仍有视差。更换画幅时先摆定全景，再检查左右端点。没有移轴时缩短行程或后移整条轨道。固定镜头须设置自己的 filmOffset，避免继承横移末帧。

weight 是运动画面的混合权重。固定全景可取 route(0) 的机位与 shift。纯横移导出 start 到 end。完整循环在到达后停至 holdUntil，再短叠化回左端。机位全程不反向。逐帧核验 x 单调、朝向及焦距恒定、书角与景物轮廓均留有边距。

## 单独出环绕影片

保留原远景工程和横移版。环绕版从正面固定机位出景，长齐后从正面向画面右侧缓缓起步，绕一周并停回完全相同的正面。主轨道与布局检查分开。避免把 O 键的匀速俯视轨道直接接在出景后造成跳镜。

[orbit.mjs](assets/orbit.mjs) 的 orbitFilm(q,options) 在速度缓入缓出之间保持匀速。出景期 q=0，之后 q 为成景后经过秒数除以本圈时长。range 是到 target 的固定半径。front 与 rear 为正面和背面的仰角弧度，后面有高山时可逐渐抬高。fov 固定，reframe 补偿画框下缘，避免书角被切。移植时清除旧机位的 filmOffset。每帧按以下顺序更新。

```js
import {orbitFilm,frameOrbit} from './orbit.mjs';
const k=orbitFilm(q);
camera.position.fromArray(k.eye);
camera.lookAt(...k.look);
camera.fov=k.fov;
camera.filmOffset=0;
camera.updateProjectionMatrix();
frameOrbit(camera,k);
camera.updateMatrixWorld();
```

[check-orbit.mjs](assets/check-orbit.mjs) 的 checkOrbit({points,aspect,frames,options}) 接收世界坐标数组和整圈帧数。margin 是检查点至最近边缘的最小画幅比例，负数表示出界。输入书角、书签和树冠边缘，至少留约 3% 余量。检查八个方位的实际画面，山背和树冠会挡住部分细节，明确指出。该函数只检查投影。

## 单次定心短弧

当要求从左往右看、中心不动时，调用 [arc.mjs](assets/arc.mjs) 的 `centerArc(seconds, options)`。target 同时是旋转中心、瞄点与焦点。以恒定 range、elevation、fov 从负 halfAngle 到正 halfAngle，角度单位为度，仰角为弧度。start、end 为绝对秒数。输入不取模，片尾停在右端。清除移轴和转场，保持物体布局不变。书封竖起时另查上方余量，避免为平放状态定框后裁掉封面。

### 私人肖像与远岸地标

风格化人物与萌宠朝向圆弧中点，整段保持正面露脸。实测人物到同层门洞的世界高度比和投影高度比，不能为了显示五官让人比身旁的门还高。真实比例的定制书在一个世界和一台透视相机里构图。门和人另用正交图量尺寸。对照图可另放模型的静态细节，书页镜头维持原轨道。

### 放大书页占比

轨道与布局已定时，给整段设置一个固定的 camera.zoom，然后更新投影矩阵。使用 [book-bounds.mjs](assets/book-bounds.mjs) 的 bookBounds(bindingGroup, camera)，逐帧在开合与运镜更新后采样。width 为整本书的横向画幅占比，margin 为最近边缘的留白比例。首次以倍率 1 采样。居中透视下，最大安全倍率为 (1 − 2 × 预留比例) / (1 − 2 × 全段最小 margin)。应用后重新测量。该函数只测普通网格的 CPU 顶点，树梢、飞鸟和着色器形变须另看成片。避免逐帧调整倍率。

### 相册某一页需要推进

用户要求看清某页地标时，用 [page-push.mjs](assets/page-push.mjs) 的 `pagePush(shot, config, localSeconds, duration)`。shot 是该页的全景机位，config 的 from、to、hold、back 是推进起点、近景到达、近景停留终点与回到全景的秒数。scale 控制距离，look 指向实际地标组。按页时长压缩运镜，保持两次翻页之间一次推进、一次回程。复查全景与近景里主物大小、背景余量和铺地留白，近景要能读出构图关系。

## 锁定镜头后的遮挡检查

保持轨道、俯角、焦距和时间曲线不变。调用 [occlusion.mjs](assets/occlusion.mjs) 的 `maskAudit(THREE, subject, blockers, roofY, aspect)`。传入已成景的主体组、遮挡组数组及屋檐下缘世界高度。每转 1° 更新相机矩阵，用 `audit.view(camera)` 记录 total 和 roof，即相对于主体单独投影时整体与屋顶的可见比例。结束调用 `audit.dispose()`。

测量时透明面按实体计，只统计指定遮挡组。改物体变换后重新建 audit。回看最低比例附近的实际画面，包括最强风时。优先错开树和亭的平面位置、收窄冠深、降低近侧支脉。保留合理的底座遮挡和背面的前后景。

## 独立查看布局

需要检查四面时才开启 [orbit.mjs](assets/orbit.mjs) 的 orbitLayout(q)。q 从 0 到 1 绕一周，返回恒距、恒仰角、无移轴的机位。range、elevation（弧度）、target、fov 可调。检查书角、树梢和书签在一圈内都留白。远景影片保持自己的轨道。花溪进入 `?fixed` 模式后，O 键仅切换布局预览，回到影片时恢复原相位。

## 明确要求其他运镜时

[track.mjs](assets/track.mjs) 是独立插值器。每行依次为时间、相机位置、瞄点、焦点、垂直视角（度）、景深强度。三个坐标均为世界坐标数组。时间严格递增，秒或归一化相位任选。相邻同值可停留，端点自动缓入缓出。剪切使用两条独立轨道。

```js
import {cameraTrack} from './track.mjs';
const wide=[[1,3,8],[0,.65,0],[0,.65,.3],29,3];
const detail=[[0,1,4],[0,.65,.8],[0,.65,.8],15,8];
const track=cameraTrack([[0,...wide],[.4,...detail],[.65,...detail],[1,...wide]]);
const s=track(q);
camera.position.fromArray(s.eye);
camera.lookAt(...s.look);
camera.fov=s.fov;
camera.updateProjectionMatrix();
camera.updateMatrixWorld();
```

接入景深时使用相机空间的轴向焦距，即 -camera.worldToLocal(focusVector).z。blur 需按项目后期效果换算。书页工程移除 slide 后配置 shots，两端由播放器补齐。其他场景另定时点，勿沿用柳岸坐标。

更新姿态与投影矩阵后，用 [framing.mjs](assets/framing.mjs) 的 `framing(subject,camera)` 逐帧检查普通 Three.js 网格。inside 表示完全入画，outside 表示完全位于同一裁切面之外。输出状态变化时刻，与计划的出入画时刻对照。margin 是横纵方向距画框最近的归一化距离。主体应在相机前方，勿将幕布、支点或实例网格一起传入。着色器变形、遮挡与倒影需在实际画面上检查。

先读 photo-to-scene-brief。区分人物肩后的建筑与画面最右的海域。按主图记录各组的屏幕顺序，锁定书心、半径、焦距及高度。检查三处机位，再沿短弧连续采样。地标被遮挡，调整空间和视差，不删除建筑群。镜头前后都应能读出门、人、宠物、楼群、风车、穹顶和船。

发丝检查片段可以独立锁定半身机位，复用主片时钟，不把近镜插回主片。远景细节不足，先提高输出分辨率与抗锯齿质量，保持头身比例。

多角度核对在主镜头外做。用同一时刻的南、东、北、西四向和斜后方、俯视检查门后的主体结构。分别拍全场和暂时隐藏中远景的房体，避免把隐藏效果当实际可见度。对大房屋逐帧投影屋顶和烟囱包围盒，裁顶先调立起速度。维持既定主镜头与主体朝向。

## 近处建筑与崖岸楼群

参考照片里能读出完整楼群时，给楼群留一层可辨的中景。按原图先查屋顶高度、阶梯连通和岸线所在位置。在当前机位对比近屋门洞、可见白楼面积和船、海留白。先改楼群共同的呈现距离，再用错落的街道、岩岸与灌木衔接。远岛和白帆保留更淡的色调与更远的距离。在左、中、右各取新旧版对应的同一帧对比。海湾样例在工作区可运行 scenic-film-review 的 check-depth.cjs，从两份预览读取可见面积、海面方位和前景通透度。

## 核对书体与页内景物的朝向

把用户所说的角度落实到具体物体。正对立体书仍要看到照片里的斜侧面时，让主机位对准书脊，在书页坐标里旋转小屋、人物、露台和岸线。先确定正对书体的画面，根据照片里能看到的门和侧窗核对旋转方向。centerArc 的 centerAngle 仅控制相机相对书脊的方位，场景朝向在场景平面配置中定义。海港例的相机以 0° 为中心做 ±4° 短弧，摊平后页内蓝门轴线为 45°。如需整书全景，先锁合书、半开、摊平的取景边界，再用景物在页内的相对大小控制近中远。参考 Paper Vinyl 的完整底座取景，控制屋体和人物的屏幕占比，留出书脊、纸边和水面的连续轮廓。

## 定心半圆 V 形推进

明确要求边绕边看近处时，调用 [arc.mjs](assets/arc.mjs) 的 `centerDollyArc(seconds, options)`。从左前方到右前方走一段弧，方位角单调。用户提供取景截图时，用书边的斜率和可见的建筑立面辨认起点、最近帧和终点的方向。侧面机位只在参考取景里需要它时加入。V 形指距离随时间只缩短一次，再增大一次。可在最短距离短暂停留，角度继续前进。旋转中心、瞄点与景深焦点使用同一固定坐标。焦距固定，以相机位置产生放大和视差。

`centerAngle ± halfAngle` 是相对书体正面的起止角。仅在取景确实需要两侧正侧面时使用 `halfAngle: 90`。用 `wide` 和 `near` 调整远近，`start` 与 `end` 为绝对秒数。可用 `panEnd` 先完成方位变化，让最后一段缓慢退远；省略时与 `end` 一同结束。`approach`、`close`、`leave` 和 `retreat` 是这段运镜内归一化的进退时点。立体书工程在场景配置中添加 `dollyArc` 选用，其他配置默认仍走原有镜头。

先确认全景开书和末帧都收全书。用户要略微靠近时，用同框的全身人物、门口花枝、后坡及水域确定最近范围。最近两侧各取样核对这几个空间锚点。允许书角离开近景时，检查出入画是否自然。若要照顾画面边缘的植被，用最近距和到达的方位来控制取景。
