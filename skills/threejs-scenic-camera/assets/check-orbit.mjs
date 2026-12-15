import {PerspectiveCamera,Vector3} from 'three';
import {orbitFilm,frameOrbit} from './orbit.mjs';
// Fixed landmarks only. Visibility through other geometry must be checked on the film.
export function checkOrbit({points,aspect,frames,options={}}){
  if(!points.length||!(aspect>0)||!Number.isInteger(frames)||frames<2)throw Error('Invalid check');
  const cam=new PerspectiveCamera(34,aspect,.12,48),v=new Vector3(),start=orbitFilm(0,options);
  let margin=Infinity,frame=-1,point=-1,turn=0,range;
  for(let i=0;i<=frames;i++){
    const s=orbitFilm(i/frames,options);
    const d=Math.hypot(...s.eye.map((x,j)=>x-s.look[j]));range??=d;
    if(Math.abs(d-range)>1e-8||s.fov!==start.fov||s.turn<turn)throw Error('Moving closer, zooming or reversing');
    turn=s.turn;cam.position.fromArray(s.eye);cam.lookAt(...s.look);cam.fov=s.fov;
    cam.updateProjectionMatrix();frameOrbit(cam,s);cam.updateMatrixWorld();
    for(let j=0;j<points.length;j++){
      v.fromArray(points[j]).project(cam);
      if(v.z< -1||v.z>1)throw Error('Depth clipping');
      const m=.5*(1-Math.max(Math.abs(v.x),Math.abs(v.y)));
      if(m<margin){margin=m;frame=i;point=j}
    }
  }
  if(turn!==1||cam.position.distanceTo(v.fromArray(start.eye))>1e-7)throw Error('Incomplete orbit');
  return {margin,frame,point,range,fov:cam.fov,turn};
}
