import * as T from 'three'
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js'

// 长春南湖四亭桥。WebGL 透视投影、普通深度，颜色与深度由同一机位采样。
// 材质显色与粒子落位共用 powerAt，两个通道换成独立噪声会让亮边与亭檐错开。
const common=`
 uniform sampler2D land,film,depth;
 uniform vec2 size,planes;
 uniform mat4 inv,world;
 uniform vec3 eye;
 uniform float phase;
 float sat(float p){return clamp(p,0.,1.);}
 float h2(vec2 p){vec3 a=fract(p.xyx*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
 float silk(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1)),f.x),f.y);}
 float dep(vec2 p){return planes.x*planes.y/(planes.y-(planes.y-planes.x)*texture2D(depth,p).x);}
 float luma(vec3 c){return dot(c,vec3(.22,.678,.102));}
 float heightAt(vec2 p,float dd){
   vec3 v=mat3(world)*(inv*vec4(2.*p-1.,1.,1.)).xyz;
   vec3 wp=eye+v*dd;
   return sat((wp.y+1.5)/8.);
 }
 float subjectAt(vec2 p,float dd){
   vec3 w=eye+dd*mat3(world)*(inv*vec4(2.*p-1.,1.,1.)).xyz;
   // 一组折线桥廊，中心在 xz = (-8, -8)。换地标时按自己的空间范围改这一处。
   return (1.-smoothstep(11.,14.,min(abs(w.x+8.),abs(w.z+8.))))*(1.-smoothstep(17.,25.,max(abs(w.x+8.),abs(w.z+8.))))*smoothstep(-1.81,-.34,w.y);
 }
 float powerAt(vec2 p,float dd){
   float up=heightAt(p,dd);
   float w=mix(p.y,up,.30);
   float wave=.097*sin(p.x*5.-.71)+.043*sin(p.x*12.+p.y*2.4);
   return .33+.475*(w+wave+(.158*silk(p*vec2(15.,9.))-.079)+.089*abs(p.x-.52));
 }
 float contour(vec2 p,float base,float d,vec2 pitch){
   vec2 a=p+vec2(pitch.x,0.),b=p+vec2(0.,pitch.y);
   vec2 q=abs(vec2(luma(texture2D(film,a).rgb),luma(texture2D(film,b).rgb))-base);
   vec2 e=abs(vec2(dep(a),dep(b))-d)/max(.22,d);
   return sat(smoothstep(.024,.25,length(q))*.88+smoothstep(.006,.059,max(e.x,e.y)));
 }
`
const vertex='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}'
const fragment=common+`
varying vec2 v;
uniform vec2 pivot;
uniform float rush,ratio;
vec3 mapPaper(vec2 p){
 vec2 q=(p-pivot)*vec2(size.x/size.y,1.)/ratio;
 vec2 t=q*vec2(1.28,1.78);
 vec2 h=abs(t);
 float mist=length(h*vec2(1.01,1.27))*.67+max(h.x,h.y)*.33;
 float rough=.3*silk(q*6.)+.27*silk(q*17.)+.12*silk(q*53.)+.083*silk(q*155.);
 float clouds=.055*silk(p*3.57)+.068*silk(p*13.2)+.025*silk(p*239.);
 float grit=h2(gl_FragCoord.xy);
 vec3 parchment=vec3(.987,.977,.944)+.23*(clouds-.069)+.026*(grit-.5);
 float open=smoothstep(.045,.268,phase);
 float opacity=1.-smoothstep(.423+open,.684+open,mist+.57*(rough-.421));
 vec3 m=texture2D(land,p).rgb;
 if(rush>.001){
    vec2 smear=(p-.5)*rush*.115;
    for(int i=1;i<9;i++)m+=texture2D(land,p-smear*float(i)/8.).rgb;
    m/=9.;
 }
 vec3 dye=mix(pow(max(m,vec3(0.)),vec3(.455)),vec3(.915,.937,.922),.025);
 return mix(parchment,dye,opacity)+.018*(grit-.5)+.059*(rough-.361)*opacity;
}
void main(){
 vec2 p=v;
 vec3 paper=vec3(1.);
 if(phase<.532)paper=mapPaper(p);
 if(phase<.246){gl_FragColor=vec4(paper,1.);return;}
 float d=dep(p);
 vec3 c=texture2D(film,p).rgb;
 float lum=luma(c);
 vec2 pitch=1./size;
 float sc=clamp(size.y/810.,.91,1.87);
 float hdr=contour(p,lum,d,pitch*sc);
 float line=max(hdr,contour(p,lum,d,-pitch*sc));
 float subject=subjectAt(p,d);
 float halo=.125+.875*subject;
 line*=halo;
 float wide=halo*contour(p,lum,d,pitch*sc*3.84);
 float tint=h2(gl_FragCoord.xy);
 float m=silk(p*vec2(8.,5.));
 float speck=silk(p*vec2(365.,246.));
 float arrive=powerAt(p,d);
 float a=(phase-arrive)+.028*(speck-.5)+.024*(tint-.5);
 float sky=smoothstep(.962,.996,d/planes.y);
 float gold=exp(-abs(a+.015)*20.);
 float pulse=smoothstep(.247,.42,phase)*(1.-smoothstep(.76,.953,phase));
 float veil=1.-smoothstep(.77,1.,phase);
 float lift=smoothstep(-.008,.081,a);
 vec3 wash=vec3(.035,.102,.141)+vec3(.48,.521,.551)*lum+.122*c+.038*(speck-.6);
 wash=mix(wash,vec3(.427,.553,.633)*(.58+.38*lum),sky);
 vec3 ink=vec3(.91,.75,.53)*(.79+.21*tint);
 wash=mix(wash,ink,line*.56*(1.-sky));
 vec3 col=mix(wash,c,1.-(1.-lift)*veil);
 col+=pulse*vec3(1.,.681,.24)*(  .54*line+.14*wide+.132*halo )*gold;
 col+=pulse*vec3(1.,.799,.485)*(.286*line+.036*wide)*exp(-abs(a+.03)*5.)*(1.-sky);
 float drift=length((p-.5)*vec2(1.13,1.))-.49;
 float transition=smoothstep(.251,.437,phase-.139*drift+.127*(m-.5)+.065*(speck-.5)+.023*(tint-.5));
 float veilGold=4.*transition*(1.-transition);
 col=mix(paper,col,transition);
 col+=vec3(.192,.121,.037)*veilGold*(.62+line);
 gl_FragColor=vec4(clamp(col,0.,1.),1.);
}`
// 从当前景深与色彩的边缘筛出金粒。少量样本单独负责飘雪和地图散开。
const gildVert=common+`
 attribute vec4 seeds;
 varying vec3 dye;
 varying float weight;
 void main(){
  vec2 p=seeds.xy;
  float a=seeds.z,b=seeds.w;
  float z=dep(p);
  float d=powerAt(p,z);
  float c=luma(texture2D(film,p).rgb);
  float edge=contour(p,c,z,vec2(1.74,1.74)/size);
  float detour=phase-d+.062*(a-.5);
  float spin=6.283185*b;
  float snow=step(.981,a);
  float loose=1.-smoothstep(-.281,-.003,detour);
  float exitTrail=smoothstep(.013,.21,detour);
  float life=smoothstep(-.31,-.063,detour)*(1.-smoothstep(.013,.154+.048*b,detour));
  float wake=loose*loose;
  float k=b*8.-6.*phase;
  float signX=b<.5?-1.:1.;
  vec2 fly=vec2(signX*(.23+.69*a)+.117*cos(k),.18+.145*sin(spin*3.)+.236*cos(spin*6.));
  vec2 offset=fly*wake+vec2(.05*sin(k+4.*p.y),.032*cos(6.*p.x+k))*loose;
  offset+=exitTrail*exitTrail*vec2(.056*cos(spin*4.),.059+.077*b);
  float looseGold=(.035+.061*step(.91,a)+.761*edge)*(.182+.818*subjectAt(p,z));
  float fade=smoothstep(.255,.37,phase)*life*looseGold*(1.-smoothstep(.964,.995,z/planes.y));
  vec3 colour=mix(vec3(1.,.474,.102),vec3(1.,.931,.707),b*b);
  float pixel=(.77+1.89*a)*(.73+.53*edge+1.24*wake);
  if(snow>.5){
    float s=phase*1.3+b;
    float tail=smoothstep(.156,.306,phase)*(1.-smoothstep(.73,.981,phase));
    fade=.143*tail*(.52+b*.82);
    vec2 radial=p-.5;
    offset=radial*(.74-.9*s)+.061*vec2(cos(3.1*s+43.*p.y),sin(7.*s+41.*p.x));
    offset+=vec2(signX*pow(abs(phase-.558)*2.,2.),phase*.11);
    pixel=1.55+11.34*pow(b,8.);
    colour=mix(colour,vec3(1.,.96,.786),.4);
  }
  float scatter=smoothstep(.192,.289,phase)*(1.-smoothstep(.334,.461,phase));
  if(a<.052&&scatter>.001){
    vec2 direction=p-.5;
    float spark2=sat(1.-luma(texture2D(land,p).rgb));
    offset=direction*pow(max(0.,phase-.138)*3.1,2.)*(.59+1.6*b)+vec2(sin(spin*9.),cos(spin*5.))*pow(phase-.135,2.)*1.5;
    fade=max(fade,scatter*(.046+spark2*.344));
    pixel=(.99+1.85*b*b)*(.73+.65*scatter);
  }
  fade*=smoothstep(.13,.246,phase)*(1.-smoothstep(.86,.997,phase));
  weight=fade;dye=colour;
  gl_Position=vec4((p+offset)*2.-1.,.2,1.);
  gl_PointSize=max(1.,pixel*clamp(size.y/764.,.85,1.62));
  if(fade<.019)gl_Position=vec4(3.,3.,3.,1.);
 }`
