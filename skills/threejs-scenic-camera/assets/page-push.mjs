import {MathUtils} from 'three';

// A page can name a single point of interest. The hold and return share the same path.
export function pagePush(shot,config,time,duration=Infinity){
  const {from,to,hold,back,scale,look,yawOffset=0,elevation}=config;
  if(!(from<to&&to<=hold&&hold<back&&scale>0&&scale<1))throw Error('Invalid page push');
  const clock=time*Math.max(1,(back+.21)/duration);
  const amount=MathUtils.smootherstep(clock,from,to)-MathUtils.smootherstep(clock,hold,back);
  if(amount<=0)return shot;
  const [dx,dy,dz]=shot.eye.map((value,i)=>value-shot.look[i]);
  const horizontal=Math.hypot(dx,dz);
  const range=Math.hypot(horizontal,dy)*MathUtils.lerp(1,scale,amount);
  const flat=Math.atan2(dy,horizontal);
  const tilt=MathUtils.lerp(flat,elevation??flat,amount);
  const yaw=Math.atan2(dx,dz)+MathUtils.degToRad(yawOffset)*amount;
  const target=shot.look.map((value,i)=>MathUtils.lerp(value,look[i],amount));
  return {...shot,look:target,focus:target,eye:[
    target[0]+range*Math.cos(tilt)*Math.sin(yaw),
    target[1]+range*Math.sin(tilt),
    target[2]+range*Math.cos(tilt)*Math.cos(yaw)
  ]};
}
