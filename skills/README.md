# 《潮起云航》共用技能

两个版本都从这个目录引用技能。这里保留工程侧的脚本和参考资料，版本变化写在各自的提示词里。更换版本无需重新安装技能。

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

`threejs-living-book` 仅包含本作品用到的几何工具和核验部分。其他技能里提到的书页、手卷、旅行相册与外部场景工程是其他项目的用法，不随这两个视频发布。原工程专有链接已去掉，通用脚本保留。树木和配乐参考的第三方许可分别见 [Three.js](threejs-breeze-trees/assets/tree/LICENSE) 和 [ReelCue](video-music-direction/references/reelcue/LICENSE)。

在仓库根目录用 Node.js、Python 3、FFmpeg 和 ffprobe 检查两段有声预览。

```shell
node skills/threejs-living-book/scripts/test-features.cjs
python skills/scenic-film-review/scripts/check.py works/sky-voyage/astra-6.2/sky-voyage-astra-6.2-preview.mp4 --fps 24 --duration 10 --size 1280x720 --audio
python skills/scenic-film-review/scripts/check.py works/sky-voyage/astra-6.3/sky-voyage-astra-6.3-preview.mp4 --fps 24 --duration 10 --size 1280x720 --audio
```