const gildFrag=`
 varying vec3 dye;
 varying float weight;
 void main(){
   vec2 p=gl_PointCoord-.5;
   float t=dot(p,p);
   float mist=exp(-t*18.)*.74+exp(-t*5.1)*.28;
   gl_FragColor=vec4(dye*mist*weight,1.);
 }`

// 每个播放器只创建一次。网页 139000 点，离线版 252000 点。
export function createReveal({count = 139000} = {}) {
  if (!Number.isSafeInteger(count) || count < 0) throw new RangeError('粒子数应为非负整数')
  const values = {
    land: null, film: null, depth: null, phase: 0, rush: 0, ratio: 1,
    size: new T.Vector2(), planes: new T.Vector2(), pivot: new T.Vector2(),
    eye: new T.Vector3(), world: new T.Matrix4(), inv: new T.Matrix4()
  }
  const uniforms = Object.fromEntries(Object.entries(values).map(([k,value]) => [k,{value}]))
  const pass = {uniforms, depthTest:false, depthWrite:false}
  const quad = new FullScreenQuad(new T.ShaderMaterial({
    ...pass, vertexShader:vertex, fragmentShader:fragment
  }))
  const g = new T.BufferGeometry()
  const seeds = new Float32Array(count * 4)
  let seed = 1946
  for (let i = 0; i < seeds.length; i++) {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0
    seeds[i] = seed / 4294967296
  }
  g.setAttribute('seeds', new T.BufferAttribute(seeds, 4))
  g.setAttribute('position', new T.BufferAttribute(new Float32Array(count * 3), 3))
  const sparks = new T.Points(g, new T.ShaderMaterial({
    ...pass, vertexShader:gildVert, fragmentShader:gildFrag,
    blending:T.AdditiveBlending, transparent:true
  }))
  sparks.frustumCulled = false
  const layer = new T.Scene()
  layer.add(sparks)

  return {
    // land 为线性地图色，film 为完成调色的景区显示色，depth 为原始深度。
    // 三张纹理均与画布等大。可选 pivot、ratio 可替换横屏的地图布局。
    render(renderer, camera, {land, film, depth, phase, align = 1, rush = 0, pivot, ratio}) {
      renderer.getDrawingBufferSize(values.size)
      const aspect = values.size.x / values.size.y
      camera.updateWorldMatrix(true, false)
      values.eye.setFromMatrixPosition(camera.matrixWorld)
      values.world.copy(camera.matrixWorld)
      values.inv.copy(camera.projectionMatrixInverse)
      values.planes.set(camera.near, camera.far)
      values.pivot.set(...(pivot ?? [.347 + .153 * align, .493 + .007 * align]))
      uniforms.ratio.value = ratio ?? Math.min(1.52, .825 * aspect)
      uniforms.rush.value = rush
      uniforms.phase.value = phase
      uniforms.land.value = land
      uniforms.film.value = film
      uniforms.depth.value = depth

      const target = renderer.getRenderTarget()
      const autoClear = renderer.autoClear
      try {
        renderer.setRenderTarget(null)
        quad.render(renderer)
        if (count && phase > .134 && phase < .999) {
          renderer.autoClear = false
          renderer.render(layer, camera)
        }
      } finally {
        renderer.autoClear = autoClear
        renderer.setRenderTarget(target)
      }
    },
    dispose() {
      quad.material.dispose()
      quad.dispose()
      sparks.material.dispose()
      g.dispose()
    }
  }
}
