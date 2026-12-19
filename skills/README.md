# 代码视频共用 Skills

同一项技能只保留一份。作品页说明本片如何使用，技能目录提供脚本和参考资料。

| 作品 | 创作中用到的技能 |
| --- | --- |
| [影子知道的二十四节气](../works/solar-terms/README.md) | [Blender 逐帧绘本](blender-picturebook/SKILL.md) · [配乐与卡点](video-music-direction/SKILL.md) |
| [雪落长春](../works/changchun-winter/prompt.md) | [写实文旅](photoreal-tourism/SKILL.md) · [运镜](threejs-scenic-camera/SKILL.md) · [连续配乐](video-music-direction/SKILL.md) · [音画复核](scenic-film-review/SKILL.md) · [封面设计](wechat-article-cover/SKILL.md) · [多比例重排](wechat-cover-reframe/SKILL.md) |
| [BOP! 汽水广告](../works/bop-soda/prompt.md) | [配乐与动作对拍](video-music-direction/SKILL.md) · [教学封面](wechat-article-cover/SKILL.md) · [多比例重排](wechat-cover-reframe/SKILL.md) |
| [风经过的夏天](../works/summer-wind/prompt.md) | [几何](threejs-living-book/SKILL.md) · [运镜](threejs-scenic-camera/SKILL.md) · [配乐](video-music-direction/SKILL.md) · [音画复核](scenic-film-review/SKILL.md) · [教程动效](motion-language-studio/SKILL.md) |
| [云海上的山城](../works/cloud-valley/prompt.md) | [几何](threejs-living-book/SKILL.md) · [树木](threejs-breeze-trees/SKILL.md) · [运镜](threejs-scenic-camera/SKILL.md) · [配乐](video-music-direction/SKILL.md) |

### 让 GPT-6.3 用技能复刻知识讲解类代码动画

打开[《影子知道的二十四节气》复刻指南](../works/solar-terms/README.md)，把[完整提示词](../works/solar-terms/prompt.md)交给 GPT-6.3。也可以先试两个镜头。

> 为什么冬至正午的影子比夏至长？用 `blender-picturebook` 在北京的院子里竖一根 1 米高的竹竿。两次测量用同一个机位和同一把地尺。旁白讲夏至正午时，让小兔在约 0.3 米处做记号。讲到冬至正午，让影子伸到约 2 米处。用 `video-music-direction` 为两次测量安排同一个短乐句，读数时放轻音乐。

再试试“一天中什么时候影子最短”。保留竹竿和地尺，改成同一天早晨、正午、傍晚三个镜头，按新的太阳高度重算影长。

### 试一次地图入景

在[四亭桥的相机轨迹](../works/changchun-winter/shot.mjs)里，`align` 控制朝向，`push` 控制取景范围，`phase` 控制显影。先看[地图与景区怎么对齐](photoreal-tourism/references/map-dive.md)，再把[金色粒子](../works/changchun-winter/reveal.mjs)接到景区的颜色和深度上。两者共用一份[接入示例](../works/changchun-winter/prompt.md#接入自己的场景)。

### 试一段卡点

在仓库根目录运行 `python works/bop-soda/shot.py`，只需 Python 标准库。看第 31 拍的圆阵角度、第 31.75 拍的镜头位置和第 32 拍的主罐跳高。想听同一段的底鼓与开罐声，可以[生成原配乐和混音](../works/bop-soda/prompt.md#用代码听两版声音)。

### 试一段跟拍

用 Node.js 在仓库根目录运行以下命令。两个小模块只计算轨迹，不需要安装 Three.js。接入场景时，按作品页的示例将 `subject`、`eye` 和 `aim` 分别用于主体位置、相机位置和瞄点。`fov` 是垂直视场角，单位为度。

```sh
node --input-type=module -e "import {shot} from './works/summer-wind/shot.mjs'; console.log(shot(39), shot(42))"
node --input-type=module -e "import {shot} from './works/cloud-valley/shot.mjs'; console.log(shot(25), shot(28))"
```

在[海桥](../works/summer-wind/shot.mjs)上，列车比相机前进得更快。在[索道](../works/cloud-valley/shot.mjs)上，相机位置和瞄点都从同一个车厢坐标算起。把两次采样的 `eye` 分别减去 `subject`，就能看出两种跟拍的区别。

## 潮起云航 · Astra 6.2 和 6.3

| 需要解决的问题 | 入口 | 在本片中看哪里 |
| --- | --- | --- |
| 模型有没有厚度，案例是否真正接入 | [threejs-living-book](threejs-living-book/SKILL.md) | 船体、岛屿和石拱的立体结构 |
| 风雨和海浪如何影响物体 | [threejs-nature-motion](threejs-nature-motion/SKILL.md) | 浪顶、船身俯仰和风向 |
| 大树如何保留可辨识的枝叶 | [threejs-breeze-trees](threejs-breeze-trees/SKILL.md) | 山居树冠和高庭古树 |
| 远近如何分层，硬表面怎样获得手绘感 | [threejs-scenic-materials](threejs-scenic-materials/SKILL.md) | [船灯与水线](threejs-scenic-materials/references/squall-lighting.md)、云隙、石墙 |
| 如何穿云、接近、绕行 | [threejs-scenic-camera](threejs-scenic-camera/SKILL.md) | 6.2 远眺和 6.3 近城两条独立路线 |
| 配乐如何对齐情绪转折 | [video-music-direction](video-music-direction/SKILL.md) | [原版配乐设计](video-music-direction/references/storm-example.md)及两版共用音轨 |
| 如何检查原速片段 | [scenic-film-review](scenic-film-review/SKILL.md) | 视频帧数、声音连续性、出云衔接和遮挡 |

## 在自己的工程里使用

从对应目录读取 `SKILL.md`，按任务加载它引用的脚本与资料。保留目录间的相对位置。无需向本机全局技能目录复制文件。已有同名技能时，先比对差异。

`threejs-living-book` 只收录风景作品用到的几何工具和核验部分。`motion-language-studio` 收录海岛教程使用的屏幕动效和波形图示。书页、手卷、旅行相册与外部场景工程不随这些视频发布。树木和配乐参考的第三方许可分别见 [Three.js](threejs-breeze-trees/assets/tree/LICENSE) 和 [ReelCue](video-music-direction/references/reelcue/LICENSE)。

在仓库根目录用 Node.js、Python 3、FFmpeg 和 ffprobe 检查两段有声预览。

```shell
node skills/threejs-living-book/scripts/test-features.cjs
python skills/scenic-film-review/scripts/check.py works/sky-voyage/astra-6.2/sky-voyage-astra-6.2-preview.mp4 --fps 24 --duration 10 --size 1280x720 --audio
python skills/scenic-film-review/scripts/check.py works/sky-voyage/astra-6.3/sky-voyage-astra-6.3-preview.mp4 --fps 24 --duration 10 --size 1280x720 --audio
```
