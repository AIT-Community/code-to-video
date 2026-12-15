// 《风经过的夏天》正片第 10 镜。t 是从正片开头计算的秒数。
// 单位为米，Y 轴向上。subject 是列车组原点，车头朝 -Z 方向。
export function shot(t) {
  if (!Number.isFinite(t) || t < 39 || t >= 44) {
    throw new RangeError('过桥镜头的时间范围为 39 ≤ t < 44 秒');
  }
  const u = (t - 39) / 5;
  const k = 0.68 * u + 0.32 * u * u * (3 - 2 * u);

  // 从往返线路中截取驶向灯塔的一程。相机沿桥走，瞄点跟着车走。
  const railTime = 34.8 + 1.30 * (t - 31.5);
  const z = -190 * Math.sin((railTime - 37) * 7.65 / 190) - 6;
  return {
    subject: [0, 2.55, z],
    eye: [-15.2 - 2.8 * k, 1.15 - 0.05 * k, -95 - 21 * k],
    aim: [0, 3.9, z - 6],
    fov: 30
  };
}
