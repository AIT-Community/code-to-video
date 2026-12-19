<p align="center">
  <a href="https://ait-community.github.io/code-to-video/"><img src="docs/assets/code-to-video.svg" width="100%" alt="Code to Video · AIT Community"></a>
</p>

<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong> · <a href="https://ait-community.github.io/code-to-video/"><strong>在线展厅</strong></a> · <a href="#纸上微景">纸上微景</a> · <a href="#快速上手">快速上手</a> · <a href="#微信交流群">微信交流群</a> · <a href="#素材来源">素材来源</a>
</p>

<p align="center">用代码拍短片。点开动图，看镜头背后的提示词和做法。</p>

<p align="center">
  <a href="#纸上微景"><img src="docs/assets/loops.svg" alt="作品集共 20 张动图"></a>
  <a href="#潮起云航"><img src="docs/assets/audio.svg" alt="观看《潮起云航》的 2 段有声 MP4"></a>
  <a href="#创作-skills"><img src="docs/assets/skills.svg" alt="查看 12 个创作 Skills"></a>
</p>

## 影子知道的二十四节气

**同一根竹竿，为什么冬至正午的影子比夏至长？** 让 GPT-6.3 用两个技能复刻这部知识讲解动画。小兔在北京的院子里立起一根 1 米高的竹竿，沿着地上的刻度量影子。夏至正午约 0.3 米，冬至正午约 2 米。

<p align="center">
  <a href="works/solar-terms/prompt.md"><img src="works/solar-terms/spring-catch.gif" width="480" alt="围红围巾的小兔在院子里跳起来，接住一朵花"></a>
</p>

动图是片中立春接花的 76 帧原画。用 GPT-6.3 打开本仓库，试着把下面这段话发给它。

> 用 `blender-picturebook` 复刻《影子知道的二十四节气》。让小兔两次回到同一座院子，保持竹竿、刻度和机位不变。旁白说到“太阳越高”，就画出阳光从竿顶照向地面。说到“影子就越短”，让红点沿着刻度靠近竹竿。用 `video-music-direction` 安排四季配乐，说到数字时把音乐放轻。导出带中文旁白和字幕的 MP4。

换个问题也能沿用这个方法。想讲“一天里影子怎么变”，就固定日期，让小兔在早晨、正午和傍晚各量一次。

