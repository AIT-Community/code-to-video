// threejs-living-book/assets/book/src/birds.js
import * as T8 from "three";

// threejs-living-book/assets/book/src/model.js
import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
var V = (x, y, z) => new T.Vector3(x, y, z);
var tau = Math.PI * 2;
function rng(seed) {
  return () => {
    seed = Math.imul(1664525, seed) + 1013904223 >>> 0;
    return seed / 4294967296;
  };
}
var standard = (color, options = {}) => new T.MeshStandardMaterial({ color, roughness: 0.78, ...options });
var box = new T.BoxGeometry(1, 1, 1);
var sphere = new T.SphereGeometry(1, 16, 10);
var stone = new T.IcosahedronGeometry(1, 0);
var shaft = new T.CylinderGeometry(1, 1, 1, 10);
var identity = new T.Quaternion();
var up = V(0, 1, 0);
function place(parent, geom, mat, x, y, z, sx = 1, sy = sx, sz = sx, rot = null) {
  const o = new T.Mesh(geom, mat);
  o.position.set(x, y, z);
  o.scale.set(sx, sy, sz);
  if (rot) o.rotation.set(...rot);
  o.castShadow = !mat.transparent;
  o.receiveShadow = true;
  parent.add(o);
  return o;
}
function wire(parent, points, r, mat, steps = Math.max(8, points.length * 2)) {
  const path = new T.CatmullRomCurve3(points);
  return place(parent, new T.TubeGeometry(path, steps, r, 6, false), mat, 0, 0, 0);
}
function bake(group2) {
  const batches = /* @__PURE__ */ new Map();
  for (const o of [...group2.children]) {
    if (!o.isMesh || o.isInstancedMesh) continue;
    o.updateMatrix();
    let g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone();
    g.applyMatrix4(o.matrix);
    for (const a of Object.keys(g.attributes)) if (!["position", "normal", "uv"].includes(a)) g.deleteAttribute(a);
    if (!g.attributes.uv) g.setAttribute("uv", new T.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2));
    if (!batches.has(o.material)) batches.set(o.material, []);
    batches.get(o.material).push(g);
    group2.remove(o);
  }
  for (const [mat, parts] of batches) {
    const merged = mergeGeometries(parts);
    place(group2, merged, mat, 0, 0, 0);
    parts.forEach((p) => p.dispose());
  }
}

// threejs-living-book/assets/book/src/grove.js
import * as T6 from "three";

