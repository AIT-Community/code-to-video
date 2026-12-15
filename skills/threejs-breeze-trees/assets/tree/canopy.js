import * as T from 'three';
import {TreeGenerator} from './TreeGenerator.js';

const vector=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
const radial=(angle,r,y)=>vector(Math.cos(angle)*r,y,Math.sin(angle)*r);
const tau=2*Math.PI;
function wave(t){
  const a=t*tau/16;
  return .27+.50*Math.sin(3*a-1.8)+.23*Math.sin(4*a-2.4)+.13*Math.sin(7*a+.7);
}
const motion=`
uniform float treeTime,treeWind;
attribute vec4 flex;
float breezeTree(float t){
  float a=t*.39269908;
  return .27+.50*sin(3.*a-1.8)+.23*sin(4.*a-2.4)+.13*sin(7.*a+.7);
}
`;
function bind(material,clock,leaves){
  material.customProgramCacheKey=()=> 'wind-tree-'+leaves;
  material.onBeforeCompile=shader=>{
    Object.assign(shader.uniforms,clock);
    shader.vertexShader=motion+shader.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      float t=treeTime-flex.z;
      float gust=breezeTree(t);
      float flutter=sin(t*6.283185+position.y*73.+position.x*49.);
      transformed+=treeWind*vec3(
        (flex.x+flex.y)*gust+.68*flex.w*flutter,
        .135*flex.y*gust*gust+flex.w*flutter,
        (.24*flex.x+.32*flex.y)*breezeTree(t-.39)+flex.w*.43*flutter);
    `);
    if(leaves)shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
      outgoingLight+=diffuseColor.rgb*vec3(.20,.24,.105);
      #include <opaque_fragment>`);
  };
  return material;
}

