// Fixed-size parallel dolly. Blend wide and close *images*, never interpolate their lenses.
export function sidePass({from,to,eye,look,focus,fov,blur,start,end,fade,holdUntil=end,anchorDepth=0}){
  if(!(from<to && fade>0 && start>=fade && start<end && end<=holdUntil && holdUntil+fade<=1 && anchorDepth>=0))
    throw Error('Invalid left-to-right slide');
  const ramp=u=>{u=Math.min(1,Math.max(0,u));return u*u*(3-2*u)};
  return q=>{
    const x=from+(to-from)*ramp((q-start)/(end-start)),shift=([a,b,c])=>[a+x,b,c];
    return {eye:shift(eye),look:shift(look),focus:shift(focus),fov,blur,
      shift:anchorDepth?-x/anchorDepth:0,
      weight:ramp(1+(q-start)/fade)*ramp(1-(q-holdUntil)/fade)};
  };
}
