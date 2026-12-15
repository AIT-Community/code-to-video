import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
export const V = (x,y,z) => new T.Vector3(x,y,z);
export const tau = Math.PI*2;
export function rng(seed) {
  return () => {
    seed = (Math.imul(1664525,seed) + 1013904223) >>> 0;
    return seed / 4294967296;
  };
}
export const standard = (color, options={}) => new T.MeshStandardMaterial({color,roughness:.78,...options});
export const box = new T.BoxGeometry(1,1,1);
export const sphere = new T.SphereGeometry(1,16,10);
export const stone = new T.IcosahedronGeometry(1,0);
const shaft = new T.CylinderGeometry(1,1,1,10);
const identity = new T.Quaternion(), up=V(0,1,0);
export function place(parent, geom, mat, x,y,z, sx=1,sy=sx,sz=sx, rot=null) {
  const o=new T.Mesh(geom,mat);
  o.position.set(x,y,z); o.scale.set(sx,sy,sz);
  if(rot) o.rotation.set(...rot);
  o.castShadow=!mat.transparent;o.receiveShadow=true;parent.add(o);return o;
}
export function rod(parent,a,b,r,mat) {
  const delta=b.clone().sub(a);
  const o=place(parent,shaft,mat,(a.x+b.x)/2,(a.y+b.y)/2,(a.z+b.z)/2,r,delta.length(),r);
  o.quaternion.setFromUnitVectors(up,delta.normalize());return o;
}
export function wire(parent,points,r,mat,steps=Math.max(8,points.length*2)) {
  const path=new T.CatmullRomCurve3(points);
  return place(parent,new T.TubeGeometry(path,steps,r,6,false),mat,0,0,0);
}
export function bake(group) {
  // Join static pieces by material in the parent's space. Moving hinges stay in their own groups.
  const batches=new Map();
  for(const o of [...group.children]){
    if(!o.isMesh || o.isInstancedMesh) continue;
    o.updateMatrix();
    let g=o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone();
    g.applyMatrix4(o.matrix);
    for(const a of Object.keys(g.attributes)) if(!['position','normal','uv'].includes(a))g.deleteAttribute(a);
    if(!g.attributes.uv)g.setAttribute('uv',new T.BufferAttribute(new Float32Array(g.attributes.position.count*2),2));
    if(!batches.has(o.material)) batches.set(o.material,[]);
    batches.get(o.material).push(g);group.remove(o);
  }
  for(const [mat,parts] of batches){
    const merged=mergeGeometries(parts);place(group,merged,mat,0,0,0);parts.forEach(p=>p.dispose());
  }
}
export class Batch {
  constructor(geometry,material){this.geometry=geometry;this.material=material;this.items=[];}
  add(x,y,z,sx,sy,sz,rx,ry,rz,color){
    const q=rx||ry||rz?new T.Quaternion().setFromEuler(new T.Euler(rx,ry,rz,'YXZ')):identity;
    this.items.push([new T.Matrix4().compose(V(x,y,z),q,V(sx,sy,sz)),new T.Color(color)]);
  }
  finish(group,cast=false){
    const mesh=new T.InstancedMesh(this.geometry,this.material,this.items.length);
    this.items.forEach(([m,c],i)=>{mesh.setMatrixAt(i,m);mesh.setColorAt(i,c);});
    mesh.castShadow=cast;mesh.receiveShadow=true;group.add(mesh);
    return mesh;
  }
}
