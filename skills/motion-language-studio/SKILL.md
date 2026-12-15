---
name: motion-language-studio
description: 将讲解里的关键词与画面变化对齐。用于代码视频教程中的文字划亮、地图展开、逐字输入和配乐图示。
---

# 让画面跟上讲解

这是[《风经过的夏天》教程](../../works/summer-wind/prompt.md)使用的动效子集。两个 ES 模块可直接放进支持 Canvas 2D 的项目。原工程用 Node.js 和 `@napi-rs/canvas` 逐帧绘制，也可以传入浏览器的 Canvas 2D 上下文。

先从旁白里找出观众需要看见的东西，标出说到这个词的时间。讲“小镇”就让街道出现，讲“微风”就切到风铃纸签。说明文字划亮后，留出时间看画面里的变化。

| 教程时间 | 旁白对应的画面 | 用法 |
| --- | --- | --- |
| 7.64–10.89 秒 | 依次划过小镇、列车、微风，下面出现三段实景 | 用 `selectionSweep` 控制每道线的长度，每个词单独计时。 |
| 13.19–13.73 秒 | 从自由探索画面展开整张岛屿地图 | 用 `windowReveal` 控制裁切区域的宽度，保持底图比例。 |
| 19.12–22.52 秒 | 分三行输入时长、画幅和界面要求 | 用 `typewrite` 控制已出现的字数和光标。 |
| 47–50.9 秒 | 进入选曲环节，两色音柱起伏 | 用 `drawProp` 画示意图。需要展示真实响度时，另从音频采样。 |

## 逐帧绘制

将下面的示例放在本目录，从 [ui-effects.mjs](assets/ui-effects.mjs) 和 [waveform.mjs](assets/waveform.mjs) 导入函数。传入当前帧号与帧率，按绝对时间计算进度，就能直接跳到任何一帧。示例缩到 960 × 540 画布，把相隔几十秒的两段动作合在四秒里，方便试用。

```js
import { uiMotionState } from './assets/ui-effects.mjs';
import { drawProp } from './assets/waveform.mjs';

export function draw(ctx, frame, fps = 30) {
  const t = frame / fps;
  const progress = (a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
  const title = '让风铃声穿过配乐';
  const { type, caret } = uiMotionState('typewrite', progress(0, 1.3));
  const { selection } = uiMotionState('selectionSweep', progress(1.3, 2));
  const text = [...title].slice(0, Math.ceil(type * [...title].length)).join('');
  ctx.save();
  ctx.fillStyle = '#fbf6e8';
  ctx.fillRect(0, 0, 960, 540);
  ctx.font = 'bold 56px sans-serif';
  ctx.fillStyle = '#103642';
  ctx.fillText(text, 96, 160);
  ctx.fillStyle = '#ef6344';
  if (caret) ctx.fillRect(102 + ctx.measureText(text).width, 110, 4, 56);
  ctx.fillRect(96, 182, selection * ctx.measureText(title).width, 6);
  ctx.translate(480, 350);
  drawProp(ctx, 'waveform', {
    width: 640, height: 240, progress: progress(0, 4),
    colors: { accent: '#117c7f', secondary: '#ef6344' }
  });
  ctx.restore();
}
```

换成自己的素材时，先改词和时间。把 `selection` 乘以实际文字宽度，把 `window` 乘以画布宽度。每次切换素材都重新确定起止帧，避免上一个镜头的进度延续到下一个镜头。
