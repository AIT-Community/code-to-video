// A separate layout inspection. Does not change the film camera or animation clock.
export function orbitLayout(q,{range=12.5,elevation=0.97,target=[0,.42,0],fov=36}={}){
  const a=q*2*Math.PI,w=range*Math.cos(elevation);
  return {eye:[target[0]+w*Math.sin(a),target[1]+range*Math.sin(elevation),target[2]+w*Math.cos(a)],
    look:target,focus:target,fov,blur:.85,shift:0};
}


// One revolution. The speed ramps integrate to exactly one turn.
// The elevation rises behind the ridge; the spherical distance and focal length stay fixed.
export function orbitFilm(q,{range=11.85,target=[0,.64,0],fov=34.4,
  front=.46,rear=1.05,reframe=.058,start=.078125,stop=.890625,ease=.118}={}){
  if(!(start>=0&&start<stop&&stop<=1&&ease>0&&ease<.5))throw Error('Invalid orbit timing');
  const t=Math.max(0,Math.min(1,(q-start)/(stop-start)));
  const integral=u=>ease*(u*u*u-.5*u**4);
  const turn=t<ease?integral(t/ease)/(1-ease):
    t>1-ease?1-integral((1-t)/ease)/(1-ease):(t-.5*ease)/(1-ease);
  const arc=turn===1?0:turn,back=.5-.5*Math.cos(arc*2*Math.PI);
  const pose=orbitLayout(arc,{range,elevation:front+(rear-front)*back,target,fov});
  return {...pose,turn,blur:1.75,raise:back*reframe};
}
// Reframe vertically without zooming. Call after camera.updateProjectionMatrix().
export function frameOrbit(camera,pose){
  if(!pose.raise)return;
  camera.projectionMatrix.elements[9]-=pose.raise*camera.projectionMatrix.elements[5];
  camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
}
