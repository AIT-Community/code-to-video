// Local trusted Three.js exports only.
const {chromium}=require("playwright-core"),fs=require("fs"),path=require("path"),assert=require("node:assert/strict");
const {pathToFileURL}=require("url");
(async()=>{
  const [app,briefPath]=process.argv.slice(2),brief=JSON.parse(fs.readFileSync(briefPath,'utf8'));
  assert(brief.features.every(f=>!f.asset.startsWith('TODO ')),'Missing model assets');
  const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||chromium.executablePath()});
  try{
    const p=await b.newPage({viewport:{width:800,height:640}});
    await p.context().setOffline(true);
    await p.goto(pathToFileURL(path.resolve(app)).href+'?frame=0');
    await p.waitForFunction(()=>window.livingPage);
    const minima={};
    for(let i=0;i<17;i++){
      const [v,h]=await p.evaluate(i=>{
        livingPage.frame(livingPage.grow+livingPage.period*i/16);
        return [livingPage.visibility(),livingPage.audit().harbor];
      },i);
      for(const [k,c] of Object.entries(brief.palette))assert.equal(k==='hair'?'#'+h.hair:h.palette[k],c,k);
      assert.equal(h.bay.distance,brief.estimates.projectionDistanceM);
      const ids=Object.fromEntries(brief.features.map(f=>[f.id,f.mask]));
      for(const a of brief.features){
         if(!a.mask){assert(a.manual,'Missing check '+a.id);continue;}
         const n=v[a.mask]?.count;
         assert(n>=a.minPx,'Occluded at sample '+i+' '+a.mask+' pixels '+n);
         minima[a.id]=Math.min(minima[a.id]??Infinity,n);
      }
      const xs=brief.leftToRight.map(id=>v[ids[id]].x);
      assert(xs.slice(1).every((x,i)=>x>xs[i]),'Landmarks out of order');
    }
    console.log('17 views, minimum approximate opaque coverage in 600px audit',minima);
    console.log('Manual review required', brief.features.filter(f=>f.manual).map(f=>f.id));
  }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
