const assert = require('node:assert/strict');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright-core');

async function main() {
  const file=process.argv[2];
  assert(file,'Usage: node scripts/check-dolly-arc.cjs preview.html');
  const browser=await chromium.launch({
    executablePath:process.env.CHROMIUM_PATH || chromium.executablePath()
  });
  try {
    const page=await browser.newPage({viewport:{width:960,height:768}});
    const errors=[];
    page.on('pageerror',error=>errors.push(error.message));
    page.on('console',msg=>{if(msg.type()==='error')errors.push(msg.text())});
    await page.context().setOffline(true);
    await page.goto(pathToFileURL(path.resolve(file)).href+'?frame=0');
    await page.waitForFunction(()=>window.livingPage);
    const {config,target,rows}=await page.evaluate(()=>{
      const config=LIVING_BOOK.dollyArc;
      const target=config.target??LIVING_BOOK.arc?.target??[0,.64,0];
      const {grow,span}=livingPage;
      const start=config.start??grow*.56,end=config.end??grow+span*.92;
      const times=[0,grow*.5,...Array.from({length:25},(_,i)=>start+(end-start)*i/24),grow+span-.02];
      const rows=times.sort((a,b)=>a-b).map(time=>{
        livingPage.frame(time);
        return {time,...livingPage.cameraPose(),...livingPage.cameraAudit()};
      });
      return {config,target,rows};
    });
    const origin=rows[0],last=rows.at(-1),angle=config.halfAngle??90,wide=config.wide??15.4,near=config.near??10.45;
    assert(origin.margin>.02 && last.margin>.02,'Wide endpoints clip the book');
    assert(Math.abs(last.yaw-origin.yaw-2*angle)<1e-5,'Incorrect sweep angle');
    const distances=rows.map(({eye})=>Math.hypot(...eye.map((x,i)=>x-target[i])));
    assert(Math.abs(distances[0]-wide)<1e-6 && Math.abs(distances.at(-1)-wide)<1e-6);
    assert(Math.abs(Math.min(...distances)-near)<.006,'Closest range was not reached');
    let approached=false,retreated=false;
    rows.forEach((row,i)=>{
      assert.deepEqual(row.focus,target);
      assert.deepEqual(row.look,target);
      const direction=row.eye.map((pos,j)=>(target[j]-pos)/distances[i]);
      assert(Math.hypot(...direction.map((x,j)=>x-row.direction[j]))<1e-6,'Optical axis drifts away from the target');
      assert(row.fov===origin.fov && row.zoom===origin.zoom && row.offset===0,'Unexpected zoom or shift');
      if(!i)return;
      assert(row.yaw>=rows[i-1].yaw-1e-6,'Orbit reverses direction');
      const delta=distances[i]-distances[i-1];
      if(delta<-.0001){
        assert(!retreated,'More than one approach');
        approached=true;
      }
      if(delta>.0001){
        assert(approached,'Moves away before the approach');
        retreated=true;
      }
    });
    assert(approached&&retreated);
    assert.deepEqual(errors,[]);
    const closer=rows.find((_,i)=>Math.abs(distances[i]-near)<.006);
    console.log(JSON.stringify({
      angles:[origin.yaw,last.yaw],
      range:[wide,near,wide],
      fixedTarget:target,
      closestAt:closer.time,
      bookWidthsAtEnds:[origin.width,last.width],
      nearestBookMargin:closer.margin,
      samples:rows.length
    }));
  } finally {
    await browser.close();
  }
}

main().catch(error=>{console.error(error);process.exitCode=1;});
