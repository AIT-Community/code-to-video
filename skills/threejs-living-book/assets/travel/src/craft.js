import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {V,place,standard,tau,wire,sphere,rod} from './model.js';
const cache=new Map();
export function M(color){
 if(color.isMaterial)return color;
 if(!cache.has(color))cache.set(color,standard(color,{side:T.DoubleSide}));
 return cache.get(color);
}
export function group(p,x=0,y=0,z=0){let g=new T.Group();g.position.set(x,y,z);p.add(g);return g}
export const orb=(p,c,x,y,z,w,h=w,d=w)=>place(p,sphere,M(c),x,y,z,w,h,d);
export const block=(p,c,x,y,z,w,h,d,r=.02)=>place(p,r?new RoundedBoxGeometry(w,h,d,2,Math.min(r,w*.44,h*.44,d*.44)):new T.BoxGeometry(w,h,d),M(c),x,y,z);
export const cone=(p,c,x,y,z,b,t,h,n=28)=>place(p,new T.CylinderGeometry(t,b,h,n),M(c),x,y+h/2,z);
export const line=(p,c,w,...ps)=>ps.length===2?rod(p,V(...ps[0]),V(...ps[1]),w,M(c)):wire(p,ps.map(a=>V(...a)),w,M(c),Math.max(14,ps.length*2));
export function cloth(p,c,n,k,fn){
 let g=new T.PlaneGeometry(1,1,n,k),uv=g.attributes.uv,pos=g.attributes.position;
 for(let i=0;i<pos.count;i++)pos.setXYZ(i,...fn(uv.getX(i),uv.getY(i)));
 g.computeVertexNormals();return place(p,g,M(c),0,0,0);
}
export function lathe(p,c,rows,pleat=0,n=56){
 return cloth(p,c,n,rows.length-1,(u,v)=>{
  const [y,rx,rz=rx,dz=0,dx=0]=rows[Math.round(v*(rows.length-1))],a=tau*u;
  const s=1+pleat*(Math.sin(a*13+v*2)+.52*Math.sin(21*a-v*8));
  return [dx+rx*s*Math.cos(a),y,dz+rz*s*Math.sin(a)];
 });
}
