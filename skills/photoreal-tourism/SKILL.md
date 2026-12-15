---
name: photoreal-tourism
description: 为真实地点制作或返修三维文旅短片和互动导览。用当地实拍校正机位、比例、接地和视差，衔接俯视地图与景中相机，沿景物轮廓实现粒子显影。
---

# 写实文旅

先把地名和字幕关掉。观众能否凭一处地标认出地点？相机横移半步，桥柱会不会挡住对岸，冰块下缘能不能稳稳落在雪里？

## 从一张实拍到一段能转看的镜头

1. **挑一处有当地特征的关系。** 主图看方向和构图，侧图看厚度和遮挡。把实拍可见、资料可证和创作推断分开记。先确认照片、地图、模型和音乐分别允许怎样使用。Three.js 项目按[分项核验](../threejs-living-book/references/component-review.md)处理，授权范围不能迁移到新项目或其他部件。
2. **校正机位。** 用[照片中的直线](references/camera.md)估算地平线和视场。在相同画幅里叠看灰模轮廓，用没有参与计算的窗角或台阶转折复核。
3. **选一帧，只改一处。** 按[实拍对照与返修](references/reference-loop.md)锁住相机和太阳，先处理轮廓、支承和遮挡，再按[接地与材料](references/fieldwork.md)补细节。雪岸、冰块和远山的空间关系见[冬季水岸](references/winter-shores.md)。去掉粒子、雾和景深，复查正面、侧面与掠过主体后的视角。
4. **把地标带进地图。** 若需点选后入景，按[地图推进与粒子重现](references/map-dive.md)匹配两套相机。给同一组桥柱或屋檐标三个点，逐帧看有没有分成两套轮廓。
5. **回看连续运动。** 用原速视频检查最近点、转头和前景遮挡。按[帧间变化](references/reference-loop.md#定位运动突变)找值得放大的几帧。交互版另试窄屏、暂停、转看和中途回图。

## 可运行的工具

从仓库根目录执行示例。建议 Python 3.10 或更新版本。三个脚本只读输入，将 JSON 打印到终端。

| 要回答的问题 | 入口 | 依赖 |
| --- | --- | --- |
| 参考机位大约用了多大视场 | [fit_camera.py](scripts/fit_camera.py) · [标注样例](references/camera-example.json) | Python 标准库 |
| 雪面层次变了吗，局部修改有没有波及周围 | [plate_check.py](scripts/plate_check.py) | NumPy、FFmpeg |
| 哪些时刻需要逐帧复看 | [check_motion.py](scripts/check_motion.py) | NumPy、FFmpeg、ffprobe |

需要 NumPy 时运行 `python -m pip install numpy`。确保命令行能调用 `ffmpeg` 和 `ffprobe`，并使用支持 `-fps_mode` 的 FFmpeg。可先用随附的直线标注运行一次机位估算。

```sh
python skills/photoreal-tourism/scripts/fit_camera.py skills/photoreal-tourism/references/camera-example.json --jitter 1
```

## 长春实例

在[《雪落长春》的完整提示词](../../works/changchun-winter/prompt.md)里看四景怎样共用一条时间线。对照[镜头示例](../../works/changchun-winter/shot.mjs)，留意地图上的四亭桥如何接上真实透视的景中机位。换成另一座城市时，重新选择当地照片、地标坐标和遮挡关系，保留对位和验证方法。
