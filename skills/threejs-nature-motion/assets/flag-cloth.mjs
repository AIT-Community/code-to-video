import * as T from 'three';

// Generate the statutory graphic without hand-painted text, symbols or stars.
export function chinaFlagTexture() {
  const canvas = document.createElement('canvas');
  canvas.width = 900;
  canvas.height = 600;
  const ink=canvas.getContext('2d');
  ink.fillStyle='#de2910';ink.fillRect(0,0,900,600);
  ink.scale(30,30);
  ink.fillStyle='#ffde00';
  function star(x,y,r,rotation){
    ink.beginPath();
    for(let i=0;i<10;i++){
      const a=rotation+i*Math.PI/5, l=r*(i%2?.381966:1);
      const px=x+l*Math.cos(a),py=y+l*Math.sin(a);
      i?ink.lineTo(px,py):ink.moveTo(px,py);
    }
    ink.closePath();ink.fill();
  }
  star(5,5,3,-Math.PI/2);
  for(const [x,y] of [[10,2],[12,4],[12,7],[10,9]])star(x,y,1,Math.atan2(5-y,5-x));
  const map=new T.CanvasTexture(canvas);
  map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;
  return map;
}

export function hangFlag(parent, {poleHeight, width, texture}) {
  const across=72, down=36;
  const height=width/1.5;
  const geometry=new T.PlaneGeometry(width,height,across,down);
  const position=geometry.attributes.position;
  position.setUsage(T.DynamicDrawUsage);
  const weave=document.createElement('canvas');
  weave.width=weave.height=64;
  const ink=weave.getContext('2d');
  ink.fillStyle='#838383';ink.fillRect(0,0,64,64);
  for(let i=0;i<64;i+=2) {
    ink.fillStyle=i%4===0?'#969696':'#757575';
    ink.fillRect(i,0,1,64);ink.fillRect(0,i,64,1);
  }
  const threads=new T.CanvasTexture(weave);
  threads.wrapS=threads.wrapT=T.RepeatWrapping;
  threads.repeat.set(10,7);
  const material=new T.MeshStandardMaterial({
    map:texture,bumpMap:threads,bumpScale:.00059,side:T.DoubleSide,roughness:.91,metalness:0,
    emissive:0x681409,emissiveIntensity:.21
  });
  const flutter={value:0};
  material.onBeforeCompile=shader=>{
    shader.uniforms.flagFlutter=flutter;
    shader.fragmentShader='uniform float flagFlutter;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
      vec2 panel=vec2(vMapUv.x,1.-vMapUv.y);
      float clothLoose=pow(panel.x,1.30);
      float fold=cos(panel.x*10.5-flagFlutter*3.55+panel.y*.95);
      fold+=.45*cos(panel.x*22.1-flagFlutter*4.65+panel.y*1.51);
      float foldLight=.74+.36*smoothstep(-.91,.88,fold);
      float translucency=pow(.51+.49*foldLight,3.);
      float seam=1.-smoothstep(.007,.014,min(panel.y,1.-panel.y));
      outgoingLight*=mix(1.,foldLight,clothLoose);
      outgoingLight+=diffuseColor.rgb*vec3(.11,.07,.064)*translucency;
      outgoingLight*=1.-.18*seam;
      #include <opaque_fragment>`);
  };
  material.customProgramCacheKey=()=> 'soft-backlit-flag-cloth';
  const flag=new T.Mesh(geometry,material);
  flag.position.set(-.003,poleHeight-.016,.003);
  flag.castShadow=true;flag.receiveShadow=false;flag.frustumCulled=false;
  parent.add(flag);

  function draw(time){
    flutter.value=time;
    const puff=.50+.26*Math.sin(time*1.65)+.17*Math.sin(time*2.8+.32);
    for(let row=0;row<=down;row++){
      let x=0,z=0;
      const v=row/down;
      for(let col=0;col<=across;col++){
        const u=col/across,tip=u**1.42;
        if(col){
          const curl=.53*Math.sin(u*10.5-time*3.55+v*.95)+.22*Math.sin(u*22.1-time*4.65+v*1.51);
          const looseCurl=u**5*(.34+.40*Math.sin(time*3.79-v*2.32));
          const angle=.29+u*(curl*(.53+puff)+.25*v)+looseCurl;
          x -= width/across*Math.cos(angle);
          z += width/across*Math.sin(angle);
        }
        const sag=-height*tip*(.21+.14*v-.17*puff);
        const hem=height*tip*(.108*Math.sin(u*11.3-time*4.8+v*2.15)+.071*Math.sin(u*19.-time*6.1-v*2.));
        const y=-v*height+sag+hem*(.48+.52*Math.abs(2*v-1));
        position.setXYZ(row*(across+1)+col,x,y,z);
      }
    }
    position.needsUpdate=true;
    geometry.computeVertexNormals();
  }
  draw(0);
  draw.probe=()=>{
    const grid=(row,col)=>new T.Vector3().fromBufferAttribute(position,row*(across+1)+col).toArray();
    return {
      hoist:[grid(0,0),grid(down/2,0),grid(down,0)],
      free:[grid(0,across),grid(down/2,across),grid(down,across)],
      restWidth:width,restHeight:height
    };
  };
  return draw;
}
