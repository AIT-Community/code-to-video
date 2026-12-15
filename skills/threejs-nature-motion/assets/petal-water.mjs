import * as T from 'three';
const S=(a,b,t)=>T.MathUtils.smoothstep(t,a,b),mix=T.MathUtils.lerp;
// One list drives release, landing, settling and the shader. x,z in book coordinates.
export const contacts=[
 [-2.34,1.58,.51, -.74,.69,3.05],[-2.06,1.89,.51,-.34,.35,3.49],
 [-2.17,1.33,.49,-.50,.87,4.05],[-1.83,1.42,.60,.005,.604,4.55]
];
export const rippleGLSL=`
uniform vec3 drops[4]; // x,z and seconds since impact, -1 means hidden
float impacts(vec2 site,inout vec2 refractUV){
 float light=0.;
 for(int i=0;i<4;i++){
   vec3 hit=drops[i];float t=hit.z;
   if(t<0. || t>1.52)continue;
   vec2 offset=site-hit.xy;float rr=length(offset);vec2 v=offset/max(rr,.001);
   float radius=.036+.222*t-.04*t*t;
   float d=rr-radius+.003*sin(37.*site.y+13.*site.x+t)*t;
   float w=.009+.004*t+fwidth(rr)*.46;
   float crest=exp(-d*d/(w*w)),hollow=exp(-pow(abs(d-w*1.47)/w,2.));
   float energy=smoothstep(0.,.07,t)*(1.-smoothstep(.39,1.52,t));
   light+=energy*(crest*(.145+.49*pow(abs(dot(v,vec2(.68,.72))),1.6)+.055*sin(53.*site.y-t*3.))-.115*hollow);
   refractUV+=.0023*energy*(crest-hollow)*vec2(v.x,-v.y);
 }
 return light;
}`;
// Curved, double-lobed cherry petal; its base contacts the water when rotation flattens.
function petal(){
 const g=new T.PlaneGeometry(1,1,10,12),p=g.attributes.position,c=[];
 for(let i=0;i<p.count;i++){
   const t=p.getY(i)+.5,s=2*p.getX(i);
   p.setXYZ(i,s*(.045*Math.sin(2.51*t)+.003),.009*s*s*t+.013*(t-.45)**2,
     .119*(t-.46)-.013*t**6*(Math.exp(-16*s*s)+s*s));
   c.push(...new T.Color(0xe73c68).lerp(new T.Color(0xffded2),.76*t*t+.16*s*s).toArray());
 }
 g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.computeVertexNormals();return g;
}
// Sources are actual flower centers in world space. dx,dy,dz record branch offset at release.
export function flight(root,sources,drops,wind,targets=contacts,level=.144){
 if(!sources.length||targets.length!==4)throw Error('Need flower anchors and four water sites');
 const g=petal(),m=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,
   emissive:0xdf4266,emissiveIntensity:.41,roughness:.58});
 const petals=targets.map(([x,y,z,ex,ez,duration],i)=>{
   const score=p=>(p.x-x)**2+(p.y-y)**2+1.9*(p.z-z)**2;
   const a=sources.reduce((p,b)=>score(p)<score(b)?p:b);
   const mesh=new T.Mesh(g,m);root.add(mesh);mesh.castShadow=true;
   return {a,mesh,ex,ez,duration,birth:.89+.88*(a.x+2.12)+.23*(a.z+.29)+.08*i};
 });
 function update(rise,q){
  const t=q*16;
  petals.forEach(({a,mesh,ex,ez,duration,birth},i)=>{
   const second=t>=birth+8.20,age=t-birth-(second?8.2:0),length=duration*(second?.906:1),hit=age-length;
   mesh.visible=rise>=1&&wind.value>0&&age>=0&&hit<1.92;
   drops.value[i].set(ex,ez,mesh.visible&&hit>=0?hit:-1);
   if(!mesh.visible)return;
   const u=Math.min(1,age/length),s=Math.sin(Math.PI*u),f=u*(1.37-.37*u);
   const w=u*(9.6+i*.69)+i*1.43+(second?1.61:0);
   const push=wind.value*(second?.84:.95);
   const x=mix(a.x+(a.dx||0)*push,ex,f)+s*(.077*Math.cos(w)-.24);
   const z=mix(a.z+(a.dz||0)*push,ez,u)+s*(.62+.12*Math.sin(w))*(1-S(.48,.93,u));
   const y=mix(a.y+(a.dy||0)*push,level+.001,u)+s*(.10*Math.sin(w)-.084);
   const bob=Math.max(hit,0);
   mesh.position.set(x+bob*.048,Math.max(y,level+.001),z+.01*bob);
   const free=1-S(.78,1,u);
   mesh.rotation.set(free*(.34+.86*Math.sin(w)),.76*w+.16*bob,free*.72*Math.cos(w+.9),'YXZ');
   mesh.scale.setScalar([.89,1,.81,.96][i]*S(0,.14,age)*(1-S(1.38,1.92,bob)));
  });
 }
 update.events=petals;return update;
}
