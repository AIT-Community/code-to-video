// threejs-living-book/assets/book/src/reveal.js
import * as T2 from "three";

// threejs-living-book/assets/book/src/model.js
import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
var V = (x, y, z) => new T.Vector3(x, y, z);
var tau = Math.PI * 2;
var standard = (color2, options = {}) => new T.MeshStandardMaterial({ color: color2, roughness: 0.78, ...options });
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

// threejs-living-book/assets/book/src/mountains.js
import * as T3 from "three";
var { sin, cos, abs, floor, min, max } = Math;
var mix = T3.MathUtils.lerp;

// threejs-living-book/assets/book/src/spring.js
import * as T7 from "three";

// threejs-living-book/assets/book/src/land.js
import * as T6 from "three";
import { Reflector } from "three/addons/objects/Reflector.js";

// threejs-living-book/assets/book/src/binding.js
import * as T4 from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

// threejs-living-book/assets/book/src/leaves.js
import * as T5 from "three";

// threejs-living-book/assets/book/src/land.js
var smooth = (a, b, t) => T6.MathUtils.smoothstep(t, a, b);
var mix2 = T6.MathUtils.lerp;

// threejs-living-book/assets/book/src/spring.js
var { sin: sin2, cos: cos2, abs: abs2, pow } = Math;
var color = (c) => new T7.Color(c);
function group(g, x = 0, y = 0, z = 0) {
  const a = new T7.Group();
  g.add(a);
  a.position.set(x, y, z);
  return a;
}
var globe = new T7.SphereGeometry(1, 32, 22);
function ball(g, c, x, y, z, rx, ry = rx, rz = rx, angle = 0) {
  return place(g, globe, c, x, y, z, rx, ry, rz, [0, 0, angle]);
}
function surface(parent, nu, nv, func, mat) {
  const geo = new T7.PlaneGeometry(1, 1, nu, nv), { uv, position } = geo.attributes, colors = [];
  for (let i = 0; i < uv.count; i++) {
    const [p, c] = func(uv.getX(i), uv.getY(i));
    position.setXYZ(i, ...p);
    colors.push(c.r, c.g, c.b);
  }
  geo.setAttribute("color", new T7.Float32BufferAttribute(colors, 3));
  geo.computeVertexNormals();
  return place(parent, geo, mat, 0, 0, 0);
}
function cub(parent, coat, side, sleep) {
  const cream = 16772564, brown = 5254967;
  const paint = standard(16777215, { vertexColors: true, side: T7.DoubleSide, roughness: 1 });
  paint.onBeforeCompile = (s) => {
    s.vertexShader = "varying vec2 coatUV;\n" + s.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\ncoatUV=uv;");
    s.fragmentShader = "varying vec2 coatUV;\n" + s.fragmentShader.replace("#include <color_fragment>", `
      #include <color_fragment>
      vec2 fiber=coatUV*vec2(273.,41.);
      fiber.x+=3.*sin(7.*coatUV.y+6.*coatUV.x);
      float brush=sin(fiber.x*6.+sin(fiber.y*2.));
      float grain=fract(472.1*sin(dot(floor(fiber),vec2(8.75,5.091))));
      diffuseColor.rgb*=1.+(.10*brush+.20*(grain-.5))/(1.+length(fwidth(fiber)));
    `);
  };
  const fur = standard(coat), white = standard(cream), ink = standard(4269617), feet = standard(7685427);
  const shine = standard(16774621), iris = standard(2693401, { roughness: 0.27 });
  const body = group(parent), head = group(parent, 0, sleep ? 0.17 : 0.28, 0.092);
  surface(body, 72, 38, (u, v) => {
    const a = u * tau, b = (v - 0.5) * Math.PI, X = sin2(a) * cos2(b), Y = sin2(b), Z = cos2(a) * cos2(b);
    const c = color(coat).lerp(color(6896425), 0.29 * (1 - smooth(-0.86, 0.43, Y)) + 0.14 * abs2(X));
    c.lerp(color(16766088), 0.112 * smooth(0.36, 1, Y + 0.14 * Z));
    const width = 0.225 * (1 - 0.18 * Z);
    return [[side * (0.069 - 0.027 * Z) + width * X, 0.144 + 0.149 * Y + 0.028 * Z, -0.065 + 0.243 * Z], c];
  }, paint);
  ball(body, white, 0, 0.12, 0.079, 0.143, 0.127, 0.132);
  const eyes = [], ears = [], closed = [];
  surface(head, 108, 52, (u, v) => {
    const a = tau * u, b = Math.PI * (v - 0.5), xy = cos2(b), Y = sin2(b), X = sin2(a) * xy, Z = cos2(a) * xy;
    const cheek = 1 + 0.15 * Math.exp(-((Y + 0.25) ** 2) * 22);
    const nose = 0.075 * Math.exp(-16 * X * X - 9 * (Y + 0.2) ** 2) * Math.max(0, Z);
    const cut = -0.23 + 0.19 * abs2(X) + 0.021 * sin2(56 * X + 13 * Y) + 0.025 * sin2(21 * X);
    const pale = 1 - smooth(cut - 0.04, cut + 0.03, Y);
    const c = color(coat).lerp(color(cream), pale * smooth(-0.42, 0.09, Z));
    c.lerp(color(15833459), 0.32 * Math.exp(-49 * (abs2(X) - 0.56) ** 2 - 65 * (Y + 0.16) ** 2) * Math.max(Z, 0));
    c.multiplyScalar(1 + 0.046 * sin2(Y * 128 + sin2(63 * X)) + 0.029 * cos2(96 * X + 9 * Y));
    return [[0.191 * X * cheek, 0.16 * Y, 0.154 * Z + nose], c];
  }, paint);
  ball(head, ink, 0, -0.027, 0.222, 0.024, 0.015, 0.016);
  ball(head, shine, -7e-3, -0.022, 0.236, 4e-3, 2e-3, 1e-3);
  for (const s of [-1, 1]) {
    const ear = group(head, s * 0.105, 0.087, -0.013);
    ears.push(ear);
    surface(ear, 44, 24, (u, v) => {
      const a = u * tau, t = pow(Math.max(0, 1 - v), 0.73), x = sin2(a), z = cos2(a);
      const core = smooth(0.45, 0.77, z) * smooth(0.075, 0.21, v) * (1 - smooth(0.79, 0.95, v));
      const c = color(coat).lerp(color(brown), smooth(0.72, 0.98, v) * 0.91);
      c.lerp(color(cream), core).lerp(color(14124664), core * smooth(0.75, 0.93, z) * smooth(0.21, 0.39, v));
      return [[0.079 * t * x + s * 0.047 * v, 0.19 * v, 0.051 * t * z - 0.024 * core * z - 0.012 * v], c];
    }, paint);
    ball(body, feet, s * 0.088, 0.04, 0.167, 0.051, 0.049, 0.103);
    for (let j = -1; j <= 1; j++) ball(body, feet, s * 0.088 + 0.023 * j, 0.032, 0.239, 0.017, 0.023, 0.027);
    const eye = group(head, s * 0.077, 4e-3, 0.146);
    eye.rotation.y = s * 0.48;
    eyes.push(eye);
    if (!sleep) {
      const lid = group(head, s * 0.077, 4e-3, 0.15);
      lid.rotation.y = s * 0.48;
      closed.push(lid);
      wire(lid, [V(-0.021, 0, 0), V(0, -6e-3, 4e-3), V(0.021, 1e-3, 1e-3)], 35e-4, ink);
    }
    if (sleep) {
      wire(eye, [V(-0.022, 0, 0), V(0, -6e-3, 3e-3), V(0.024, 1e-3, 1e-3)], 36e-4, ink);
    } else {
      ball(eye, iris, 0, 0, 0, 0.02, 0.023, 0.01);
      ball(eye, shine, -6e-3, 8e-3, 9e-3, 46e-4);
      ball(eye, shine, 6e-3, -8e-3, 9e-3, 2e-3);
    }
    ball(head, white, s * 0.086, 0.044, 0.134, 0.015, 6e-3, 3e-3, s * -0.29);
    wire(head, [V(0, -0.042, 0.219), V(s * 0.011, -0.052, 0.211), V(s * 0.026, -0.048, 0.202)], 17e-4, ink);
    for (let j = 0; j < 3; j++) ball(head, white, s * (0.171 - 0.013 * j), -0.044 - j * 0.019, 0.054, 0.048, 0.017, 0.038, s * (0.27 + j * 0.05));
    bake(eye);
  }
  const path = new T7.CatmullRomCurve3([
    V(0.09 * side, 0.116, -0.284),
    V(0.311 * side, 0.106, -0.201),
    V(0.313 * side, 0.103, 0.08),
    V(0.235 * side, 0.08, 0.208),
    V(0.054 * side, 0.047, 0.274)
  ]);
  surface(body, 60, 28, (u, v) => {
    const pt = path.getPoint(u), d = path.getTangent(u), a = v * tau;
    const w = (0.102 + 2e-3 * sin2(27 * u + 8 * a)) * pow(Math.max(0, sin2(Math.PI * u)), 0.59);
    const contrast = u + 0.024 * cos2(7 * a) + 0.015 * sin2(12 * a);
    const c = color(coat).lerp(color(cream), smooth(0.609, 0.641, contrast));
    return [[pt.x + d.z * w * cos2(a), pt.y + w * sin2(a), pt.z - d.x * w * cos2(a)], c];
  }, paint);
  for (const g of [head, body]) {
    const parts = g.children.filter((o) => o.material === paint);
    parts.forEach((o) => g.remove(o));
    bake(g);
    parts.forEach((o) => g.add(o));
  }
  return (q) => {
    const p = cubPose(q);
    const pulse = sin2(q * tau * (sleep ? 4 : 5) + side * 2);
    body.scale.y = 1 + (sleep ? 0.019 : 0.012) * pulse;
    if (sleep) {
      head.position.set(-4e-3 * p.touch + 0.014 * p.reply, 0.17 + 25e-4 * pulse + 0.025 * p.reply, 0.096 + 0.019 * p.reply);
      head.rotation.set(0.13 - 0.107 * p.reply, 0.12 + 0.169 * p.reply, -0.095 - 0.103 * p.reply);
      ears[1].rotation.z = 0.164 * p.reply;
      return;
    }
    head.position.set(-0.057 * p.touch - 3e-3 * p.rub + 0.017 * p.reply, 0.274 + 0.028 * p.watch - 0.038 * p.touch + 2e-3 * pulse + 0.011 * p.rub + 8e-3 * p.reply, 0.083 + 0.059 * p.touch);
    head.rotation.order = "YXZ";
    head.rotation.set(
      -0.086 - 0.426 * p.watch + 0.177 * p.touch + 0.061 * p.rub,
      -0.25 + p.watch * (p.yaw + 0.25) - 0.31 * p.touch,
      0.065 + 0.122 * p.touch
    );
    ears[1].rotation.z = -0.22 * p.flick;
    ears[1].rotation.x = -0.085 * p.flick;
    for (let i = 0; i < 2; i++) {
      eyes[i].visible = p.lid < 0.86;
      closed[i].visible = !eyes[i].visible;
      eyes[i].scale.y = 1 - 0.94 * p.lid;
      eyes[i].position.y = 4e-3 + 5e-3 * p.watch;
    }
  };
}
function butterflyPoint(q) {
  const a = q * tau;
  return V(1.5 + 0.6 * cos2(a - 2.19) + 0.17 * smooth(0.32, 0.401, q) * (1 - smooth(0.46, 0.541, q)), 1.09 + 0.061 * sin2(3 * a) + 0.018 * cos2(7 * a), 1.14 - 0.17 * cos2(a));
}
function cubPose(q) {
  const watch = smooth(0.328, 0.442, q) * (1 - smooth(0.554, 0.604, q));
  const touch = smooth(0.604, 0.714, q) * (1 - smooth(0.862, 0.967, q));
  const rub = smooth(0.708, 0.75, q) * (1 - smooth(0.75, 0.794, q));
  const flick = smooth(0.496, 0.505, q) * (1 - smooth(0.507, 0.519, q)) - 0.24 * smooth(0.517, 0.523, q) * (1 - smooth(0.525, 0.538, q));
  const target = butterflyPoint(q - 9e-3);
  const yaw = T7.MathUtils.clamp(Math.atan2(target.x - 1.823, target.z - 0.78), -0.52, 0.29);
  const lid = Math.max(smooth(0.654, 0.686, q) * (1 - smooth(0.873, 0.906, q)), Math.exp(-((q - 0.302) ** 2) * 71e3));
  const reply = smooth(0.747, 0.804, q) * (1 - 0.71 * smooth(0.824, 0.872, q) - 0.29 * smooth(0.872, 0.943, q));
  return { watch, touch, rub, flick, yaw, lid, reply };
}
function butterfly(parent) {
  const g = group(parent), wings = [], black = standard(6305077), paint = standard(16777215, { vertexColors: true, side: T7.DoubleSide });
  ball(g, black, 0, 0, 0, 5e-3, 7e-3, 0.044);
  for (const s of [-1, 1]) {
    wire(g, [V(0, 0, 0.035), V(s * 7e-3, 0.013, 0.052), V(s * 0.014, 0.022, 0.063)], 13e-4, black);
    const a = group(g);
    wings.push([a, s]);
    for (const k of [1, -1]) {
      surface(a, 32, 32, (u, v) => {
        const scallop = 1 - 0.019 * cos2(v * 36), d = (k > 0 ? 0.104 : 0.076) * pow(Math.max(0, sin2(v * Math.PI)), 0.59) * scallop;
        const edge = smooth(0.81, 0.88, u), spot = Math.hypot((u - 0.926) * 15, (v * 10 % 1 - 0.5) * 2);
        const c = color(15434767).lerp(color(16768081), u).lerp(color(3283740), edge);
        c.multiplyScalar(1 - 0.31 * pow(0.5 + 0.5 * cos2(v * 44), 19));
        if (spot < 0.56) c.set(16772796);
        return [[s * u * d, 9e-3 * u * v + (k > 0 ? 1e-3 : 0), k * (u * (0.01 + 0.081 * (v - 0.25)) + 0.027 * (v - 0.3))], c];
      }, paint);
    }
  }
  return (q) => {
    const a = tau * q;
    g.position.copy(butterflyPoint(q));
    g.rotation.set(0.22 * cos2(4 * a), -1.35 + 0.48 * cos2(2 * a), 0.27 * sin2(3 * a));
    for (const [w, s] of wings) w.rotation.z = s * (0.62 + 0.71 * sin2(47 * a + 0.71 * sin2(6 * a)));
  };
}
export {
  butterfly,
  butterflyPoint,
  cub,
  cubPose
};
