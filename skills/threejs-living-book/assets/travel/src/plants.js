import * as T from 'three';
import { V, place, rng, tau } from './model.js';
import { group } from './craft.js';

const {sin,cos,PI}=Math;
const UP=V(0,1,0);
const pigment=new Map();
const foliage=new T.MeshStandardMaterial({
  vertexColors:true,side:T.DoubleSide,roughness:.85
});

function tint(hex){
  if(!pigment.has(hex))pigment.set(hex,new T.Color(hex));
  return pigment.get(hex);
}
function frame(axis,normal){
  const across=axis.clone().cross(normal).normalize();
  if(across.lengthSq()<.00001)across.set(1,0,0);
  return [across,across.clone().cross(axis).normalize()];
}

// All pieces retain their own outline in one indexed, vertex-colored mesh
// per motion group. Keeps the leaves and the model's shadow in the same pose.
export class PlantMesh {
  positions=[];
  colors=[];
  indices=[];
  windSpans=[];
  vertex(point,color,value=1){
    this.positions.push(point.x,point.y,point.z);
    this.colors.push(color.r*value,color.g*value,color.b*value);
  }
  leaf(start,tip,width,lift,color,normal=UP,shape='leaf'){
    const axis=tip.clone().sub(start).normalize();
    const [across,face]=frame(axis,normal);
    const shade=tint(color),first=this.positions.length/3;
    const sections=shape==='grass'?4:3;
    const broad=shape==='bract'?.69:shape==='petal'?.76:1;
    for(let j=0;j<=sections;j++){
      const u=j/sections;
      const seam=start.clone().lerp(tip,u).addScaledVector(face,sin(PI*u)*lift);
      const profile=shape==='grass'?(1-u)*(.74+.39*sin(PI*u)):Math.pow(sin(PI*u),broad);
      const radius=width*Math.max(.014,profile);
      const fold=shape==='grass'?-radius*.26:shape==='petal'?radius*.26:-radius*.17;
      for(const k of [-1,0,1]){
        const point=seam.clone().addScaledVector(across,k*radius).addScaledVector(face,Math.abs(k)*fold);
        this.vertex(point,shade,(.84+.16*u)*(k===0?1.13:k>0?.90:1));
      }
      if(j>0){
        const i=first+j*3;
        for(const k of [0,1])this.indices.push(i+k-3,i+k,i+k+1,i+k-3,i+k+1,i+k-2);
      }
    }
  }
  stem(points,radius,tipRadius,color){
    const shade=tint(color),first=this.positions.length/3;
    const sides=5;
    for(let j=0;j<points.length;j++){
      const along=points[Math.min(j+1,points.length-1)].clone().sub(points[Math.max(j-1,0)]).normalize();
      const [side,face]=frame(along,Math.abs(along.y)>.86?V(0,0,1):UP);
      const width=T.MathUtils.lerp(radius,tipRadius,j/(points.length-1));
      for(let k=0;k<sides;k++){
        const theta=tau*k/sides;
        this.vertex(points[j].clone().addScaledVector(side,width*cos(theta)).addScaledVector(face,width*sin(theta)),shade,.88+.13*sin(theta+j*.34));
      }
      if(j>0){
        for(let k=0;k<sides;k++){
          const a=first+j*sides+k,b=first+j*sides+(k+1)%sides;
          this.indices.push(a-sides,a,b,a-sides,b,b-sides);
        }
      }
    }
  }
  sway(first,root,length,amplitude,radial=false){
    this.windSpans.push({first,last:this.positions.length/3,root,length,amplitude,radial});
  }
  finish(parent,name,cast=true,wind=null,delay=0){
    if(!this.indices.length)return;
    const geometry=new T.BufferGeometry();
    geometry.setAttribute('position',new T.Float32BufferAttribute(this.positions,3));
    geometry.setAttribute('color',new T.Float32BufferAttribute(this.colors,3));
    geometry.setIndex(this.indices);
    geometry.computeVertexNormals();
    const mesh=place(parent,geometry,foliage,0,0,0);
    mesh.name=name;
    mesh.castShadow=cast;
    if(wind && this.windSpans.length){
      const bend=new Float32Array(this.positions.length/3*4);
      for(const {first,last,root,length,amplitude,radial} of this.windSpans){
        for(let i=first;i<last;i++){
          const dx=this.positions[i*3]-root.x,dy=this.positions[i*3+1]-root.y,dz=this.positions[i*3+2]-root.z;
          const fraction=(radial?Math.hypot(dx,dy,dz):dy)/length;
          const flex=T.MathUtils.clamp(fraction,0,1)**1.8;
          bend.set([root.x,root.y,root.z,flex*amplitude],i*4);
        }
      }
      geometry.setAttribute('plantBend',new T.BufferAttribute(bend,4));
      wind.bind(mesh,delay);
    }
    return mesh;
  }
}

