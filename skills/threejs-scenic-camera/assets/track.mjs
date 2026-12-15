// Shape-preserving cubic track. Rows carry seconds, eye, look, focus, field of view and blur.
export function cameraTrack(rows) {
  const points=rows.map(([t,eye,look,focus,fov,blur])=>[t,...eye,...look,...focus,fov,blur]);
  if(points.length<2||points.some((p,i)=>p.length!==12||p.some(x=>!Number.isFinite(x))||(i&&p[0]<=points[i-1][0])))
    throw Error('Invalid camera keyframes');
  function velocity(i,j){
    const [a,b,c]=[points[i-1],points[i],points[i+1]];
    if(!a||!c)return 0;
    const l=(b[j]-a[j])/(b[0]-a[0]),r=(c[j]-b[j])/(c[0]-b[0]);
    return l*r<=0?0:2*l*r/(l+r);
  }
  return t=>{
    let i=0;while(i+2<points.length&&t>points[i+1][0])i++;
    const a=points[i],b=points[i+1],h=b[0]-a[0],u=Math.max(0,Math.min(1,(t-a[0])/h));
    const v=u===1?b:u===0?a:a.map((x,j)=>x+(b[j]-x)*u*u*(3-2*u)+h*u*(1-u)*((1-u)*velocity(i,j)-u*velocity(i+1,j)));
    return {eye:v.slice(1,4),look:v.slice(4,7),focus:v.slice(7,10),fov:v[10],blur:v[11]};
  };
}
