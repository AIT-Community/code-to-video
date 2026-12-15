# Paper Vinyl 的风景处理

## 4.2.0 的 Three.js 原例

[4.2.0 更新](https://github.com/Rain-dust/paper-vinyl/commit/dde15fae2e0020906c1ea0ae70e1de31609d87df) 提供 Three.js r160 的六秒铜钟练习和独立的水面、火光模块。实跑铜钟练习，看到基座、立柱和钟架按支撑关系显景，槌头摆过后钟身继续轻晃，再逐渐回稳。新版水景做法依据[水景指南](https://github.com/Rain-dust/paper-vinyl/blob/dde15fae2e0020906c1ea0ae70e1de31609d87df/skills/paper-vinyl/references/water-and-shore.md)和[镜像水面源码](https://github.com/Rain-dust/paper-vinyl/blob/dde15fae2e0020906c1ea0ae70e1de31609d87df/skills/paper-vinyl/assets/effects/river.js)。社区参考用于构图、动作和验收，工程接入沿用 Three.js 官方原例分项核验。

- **先在全景里排景深。** 作者的[雪景样帧](https://github.com/Rain-dust/paper-vinyl/blob/dde15fae2e0020906c1ea0ae70e1de31609d87df/skills/paper-vinyl/references/silk-snow-wide.webp)用近处枝影、盘中亮雪与远处淡山分层。大雪手卷的暖窗和腊味集中在同一平面。设计下一版时，先排一处低矮前景、一段辨识度高的檐廊和错位退后的邻屋，再用受光集中视线。让装裱的颜色和受光服务于庭院所处的环境。
- **先定支点和可见的动作。** 同一地点先由纸面晕墨、地基就位，再显出柱、檐和挂件。建筑用刚体抬升保留比例。用一次掠过檐口的风驱动雪粉离檐、近处挂绳偏摆、远处挂绳滞后与各自回稳。把接触前、接触时和余动排在一条能跟踪的路径上。临水场景从真实触水点向外传播余波。 [原例动作代码](https://github.com/Rain-dust/paper-vinyl/blob/dde15fae2e0020906c1ea0ae70e1de31609d87df/skills/paper-vinyl/assets/three-runtime/world.js)
- **让验收区分相机与动作。** 先在目标全景看全段，再锁定时间和机位，仅停掉主体动作，比较约 390 像素宽的接触前、接触和余动帧。有水时分别开关镜像、直接高光与对应的波面扰动，沿同一件物体的倒影检查位移和遮挡。 [原例抽帧工具](https://github.com/Rain-dust/paper-vinyl/blob/dde15fae2e0020906c1ea0ae70e1de31609d87df/skills/paper-vinyl/assets/three-runtime/sample_frames.py)

复跑用 `new_project.py --demo` 生成工程，`sample_frames.py --at 3.40 3.60 3.70 4.02 --out strike`，再加 `--rest` 输出同帧对照。实测 390 像素宽下，RGB 任一通道相差超过 8 的像素依次为 0、137、264、11，变化集中在钟、槌和局部阴影附近。数值用于定位效果，不作为不同场景的幅度阈值。六秒带声导出有 180 帧，原速播放无掉帧，解码音轨与工程音频哈希一致。

## 早期 Blender 版的布景经验

| 原作 | 学到的做法 | 海港版的落点 |
| --- | --- | --- |
| [雪岸](https://github.com/Rain-dust/paper-vinyl/blob/a38330a662d8448e935efc8f61f64bd7e27fec90/skills/paper-vinyl/references/lakeshore.md) 和 [松枝代码](https://github.com/Rain-dust/paper-vinyl/blob/a38330a662d8448e935efc8f61f64bd7e27fec90/skills/paper-vinyl/assets/snow_boughs.py) | 近枝有重量，枝间留孔，观众可从空隙中看到后面的地标 | 三角梅主藤带下垂侧枝，折叠苞片随枝动，从空隙看到白墙蓝门 |
| [写实微缩设计](https://github.com/Rain-dust/paper-vinyl/blob/a38330a662d8448e935efc8f61f64bd7e27fec90/skills/paper-vinyl/references/real-miniatures.md) | 真实承托、接触面和水面倒影比散点装饰重要 | 白楼的地基、石崖与水线，几何镜像和波纹扰动 |
| [材质节点](https://github.com/Rain-dust/paper-vinyl/blob/a38330a662d8448e935efc8f61f64bd7e27fec90/skills/paper-vinyl/assets/miniature_surfaces.py) | 按材质区别粗糙度、局部纹理尺度和方向 | 岩壁与露台分别定纹理频率，保留低饱和色差，水面碎光有方向 |
| [夜樱双鹤](https://github.com/Rain-dust/paper-vinyl/blob/a38330a662d8448e935efc8f61f64bd7e27fec90/skills/paper-vinyl/references/yozakura.md) | 用稳定的边界和明暗层次，让小动作在全景里仍可见 | 桌面有接触影，远天少细节，书页上的风车、花枝和小船可辨 |

## 把平面地景重排成微缩景观

1. 在最终画幅做一张构图小样。先确定最先读到的体块、两个独立的远近参照和可穿透的轮廓空隙。放大需要辨认的主体，可用整体等比、镜头距离或灯光分离。压低路面标线、等距树列和重复铺装的对比。原图提供辨识点，铺装或树林在照片中的占比可改编。
2. 近处用带根的枝叶、岸石或低花床切入视线。中景主轮廓落在近枝空隙。远层从实体岸坡和高低错开的树林继续过渡到低反差的远山。连续的水域要有深浅和镜面关系，保留一条视觉通道。色点和运动聚在少数区域。
3. 纸边、地面和书外环境各有承重线。水平道路和湖面共用接触标高，以不同的岸线、浅色地面和边缘纤维收住四周。桌面纹理沿透视缩小，接触影从书脚往外衰减，远景明暗低于主角。敞开场地的留白可以交代距离。
4. 用缩到 400 像素宽的同尺寸对比图核对观看顺序，再回原画幅查瓦檐、布边、枝尖和折页。若树冠、屋顶、桥孔和倒影只能在局部放大后读出，回到构图小样调整。
