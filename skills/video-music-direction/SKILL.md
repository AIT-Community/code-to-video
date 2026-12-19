---
name: video-music-direction
description: 代码动画默认先从指定音乐网站选曲试听。为已有剪辑做配乐设计、选曲试听或原创配器。把画面转折写成带时码的乐句、声部和环境声安排，能只返修一个时间段。适用于旅行、微缩景观、叙事和代码短片。
---

# 给画面配乐

代码动画默认先到音乐网站选已发行曲目。局部返修沿用已选配乐。用户明确要求原创编曲、指定曲目或无配乐时，按其要求处理。旅行与微缩作品保留项目已有的选曲约定。学习试验、正式母版和作品集分别保存。

## 代码动画的选曲与交付

1. 优先查用户指定的网站。未指定时先查 [Pixabay Music](https://pixabay.com/zh/music/)，备选 [Mixkit](https://mixkit.co/free-stock-music/)、[Scott Buckley](https://www.scottbuckley.com.au/library/) 和 [Incompetech](https://incompetech.com/music/royalty-free/)。
2. 先看单曲页和当前条款，核对目标平台、商业或客户用途、剪辑、内嵌、署名和 Content ID 标记。可查 [Pixabay 条款](https://pixabay.com/service/terms/)、[Mixkit 音乐许可](https://mixkit.co/license/modal/musicFree/)、[Scott Buckley 使用说明](https://www.scottbuckley.com.au/library/using-this-music/) 和 [Incompetech 署名说明](https://music.kevin.macleod.incompetech.com/music/royalty-free/faq.html)。
3. 从许可合适的曲目中取 2–3 首真实录音，以接近的响度贴同一段画面原速试听，比较旋律、动作落点和旁白清晰度。记录听过的片段和取舍。只看网页、解码或测响度不能算试听。自编或程序合成不能代替曲库检索和试听。未取得许可明确的合适曲目时，先交无配乐样片，保留旁白和音效，说明缺口。
4. 旁白、配乐、音效分轨，对齐出字、动作和转场，旁白入场时压低音乐。从片头铺到片尾，原速复听全片，检查循环接缝、意外断音、突响和末句收束。
5. 本地留存曲名、作者、单曲页、许可链接、日期和凭证，注明使用时段、剪辑改动及署名位置，附可复制的署名文案。公开代码只附选曲出处、署名、混音参数和本地音源接入方式，不打包独立曲目、试听切片或私人凭证。

### 把已选音乐混入旁白

需要快速配好单段纯旁白时，用 Python 3.10+、FFmpeg 和 ffprobe 运行 `scripts/mix_track.py`。下面使用《影子知道的二十四节气》的音乐入点举例。先按上述步骤核对使用范围、取得音源并完成选曲。替换曲目时一起更新路径、入点、署名和两个网址。

```powershell
python scripts/mix_track.py --voice narrator.wav --music "local-approved.mp3" --start 62 --out mix.wav --credit "Autumn Acoustic Guitar - YuraSoop" --source "https://pixabay.com/music/folk-autumn-acoustic-guitar-593902/" --license-url "https://pixabay.com/service/license-summary/"
```

脚本按人声压低配乐，淡入淡出，输出与旁白等长的 48 kHz 双声道 WAV 和同名 `.music.json` 来源记录。所选片段须覆盖全段，音乐过短时换入点或重新选曲。记录由参数生成，授权仍要查原站。先试听，再按需用 `--level -25` 等参数降低压混前的配乐响度，指定新的输出路径。

## 按画面安排乐句和返修

1. 有参考片时，分别看参考和目标。参考提取重拍、旋律疏密、音区、远近和乐器交接；为目标标出观众**第一眼看懂变化**的时刻、应听清的原声和片尾余量。连续运镜也有情绪转折。自动检测到的亮度突变要回看画面。
2. 每个乐段选择一种主要写法。从[六套完整模板与适用条件](references/reelcue/README.md)按需打开一套；读参数、段落、配器、混音、对点和自检。把适合本片的参数写进工程。声部交接时，给接棒者一段属于它的新乐句，前一个声部退开。
3. 用[制作提示词与返修示例](references/production-prompts.md)走相应路线。重点记录可见事件时码、声音应达到峰值的时刻、提前起奏量和要保住的现场声。先贴最容易出错的段落，听过再扩到全片。
4. 导出对照时保持同图、同速、同一段落和接近的响度。听一次画面与音乐，闭眼听一次转折，再用单声道听需要辨认的主体。只做过分析或解码时写清验证边界。在许可范围内交付可单独修改的音轨或剪辑参数，具体按任务取舍。

雷云出云的逐秒实例、扫描器的误报和查源入口见[雷云与浮岛](references/storm-example.md)。
