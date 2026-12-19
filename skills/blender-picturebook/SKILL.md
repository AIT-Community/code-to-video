---
name: blender-picturebook
description: 用 Blender 5.3 的三维布景和 Grease Pencil 逐帧角色复刻《影子知道的二十四节气》，或把知识讲解稿做成有声代码动画。适用于接花、接秋叶、接雪花的短镜头练习，修改兔子跳跃、手与道具接触、分镜时长，或导出可编辑的 23 镜科普动画、字幕与 MP4。用户提到节气绘本、Blender 混合分镜、逐帧小兔动画或同款复刻时使用。
---

# Blender 逐帧绘本

从本目录运行命令。读取 `assets/timeline.json` 的镜头与字幕、`assets/acting.json` 的表演参数。调用系统 Python 3.10+ 启动随附脚本。绘图在 Blender 5.3 内进行，使用自带的 Storyboarding 模板和 NumPy。无需安装第三方插件。视频编码另需支持 libx264 的 FFmpeg。

## 把知识点画成动作

从用户的讲稿里挑出一句能验证的关系，拆成固定条件、可变参数、观众能观察到的结果。问清或依据资料核实数值和使用范围。优先让用户给出题目和资料，执行端负责构建和渲染。要求知识动画时直接制作所讲的内容。

以北京正午的日影为例。保持竖杆一米高、水平地面、竖直方向和机位不变。对照两至日，太阳高度不同，影长约从 0.3 米变到 2 米。用 `pole` 和 `angle` 演示，把太阳方向、影长、地面红点和读数绑在一起。在节气盘上让一格对应 15° 太阳黄经。换题时按新题目重新建模，改写绘图与运动逻辑，避免沿用旧题材的画面和字幕。

先读 `assets/timeline.json`，需要配音时按每句时间生成中文语音，保留完整话尾，再排画面。新录音放不下时重排或缩短文案，同时更新字幕、字卡和镜头长度。配乐使用同级 `video-music-direction`，先查 Pixabay Music 和用户指定的曲库，筛许可、实听比较、避让人声，再将旁白和音乐混成与画面等长的 WAV 交给 `--audio`。要求有声成片时，先保存画面和工程，补好混音再交付。仅当明确选择无声或暂缺可用音源时，说明当前版本缺少的声音。

## 先做一个镜头

1. 确认用户要的是原片、改动作还是新主题。节气知识片先试 `pole` 或 `angle`，练习接花时选 `blossom`。用户已明确要整片时直接完成整片。
2. 用 `python scripts/recreate.py --list` 读出编号、帧数和可调跳高的镜头。检查 `blender --version`、`ffmpeg -version`。Windows 标准路径也能自动识别 Blender，便携版可用 `--blender "D:\tools\Blender 5.3\blender.exe"` 或设置 `BLENDER` 环境变量。用 `--ffmpeg` 指定编码器。
3. 将 `--out` 指向用户项目中新建或空的英文目录。Skill 安装在只读目录时用绝对输出路径。每一次改动都保留旧版。
4. 在 24 fps 下导出。以下命令可独立使用。

```powershell
python scripts/recreate.py --shot blossom --out build
python scripts/recreate.py --shot blossom --jump-height 0.55 --out higher
python scripts/recreate.py --shot maple --out autumn
python scripts/recreate.py --shot all --project-only --out board
python scripts/recreate.py --shot all --labels --out film
```

输出同名 `.blend`、`.srt`、`.mp4` 和 `frames/`。只建工程使用 `--project-only`，保留工程和字幕。只跳过编码用 `--frames-only`。后两种模式都无需 FFmpeg。默认 MP4 为无声、无字画面。用 `--labels` 加节气图解，`--font` 指向有授权的本地中文字体烧录字幕，`--audio` 传入与所选镜头从首帧对齐的 WAV。过短补静音，过长截到片尾。移动工程要带上生成的 `labels/` 并确保字体可用。

## 让整部节气片带上旁白和配乐

拿到讲稿后由助手完成后续操作。Windows 桌面已装中文 SAPI 语音时，可用下面的离线方案给随附讲稿配音。它按 32 句的原时码生成 108.25 秒纯旁白。音色与示例片的在线配音不同。用自有配音时从第二行开始，确保首帧对齐、片长一致。按选曲技能核实许可，把取得的对应录音放到本地，以实际路径替换 `local-approved.mp3`。换音乐时一并换入点、署名和来源。

```powershell
python scripts/narrate.py --out narrator.wav
python ../video-music-direction/scripts/mix_track.py --voice narrator.wav --music "local-approved.mp3" --start 62 --out mix.wav --credit "Autumn Acoustic Guitar - YuraSoop" --source "https://pixabay.com/music/folk-autumn-acoustic-guitar-593902/" --license-url "https://pixabay.com/service/license-summary/"
python scripts/recreate.py --shot all --labels --font "C:\Windows\Fonts\msyh.ttc" --audio mix.wav --out film
```

## 换成数学题，演示圆滚一周

运行 `python scripts/roll.py --out roll_demo --radius 1`，生成 8 秒无声演示 `roll.mp4` 和工程 `roll.blend`。轮缘的红点从地面出发，圆心向前走的距离等于半径乘以转角（弧度）。红点再次落地时，地面铺开的线长为 2πr。试把半径改为 2，另存到新目录。画面会自动调整取景，计算出的距离变为原来的两倍。只需要工程时追加 `--project-only`。

## 让手接住道具

- 先在 `05 | blossom` 看局部第 22、33、43 帧，分别看压低、接触、落地缓冲。整片 `Edit` 中这三个位置为第 702、713、723 帧。单镜 `Edit` 从 1 开始。
- 在 `scripts/performance.py` 中找到 `paint`。`jump` 的四个量依次为起跳时间占比、腾空帧数、高度和横移。`--jump-height` 替换第三个量，允许 0 到 1.5。用在 `all` 会改动所有有跳跃的镜头。只改一镜时复制工程目录后在 `assets/acting.json` 改对应条目。
- 先在接触帧试算手心坐标，再让道具飞向它。接触之后每帧重读 `hand`。保留 `pulse` 产生的轻微下沉，防止花漂浮或穿爪。换尺寸要同步改 `0.087` 这一托举高度。`maple` 和 `snow` 也走这条逻辑。不同镜头用各自的时间重新算接触帧。
- 改故事时在副本中操作。`scripts/picturebook.py` 负责场景、镜头与光影，`nature.py` 和 `critters.py` 负责环境和小动物，`blender_render.py` 将场景排成 `Edit`。保留镜头名与分支的对应关系。新增题材需实际绘制新道具并写动作分支。改时长时同步修改连续的零基起止帧、镜头内字幕和 `assets/labels.json` 的全局图层区间。

## 交付

脚本会核对工程和预期的每一张图片是否存在且非空。接花应有 76 帧，整片 2598 帧，片长 108.25 秒。报告实际生成的文件、音轨来源、是否叠字和未完成的步骤。区分程序生成的逐帧笔画与手工绘制。不要把项目生成、编码完成和观众的视觉验收混为一谈。
