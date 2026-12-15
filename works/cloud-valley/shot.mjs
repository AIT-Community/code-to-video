// 《云海上的山城》正片第 5 镜。t 是正片秒数，坐标以米计，Y 轴向上。
// 仅取第一节车厢在两座索塔之间的一段，省去回程和两端的转弯。
function cabin(t) {
  const length = Math.hypot(280, 270);
  const clock = 7 + (t - 26.5) * 0.66;
  const distance = 0.3 * length + 3.4 * (clock - 7);
  const q = distance / length;
  const wireY = 66.6 - 0.7 * q - 4 * q * (1 - q) * 8.5;
  const roll = 0.011 * Math.sin(clock * 1.118) + 0.004 * Math.sin(clock * 2.017);
  const side = -3.68 * Math.sin(roll);
  return [
    112 + (-280 * distance + 270 * side) / length,
    wireY - 3.68 * Math.cos(roll),
    145 + (-270 * distance - 280 * side) / length
  ];
}

// 保留成片把 3 秒预演映射到 7.5 秒分镜时的两次缓动。
export function shot(t) {
  if (!Number.isFinite(t) || t < 22.5 || t >= 30) {
    throw new RangeError('缆车镜头的时间范围为 22.5 ≤ t < 30 秒');
  }
  const a = (t - 22.5) / 7.5;
  const u = Math.min(2.9999 / 3, 0.68 * a + 0.32 * a * a * (3 - 2 * a));
  const k = 0.85 * u + 0.15 * u * u * (3 - 2 * u);
  const [x, y, z] = cabin(t);
  return {
    subject: [x, y, z],
    eye: [x + 10.6 + 5.3 * k, y - 0.66 + 2.06 * k, z + 4.81 - 2.76 * k],
    aim: [x - 1, y + 1.13 - 0.99 * k, z - 1.73],
    fov: 44
  };
}