const oliveLeaf=[0x74815f,0x889672,0xa4ae8c,0xb6c1a0,0x667955,0x7f946d];
const hardyLeaf=[0x657b49,0x859859,0x8aa064,0xa1ad76,0x58754c];
const grassLeaf=[0x7b874f,0x89966a,0x6b7d52,0xa4a376,0x89905b,0x667a4c,0xaa9d70];
const vineLeaf=[0x345839,0x496c3f,0x648349,0x758e55,0x456943,0x698642];
const bracts=[0xcb235f,0xd7306f,0xe94c83,0xf2769f,0xa8265c,0xe74087];
const pink=[0xd14577,0xe36d8d,0xf4a2a6,0xe8849e,0xc95283];
const lavender=[0xa489b0,0xb5a1c6,0xc7b8d7,0xe1d5e9,0x9983a4];
const pick=(r,a)=>a[Math.floor(r()*a.length)];
const vector=(angle,radius,y)=>V(cos(angle)*radius,y,sin(angle)*radius);

export function grassTuft(mesh,base,height,r,count=8){
  const first=mesh.positions.length/3,shift=r()*tau;
  for(let j=0;j<count;j++){
    const a=shift+j*2.4+r()*.44;
    const blade=height*(.48+.62*r()),lean=height*(.23+.53*r());
    const start=base.clone().add(vector(a,.002+r()*.09*height,0));
    const normal=vector(a+.3,1,.27);
    mesh.leaf(start,start.clone().add(vector(a,lean,blade)),blade*(.055+.064*r()),blade*.29,pick(r,grassLeaf),normal,'grass');
  }
  if(r()<.34){
    const a=r()*tau,path=base.clone().add(vector(a,height*.28,height*1.17));
    mesh.stem([base,base.clone().lerp(path,.58).add(V(0,height*.12,0)),path],height*.027,height*.012,0xa79568);
    for(let j=0;j<3;j++){
      const start=path.clone().add(vector(a,0,-height*.085*j));
      mesh.leaf(start,start.clone().add(vector(a+.42*j,height*.085,height*.13)),height*.028,height*.012,0xc3b07e);
    }
  }
  mesh.sway(first,base,height,.29*height);
}

export function scrub(mesh,base,height,spread,r,twigs=4){
  const first=mesh.positions.length/3;
  for(let j=0;j<twigs;j++){
    const a=j*2.4+r()*.57;
    const end=base.clone().add(vector(a,spread*(.36+.48*r()),height*(.58+.40*r())));
    mesh.stem([base,base.clone().lerp(end,.46),end],height*.046,height*.013,0x766c54);
    for(let k=0;k<6;k++){
      const u=.30+.115*k;
      const start=base.clone().lerp(end,u);
      const yaw=a+(k%2===0?1:-1)*(.67+r()*.43);
      const length=height*(.67+(1-u)*.48);
      const tip=start.clone().add(vector(yaw,length*.88,length*(.10+r()*.20)));
      mesh.leaf(start,tip,length*(.207+.075*r()),length*.15,pick(r,hardyLeaf),vector(yaw+1,.63,.82));
    }
  }
  mesh.sway(first,base,height,.125*height);
}

