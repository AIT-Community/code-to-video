// 从原素材库的 drawProp 提取 waveform 分支，内联原来的圆角矩形绘制。
// 先把画布原点移动到图示中心。音柱随进度变化，不读取音频采样。
export function drawProp(ctx, id, { width = 700, height = 600, progress = 1, colors = {} } = {}) {
  if (id !== 'waveform') throw new Error('本子集只提供 waveform');
  if (!Number.isFinite(progress)) throw new TypeError('进度须为有限数值');
  const p = Math.min(1, Math.max(0, progress));
  const accent = colors.accent ?? '#24d5d8';
  const second = colors.secondary ?? '#ff985b';
  ctx.save();
  ctx.scale(width / 1000, height / 800);
  ctx.lineJoin = 'round';
  for (let i = 0; i < 29; i++) {
    const x = (i - 14) * 25;
    const amp = 35 + Math.sin(i * 0.67 + p * 5) ** 2 * 200 * (1 - Math.abs(i - 14) / 18);
    ctx.beginPath();
    ctx.roundRect(x - 7, -amp, 14, amp * 2, 7);
    ctx.fillStyle = i < 14 ? accent : second;
    ctx.fill();
  }
  ctx.restore();
  return { id, progress: p };
}
