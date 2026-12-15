// oia-book/project/src/fibers.js
import * as T2 from "three";

// oia-book/project/src/model.js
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
var box = new T.BoxGeometry(1, 1, 1);
var sphere = new T.SphereGeometry(1, 16, 10);
var stone = new T.IcosahedronGeometry(1, 0);
var shaft = new T.CylinderGeometry(1, 1, 1, 10);
var identity = new T.Quaternion();
var up = V(0, 1, 0);

// oia-book/project/src/fibers.js
var { sin, cos, abs, PI } = Math;
function fibers(head, color) {
  const rand = rng(1618), j = () => rand() * 2 - 1;
  const guides = [], add = (pts, r, phase, bias, mobility) => guides.push({ pts, r, phase, bias, mobility });
  for (let i = 0; i < 4200; i++) {
    const a = PI * (rand() * 1.19 - 0.595), x = Math.sin(a), z = -Math.cos(a);
    const stray = i < 115, b = 0.92 + rand() * 0.13, loose = stray ? rand() : 0;
    const phase = a * 1.7 + 0.18 * j() + 0.1 * sin(11 * a), w = 0.107 * b * x;
    const L = 0.199 + 0.019 * cos(a * 6) + 0.023 * j() + 0.028 * rand() - 0.044 * loose;
    const drift = 0.035 + 0.018 * cos(a * 5) + 8e-3 * j() + 0.045 * loose;
    const pts = [
      [0.037 * x, 0.11, -0.024 + 0.052 * z],
      [0.082 * x * b, 0.063, -0.027 + 0.098 * z * b],
      [w, 3e-3, -0.026 + z * b * 0.108],
      [w * 1.047, -0.089, -0.049 + z * 0.083]
    ];
    const trem = j() * 6.2;
    for (let k = 1; k <= 15; k++) {
      const t = k / 15;
      pts.push([
        w * (1 + 0.48 * t) - drift * t ** 1.54 + 0.022 * t * sin(11 * t + phase) + (3e-3 + 0.022 * loose) * sin(t * 16 + trem) * t,
        -0.079 - L * t + 0.042 * t * t * t + 0.083 * loose * t * t,
        -0.049 + z * 0.083 - 0.126 * Math.min(1, t * 3.65) + 0.031 * t * sin(13 * t + phase + 1.4) + t * j() * 6e-4
      ]);
    }
    add(pts, stray ? 104e-6 : 15e-5 + rand() * 59e-6, phase, 0.15 * sin(a * 33) + 0.29 * j() + 0.34 * loose, 0.83 + 0.11 * j() + 0.64 * loose);
  }
  for (let i = 0; i < 49; i++) {
    const side = i < 24 || i >= 38 && i < 43 ? -1 : 1, front = i >= 38, z0 = front ? 4e-3 : -0.016 - rand() * 0.077;
    const phase = rand() * 4 - 0.83, L = front ? 0.128 + rand() * 0.098 : 0.225 + rand() * 0.085, depth = rand();
    const drift = front ? 8e-3 : -side * (0.014 + rand() * 0.052) + 0.018 * (1 - depth);
    const g = j(), bulge = 0.023 + j() * 0.014;
    for (let m = 0; m < (front ? 112 : 51); m++) {
      const x0 = side * (0.093 + j() * 0.01), depth0 = 5e-3 * j(), dx = 4e-3 * j(), stray = rand() < 0.073 ? rand() : 0;
      const pts = [[x0 * 0.72, 0.096, -8e-3], [x0 * 1.052, 0.031, z0 + depth0], [x0 * 1.109, -0.052, z0 + depth0]];
      const end = 0.928 + 0.072 * j();
      for (let k = 1; k <= 16; k++) {
        const t = end * k / 16;
        if (front) pts.push([
          x0 * 1.095 + side * (0.025 * sin(t * 9 + phase * 0.42) + 0.043 * t + 0.025 * g) * sin(t * 2.04) + dx * t - 0.014 * t * t,
          -0.052 - L * t,
          0.012 + depth0 + 0.128 * Math.min(t * L / 0.156, 1) + 8e-3 * t * cos(t * 6 + phase)
        ]);
        else pts.push([
          x0 - drift * (0.27 * t + 0.93 * t ** 1.25) + bulge * t * sin(t * 10 + phase * 1.64) + dx * t - 0.088 * stray * t,
          -0.052 - L * t + 0.074 * t ** 3 + 0.057 * stray * t * t,
          z0 - 0.072 * Math.min(t * 4, 1) - 0.031 * t + 0.016 * sin(10 * t + phase) * t + depth0
        ]);
      }
      add(pts, front ? 112e-6 : 113e-6 + 47e-6 * rand(), phase + 0.13 * j(), 0.31 * g + 0.35 * j(), front ? 0.38 : 0.98 + 0.36 * stray + 0.059 * j());
    }
  }
  for (let i = 0; i < 1630; i++) {
    const s = i % 3 === 0 ? 1 : -1, t = rand(), loose = rand() < 0.07 ? rand() : 0, dx = 0.081 * s;
    let layer = 0.029 * rand(), start = 0.022 + 3e-3 * j(), wave = 8e-3 * j(), end = 0.023 + 0.064 * t;
    const tail = (0.016 + 0.162 * (1 - t) ** 1.8 + 0.035 * j()) * (0.53 + rand() * 0.8);
    const pts = [
      [start, 0.129 + layer, 0.018 + t * 0.049],
      [start + 0.021 * s, 0.106 - 0.05 * t + layer, 0.065 + 0.022 * t],
      [start * 0.486 + dx * 0.61, 0.102 - 0.078 * t + layer, 0.07 + t * 0.012 + wave],
      [dx * 0.97, 0.061 - 0.059 * t + layer, 0.037 + 0.015 * t + wave],
      [dx * (1.1 + 0.08 * loose), -0.022 + 0.042 * t, 8e-3 + 0.012 * t + wave],
      [dx * (1.04 + 0.061 * sin(t * 18)) - 7e-3 * loose, -0.025 - Math.max(9e-3, tail), 0.031 + wave + 9e-3 * loose]
    ];
    add(pts, 112e-6 + rand() * 43e-6, s * 0.92 + t * 3, 0.17 * cos(t * 43) + 0.24 * j(), 0.03 + 0.09 * loose);
  }
  for (let i = 0; i < 270; i++) {
    let t = rand(), s = i % 4 === 0 ? 1 : -1;
    add([
      [0.022 + 9e-3 * j(), 0.134, 0.043],
      [0.022 + 6e-3 * j(), 0.086, 0.079],
      [0.018 + 0.015 * t * s, 0.057, 0.093 + 3e-3 * j()],
      [0.015 + (9e-3 + 0.032 * t) * s, 0.028 + 9e-3 * t, 0.088 - 0.012 * t],
      [0.01 + (0.021 + 0.039 * t) * s, 8e-3 + 0.013 * j() + 7e-3 * t, 0.088 - 0.02 * t]
    ], 85e-6 + rand() * 36e-6, t, 0.31 * j(), 0.035);
  }
  const geo = new T2.BufferGeometry(), pos = [], tangent = [], meta = [], info = [], indices = [];
  guides.sort((a, b) => a.pts[2][2] - b.pts[2][2]);
  for (const { pts, r, phase, bias, mobility } of guides) {
    const curve = new T2.CatmullRomCurve3(pts.map((p) => V(...p)));
    const n = pts.length > 10 ? 34 : 19, path = curve.getPoints(n);
    for (let i = 0; i <= n; i++) {
      const u = i / n, k = pos.length / 3, point = path[i];
      const dir = V().subVectors(path[Math.min(n, i + 1)], path[Math.max(0, i - 1)]).normalize();
      for (const side of [-1, 1]) {
        pos.push(...point.toArray());
        tangent.push(...dir.toArray());
        meta.push(u, side, r * (1 - 0.985 * u ** 11), bias);
        info.push(phase, mobility);
      }
      if (i > 0) indices.push(k - 2, k - 1, k, k - 1, k + 1, k);
    }
  }
  for (const [name, data, n] of [["position", pos, 3], ["along", tangent, 3], ["meta", meta, 4], ["info", info, 2]])
    geo.setAttribute(name, new T2.Float32BufferAttribute(data, n));
  geo.setIndex(indices);
  const uniforms = { tone: { value: new T2.Color(color) }, turn: { value: new T2.Matrix4() }, clock: { value: 0 }, height: { value: 1600 } };
  const mat = new T2.ShaderMaterial({
    uniforms,
    side: T2.DoubleSide,
    transparent: true,
    forceSinglePass: true,
    depthWrite: false,
    vertexShader: `
   attribute vec3 along;attribute vec4 meta;attribute vec2 info;
   uniform mat4 turn;uniform vec3 tone;uniform float height,clock;
   varying float U,coverage;varying vec3 rgb;
   void main(){
     float t=meta.x,phase=info.x,lag=clock*3.-1.72*t+phase*.21;
     float gust=.48+.32*sin(lag)+.128*sin(clock*5.-t*3.3+.77*phase)+.069*sin(clock*8.-t*8.+phase);
     float k=smoothstep(.061,.281,-position.y);
     vec3 p=position,dir=along;
     float flex=t*(.351+.649*t)*info.y;
     p+=flex*vec3(-.059*gust,.019*gust,.009*sin(lag-.55));
     p=mix(p,mat3(turn)*p,k);dir=mix(dir,mat3(turn)*dir,k);
     vec4 eye=modelViewMatrix*vec4(p,1.);
     vec3 tangent=normalize(mat3(modelViewMatrix)*dir);
     vec2 side=normalize(vec2(-tangent.y,tangent.x)+vec2(.0001,0.));
     float unit=length(modelMatrix[0].xyz);
     float px=2.*max(1.,-eye.z*abs(projectionMatrix[2][3]))/(height*projectionMatrix[1][1]);
     float w=meta.z*unit,r=max(w,.68*px);
     eye.xy+=meta.y*r*side;
     U=meta.y;coverage=w/r;
     float shimmer=dot(tangent,normalize(vec3(-.26,.22,1.)))+.076*meta.w;
     float band=exp(-shimmer*shimmer*21.);
     float shade=.39+meta.w*.73+.31*t+.43*band+.083*sin(phase*4.);
     rgb=tone*max(.054,shade*.67)+mix(vec3(.027,.028,.033),vec3(.092,.075,.054),min(1.,length(tone)*2.))*band*(.71+.5*meta.w);
     gl_Position=projectionMatrix*eye;
   }`,
    fragmentShader: `
 varying float U,coverage;varying vec3 rgb;
 void main(){gl_FragColor=vec4(rgb,coverage*(1.-smoothstep(.48,1.,abs(U))));
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`
  });
  const bundle = new T2.Mesh(geo, mat), parent = new T2.Group();
  head.add(parent);
  parent.add(bundle);
  bundle.name = "fibers";
  bundle.userData.strands = guides.length;
  bundle.renderOrder = 4;
  bundle.frustumCulled = false;
  const viewport = new T2.Vector4();
  bundle.onBeforeRender = (r) => {
    r.getCurrentViewport(viewport);
    uniforms.height.value = viewport.w;
  };
  return (q) => {
    uniforms.turn.value.makeRotationFromQuaternion(head.quaternion).invert();
    uniforms.clock.value = q * tau;
  };
}
export {
  fibers
};