[跟着复刻](works/solar-terms/README.md) · [复制完整提示词](works/solar-terms/prompt.md) · [看原片 10 秒有声节选](https://ait-community.github.io/code-to-video/films/solar-terms/)

## 纸上微景

**翻开一本书，白房子和海湾从书页上立起来。** 换成手卷，雪山从淡墨里显出来。再把针落到唱片上，第一圈还没转完，湖边已经有了一座钟亭。

<table>
  <tr>
    <td width="33%" align="center" valign="top">
      <a href="works/miniatures/aegean-breeze/prompt.md"><img src="works/miniatures/aegean-breeze/aegean-breeze.gif" width="100%" alt="蓝门、白帆与掀起的裙角"></a><br>
      <a href="works/miniatures/aegean-breeze/prompt.md"><strong>海边旅行</strong></a><br>
      <sub>蓝门、白帆与掀起的裙角</sub>
    </td>
    <td width="33%" align="center" valign="top">
      <a href="works/miniatures/jade-snow/prompt.md"><img src="works/miniatures/jade-snow/jade-snow.gif" width="100%" alt="墨迹铺开，云散后看见雪峰"></a><br>
      <a href="works/miniatures/jade-snow/prompt.md"><strong>陪你等到雪山</strong></a><br>
      <sub>墨迹铺开，云散后看见雪峰</sub>
    </td>
    <td width="33%" align="center" valign="top">
      <a href="works/miniatures/snow-vinyl/prompt.md"><img src="works/miniatures/snow-vinyl/snow-vinyl.gif" width="100%" alt="唱针落下，雪岸沿唱片长出"></a><br>
      <a href="works/miniatures/snow-vinyl/prompt.md"><strong>松亭听雪</strong></a><br>
      <sub>唱针落下，雪岸沿唱片长出</sub>
    </td>
  </tr>
</table>

<p align="center">
  <a href="works/miniatures/README.md"><strong>看全部 13 部微景与完整提示词 →</strong></a><br>
  <sub>5 部立体书 · 6 部手卷 · 2 部桌面微景 · <a href="works/miniatures/README.md#素材署名">素材署名</a></sub>
</p>

## 雪落长春

**盯住地图上的四座亭子。** 镜头往下落，金色粒子沿桥栏爬上亭檐。金光散去，红柱映在水里，镜头顺着石桥飞向第一座亭子。

<p align="center">
  <a href="works/changchun-winter/prompt.md"><img src="works/changchun-winter/changchun-winter.gif" width="480" alt="镜头从长春地图落向南湖四亭桥，金色粒子勾出积雪的亭檐和红柱。"></a><br>
  <sub>南湖四亭桥 · Three.js · 64 秒正片 · 第 32.5–38.3 秒原速</sub><br>
  <sub>地图数据 © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a></sub>
</p>

<p align="center">
  <a href="https://www.bilibili.com/video/BV1zjUuzAEWX/">▶ B 站完整视频</a> · <a href="https://www.bilibili.com/video/BV1zjUuzAEWX/?t=32">00:32 看地图入景</a><br>
  <a href="works/changchun-winter/prompt.md">提示词与拆解</a> · <a href="works/changchun-winter/shot.mjs">镜头轨迹</a> · <a href="works/changchun-winter/reveal.mjs">粒子显影</a> · <a href="skills/photoreal-tourism/SKILL.md">写实文旅 Skill</a>
</p>

## 汽水罐怎么踩上鼓点

**关掉声音，还能看出鼓点在哪儿吗？** 盯住橙罐的底部。它刚碰到黑胶唱片，底鼓就响了。两边的罐子晚了约 **88 毫秒** 才弹起。

<p align="center">
  <a href="works/bop-soda/prompt.md"><img src="works/bop-soda/bop-soda.gif" width="480" alt="七罐汽水旋转后停住，镜头推向笑脸，橙罐带着两罐汽水从黑胶上弹起。"></a><br>
  <sub>BOP! SOUND SODA · 6.3 Astra · 30 秒 64 拍 · 128 BPM</sub>
</p>

<p align="center">
  <a href="https://www.bilibili.com/video/BV1FRC9z7EzF/?t=30">▶ 00:30 看正片</a> · <a href="https://www.bilibili.com/video/BV1FRC9z7EzF/">B 站教程与正片</a><br>
  <a href="works/bop-soda/prompt.md">提示词与拆解</a> · <a href="works/bop-soda/shot.py">八拍代码</a> · <a href="works/bop-soda/music.py">配乐代码</a>
</p>

动图截自广告第 **13.2–16.8 秒**，保持原速。听正片第 **15 秒**，底鼓和开罐声一起回来了。

## 大世界怎么拍

一座海岛，十三个镜头。一座山城，十个镜头。每部短片都用 Three.js 搭一张完整的地图，再在地图里换机位。看下面的两次跟拍，留意车窗和背景的相对运动。

<table>
  <tr>
    <td width="50%" align="center">
      <strong>风经过的夏天</strong><br>
      <sub>海上列车 · 39–43 秒</sub><br><br>
      <a href="works/summer-wind/prompt.md"><img src="works/summer-wind/summer-wind.gif" width="100%" alt="红色列车掠过海桥，近处的桥墩和浪花滑出画面。"></a><br>
      <a href="https://www.bilibili.com/video/BV1EfC9zyEkz/?t=80">▶ 01:20</a> · <a href="https://www.bilibili.com/video/BV1EfC9zyEkz/">教程</a><br>
      <a href="works/summer-wind/prompt.md" title="完整提示词与 13 镜分镜">提示词</a> · <a href="works/summer-wind/shot.mjs">代码</a>
    </td>
    <td width="50%" align="center">
      <strong>云海上的山城</strong><br>
      <sub>高山缆车 · 25–29 秒</sub><br><br>
      <a href="works/cloud-valley/prompt.md"><img src="works/cloud-valley/cloud-valley.gif" width="100%" alt="红缆车越过湖湾，背后的钟楼和山镇逐渐露出来。"></a><br>
      <a href="https://www.bilibili.com/video/BV1P2C9zXE5H/?t=55">▶ 00:55</a> · <a href="https://www.bilibili.com/video/BV1P2C9zXE5H/">教程</a><br>
      <a href="works/cloud-valley/prompt.md" title="完整提示词与 10 镜分镜">提示词</a> · <a href="works/cloud-valley/shot.mjs">代码</a>
    </td>
  </tr>
</table>

**列车从镜头前赶过去**，相机也沿着桥走，只是慢了一点。**缆车一直留在画面里**，相机先跟着车厢走，再侧移拉开距离，露出背后的红屋顶。两张动图均为原速。

想把自己的短片做成教程，可以从[旁白、关键词和画面怎么对齐](skills/motion-language-studio/SKILL.md)开始。

## 潮起云航

同一艘渔船，同一段音乐。Astra 6.2 穿过暴雨，远望落日下的群岛。Astra 6.3 把目的地换成空中花园城。

<table>
  <tr>
    <td width="50%" align="center">
      <strong>Astra 6.2</strong><br>
      <sub>雷云后的群岛</sub><br><br>
      <a href="works/sky-voyage/astra-6.2/prompt.md"><img src="works/sky-voyage/astra-6.2/sky-voyage-astra-6.2.gif" width="100%" alt="飞艇飞入落日下的群岛。"></a><br>
      <a href="works/sky-voyage/astra-6.2/sky-voyage-astra-6.2-preview.mp4?raw=1">▶ 10 秒有声</a><br>
      <a href="https://www.bilibili.com/video/BV1dNCRzzEwV/" title="迟来的 6.2 Astra">正片</a> · <a href="works/sky-voyage/astra-6.2/prompt.md">提示词</a>
    </td>
    <td width="50%" align="center">
      <strong>Astra 6.3</strong><br>
      <sub>空中花园城 · G 版</sub><br><br>
      <a href="works/sky-voyage/astra-6.3/prompt.md"><img src="works/sky-voyage/astra-6.3/sky-voyage-astra-6.3.gif" width="100%" alt="沿向阳的石拱绕进空中花园。"></a><br>
      <a href="works/sky-voyage/astra-6.3/sky-voyage-astra-6.3-preview.mp4?raw=1">▶ 10 秒有声</a><br>
      <a href="https://www.bilibili.com/video/BV1fZC9z5Eig/">F 版</a> · <a href="works/sky-voyage/astra-6.3/prompt.md">提示词</a>
    </td>
  </tr>
</table>

**Astra 6.3 有两个版本。** B 站的《天空之城》是 F 版，从远处看城。这里的动图、有声片段和提示词对应 G 版，镜头在第 1 秒开始抬升，最后沿石拱和庭院绕行。

**把两段有声片段都停在第 3 秒。** 一边看飞艇与群岛的距离，另一边看石拱和树冠之间的视差。比较时记得，两版的场景和机位也都变了。

两段 MP4 都截自各自原片的第 **20–30 秒**，保留原速和声音，统一为 720p、24 fps。

## 快速上手

《潮起云航》的两版提示词都按 30 秒的镜头时间展开。试着让 G 版的镜头晚一秒抬升，保留原来的视场角和飞行路线，看看花园城什么时候露出云层。

想动手试试，可以在仓库根目录运行下面任一示例，读取镜头里的动作参数。

<details>
<summary><strong>Node.js · 从地图落到四亭桥</strong></summary>

```sh
node --input-type=module -e "import {shot} from './works/changchun-winter/shot.mjs'; console.log(shot(33), shot(35.7), shot(37.1))"
```

读一下正片第 35.7 秒的结果。相机距场景基准面 49 米，垂直视场角为 38°。地图和景区里的亭子已经对齐，显影才走到约 66%。[接入自己的场景](works/changchun-winter/prompt.md#接入自己的场景)。

</details>

<details>
<summary><strong>Python 3 · 找到汽水罐落下的那一拍</strong></summary>

只用 Python 标准库。

```sh
python works/bop-soda/shot.py
```

依次看第 31 拍的圆阵角度、第 31.75 拍的镜头位置和第 32 拍的主罐跳高。按 128 BPM 计算，第 32 拍刚好落在第 15 秒。

</details>

<details>
<summary><strong>Node.js · 对比列车和缆车的跟拍轨迹</strong></summary>

两个模块只计算轨迹，无需安装 Three.js。

```sh
node --input-type=module -e "import {shot} from './works/summer-wind/shot.mjs'; console.log(shot(39), shot(42))"
node --input-type=module -e "import {shot} from './works/cloud-valley/shot.mjs'; console.log(shot(25), shot(28))"
```

在每个采样点，用相机位置 `eye` 减去主体位置 `subject`，就能看出相机相对车厢怎么移动。`aim` 是瞄点，`fov` 是垂直视场角，单位为度。

</details>

## 创作 Skills

从[完整 Skills 索引](skills/README.md)按作品查找，也可以直接从手头的问题开始。

| 任务 | 可复用的 Skills |
| --- | --- |
| 知识讲解动画 | [逐帧绘本](skills/blender-picturebook/SKILL.md) · [配乐与卡点](skills/video-music-direction/SKILL.md) |
| 写实文旅 | [实拍对照与地图入景](skills/photoreal-tourism/SKILL.md) |
| 场景 | [立体几何](skills/threejs-living-book/SKILL.md) · [树木](skills/threejs-breeze-trees/SKILL.md) · [材质与光影](skills/threejs-scenic-materials/SKILL.md) |
| 动态 | [镜头运动](skills/threejs-scenic-camera/SKILL.md) · [风雨与海浪](skills/threejs-nature-motion/SKILL.md) · [配乐与卡点](skills/video-music-direction/SKILL.md) |
| 后期 | [音画复核](skills/scenic-film-review/SKILL.md) · [教程动效](skills/motion-language-studio/SKILL.md) |
| 封面 | [封面设计](skills/wechat-article-cover/SKILL.md) · [多比例重排](skills/wechat-cover-reframe/SKILL.md) |

## 微信交流群

<p align="center">
  用微信扫码加入「小雨AI验货局 &amp; AIT社区 1 群」，交流代码视频创作。<br><br>
  <a href="docs/assets/wechat-group.png"><img src="docs/assets/wechat-group.png" width="300" alt="小雨AI验货局 &amp; AIT社区 1 群的微信入群二维码"></a><br>
  <sub>请在 2026 年 12 月 22 日前扫码。点击图片可查看原图。</sub>
</p>

## 素材来源

- 渔船采用 Poly by Google 的 [Boat](https://poly.pizza/m/d2QPCNGeGp3)，按 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 署名。调整了几何结构、配色和舱窗玻璃，并为新版调整灯光与材质。
- 飞艇采用 Innerscene Corp 的 [Airship Blimp](https://www.innerscene.com/tools/library/3d-parts/airship-blimp-c24324d5)，原模型标记为 CC0，成片调整了艇身、配色和运动。
- Skills 中的第三方许可见 [Three.js](skills/threejs-breeze-trees/assets/tree/LICENSE) 和 [ReelCue](skills/video-music-direction/references/reelcue/LICENSE)。

## 开源协议

本项目采用 [MIT 许可证](LICENSE)。第三方代码和素材遵循各自的许可条款。

---

<p align="center">
  <a href="https://github.com/AIT-Community">AIT Community</a> · <a href="https://github.com/AIT-Community/code-to-video/issues">反馈建议</a> · <a href="README.md">English</a>
</p>
