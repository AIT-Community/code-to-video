# code-to-video
用代码制作视频。先看动图，再从感兴趣的镜头进入提示词、示例代码和 [Skills 索引](skills/README.md)。

## 汽水罐怎么踩上鼓点

| BOP! SOUND SODA · 6.3 Astra | 30 秒广告里的 64 拍 |
| :---: | :--- |
| [![七罐汽水旋转后停住，镜头推向笑脸，橙罐带着两罐汽水从黑胶上弹起](works/bop-soda/bop-soda.gif)](works/bop-soda/prompt.md) | **先看橙罐的底部。**<br>鼓点落下时，它刚好碰到唱片。再看两边的罐子，弹跳晚了约 88 毫秒。<br><br>[▶ B 站教程与正片](https://www.bilibili.com/video/BV1FRC9z7EzF/) · [从 00:30 看正片](https://www.bilibili.com/video/BV1FRC9z7EzF/?t=30)<br><br>[完整提示词与制作拆解](works/bop-soda/prompt.md)<br>[八拍动作代码](works/bop-soda/shot.py) · [原配乐合成代码](works/bop-soda/music.py) |

动图截自正片第 13.2–16.8 秒，保持原速。听 B 站正片的第 15 秒，底鼓和开罐声一起回来。

## 大世界怎么拍

一座海岛，十三个镜头。一座山城，十个镜头。每部短片都用 Three.js 搭一张完整的地图，再在地图里换机位。看下面的两次跟拍，留意车窗和背景的相对运动。

| 风经过的夏天 · 海上列车 | 云海上的山城 · 高山缆车 |
| :---: | :---: |
| [▶ B 站教程与正片](https://www.bilibili.com/video/BV1EfC9zyEkz/) · [从 01:20 看正片](https://www.bilibili.com/video/BV1EfC9zyEkz/?t=80) | [▶ B 站教程与正片](https://www.bilibili.com/video/BV1P2C9zXE5H/) · [从 00:55 看正片](https://www.bilibili.com/video/BV1P2C9zXE5H/?t=55) |
| [![红色列车掠过海桥，近处的桥墩和浪花滑出画面](works/summer-wind/summer-wind.gif)](works/summer-wind/prompt.md) | [![红缆车越过湖湾，背后的钟楼和山镇逐渐露出来](works/cloud-valley/cloud-valley.gif)](works/cloud-valley/prompt.md) |
| [完整提示词与 13 镜分镜](works/summer-wind/prompt.md) · [列车跟拍代码](works/summer-wind/shot.mjs) | [完整提示词与 10 镜分镜](works/cloud-valley/prompt.md) · [缆车跟拍代码](works/cloud-valley/shot.mjs) |

左边截自正片第 39–43 秒，相机沿桥移动，列车从镜头前赶过去。右边截自第 25–29 秒，相机跟着车厢一起走，再侧移拉开距离，让出背后的红屋顶。两张 GIF 均为原速。

想把自己的短片做成教程，可以从[旁白、关键词和画面怎么对齐](skills/motion-language-studio/SKILL.md)开始。

## 潮起云航

同一艘渔船，同一段音乐。Astra 6.2 穿过暴雨，远望落日下的群岛。Astra 6.3 把目的地换成空中花园城。B 站发布的 F 版从远处看城，仓库里的 G 版在第 1 秒开始抬升，最后沿石拱和庭院绕行。

| Astra 6.2 · 雷云后的群岛 | Astra 6.3 · 空中花园城 |
| :---: | :---: |
| [▶ B 站看完整版 · 迟来的 6.2 Astra](https://www.bilibili.com/video/BV1dNCRzzEwV/) | [▶ B 站看完整版 · 天空之城（F 版远景）](https://www.bilibili.com/video/BV1fZC9z5Eig/) |
| ![飞艇飞入落日下的群岛](works/sky-voyage/astra-6.2/sky-voyage-astra-6.2.gif) | ![沿向阳的石拱绕进空中花园](works/sky-voyage/astra-6.3/sky-voyage-astra-6.3.gif) |
| [10 秒有声片段 · MP4](works/sky-voyage/astra-6.2/sky-voyage-astra-6.2-preview.mp4?raw=1) · [提示词](works/sky-voyage/astra-6.2/prompt.md) | [G 版绕城 · 10 秒有声片段](works/sky-voyage/astra-6.3/sky-voyage-astra-6.3-preview.mp4?raw=1) · [G 版提示词](works/sky-voyage/astra-6.3/prompt.md) |

两段 MP4 都截自各自原片的第 20–30 秒，保持原速，统一为 720p、24 fps。可以同时看第 3 秒，一边是飞艇与群岛的距离，另一边是石拱和树冠之间的视差。两版的场景和机位也有变化，比较时请把这些变化一起考虑。

### 怎么复用

两版提示词都按 30 秒的镜头时间展开。想试试改变出云时机对画面的影响，可以配合[共用 Skills](skills/README.md)，只调整抬升起点，保留原来的视场角和飞行路线。

### 素材来源

- 渔船采用 Poly by Google 的 [Boat](https://poly.pizza/m/d2QPCNGeGp3)，按 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 署名。调整了几何结构、配色和舱窗玻璃，并为新版调整灯光与材质。
- 飞艇采用 Innerscene Corp 的 [Airship Blimp](https://www.innerscene.com/tools/library/3d-parts/airship-blimp-c24324d5)，原模型标记为 CC0，成片调整了艇身、配色和运动。
