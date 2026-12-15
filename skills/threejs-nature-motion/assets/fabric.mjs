import {DynamicDrawUsage, Vector3} from 'three';

const {cos, sin, PI} = Math;
const tau = PI * 2;

// Local breeze comes from the sea (+X). Each fabric point receives the
// same breeze at a different phase, delayed toward the free edge.
export function breeze(phase) {
  return .51 + .30 * sin(phase * 3 - .73) + .146 * sin(phase * 2 + 1.1) +
    .05 * sin(phase * 7 + .45);
}

// Rebuild the surface from its resting shape at every timestamp,
// rather than accumulating error across simulation steps or seeking.
export function fabricSurface(mesh, sample) {
  const {position, uv} = mesh.geometry.attributes;
  position.setUsage(DynamicDrawUsage);
  mesh.geometry.attributes.normal.setUsage(DynamicDrawUsage);
  mesh.frustumCulled = false;
  const point = new Vector3();
  return phase => {
    for (let i = 0; i < position.count; i++) {
      sample(point, uv.getX(i), uv.getY(i), phase);
      position.setXYZ(i, point.x, point.y, point.z);
    }
    position.needsUpdate = true;
    mesh.geometry.computeVertexNormals();
  };
}

export function skirtPoint(point, angle, length, edge, phase) {
  const c = cos(angle), s = sin(angle);
  const loose = length * length;
  const exposed = .38 + .62 * Math.max(0, -c);
  const force = breeze(phase - length * .58 - .48 * c);
  const fold = sin(angle * 8 + phase * 3 - length * 4);
  const trim = .049 * cos(14 * angle + 3 * length) + .021 * sin(22 * angle - 5 * length);
  const width = (.129 + .264 * length + .067 * loose + edge) *
    (1 + trim + .040 * sin(7 * angle - length) + loose * .049 * force * fold);
  const push = (.096 + .179 * force) * loose;
  const rise = loose * (exposed * (.043 + .177 * force * force) +
    .034 * sin(4 * angle - .72) + .022 * cos(9 * angle) + .031 * force * fold);

  return point.set(
    width * c - push,
    -.839 * length + rise,
    width * .66 * s - .036 * length + loose * (.032 * force * s + .027 * cos(phase * 3 - c * .61) * exposed)
  );
}

// Tape as a chain with a constant rest length. First center and width are
// pinned at the knot; the pitch and twist grow toward the ends.
export function streamer(mesh, {length, width, side, kind}) {
  const count = 32;
  const centers = Array.from({length:count+1},()=>new Vector3());
  const out = new Vector3(), across = new Vector3(), tangent = new Vector3();
  const arc = length / count;
  const update = fabricSurface(mesh, (p, u, v, a) => {
    const at = Math.min(count-1, Math.floor(v * count)), mix = v * count - at;
    p.copy(centers[at]).lerp(centers[at+1], mix);
    tangent.subVectors(centers[at+1], centers[at]).normalize();
    across.set(-tangent.y,tangent.x,0).normalize()
      .applyAxisAngle(tangent, v * (.2 * side + .69 * sin(3 * a - 5 * v + side)));
    const taper = v > .88 ? 1 - .65 * (v - .88) / .12 : 1;
    p.addScaledVector(across, (u - .5) * width * taper);
  });
  return phase => {
    for (let k = 1; k <= count; k++) {
      const v = (k - .5) / count;
      const force = breeze(phase - .18 - v * 1.04 + side * .19);
      const ripple = sin(3 * phase - 6.7 * v + side * .4);
      const angle = (kind === 'hat' ? .87 : .33) + (.76 - .2 * v) * force +
        .24 * v * ripple + .13 * side;
      out.set(-sin(angle), -cos(angle), (kind === 'hat' ? .18 : .50) +
        v * .19 * cos(3 * phase - v * 4.7 + side));
      centers[k].copy(centers[k-1]).addScaledVector(out.normalize(),arc);
    }
    update(phase);
  };
}
