import {Vector3} from 'three';
// Sample rigid boards, flexible pages deformed on the CPU and ribbon.
// The caller advances both the camera and the book before each sample.
export function bookBounds(root,camera){
 root.updateWorldMatrix(true,true);camera.updateMatrixWorld();
 const v=new Vector3();
 let left=Infinity,right=-Infinity,top=-Infinity,bottom=Infinity;
 root.traverseVisible(mesh=>{
  if(!mesh.isMesh)return;
  if(mesh.isInstancedMesh)throw Error('Use only the binding group');
  const pos=mesh.geometry.attributes.position;
  for(let i=0;i<pos.count;i++){
   v.fromBufferAttribute(pos,i).applyMatrix4(mesh.matrixWorld).project(camera);
   if(!(Math.abs(v.z)<=1))throw Error('Outside depth range');
   left=Math.min(left,v.x);right=Math.max(right,v.x);
   bottom=Math.min(bottom,v.y);top=Math.max(top,v.y);
  }
 });
 if(!Number.isFinite(left))throw Error('Empty or invalid binding');
 const max=Math.max(-left,right,-bottom,top);
 return {width:(right-left)/2,margin:(1-max)/2,left,right,bottom,top};
}
