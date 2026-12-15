// Opaque geometric coverage, one view at a time. Transparent surfaces count as solid.
export function maskAudit(T,subject,blockers,roofY,aspect,width=500){
 const renderer=new T.WebGLRenderer({antialias:false});
 const target=new T.WebGLRenderTarget(width,Math.round(width/aspect));
 const data=new Uint8Array(target.width*target.height*4);
 const scene=new T.Scene(),others=new T.Group(),mats=new Set();scene.add(others);
 function copy(parent,src,subject){
   src.updateWorldMatrix(true,true);
   src.traverseVisible(o=>{
     if(!o.isMesh)return;
     const c=o.clone(false),m=new T.MeshBasicMaterial({side:T.DoubleSide});
     mats.add(m);c.material=m;c.matrixAutoUpdate=false;c.matrix.copy(o.matrixWorld);
     c.frustumCulled=false;parent.add(c);
     // Keep CPU geometry and the material's vertex deformation; strip all shading.
     m.customProgramCacheKey=()=>o.material.customProgramCacheKey()+':mask:'+subject;
     m.onBeforeCompile=(shader,renderer)=>{
       o.material.onBeforeCompile(shader,renderer);
       shader.vertexShader='varying float level;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
        #include <begin_vertex>
        vec4 vbase=vec4(transformed,1.);
        #ifdef USE_INSTANCING
        vbase=instanceMatrix*vbase;
        #endif
        level=(modelMatrix*vbase).y;`);
       shader.fragmentShader='varying float level;void main(){gl_FragColor='+(subject?
        'vec4(1.,step('+roofY.toFixed(6)+',level),0.,1.)':'vec4(0.,0.,0.,1.)')+';}';
     };
   });
 }
 copy(scene,subject,true);blockers.forEach(g=>copy(others,g,false));
 function measure(cam,show){
   others.visible=show;renderer.setRenderTarget(target);renderer.render(scene,cam);
   renderer.readRenderTargetPixels(target,0,0,target.width,target.height,data);
   let total=0,roof=0;
   for(let i=0;i<data.length;i+=4){total+=data[i]>127;roof+=data[i+1]>127}
   return {total,roof};
 }
 return {
   view(cam){
     const a=measure(cam,false),b=measure(cam,true);
     if(!a.total||!a.roof)throw Error("Subject or roof invisible");
     return {total:b.total/a.total,roof:b.roof/a.roof};
   },
   dispose(){mats.forEach(m=>m.dispose());target.dispose();renderer.dispose();renderer.forceContextLoss()}
 };
}
