// 从原动效库提取教程用到的三个分支。进度由当前帧的时间决定。
export function uiMotionState(name, p, parameters = {}) {
  if (!Number.isFinite(p) || p < 0 || p > 1) {
    throw new RangeError('进度须在 0 到 1 之间');
  }
  switch (name) {
    case 'typewrite':
      return {
        type: p,
        caret: p < 1 && Math.floor(p * (parameters.blinks ?? 6)) % 2 === 0 ? 1 : 0
      };
    case 'selectionSweep':
      return { selection: p, selectedLine: parameters.line ?? 1 };
    case 'windowReveal':
      return { window: p };
    default:
      throw new Error('未知动效 ' + name);
  }
}
