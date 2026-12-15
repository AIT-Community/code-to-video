// A single pass. Both endpoints hold; there is no cycle or dissolve.
export function centerArc(t,{start=4,end=21,halfAngle=18,centerAngle=0,range=11.85,
 elevation=.46,target=[0,.64,0],fov=34.4}={}){
 if(!(end>start && range>0 && halfAngle>0 && halfAngle<90 && Number.isFinite(centerAngle)))throw Error('Invalid arc');
 const u=Math.max(0,Math.min(1,(t-start)/(end-start)));
 const a=(centerAngle+(2*u*u*(3-2*u)-1)*halfAngle)*Math.PI/180,w=range*Math.cos(elevation);
 return {eye:[target[0]+w*Math.sin(a),target[1]+range*Math.sin(elevation),target[2]+w*Math.cos(a)],
   look:target,focus:target,blur:1.75,fov,shift:0};
}



// One push-in and one pull-out along a monotonic arc around a fixed target.
export function centerDollyArc(seconds,{
 start=4.5,end=22.7,panEnd=end,centerAngle=0,halfAngle=90,elevation=.52,
 wide=15.4,near=10.45,target=[0,.64,0],fov=26.4,blur=1.2,
 approach=.21,close=.47,leave=.54,retreat=.86,ease=.125
}={}){
 const finite=[seconds,start,end,panEnd,centerAngle,halfAngle,elevation,wide,near,fov,blur,approach,close,leave,retreat,ease,...target].every(Number.isFinite);
 if(!(finite&&target.length===3&&end>start&&panEnd>start&&panEnd<=end&&halfAngle>0&&halfAngle<=90&&Math.abs(elevation)<Math.PI/2&&
      wide>near&&near>0&&fov>0&&fov<90&&blur>=0&&
      approach>=0&&approach<close&&close<=leave&&leave<retreat&&retreat<=1&&ease>0&&ease<.5)){
   throw Error('Invalid center dolly arc');
 }
 const clamp=x=>Math.max(0,Math.min(1,x));
 const t=clamp((seconds-start)/(end-start));
 const pan=clamp((seconds-start)/(panEnd-start));
 const ramp=x=>ease*x*x*x*(1-.5*x);
 const turn=pan<ease?ramp(pan/ease)/(1-ease):
   pan>1-ease?1-ramp((1-pan)/ease)/(1-ease):(pan-.5*ease)/(1-ease);
 const smoother=x=>{const u=clamp(x);return u*u*u*(10+u*(-15+6*u));};
 const inward=smoother((t-approach)/(close-approach));
 const outward=smoother((t-leave)/(retreat-leave));
 const range=wide-(wide-near)*(inward-outward);
 const angle=(centerAngle+(2*turn-1)*halfAngle)*Math.PI/180;
 const horizontal=range*Math.cos(elevation);
 return {
   eye:[target[0]+horizontal*Math.sin(angle),target[1]+range*Math.sin(elevation),target[2]+horizontal*Math.cos(angle)],
   look:target,focus:target,fov,blur,shift:0
 };
}
