import * as T from 'three';
// Independent, art-directed distance haze. Angles follow the book's world yaw.
export const atmosphere=`
 float skhash(vec2 q){
   vec3 t=fract(vec3(q.xyx)*.1031);t+=dot(t,t.yzx+33.33);return fract((t.x+t.y)*t.z);
 }
 float skn(vec2 p){
   vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);
   return mix(mix(skhash(a),skhash(a+vec2(1.,0.)),b.x),mix(skhash(a+vec2(0.,1.)),skhash(a+1.),b.x),b.y);
 }
 float skcloud(vec2 p){
   float v=0.,w=.51;
   for(int i=0;i<6;i++){v+=w*skn(p);p=mat2(1.69,1.23,-1.23,1.69)*p+4.2;w*=.49;}
   return v;
 }
 vec3 coastlineSky(vec3 ray,vec2 table,vec3 original){
   float x=atan(ray.x,-ray.z)*.67, y=asin(ray.y)+.428;
   vec3 cream=vec3(1.28,.887,.495),aqua=vec3(.113,.532,.916);
   vec3 lit=mix(vec3(.81,.87,1.08),cream,.74*exp(-24.*pow(abs(x+.21),2.)));
   vec3 c=mix(lit,aqua,smoothstep(-.055,.191,y));
   vec2 p=vec2(x*12.,y*20.);
   float cloud=skcloud(p+vec2(9.44,42.2));
   float soft=exp(-pow(abs(y-.119)*15.5,2.));
   c=mix(c,mix(vec3(.926,.853,1.02),vec3(2.63,1.97,1.32),smoothstep(.48,.76,cloud)),smoothstep(.47,.70,cloud)*soft*.68);
   float h=.006+.052*pow(skcloud(vec2(11.*x,.65)),1.3);
   float ridge=.039*max(.008,skcloud(vec2(15.*x,4.91))-.19);
   vec3 far=mix(lit,vec3(.14,.273,.51),.44);
   c=mix(c,far,1.-smoothstep(h-.004,h+.002,y));
   c=mix(c,mix(far,vec3(.06,.248,.445),.44),1.-smoothstep(ridge-.004,ridge+.001,y));
   vec3 blue=mix(vec3(.104,.348,.47),vec3(.397,.554,.676),smoothstep(-.11,0.,y));
   float rip=skn(vec2(x*68.,y*721.))-.51;
   blue+=rip*.08;
   c=mix(c,blue,1.-smoothstep(-.004,.003,y));
   // Below the distant water, an ivory stone tabletop gives the book a contact surface.
   float canopy=skcloud(table*2.67);
   vec3 top=mix(original,vec3(.461,.507,.57),.25);
   top*=.90+.143*smoothstep(.36,.67,canopy);
   // The book rests on limestone. Recessed seams stay faint at full-book scale.
   vec2 pavers=mat2(.957,.29,-.29,.957)*table*vec2(.74,1.12);
   pavers.x+=.5*mod(floor(pavers.y),2.);
   vec2 joint=abs(fract(pavers)-.5);
   float seam=smoothstep(.475,.499,max(joint.x,joint.y));
   float mottling=skcloud(table*4.7);
   top=mix(top,top*vec3(.76,.79,.82),seam*.14);
   top*=.937+.12*mottling;
   top*=1.-.087*smoothstep(.56,.75,skcloud(table*1.1+7.12));
   return mix(top,c,smoothstep(-.117,-.043,y));
 }
`;
// Procedural stone layers and flecks in mesh-local coordinates. Keep pigment neutral.
export function mineral(m,scale,depth=.25){
 m.roughness=.81;
 m.customProgramCacheKey=()=>'stone-grain'+scale+':'+depth;
 m.onBeforeCompile=s=>{
   s.vertexShader='varying vec3 sp;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n sp=position;');
   s.fragmentShader='varying vec3 sp;\n'+atmosphere.slice(0,atmosphere.indexOf(' float skcloud'))+'\n'+s.fragmentShader.replace('#include <color_fragment>',`
    #include <color_fragment>
    vec3 coord=sp*${scale.toFixed(4)};
    vec2 grain=vec2(coord.x+.572*coord.z,coord.y*1.74+.881*coord.z);
    float patina=.57*skn(grain)+.3*skn(grain*3.73)+.13*skn(grain*8.27);
    diffuseColor.rgb*=1.+(patina-.53)*${depth.toFixed(4)};
   `);
 };return m;
}
// Reflect the lit scene geometry about a horizontal water plane. Camera stays fixed
// for the extra pass. Only pass the objects actually visible above that plane.
export function bayMirror(bay,env,Y=.119){
 const reflected=new T.Scene(),mirror=new T.Group();
 mirror.scale.y=-1;mirror.position.y=2*Y;reflected.add(mirror);
 reflected.environment=env;reflected.environmentIntensity=.26;
 const hemi=new T.HemisphereLight(0xfff3e5,0x4b5986,.86);
 hemi.position.y=-1;reflected.add(hemi);
 const sun=new T.DirectionalLight(0xffdfbd,1.87);
 sun.position.set(-4,-6,0);reflected.add(sun);
 const rt=new T.WebGLRenderTarget(768,614,{type:T.HalfFloatType});
 const oldColor=new T.Color();
 return {texture:rt.texture,draw(renderer,camera){
   const prev=renderer.getRenderTarget(),alpha=renderer.getClearAlpha(),owner=bay.parent;
   renderer.getClearColor(oldColor);
   mirror.add(bay);
   try{
     renderer.setRenderTarget(rt);renderer.setClearColor(0,0);renderer.clear();renderer.render(reflected,camera);
   }finally{
     owner.add(bay);renderer.setRenderTarget(prev);renderer.setClearColor(oldColor,alpha);
   }
 }};
}