export function oliveTree(parent,height,spread,seed,wind){
  const r=rng(seed),trunk=new PlantMesh();
  const foot=V(0,0,0),neck=V(-.17*spread,height*.31,.065*spread);
  const bend=V(.03*spread,height*.51,-.18*spread),fork=V(-.05*spread,height*.66,-.09*spread);
  trunk.stem([foot,neck,bend,fork],height*.059,height*.012,0x77624a);
  trunk.stem([V(-.071*spread,-.009,.16*spread),neck.clone().lerp(foot,.56),neck],.020*height,.008*height,0x8c7459);
  trunk.stem([V(.30*spread,-.008,-.11*spread),neck.clone().lerp(foot,.62)],.031*height,.013*height,0x6c5d48);
  trunk.finish(parent,'olive-trunk');

  for(let j=0;j<11;j++){
    const tier=j<3?0:j<7?1:2;
    const a=j*2.4+r()*.51;
    const base=tier===0?neck.clone():tier===1?bend.clone():bend.clone().lerp(fork,.62);
    const branch=group(parent,base.x,base.y,base.z);
    const parts=new PlantMesh();
    const reach=spread*([.87,.78,.51][tier]+.23*r());
    const crown=height*([.66,.80,.91][tier]+.11*r())-base.y;
    const tip=vector(a,reach,crown), elbow=vector(a-.24,reach*.52,crown*.73);
    parts.stem([V(0,0,0),elbow,tip],.022*height,.0033*height,0x847158);
    const sprays=5+Math.floor(r()*4);
    for(let k=0;k<sprays;k++){
      const u=.17+k*.77/(sprays-1);
      const side=a+(k%2===0?1:-1)*(.43+.77*r());
      const origin=elbow.clone().lerp(tip,u);
      const span=spread*(.23+.24*r());
      const end=origin.clone().add(vector(side,span,height*(r()*.15-.038)));
      const curve=origin.clone().lerp(end,.51).add(V(0,height*.048,0));
      parts.stem([origin,curve,end],.0063*height,.0017*height,0x9a8561);
      for(let row=0;row<7;row++){
        const node=row<3?origin.clone().lerp(curve,.34+.25*row):curve.clone().lerp(end,(row-2)*.22);
        for(const sign of [-1,1]){
          const yaw=side+sign*(.59+r()*.77);
          const length=height*(.113+.066*r())*(1-row*.041);
          const droop=(r()-.57)*.115;
          const leafTip=node.clone().add(vector(yaw,length,height*droop));
          const shade=tier===0?pick(r,[oliveLeaf[0],oliveLeaf[1],oliveLeaf[4],oliveLeaf[5]]):pick(r,oliveLeaf);
          parts.leaf(node,leafTip,length*(.169+.052*r()),length*.12,shade,vector(yaw+1.1,.57,.83));
        }
      }
    }
    parts.sway(0,V(0,0,0),Math.max(reach,crown)*1.18,height*.051,true);
    parts.finish(branch,'olive-twigs',true,wind,.10+tier*.10+(j%3)*.071);
  }
}

function blossom(mesh,center,size,color,r,petals){
  const normal=vector(r()*tau,.31,1).normalize();
  const [across,along]=frame(normal,V(.6,.1,1));
  const angle=r()*tau;
  for(let i=0;i<petals;i++){
    const t=angle+i*tau/petals;
    const axis=along.clone().multiplyScalar(cos(t)).addScaledVector(across,sin(t));
    const base=center.clone().addScaledVector(axis,size*.12);
    const tip=center.clone().addScaledVector(axis,size*(.85+.19*r())).addScaledVector(normal,size*.22);
    mesh.leaf(base,tip,size*(petals===7?.20:.255),-size*.14,color,normal,'petal');
  }
  for(let j=0;j<3;j++){
    const a=angle+j*2.4;
    const tip=center.clone().addScaledVector(across,size*.23*sin(a)).addScaledVector(along,size*.23*cos(a)).addScaledVector(normal,size*.27);
    mesh.leaf(center,tip,size*.106,size*.058, j===0?0xe1b760:0xeed48b,normal,'petal');
  }
}

