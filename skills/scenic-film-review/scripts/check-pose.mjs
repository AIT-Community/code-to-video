// Feed only the animation matrix, excluding the model's authored proportions.
export function checkSimilarity(matrix,eps=1e-6){
 const e=matrix.elements, axes=[0,4,8].map(k=>[e[k],e[k+1],e[k+2]]);
 const dot=(u,v)=>u[0]*v[0]+u[1]*v[1]+u[2]*v[2];
 const size2=dot(axes[0],axes[0]);
 if(!e.every(Number.isFinite)||size2<1e-22||matrix.determinant()<=0)throw Error('Empty or reflected pose');
 axes.forEach((u,i)=>{
   if(Math.abs(dot(u,u)/size2-1)>eps)throw Error('Non-uniform scale');
   if(Math.abs(dot(u,axes[(i+1)%3])/size2)>eps)throw Error('Shear');
 });
 return Math.sqrt(size2);
}
// Freeze a reference for a CPU-mesh subtree. Advance the animation between calls.
export function fixedPage(group,eps=1e-7){
 group.updateWorldMatrix(true,true);
 const meshes=[];
 group.traverse(o=>{
  if(o.isMesh)meshes.push([o,o.matrixWorld.elements.slice(),o.geometry.attributes.position.array.slice()]);
 });
 if(!meshes.length)throw Error('Missing page geometry');
 function same(a,b){
  if(a.length!==b.length||!b.every((v,i)=>Math.abs(a[i]-v)<=eps))throw Error('Page moved');
 }
 return ()=>{
   group.updateWorldMatrix(true,true);
   for(const [o,m,p] of meshes){same(o.matrixWorld.elements,m);same(o.geometry.attributes.position.array,p)}
 };
}
