// threejs-living-book/assets/book/src/grove.js
import * as T6 from "three";

// threejs-living-book/assets/book/src/model.js
import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
var V = (x, y, z) => new T.Vector3(x, y, z);
var tau = Math.PI * 2;
var standard = (color, options = {}) => new T.MeshStandardMaterial({ color, roughness: 0.78, ...options });
var box = new T.BoxGeometry(1, 1, 1);
var sphere = new T.SphereGeometry(1, 16, 10);
var stone = new T.IcosahedronGeometry(1, 0);
var shaft = new T.CylinderGeometry(1, 1, 1, 10);
var identity = new T.Quaternion();
var up = V(0, 1, 0);

// threejs-living-book/assets/book/src/leaves.js
import * as T2 from "three";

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
function sprayLeaf(maple) {
  const g = new T6.BufferGeometry(), xyz = [0, 0.5, 0.17], colors = [1, 0.99, 0.8], idx = [];
  const half = maple ? [[0, 0], [-0.19, 0.14], [-0.46, 0.2], [-0.25, 0.32], [-0.58, 0.54], [-0.26, 0.49], [-0.36, 0.81], [-0.12, 0.64], [0, 1]] : [[0, 0], [-0.4, 0.26], [-0.46, 0.46], [-0.28, 0.68], [0, 1]];
  const contour = half.concat(half.slice(1, -1).reverse().map(([x, y]) => [-x, y]));
  contour.forEach(([x, y], i) => {
    xyz.push(x, y, 0.27 * y * y);
    colors.push(0.89, 0.91, 0.8);
    idx.push(0, i + 1, 1 + (i + 1) % contour.length);
  });
  g.setIndex(idx);
  g.setAttribute("position", new T6.Float32BufferAttribute(xyz, 3));
  g.setAttribute("color", new T6.Float32BufferAttribute(colors, 3));
  g.computeVertexNormals();
  return g;
}
function drift(ctx) {
  const { root, random: r, autumn, uniforms } = ctx;
  const leaf = sprayLeaf(autumn), m = standard(16777215, { side: T6.DoubleSide });
  if (ctx.cfg.spring) return fallingBlossoms(root, r, m, leaf, uniforms);
  const nt = autumn ? 10 : 7, cloud = new T6.InstancedMesh(leaf, m, nt), sprite = new T6.Object3D();
  cloud.frustumCulled = false;
  root.add(cloud);
  const particles = Array.from({ length: nt }, (_, i) => {
    cloud.setColorAt(i, new T6.Color(autumn ? i % 2 ? "#d45525" : "#e48724" : i % 2 ? "#f0b6cb" : "#f9d5bd"));
    return { at: r(), z: r() * 1.1, start: -2 + r() * 1.04, y: 1.47 + 0.75 * r(), dx: 0.38 + r() * 0.68, size: (autumn ? 0.065 : 0.047) * (0.69 + 0.55 * r()) };
  });
  return (rise) => {
    const phase = uniforms.phase.value / tau;
    particles.forEach((pt, i) => {
      const t = (phase * (i % 3 === 0 ? 1 : 2) + pt.at) % 1, swirl = tau * t * 2 + i;
      sprite.position.set(pt.start + t * pt.dx + 0.09 * Math.sin(swirl), 0.17 + pt.y * (1 - t) + 0.041 * Math.cos(swirl), pt.z + 0.11 * Math.sin(swirl * 0.5));
      sprite.rotation.set(swirl * 0.77, swirl * 1.24, swirl);
      sprite.scale.setScalar(pt.size * smooth(0, 0.09, t) * smooth(0, 0.09, 1 - t) * smooth(0.79, 1, rise));
      sprite.updateMatrix();
      cloud.setMatrixAt(i, sprite.matrix);
    });
    cloud.instanceMatrix.needsUpdate = true;
  };
}
function fallingBlossoms(root, r, m, leaf, u) {
  const n = 38, mesh = new T6.InstancedMesh(leaf, m, n), dummy = new T6.Object3D();
  root.add(mesh);
  mesh.frustumCulled = false;
  const pts = Array.from({ length: n }, (_, i) => {
    mesh.setColorAt(i, new T6.Color(["#ffccca", "#ff95b0", "#e9528a", "#ffe0b4"][i % 4]));
    const x = -2.3 + 1.05 * r(), z = -0.44 + 0.81 * r();
    return {
      birth: ((i % 2 ? 9.09 : 0.89) + 0.88 * (x + 2.12) + 0.23 * (z + 0.29) + 0.64 * (r() - 0.5)) / 16,
      life: (3.25 + 1.75 * r()) / 16,
      x,
      y: 1.08 + 0.85 * r(),
      z,
      reach: 1.03 + 1.37 * r(),
      s: 0.046 + 0.028 * r(),
      turn: tau * r()
    };
  });
  return (rise, q) => {
    const strength = Math.min(1.3, Math.max(0, u.wind.value)), fade = smooth(0.84, 1, rise);
    mesh.visible = fade > 0 && strength > 0;
    if (!mesh.visible) return;
    pts.forEach((p, i) => {
      const t = Math.min(1, (q + 1 - p.birth) % 1 / p.life), w = t * tau * 1.74 + p.turn;
      const lift = Math.sin(Math.PI * t), flow = t * (1.62 - 0.62 * t) * strength;
      dummy.position.set(
        p.x + p.reach * flow + 0.16 * lift * Math.sin(w),
        p.y + (0.153 - p.y) * t + 0.17 * lift * Math.cos(w * 0.71),
        p.z + 0.97 * flow + 0.145 * lift * Math.cos(w)
      );
      dummy.rotation.set(w * 0.78, w * 1.18, 2.1 * t + 0.61 * Math.sin(w));
      dummy.scale.setScalar(p.s * smooth(0, 0.1, t) * (1 - smooth(0.88, 1, t)) * fade);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
    });
    mesh.instanceMatrix.needsUpdate = true;
  };
}
export {
  drift
};