export function flowerBed(mesh,height,spread,kind,r){
  const heads=kind===1?27:34;
  for(let j=0;j<heads;j++){
    const a=j*2.4+r()*.6,reach=spread*Math.sqrt(r());
    const y=height*(.24+.60*r());
    const base=vector(a,reach*.64,-.006);
    const tip=vector(a,reach,y);
    const middle=base.clone().lerp(tip,.52).add(vector(a+.65,spread*.11,height*.07));
    mesh.stem([base,middle,tip],height*.024,height*.009,0x657650);
    for(let k=0;k<4;k++){
      const attach=k<2?base.clone().lerp(middle,.44+.38*k):middle.clone().lerp(tip,.27+.31*(k-2));
      const yaw=a+(k%2===0?1:-1)*(1+r()*.5);
      const leaf=attach.clone().add(vector(yaw,height*(.21+.19*r()),height*.13));
      mesh.leaf(attach,leaf,height*(kind===1?.080:.046),height*.05,pick(r,hardyLeaf),vector(yaw+.65,.33,.76));
    }
    if(kind===1){
      blossom(mesh,tip,height*(.125+.070*r()),j%7===0?0xf5e5c9:pick(r,pink),r,7);
    }else{
      for(let k=0;k<3;k++){
        const f=tip.clone().add(vector(a+k*2.4,height*(.038+.047*r()),height*(.014+.07*r())));
        mesh.stem([tip,f],height*.012,height*.008,0x808e5c);
        blossom(mesh,f,height*(.079+.042*r()),pick(r,lavender),r,5);
      }
    }
  }
}

function bougainvillea(mesh,center,size,normal,r){
  const [across,along]=frame(normal,V(.3,1,.67));
  const start=r()*tau;
  const color=pick(r,bracts);
  for(let j=0;j<3;j++){
    const a=start+j*tau/3;
    const axis=across.clone().multiplyScalar(cos(a)).addScaledVector(along,sin(a));
    const tip=center.clone().addScaledVector(axis,size*(.80+.24*r())).addScaledVector(normal,size*.32);
    mesh.leaf(center,tip,size*(.34+.107*r()),size*.14,color,normal,'bract');
    const tube=center.clone().addScaledVector(axis,size*.28).addScaledVector(normal,size*.33);
    mesh.stem([center,tube],size*.053,size*.04,0xcab077);
    mesh.leaf(tube,tube.clone().addScaledVector(axis,size*.13).addScaledVector(normal,size*.04),size*.09,size*.02,0xf3ebca,normal,'petal');
  }
}

// Oval leaves and clusters of three colored bracts meet the same stem.
export function vineSprays(mesh,base,radius,count,r){
  for(let i=0;i<count;i++){
    const a=i*2.4+r()*.52,reach=radius*(.41+.63*r());
    const end=base.clone().add(vector(a,reach,(r()-.15)*radius*.85));
    const shoulder=base.clone().lerp(end,.51).add(V(0,.14*radius,0));
    mesh.stem([base,shoulder,end],.028*radius,.011*radius,0x74654d);
    for(let k=0;k<5;k++){
      const p=shoulder.clone().lerp(end,k*.21),yaw=a+(k%2===0?1:-1)*(1+.48*r());
      const length=radius*(.40+.27*r());
      const axis=vector(yaw,length,(r()-.17)*length*.73);
      mesh.leaf(p,p.clone().add(axis),length*.235,length*.102,pick(r,vineLeaf),vector(yaw+1,.37,.75));
    }
    if(r()<.84){
      const normal=V(cos(a)*.52,.48+r()*.46,.49+sin(a)*.30).normalize();
      bougainvillea(mesh,end,radius*(.34+.16*r()),normal,r);
    }
  }
}

export function looseBract(){
  const mesh=new PlantMesh();
  mesh.leaf(V(-.89,0,0),V(.91,.18,0),.58,.30,0xffffff,UP,'bract');
  const geometry=new T.BufferGeometry();
  geometry.setAttribute('position',new T.Float32BufferAttribute(mesh.positions,3));
  geometry.setIndex(mesh.indices);
  geometry.computeVertexNormals();
  return geometry;
}
