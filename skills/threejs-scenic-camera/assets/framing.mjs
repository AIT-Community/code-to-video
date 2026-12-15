// Project a posed Object3D into a perspective camera. For CPU-posed meshes;
 // GPU-only displacement and occlusion must also be checked in rendered frames.
import {Vector3} from 'three';
export function framing(object,camera,stride=1){
  if(!Number.isInteger(stride)||stride<1)throw Error('Invalid stride');
  const p=new Vector3(),lo=new Vector3(Infinity,Infinity,Infinity),hi=lo.clone().negate();
  object.updateWorldMatrix(true,true);camera.updateWorldMatrix(true,false);
  object.traverseVisible(mesh=>{
    if(!mesh.isMesh)return;
    if(mesh.isInstancedMesh)throw Error('Individual subject mesh required');
    const a=mesh.geometry.attributes.position;
    for(let i=0;i<a.count;i+=stride){
      mesh.getVertexPosition(i,p).applyMatrix4(mesh.matrixWorld).project(camera);
      lo.min(p);hi.max(p);
    }
  });
  if(!Number.isFinite(lo.x))throw Error('No visible vertices');
  const margin=Math.min(lo.x+1,lo.y+1,1-hi.x,1-hi.y);
  const outside=lo.x>1||hi.x< -1||lo.y>1||hi.y< -1||lo.z>1||hi.z< -1;
  return {lo,hi,margin,outside,inside:margin>=0&&lo.z>=-1&&hi.z<=1};
}
