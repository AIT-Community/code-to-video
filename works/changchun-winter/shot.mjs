// 《雪落长春》横版正片的南湖段。时间单位为秒，空间单位为米，Y 轴向上。
// 每行依次为景内时间、机位 x/y/z、航向、俯仰、横滚、垂直视场角。角度单位为度。
// 第 42 秒后开始减速，最后一行参与计算倒数第二行的切线。
const keys = [
  [0,    29.6,  49,   32,   -42, -41,  0,    38],
  [2.45, 12.1,  21.9, 23.5, -32, -29, -1.25, 43],
  [4.1,  5.65,  7.43, 14.23,-27, -12, -0.48, 49],
  [5.65, 1.23,  2.19, 10.84,-16,  3.51,0.62, 53],
  [7.21, 0.32,  1.65, 5.63, -11,  8,   1.48, 59],
  [8.1,  0.058, 1.68, 2.47, -29,  9,   1.19, 63],
  [9.36,-1.26,  1.721,0.19, -71,  4,   0.44, 62],
  [10.92,-6.14, 1.642,-0.37,-88,  2,  -1.47, 55]
]
const clamp = u => Math.max(0, Math.min(1, u))
const smooth = u => clamp(u) ** 2 * (3 - 2 * clamp(u))

function sample(t) {
  // 地图推进期间沿第一段反推，避免被遮住的相机停在首帧。
  if (t < 0) {
    const [a, b] = keys
    const s = t / b[0]
    const extrapolate = (k, factor = 1) => a[k] + s * (b[k] - a[k]) * factor
    return [extrapolate(1), extrapolate(2), extrapolate(3),
      extrapolate(4, .76), extrapolate(5, .71), 0, a[7] - 2.34 * t]
  }
  const j = keys.findIndex((row, i) => i > 0 && row[0] >= t)
  const a = keys[j-1], b = keys[j], p = keys[Math.max(0, j-2)], q = keys[j+1]
  const dt = b[0] - a[0], u = (t - a[0]) / dt
  return a.slice(1).map((v, i) => {
    const k = i + 1
    const m = (b[k] - p[k]) / (b[0] - p[0])
    const n = (q[k] - a[k]) / (q[0] - a[0])
    return v + (b[k] - v) * smooth(u) + dt * u * (1-u) * ((1-u)*m - u*n)
  })
}

// t 是整支电影的时间。返回景内相机参数，地图相机独立完成对位。
// 32 至 33 秒只显示地图，景内位置仅作预推。46.15 秒起，正片还叠加了下一景。此处只保留四亭桥的运动。
export function shot(t) {
  if (!Number.isFinite(t) || t < 32 || t >= 47.3)
    throw new RangeError('正片时间需满足 32 ≤ t < 47.3 秒')
  const phase = clamp((t - 33) / 4.1)
  const u = t - 42
  const local = t < 33 ? (t - 32) * 1.8 - 4.5 :
    t <= 42 ? t - 35.7 : 6.3 + u / (1 + .225 * u)
  const [x,y,z,heading,pitch,roll,fov] = sample(local)
  const rad = Math.PI / 180
  return {
    phase, local, eye: [x,y,z], rotation: [pitch*rad, -heading*rad, roll*rad, 'YXZ'],
    fov, near: .08, far: 420,
    // 地图模型角度与取景半高分别在这两个进度达到 1 时与真景相接。
    mapYaw: t < 33 ? -.021 * Math.sin(Math.PI * (t - 32)) ** 2 : 0,
    align: smooth(phase / .299),
    push: smooth((phase - .006) / .318),
    rush: Math.sin(Math.PI * clamp(phase / .485)) ** 2 * .115
  }
}
