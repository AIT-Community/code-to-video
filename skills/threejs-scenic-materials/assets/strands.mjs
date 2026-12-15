import * as T from 'three'
const V=(...p)=>new T.Vector3(...p),pi=Math.PI,S=T.MathUtils.smootherstep
// Repeatable follicle positions. Individual continuous triangular strands with tapered tips.
let seed=707
const R=()=> (seed=(seed*16807)%2147483647)/2147483647,N=()=>Math.sqrt(-2*Math.log(R()))*Math.sin(2*pi*R()),hue=()=>[0x121323,0x161527,0x211e32,0x343047,0x423954,0x615674][Math.floor(6*R()**1.6)]
const pulse={value:0}
export const wind=t=>pulse.value=t
function brush(g,id){
 let xyz=[],rgb=[],idx=[],bend=[],count=0
 function draw(pts,r,col,b=0){
 let offset=xyz.length/3,c=new T.Color(col),L=pts.length-1,side=null
 for(let j=0;j<=L;j++){
 const d=pts[Math.min(j+1,L)].clone().sub(pts[Math.max(j-1,0)]).normalize()
 if(!side)side=Math.abs(d.z)>.87?V(1,0,0):V(0,0,1)
 const up=d.clone().cross(side).normalize();side=up.clone().cross(d).normalize()
 const f=j/L,rad=r*(1-.924*f**3)
 for(let i=0;i<3;i++){
 let p=pts[j].clone().addScaledVector(side,rad*Math.cos(i*pi*2/3)).addScaledVector(up,rad*Math.sin(i*pi*2/3))
 xyz.push(...p.toArray());bend.push(f*f*b)
 let k=(.85+.12*i)*(.57+.54*f+.57*Math.sin(f*pi*1.2)**4)
 rgb.push(c.r*k,c.g*k,c.b*k)
 if(j){let u=offset+j*3+i,v=offset+j*3+(i+1)%3;idx.push(u-3,v-3,v,u-3,v,u)}
 }
 }
 count++
 }
 function mesh(){
 let geom=new T.BufferGeometry()
 geom.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
 geom.setAttribute('color',new T.Float32BufferAttribute(rgb,3))
 geom.setAttribute('bend',new T.Float32BufferAttribute(bend,1))
 geom.setIndex(idx)
 let a=new T.Mesh(geom,new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide}));a.mobile=true;g.add(a)
 a.hair=true
 let x=(globalThis.fibers??={})[id]??={strands:0,segments:0};x.strands+=count;x.segments+=idx.length/18
 return a
 }
 return {draw,mesh}
}
export function bind(a){
 a.material.onBeforeCompile=sh=>{
 sh.uniforms.hairtime=pulse
 sh.vertexShader='attribute float bend;uniform float hairtime;\n'+sh.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
 float w=hairtime*1.91+position.z*3.2+position.x*2.+position.y;
 transformed.x+=bend*(.64*sin(w)+.32*sin(w*1.88));
 transformed.z+=bend*.46*sin(w+.87);`)
 }
}
export function hair(g){
 let b=brush(g,'hair')
 for(let i=0;i<108;i++){
 const a=(.379+1.242*i/107)*pi,h=.46+.36*R(),c=R()*pi*2,flare=.16+R()*.27
 for(let j=0;j<38;j++){
 const free=R()<.21,r=.409+.014*N(),angle=a+N()*.034,x=Math.sin(angle),z=Math.cos(angle),H=h+.05*N(),wave=(free?.095:.037),phase=c+N()*.23
 let pts=[]
 for(let k=0;k<=18;k++){
 let f=k/18,u=S(f,0,.36),e=S(f,.22,1),w=wave*Math.sin(phase+f*12)*u
 let d=r*Math.sin(Math.min(1,.156+f*2.39)*pi*.5)+e*flare+(free?.093:.019)*Math.sin(f*pi)+w
 pts.push(V(x*d+e*(.046*Math.sin(phase+f*7)+R()*.003),.463+.082*Math.sin(pi*u)-f**1.43*(.473+H)+w*.44,z*d-.053-e*.232))
 }
 b.draw(pts,free?.0033:.0047,R()<.094?(i%2?0x716782:0x73647a):hue(),free?.05:.026)
 }}
 for(let i=0;i<720;i++){
 let s=i%2?1:-1,v=R(),f=R()*.08
 let p=[V(.017*s,.529+R()*.012,.06-v*.15),V(.099*s,.521+.033*v,.128-v*.145),V(.214*s,.393+.115*v,.247-.161*v),V(.324*s,.292+.116*v,.196-.164*v),V((.389+f)*s,.185-.22*v,.135-.206*v)]
 b.draw(new T.CatmullRomCurve3(p).getPoints(14),.0039,hue(),.012)
 }
 for(let j=0;j<40;j++){
 let s=j%2?1:-1,f=R(),h=R()*.23
 let p=[V(.07*s,.44,0),V(.094*s,.56+h*.45,.085),V(.22*s,.57+h,.17),V((.11+f*.28)*s,.43+h,.31)]
 b.draw(new T.CatmullRomCurve3(p).getPoints(13),.0028,hue(),.015)
 }
 b.mesh()
}
function strand(b,p,n,d,h,r,c){
 let pts=[]
 for(let i=0;i<4;i++){
 let f=i/3
 pts.push(p.clone().addScaledVector(n,h*(f-.31*f*f)-.005).addScaledVector(d,h*f*f))
 }
 b.draw(pts,r,c,h*.029)
}
export function coat(g,id,n,w,h,d){
 let b=brush(g,id),face=id==='cheeks'
 for(let i=0;i<n;i++){
 let a=R()*2*pi,v=R()*2-1,k=Math.sqrt(1-v*v),x=k*Math.cos(a),y=v,z=k*Math.sin(a)
 let dir=V(x,y,z)
 const cheek=face&&z>.7
 let len=(id==='socks'?.032:cheek?.031:face?.116:.102)*(.48+.94*R())
 let flow=V((face?x*.47:.412)+N()*.113,-.41+N()*.1,-.09)
 let c=hue()
 if(!cheek&&y>.2&&R()<.081)c=0x5c5368
 let radius=.0038+R()*.0023
 if(cheek){
  let e=((Math.abs(x*w)-.164)/.145)**2+((y*h-.076)/.152)**2
  if(e<1.13)continue
  dir.z*=.38
  flow.x+=.76*Math.sign(x);flow.y=y>.15?.67:-.42;flow.z=-.12
  radius*=.77;len*=1.73
 }
 strand(b,V(x*w,y*h,z*d),dir,flow,len,radius,c)
 }b.mesh()
}
export function earfuzz(g,s){
 let b=brush(g,'ears')
 for(let i=0;i<620;i++){
 let a=2*pi*R(),u=R(),r=.213*(1-u)+.012,n=V(Math.sin(a),.1,Math.cos(a))
 if(n.z>.58&&u<.79)continue
 strand(b,V(.145*s*u+r*n.x,.52*u-.22*s*n.x*r,n.z*r),n,V(.17*s,.95,0),.073*(.54+R()),.0037,hue())
 }b.mesh()
}
export function tailfur(g){
 let pieces=[]
 for(let i=0;i<38;i++){
 const b=brush(g,'tail')
 for(let j=0;j<106;j++){
 let a=2*pi*R(),n=V(Math.sin(a),Math.cos(a),0)
 strand(b,V(.087*n.x,.087*n.y,.054*(R()-.5)),n,V(.15*N(),.1*N(),.8),.099*(R()+.47),.0048,hue())
 }pieces.push(b.mesh())
 }
 return curve=>{let f=curve.computeFrenetFrames(38,false),A=new T.Matrix4()
 pieces.forEach((o,i)=>{curve.getPointAt((i+.5)/38,o.position)
 // continuous tangent basis via parallel transport
 o.quaternion.setFromRotationMatrix(A.makeBasis(f.normals[i],f.binormals[i],f.tangents[i]))})}
}