// All coordinates, including bend weights, use tree height as their local unit.
export function createTree(parent,{species='willow',height=1,spread=height*.60,seed=7,
    lean=0,detail='full',mature=false,groundAt=()=>0,clock={treeTime:{value:0},treeWind:{value:1}}}={}){
  const willow=species==='willow',full=detail==='full';
  const group=new T.Group();
  group.scale.setScalar(height);
  parent.add(group);
  const width=spread/height;
  let state=seed>>>0;
  function random(){state=(1664525*state+1013904223)>>>0;return state/4294967296;}
  const offset=(seed%13)*.034+parent.position.x*.20;
  const weight=(p)=>[.038*Math.max(0,p.y-.23)**1.42+.026*(p.x*p.x+p.z*p.z)*T.MathUtils.smoothstep(p.y,.1,.38),0,offset+p.x*.63+p.z*.31,0];
  const positions=[],colors=[],flex=[],indices=[],samples=[];
  let leafCount=0;
  const put=(p,c,w,shade=1)=>{
    positions.push(p.x,p.y,p.z);
    colors.push(c.r*shade,c.g*shade,c.b*shade);
    flex.push(...w);
  };
  const woody=new T.Color(willow?0x868039:0x805431);
  const deep=new T.Color(mature?0x184e3d:willow?0x22613f:0x1f573c);
  const light=new T.Color(mature?0x91b954:willow?0xabc84c:0x90ba43);
  function spray(base,a){
    const len=mature?.045+random()*.075:willow?Math.min(.18+random()*.46,base.y*(.54+.36*random())):.08+random()*.102;
    if(len<.03)return;
    const reach=willow?.045+random()*.093:len;
    const bend=(random()-.5)*.91,tilt=(random()-.30)*.14;
    const path=u=>base.clone().add(radial(a+bend*u,reach*(willow?1-Math.exp(-3.4*u):u),
      willow?.046*Math.sin(Math.PI*u)-len*u**1.52:tilt*u+.038*Math.sin(Math.PI*u)));
    const origin=weight(base),drag=(willow?.82:.29)*(.67+random()*.53);
    const at=u=>[origin[0],len*(willow?.27:.21)*u**1.72,origin[2]+drag*u,0];
    const rings=willow?12:5;
    const side=radial(a+Math.PI/2,1,0);
    for(let j=0;j<=rings;j++){
      const u=j/rings,p=path(u),w=at(u),radius=(mature?.00055:.00135)*(1-.86*u);
      const normal=path(u+.001).sub(p).cross(side).normalize();
      const first=positions.length/3;
      for(let k=0;k<3;k++){
        const f=k*tau/3;
        put(p.clone().addScaledVector(side,radius*Math.cos(f)).addScaledVector(normal,radius*Math.sin(f)),woody,w);
        if(j){
          const l=first+k,r=first+(k+1)%3;
          indices.push(l-3,l,r,r,r-3,l-3);
        }
      }
    }
    if(random()<.12)samples.push([path(1),at(1)]);
    const count=mature?21:willow?Math.ceil(len*88)+8:full?16:11;
    const hue=random()*.45;
    for(let j=0;j<count;j++){
      const u=(j+.30+.45*random())/count,p=path(u),w=at(u);
      const angle=a+j*2.4+random()*.48;
      const size=(mature?.017:willow?.038:full?.031:.059)*(.78+.43*random())*(1-.25*u);
      const half=size*(willow?.085:.275);
      const dir=radial(angle,willow?.28+random()*.42:.83,willow?-.77:random()-.55).normalize();
      const tip=p.clone().addScaledVector(dir,size);
      const across=radial(angle+1.57,1,(random()-.5)*1.5).normalize();
      const mid=p.clone().lerp(tip,.44).add(vector(0,size*.08,0));
      const c=deep.clone().lerp(light,Math.min(.98,hue+.33*random()+.16*u+.11*p.y));
      c.multiplyScalar(.48+.34*base.y+.18*Math.min(1,Math.hypot(base.x,base.z)/width));
      const n=positions.length/3;
      put(p,c,w,.67);
      w[3]=size*.049;
      put(mid.clone().addScaledVector(across,-half),c,w,.88);
      put(mid.clone().add(vector(0,half*.35,0)),c,w,1.15);
      put(mid.clone().addScaledVector(across,half),c,w);
      w[3]=size*.135;
      put(tip,c,w,1.07);
      indices.push(n,n+1,n+2,n,n+2,n+3,n+1,n+4,n+2,n+2,n+4,n+3);
      leafCount++;
    }
  }
  const bark=new T.MeshStandardMaterial({vertexColors:true,roughness:.93});
  const generator=new TreeGenerator(bark).setSeed(seed).setTrunkLength(6).setTrunkRadius(.33)
    .setMinRadius(.008).setSectionLength(.56).setRadialSegments(full?10:6)
    .setChildren(full?[8,6,5]:[6,5,3]).setBranchAngle([57,47,54]).setUpPull(.32)
    .setLengthRatio(.83).setLengthVariance(.17).setBranchLengthFalloff(.15)
    .setTrunkClear(.38).setTaper(.88).setDroop(willow?.067:.046);
  if(mature)generator.setLevels(5).setChildren([9,7,5,4]).setRadialSegments(16)
    .setTrunkRadius(.46).setRadiusExponent(2.60).setRootFlare(.76).setTrunkClear(.32)
    .setBranchAngle([57,49,48,44]).setGnarl([.085,.17,.21,.26,.3]).setUpPull(.27);
  let boleRings=null;
  const trunk=generator.build(tubes=>{
    const bounds=new T.Box3();
    for(const {rings} of tubes)for(const r of rings)bounds.expandByPoint(r.pos);
    const size=bounds.getSize(vector()),center=bounds.getCenter(vector());
    for(const {rings,level} of tubes){
      for(const ring of rings){
        const p=ring.pos,t=Math.max(0,p.y/bounds.max.y);
        const s=Math.min(t*2,1);
        p.x=(p.x-center.x*s)*width*1.6/size.x+lean/height*t+.024*Math.sin(t*8);
        p.z=(p.z-center.z*s)*width*1.53/size.z;
        p.y=(1-(1-t)**1.36)*(willow?.97:.86);
        ring.radius*=.091;
      }
      if(level<2)continue;
      const shoots=mature?(level===4?4:2):level===2?2:willow?3:full?4:3;
      for(let j=0;j<shoots;j++){
        const ri=(rings.length-1)*(.27+.73*(j+random())/shoots);
        const k=Math.floor(ri);
        const base=rings[k].pos.clone().lerp(rings[k+1].pos,ri-k);
        spray(base,Math.atan2(base.z,base.x)+j*2.4+random());
      }
    }
    if(mature){
      tubes[0].radial=64;
      boleRings=tubes[0].rings;
      // Sweep the root buttresses through the very same tube mesh as the bole.
      // Ground samples are in metres relative to the foot of the tree.
      for(let i=0;i<8;i++){
        const angle=tau*(i+.40*random())/8,run=.105+.093*random(),turn=(random()-.5)*.78;
        const at=u=>{
          const a=angle+turn*u+.055*Math.sin(u*6+i);
          const point=radial(a,.024+run*u,0);
          const soil=groundAt(point.x*height,point.z*height)/height;
          point.y=soil+.039*(1-u)**2-.014*u;
          return point;
        };
        const rings=[];
        for(let j=0;j<=15;j++){
          const u=j/15,pos=at(u),tangent=at(Math.min(1,u+.001)).sub(at(Math.max(0,u-.001))).normalize();
          const normal=vector(0,1,0).cross(tangent).normalize();
          rings.push({pos,tangent,normal,radius:.031*(1-u)**1.48+.00065});
        }
        tubes.push({rings,level:1,radial:12});
      }
    }
  });
  group.add(trunk);
  const woodFlex=[],woodColors=[],pos=trunk.geometry.attributes.position;
  if(boleRings){
    for(let j=0;j<boleRings.length;j++){
      const center=boleRings[j].pos;
      for(let k=0;k<64;k++){
        const i=64*j+k,p=vector().fromBufferAttribute(pos,i),theta=k*tau/64;
        const taper=1-T.MathUtils.smoothstep(center.y,.08,.49);
        const flute=1+taper*(.105*Math.sin(7*theta+center.y*11)+.057*Math.cos(11*theta-center.y*7));
        pos.setXYZ(i,center.x+(p.x-center.x)*flute,p.y,center.z+(p.z-center.z)*flute);
      }
    }
  }
  for(let i=0;i<pos.count;i++){
    const p=vector().fromBufferAttribute(pos,i);
    woodFlex.push(...weight(p));
    const tone=new T.Color(0x69503b).multiplyScalar(.59+.46*random()+.15*Math.sin(p.x*494+p.z*383));
    woodColors.push(tone.r,tone.g,tone.b);
  }
  function attach(mesh,weights,tints,leaf){
    const g=mesh.geometry;
    g.setAttribute('flex',new T.Float32BufferAttribute(weights,4));
    g.setAttribute('color',new T.Float32BufferAttribute(tints,3));
    g.computeVertexNormals();
    g.computeBoundingSphere();
    g.boundingSphere.radius+=.24;
    mesh.castShadow=mesh.receiveShadow=true;
    bind(mesh.material,clock,leaf);
    mesh.customDepthMaterial=bind(new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide}),clock,false);
  }
  attach(trunk,woodFlex,woodColors,false);
  const geometry=new T.BufferGeometry();
  geometry.setAttribute('position',new T.Float32BufferAttribute(positions,3));
  geometry.setIndex(indices);
  const foliage=new T.Mesh(geometry,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.75}));
  attach(foliage,flex,colors,true);
  group.add(foliage);
  function update(time,strength=1){
    clock.treeTime.value=time;
    clock.treeWind.value=strength;
  }
  update.leafCount=leafCount;
  update.probe=camera=>{
    const project=p=>camera?p.project(camera).toArray():p.toArray();
    return {root:project(group.getWorldPosition(vector())),tips:samples.map(([p,[x,y,delay]])=>{
      const t=clock.treeTime.value-delay,g=wave(t);
      const shift=vector((x+y)*g,.135*y*g*g,(.24*x+.32*y)*wave(t-.39));
      return project(group.localToWorld(p.clone().addScaledVector(shift,clock.treeWind.value)));
    })};
  };
  return update;
}