// threejs-living-book/assets/book/src/leaves.js
import * as T2 from "three";
function blade(serrated = false) {
  const p = [], co = [], idx = [], g = new T2.BufferGeometry(), n = serrated ? 12 : 7;
  for (let k = 0; k <= n; k++) {
    const u = k / n, r = 0.5 * Math.pow(Math.sin(Math.PI * u), 0.78) * (serrated && k % 2 ? 0.82 : 1) + 1e-3;
    p.push(-r, u, 0.34 * u * u, 0, u, 0.32 * u * u + 0.13 * Math.sin(Math.PI * u), r, u, 0.34 * u * u);
    co.push(0.69, 0.8, 0.65, 1, 1, 0.85, 0.75, 0.86, 0.71);
    if (k) {
      const j = (k - 1) * 3;
      idx.push(j, j + 3, j + 1, j + 1, j + 3, j + 4, j + 1, j + 4, j + 2, j + 2, j + 4, j + 5);
    }
  }
  g.setAttribute("position", new T2.Float32BufferAttribute(p, 3));
  g.setAttribute("color", new T2.Float32BufferAttribute(co, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

// threejs-living-book/assets/book/src/reveal.js
import * as T3 from "three";

// threejs-living-book/assets/book/src/land.js
import * as T5 from "three";
import { Reflector } from "three/addons/objects/Reflector.js";

// threejs-living-book/assets/book/src/binding.js
import * as T4 from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

// threejs-living-book/assets/book/src/land.js
var smooth = (a, b, t) => T5.MathUtils.smoothstep(t, a, b);
var mix = T5.MathUtils.lerp;

// threejs-living-book/assets/book/src/grove.js
function twig(parent, pts, r1, r2, mat) {
  const path = new T6.CatmullRomCurve3(pts), segments = pts.length * 3;
  const geom = new T6.TubeGeometry(path, segments, 1, 7, false), p = geom.attributes.position;
  for (let j = 0; j <= segments; j++) {
    const mid = path.getPointAt(j / segments), r = r1 + (r2 - r1) * j / segments;
    for (let k = 0; k < 8; k++) {
      const i = j * 8 + k;
      const q = V(p.getX(i), p.getY(i), p.getZ(i)).sub(mid).multiplyScalar(r).add(mid);
      p.setXYZ(i, q.x, q.y, q.z);
    }
  }
  geom.computeVertexNormals();
  place(parent, geom, mat, 0, 0, 0);
  return path;
}

// threejs-living-book/assets/book/src/kingfisher.js
import * as T7 from "three";
var { sin, cos, abs, pow } = Math;
function group(parent) {
  const g = new T7.Group();
  parent.add(g);
  return g;
}
function plumage(kind) {
  const N = 768, r = rng(99), rgba = new Uint8Array(N * N * 4);
  const blue = 1205624, orange = 12280619, white = 15524548;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const u = x / N, v = y / N, a = abs(2 * v - 1) + 9e-3 * sin(92 * u + 12 * v) + 6e-3 * sin(235 * u - 16 * v) + 7e-3 * sin(418 * v + 226 * u) + 9e-3 * (r() - 0.5);
    let c = blue, dots = false, value = 1;
    if (kind === "head") {
      const line = 0.417 - 0.045 * cos(u * 6);
      dots = a < line;
      c = dots ? 1197912 : a < line + 0.174 ? u < 0.32 + 0.74 * (a - 0.54) ? white : u > 0.66 ? 2635061 : 12084776 : a < 0.715 - 0.039 * u ? 1470854 : white;
      if (a > line - 0.055 && a < line && u > 0.76) c = 12419133;
    } else if (kind === "body") {
      c = a < 0.155 ? 1416913 : a < 0.41 ? blue : orange;
      if (a > 0.69 && u > 0.81 - 0.105 * (a - 0.69)) c = white;
      value += 0.2 * (u - 0.5) + 0.07 * sin(v * 33 + u * 8);
    } else {
      dots = v < 0.44 && u < 0.81;
      c = dots ? 1332842 : v < 0.61 && u < 0.79 ? 1990514 : 2178123;
      const rib = u * 17 % 1;
      if (!dots) {
        value *= 0.88 + 0.22 * rib + 0.2 * (abs(rib - 0.52) < 0.035);
        if (rib > 0.78) c = 2842740;
      }
    }
    const yy = (v + 0.012 * sin(12 * u)) * (kind === "wing" ? 12 : 51);
    const row = Math.floor(yy), xx = u * (kind === "wing" ? 22 : 20) + row * 0.526 + 0.29 * sin(row * 137 + 22 * u);
    const col = Math.floor(xx), h = sin(row * 122 + col * 174);
    const dx = xx - col - 0.5, dy = yy - row - 0.49 + 0.2 * h + 0.24 * dx;
    if (dots && dx * dx * (kind === "wing" ? 26 : 4.4) + dy * dy * (kind === "wing" ? 6 : 21) < 0.3 + 0.38 * h + 0.16 * r())
      c = h > 0.56 ? 5809837 : h > 0 ? 3382182 : 2589594;
    value += 0.052 * sin(2170 * v + 63 * u + 6 * sin(21 * u + v * 9));
    const barb = sin((dy * 5 - 0.52 * dx + 0.21 * h) * tau);
    value *= 0.94 + r() * 0.12 + 0.086 * h + 0.055 * sin((dx + dy * dy) * tau) + 0.067 * barb;
    if (kind === "body" && a > 0.5) value += 0.1 * sin(a * 4 - 1) + 0.11 * (u - 0.45);
    const buff = kind === "body" && c === orange ? 0.42 * smooth(0.64, 0.98, a) + 0.11 * (0.5 + 0.5 * h) : 0;
    value += 0.07 * sin((63 * v + 2.4 * u + 0.22 * sin(27 * u + v * 7)) * tau);
    const offset = 4 * (y * N + x);
    for (let j = 0; j < 3; j++) rgba[offset + j] = Math.min(255, mix(c >> 16 - j * 8 & 255, [235, 171, 99][j], buff) * value);
    rgba[offset + 3] = 255;
  }
  const tex = new T7.DataTexture(rgba, N, N);
  tex.generateMipmaps = true;
  tex.minFilter = T7.LinearMipmapLinearFilter;
  tex.magFilter = T7.LinearFilter;
  tex.colorSpace = T7.SRGBColorSpace;
  tex.anisotropy = 4;
  tex.needsUpdate = true;
  return standard(16777215, { map: tex, bumpMap: tex, bumpScale: 32e-5, side: T7.DoubleSide, roughness: 0.84 });
}
function grid(n, m) {
  const g = new T7.PlaneGeometry(1, 1, n, m);
  const uv = g.attributes.uv, p = g.attributes.position;
  g.fill = (fn) => {
    for (let i = 0; i < uv.count; i++) fn(uv.getX(i), uv.getY(i), p, i);
    p.needsUpdate = true;
    g.computeVertexNormals();
  };
  return g;
}
function loft(parent, rows, mat, n = 38, m = 36) {
  const shape = new T7.CatmullRomCurve3(rows.map(([z, y, w]) => V(z, y, w)), false, "catmullrom");
  const height = new T7.CatmullRomCurve3(rows.map(([z, y, w, h]) => V(z, y, h)), false, "catmullrom");
  const g = grid(n, m);
  g.fill((u, v, p, i) => {
    const a = tau * (v - 0.5), q = shape.getPoint(u);
    p.setXYZ(i, q.z * sin(a), q.y + height.getPoint(u).z * cos(a), q.x);
    g.attributes.uv.setX(i, (q.x - rows[0][0]) / (rows.at(-1)[0] - rows[0][0]));
  });
  if (mat.map) {
    const rand = rng(837), p = [], uv = [], ix = [];
    for (let k = 0; k < 2100; k++) {
      const u0 = 0.18 + 0.69 * rand(), v0 = 0.013 + 0.974 * rand(), start = p.length / 3;
      const len = 0.044 + 0.06 * rand(), width = 3e-3 + 5e-3 * rand();
      const lift = 52e-5 + 216e-5 * rand(), lean = (v0 - 0.5) * 0.028 + 7e-3 * (rand() - 0.5);
      for (let j = 0; j <= 3; j++) {
        const t = j / 3, u = u0 - len * t;
        const q = shape.getPoint(u), hh = height.getPoint(u).z;
        for (let i = -1; i <= 1; i++) {
          const v = v0 + width * i * (1 - 0.91 * t * t) + lean * t, ang = tau * (v - 0.5);
          const off = lift * t - 42e-5 * (1 - t) - 26e-5 * abs(i) * (1 - t);
          p.push((q.z + off) * sin(ang), q.y + (hh + off) * cos(ang), q.x);
          uv.push((q.x - rows[0][0]) / (rows.at(-1)[0] - rows[0][0]) + 0.021 * t, v);
          if (j && i > -1) {
            const n2 = start + j * 3 + i + 1;
            ix.push(n2 - 4, n2 - 3, n2, n2 - 4, n2, n2 - 1);
          }
        }
      }
    }
    const fuzz = new T7.BufferGeometry();
    fuzz.setIndex(ix);
    fuzz.setAttribute("position", new T7.Float32BufferAttribute(p, 3));
    fuzz.setAttribute("uv", new T7.Float32BufferAttribute(uv, 2));
    fuzz.computeVertexNormals();
    place(parent, fuzz, mat, 0, 0, 0);
  }
  return place(parent, g, mat, 0, 0, 0);
}
function wing(body, s, mat) {
  const g = new T7.BufferGeometry(), marks = [], idx = [], uv = [], col = [], random = rng(831);
  function sheet(n, m, at) {
    const start = marks.length;
    for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) {
      const [u, v, h, c] = at(i / n, j / m);
      marks.push([u, v, h]);
      uv.push(u, v);
      col.push(c, c, c);
      if (i && j) {
        const k = start + j * (n + 1) + i;
        idx.push(k - n - 2, k - n - 1, k, k - n - 2, k, k - 1);
      }
    }
  }
  sheet(34, 8, (u, v) => [u, v * 0.78, 0, 1]);
  for (const [count, base, end, layer] of [[17, 0.2, 1, 1], [19, 0.14, 0.62, 2], [22, 0.04, 0.39, 3], [26, 0.012, 0.21, 4]]) {
    for (let j = 0; j < count; j++) {
      const center = (j + 0.52) / count, length = end - base + random() * 0.035 - 0.016;
      const shade = 0.84 + 0.24 * random();
      sheet(6, 8, (across, t) => {
        const b = 2 * across - 1, w = 0.68 - 0.25 * t ** 9;
        const u = T7.MathUtils.clamp(center + b * w / count, 1e-4, 0.9999);
        const v = base + length * t - 0.036 * b * b * t ** 5;
        const h = layer * 74e-5 + 55e-5 * t + 36e-5 * b + 38e-5 * (1 - b * b);
        const edge = b < -0.9 ? 0.71 : b > 0.9 ? 1.24 : b === 0 ? 1.085 : 1;
        return [u, v, h, shade * edge * (1 - 0.17 * t ** 10)];
      });
    }
  }
  const pos = new T7.Float32BufferAttribute(new Float32Array(marks.length * 3), 3);
  g.setIndex(idx);
  g.setAttribute("position", pos);
  g.setAttribute("uv", new T7.Float32BufferAttribute(uv, 2));
  g.setAttribute("color", new T7.Float32BufferAttribute(col, 3));
  mat.vertexColors = true;
  const o = place(body, g, mat, 0, 0, 0);
  o.frustumCulled = false;
  o.receiveShadow = false;
  const rest = marks.map(([u, v, h]) => {
    const arch = pow(Math.max(0, sin(Math.PI * u)), 0.64);
    const lead = 0.027 + 0.024 * arch - 0.173 * u ** 3.6;
    const trail = -0.101 - 0.045 * u - 0.025 * arch;
    const z = mix(lead, trail, v);
    const r = 0.068 * Math.sqrt(Math.max(0.045, 1 - ((z + 6e-3) / 0.154) ** 2));
    const a = 0.46 + 1.9 * u - 0.52 * v * u;
    const edge = 4e-3 * sin(Math.PI * v) - 0.011 * (1 - v) ** 8;
    return [(r + h + edge) * sin(a), 2e-3 + (r * 0.91 + h + edge) * cos(a), z, arch];
  });
  let tucked = false;
  return (open, angle, flex, hand = 0) => {
    if (open === 0 && tucked) return;
    tucked = open === 0;
    for (let i = 0; i < marks.length; i++) {
      const [u, v, h] = marks[i], [fx, fy, fz, arch] = rest[i];
      if (tucked) {
        pos.setXYZ(i, s * fx, fy, fz);
        continue;
      }
      const hinge = smooth(0.23, 0.89, u), a = angle + 0.69 * hinge * flex;
      const extend = Math.max(0, open - hand * hinge * 0.75);
      const span = 0.3 * u * (1 - 0.12 * hinge * Math.max(0, flex));
      const chord = (0.097 + 0.043 * arch) * (1 - 0.92 * pow(u, 3.9));
      const camber = 0.014 * sin(v * Math.PI) - 0.02 * v + 0.035 * v * flex * arch + h;
      const x = 0.034 + span * cos(a) - camber * sin(a);
      const y = 0.021 + span * sin(a) + camber * cos(a);
      const z = 0.048 + 0.034 * arch - 0.125 * u * u - chord * v;
      const arc = sin(Math.PI * extend) * hinge;
      pos.setXYZ(
        i,
        s * (mix(fx, x, extend) + 0.012 * arc),
        mix(fy, y, extend) + 0.014 * arc,
        mix(fz, z, extend) - 0.068 * arc
      );
    }
    pos.needsUpdate = true;
    g.computeVertexNormals();
    g.computeBoundingSphere();
  };
}
function kingfisher(actor) {
  const body = group(actor), head = group(body), feet = group(actor);
  const black = standard(2828839, { side: T7.DoubleSide, roughness: 0.46 });
  const eye = standard(592654, { roughness: 0.13 }), iris = standard(6439207);
  const red = standard(11817255), tail = standard(1532549, { side: T7.DoubleSide });
  loft(body, [
    [-0.144, 0, 0, 0],
    [-0.113, 4e-3, 0.031, 0.026],
    [-0.062, 0, 0.052, 0.049],
    [3e-3, 0, 0.063, 0.067],
    [0.053, 9e-3, 0.055, 0.062],
    [0.088, 0.021, 0.037, 0.039],
    [0.104, 0.026, 0, 0]
  ], plumage("body"));
  head.position.set(0, 0.024, 0.063);
  loft(head, [
    [-0.087, -3e-3, 0, 0],
    [-0.057, 9e-3, 0.041, 0.041],
    [-0.018, 0.017, 0.054, 0.047],
    [0.026, 0.019, 0.052, 0.046],
    [0.056, 0.015, 0.04, 0.034],
    [0.081, 0.01, 0.021, 0.019],
    [0.092, 9e-3, 0, 0]
  ], plumage("head"));
  loft(head, [[0.052, 0.019, 0.027, 0.014], [0.09, 0.016, 0.017, 0.011], [0.16, 0.012, 8e-3, 5e-3], [0.216, 8e-3, 0, 0]], black, 18, 8);
  loft(head, [[0.055, 1e-3, 0.023, 0.012], [0.088, 3e-3, 0.016, 8e-3], [0.17, 6e-3, 6e-3, 4e-3], [0.213, 8e-3, 0, 0]], black, 18, 8);
  for (let j = -3; j <= 3; j++) {
    const f = loft(body, [[-0.186, 0, 0, 0], [-0.178, 0, 0.01, 3e-3], [-0.12, 2e-3, 0.011, 4e-3], [-0.086, 6e-3, 0, 0]], tail, 12, 10);
    f.rotation.y = -j * 0.057;
    f.rotation.x = -0.062 + 0.02 * j;
    f.position.set(0, -abs(j) * 1e-3, abs(j) * 2e-3);
  }
  const mark = standard(16772552), lids = [];
  for (const s of [-1, 1]) {
    const socket = group(head);
    lids.push(socket);
    socket.position.set(0.046 * s, 0.023, 0.038);
    place(socket, sphere, iris, 0, 0, 0, 55e-4, 88e-4, 0.0102);
    place(socket, sphere, eye, 14e-4 * s, 0, 0, 55e-4, 78e-4, 89e-4);
    place(socket, sphere, mark, 64e-4 * s, 2e-3, 2e-3, 9e-4);
    place(head, sphere, eye, 0.016 * s, 0.019, 0.092, 8e-4, 12e-4, 4e-3);
    bake(socket);
    const x = s * 0.022;
    wire(feet, [V(x, -0.028, -0.022), V(x, -0.077, -0.015), V(x, -0.088, 0)], 35e-4, red);
    for (const j of [-1, 0, 1, 2]) {
      const d = j === 2 ? -1 : 1, tx = x + (d === 1 ? 5e-3 * j : 0);
      wire(feet, [V(x, -0.087, 0), V(tx, -0.09, d * 0.012), V(tx, -0.101, d * 0.017)], 19e-4, red);
      wire(feet, [V(tx, -0.1, d * 0.017), V(tx, -0.106, d * 0.016), V(tx, -0.11, d * 0.012)], 1e-3, black);
    }
  }
  bake(body);
  bake(head);
  bake(feet);
  const mat = plumage("wing"), wings = [wing(body, -1, mat), wing(body, 1, mat)];
  return { body, head, feet, wings, blink: (t) => lids.forEach((o) => o.scale.y = 1 - 0.96 * t) };
}

// threejs-living-book/assets/book/src/birds.js
var { sin: sin2, cos: cos2, exp } = Math;
var gate = (a, b, c, d, t) => smooth(a, b, t) * (1 - smooth(c, d, t));
function route(rows) {
  const pts = rows.map(([t, ...p]) => V(...p)), last = pts.length - 1;
  const speeds = pts.map((_, i) => {
    if (!i || i === last) return V(0, 0, 0);
    return pts[i + 1].clone().sub(pts[i - 1]).divideScalar(rows[i + 1][0] - rows[i - 1][0]);
  });
  return (t) => {
    let i = 0;
    while (i < last - 1 && t > rows[i + 1][0]) i++;
    const dt = rows[i + 1][0] - rows[i][0], u = T8.MathUtils.clamp((t - rows[i][0]) / dt, 0, 1);
    return pts[i].clone().lerp(pts[i + 1], u * u * (3 - 2 * u)).addScaledVector(speeds[i], dt * u * (1 - u) ** 2).addScaledVector(speeds[i + 1], -dt * u * u * (1 - u));
  };
}
function songbird(ctx) {
  const { root, cfg, uniforms } = ctx;
  const sprig = new T8.Group(), actor = new T8.Group();
  root.add(sprig, actor);
  const scale = cfg.birdSize ?? 1;
  actor.scale.setScalar(scale);
  const bark = standard(6309426, { normalMap: ctx.assets.normal, normalScale: new T8.Vector2(0.48, 0.48) }), leaf = standard(7311685, { side: T8.DoubleSide });
  sprig.position.set(-2.07, 0.148, 1.17);
  const joint = V(0.57, 0.41, -0.31);
  twig(sprig, [
    V(0, 0, 0),
    V(0.16, 0.22, -0.01),
    V(0.45, 0.37, -0.08),
    V(0.54, 0.41, -0.18),
    joint,
    V(0.598, 0.41, -0.43),
    V(0.68, 0.405, -0.66)
  ], 0.044 * scale, 5e-3 * scale, bark);
  for (const [x, y, z, s] of [[0.16, 0.22, -0.01, -1], [0.365, 0.336, -0.052, -1], [0.64, 0.406, -0.56, 1]]) {
    const end = V(x + 0.11 * s, y + (s > 0 ? 0.012 : 0.08), z + 0.04);
    twig(sprig, [V(x, y, z), V(x + 0.05 * s, y + 0.022, z + 0.023), end], 9e-3, 2e-3, bark);
    for (const k of [-1, 1]) place(sprig, blade(), leaf, ...end.toArray(), 0.025, 0.063, 0.029, [0.43, k * 0.55, -1.1 * k]);
  }
  bake(sprig);
  const { body, head, feet, wings, blink } = kingfisher(actor), base = joint.clone().add(V(0, 0.103 * scale, 0));
  const rest = base.clone().add(sprig.position).toArray();
  const lift = 2.5, land = 10.4;
  const flight = route([[lift, ...rest], ...cfg.flight ? cfg.flight.map((p, i) => [lift + (land - lift) * (i + 1) / (1 + cfg.flight.length), ...p]) : [
    [2.83, -1.33, 0.73, 0.88],
    [3.44, -0.95, 0.378, 0.699],
    [3.75, -0.74, 0.276, 0.616],
    [4.12, -0.48, 0.258, 0.582],
    [5.13, 0.2, 0.266, 0.6],
    [5.52, 0.47, 0.31, 0.657],
    [5.99, 0.86, 0.65, 0.858],
    [6.75, 1.65, 1.17, 1.13],
    [7.18, 1.75, 1.55, 1.49],
    [7.74, 1.1, 1.75, 1.65],
    [8.9, -1.8, 1.67, 1.62],
    [9.4, -2.49, 1.13, 1.2],
    [9.82, -2, 0.834, 0.86],
    [10.18, -1.6, 0.708, 0.84]
  ], [land, ...rest]]);
  const start = 7.8;
  const entry = route([
    [start, -5.8, 1.3, 1.05],
    [8.86, -3.39, 1.21, 1.33],
    [9.76, -2.04, 0.889, 0.85],
    [10.18, -1.6, 0.708, 0.84],
    [land, ...rest]
  ]);
  const yaw = 1.345, up2 = V(0, 1, 0), basis = new T8.Matrix4(), orientation = new T8.Quaternion();
  const relax = (t) => exp(-4.1 * t) * sin2(14 * t) * (1 - smooth(0.7, 0.94, t));
  return (rise, q) => {
    const arriving = rise < 1, t = arriving ? land + (rise - (cfg.reveal ? 0.905 : 0.83)) * (cfg.reveal ? 11.25 : 6) : 16 * q;
    const airborne = arriving ? 1 - smooth(9.96, land, t) : gate(lift, 2.89, 9.96, land, t);
    const open = arriving ? 1 : smooth(2.29, 2.67, t);
    const loaded = t < lift ? 1 : t < land ? 1 - smooth(lift, lift + 0.16, t) : smooth(land, land + 0.1, t);
    const kick = t >= land ? -0.061 * relax(t - land) : t > lift ? 0.019 * relax(t - lift) : 0;
    const growth = smooth(0.4, 0.78, rise);
    sprig.visible = growth > 1e-4;
    sprig.scale.setScalar(Math.max(1e-4, growth));
    sprig.rotation.z = -0.017 * loaded + kick;
    sprig.updateMatrix();
    actor.visible = !arriving || t >= start;
    const path = arriving ? entry : flight, pos = path(t);
    pos.y -= (1 - scale) * 0.079 * gate(3.29, 3.77, 5.29, 5.71, t);
    actor.position.copy(pos).addScaledVector(base.clone().applyMatrix4(sprig.matrix).sub(V(...rest)), 1 - airborne);
    actor.quaternion.copy(sprig.quaternion).multiply(orientation.setFromAxisAngle(up2, yaw));
    if (airborne > 1e-4) {
      const span = 0.048 + (arriving ? 0 : 0.19 * gate(8.8, 9.19, 9.55, 9.91, t));
      const dir = path(t + span).sub(path(t - span)).normalize();
      dir.y *= 0.63;
      dir.normalize();
      const side = up2.clone().cross(dir).normalize();
      orientation.setFromRotationMatrix(basis.makeBasis(side, dir.clone().cross(side), dir));
      actor.quaternion.slerp(orientation, airborne);
      actor.rotateZ(airborne * (arriving ? 0.06 * sin2(6 * t) : 0.54 * gate(6.4, 6.95, 7.35, 7.92, t) + 0.51 * gate(9, 9.46, 9.68, 10, t)));
    }
    const crouch = gate(2.12, 2.39, 2.48, 2.76, t) + gate(10.39, 10.48, 10.53, 10.86, t);
    const brake = gate(9.82, 10.13, 10.31, 10.48, t);
    body.position.y = -0.014 * crouch + 15e-4 * (1 - airborne) * sin2(q * tau * 7);
    body.rotation.x = mix(-0.62, -0.018, airborne) + 0.19 * crouch - 0.48 * brake * airborne;
    feet.position.set(0, 0.066 * airborne, -0.043 * airborne);
    const gaze = (1 - airborne) * (arriving ? smooth(10.5, 11.32, t) : 1);
    head.rotation.set(
      -body.rotation.x * 0.92 + 0.05 + 0.19 * gaze * gate(0.65, 0.93, 1.49, 1.79, 16 * q),
      gaze * (-0.24 * gate(11.9, 12.2, 13, 13.25, 16 * q) + 0.12 * gate(13.61, 13.79, 14.48, 14.95, 16 * q)),
      0
    );
    const burst = gate(2.35, 2.58, 3.03, 3.37, t) + gate(5.6, 5.92, 6.54, 6.88, t) + 0.72 * gate(7.62, 7.78, 8.12, 8.36, t) + 0.79 * gate(9.42, 9.7, 10.17, 10.41, t);
    const cycle = tau * (4.18 * t + 0.09 * sin2(4 * t));
    const sweep = 0.12 + 0.052 * sin2(t * 4.8) + 0.4 * brake + 0.52 * gate(2.31, 2.46, 2.65, 2.81, t) + burst * (1.06 * sin2(cycle) + 0.098 * sin2(cycle * 2));
    const flex = -0.61 * burst * cos2(cycle);
    wings.forEach((fn, i) => {
      const local = t - i * 0.042, hand = smooth(10.27, 10.69, local);
      const tuck = 0.7 * smooth(10.36, 10.72, local) + 0.3 * smooth(10.6, 11.03, local);
      const seat = 0.032 * gate(11.02, 11.09, 11.12, 11.28, local);
      fn(
        open * (1 - tuck) + seat,
        sweep + 0.3 * gate(10.38, 10.54, 10.57, 10.81, local),
        flex,
        Math.max(0, hand - tuck)
      );
    });
    blink(gate(11.44, 11.49, 11.51, 11.565, t) + gate(13.16, 13.2, 13.22, 13.28, t));
    uniforms.skim?.value.set(pos.x, pos.z, airborne * (1 - smooth(0.3, 0.4, pos.y)));
  };
}
export {
  kingfisher,
  songbird
};
