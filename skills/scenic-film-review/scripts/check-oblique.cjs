const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');

async function main(){
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH || chromium.executablePath()
  });
  try {
    const page = await browser.newPage({viewport: {width:960,height:768}});
    await page.context().setOffline(true);
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
    await page.goto(pathToFileURL(path.resolve(process.argv[2])).href + '?frame=0');
    await page.waitForFunction(()=>window.livingPage);
    const result = await page.evaluate(()=>{
      const times=[0,4.15,5.5,8,12.5,17,21,23.98];
      return times.map(time=>{
        livingPage.frame(time);
        const view=livingPage.cameraAudit();
        if(time<livingPage.grow)return {time,...view};
        const p=livingPage.visibility(true);
        const h=livingPage.audit();
        return {time,...view,personHeight:h.person.frame,housePixels:p.arch.count+p.westWall.count+p.southWall.count+p.door.count,
          connectedCoast:h.harbor.bay?.present?.includes('inlandTown'),townPixels:p.town.count,door:p.door.count,roundWindow:p.roundWindow.count,
          mill:p.mill.count,dome:p.dome.count,sail:p.sail.count,eastWall:p.eastWall.count};
      });
    });
    console.log(JSON.stringify(result,null,2));
    assert.deepEqual(errors,[]);
    assert(result.every(row=>row.yaw>=-4.01&&row.yaw<=4.01),'Camera leaves the book-front arc');
    assert(Math.abs(result.find(row=>row.time===12.5).yaw)<.01,'Camera should face the book at midpoint');
    assert(result.every(row=>row.margin>.023),'Book clips the frame');
    for(const row of result.filter(r=>r.time>=8)){
      assert(Math.abs(row.entryYaw-45)<.02,'Set the 45° direction on the scene rather than the camera');
      assert(row.width>=.70&&row.width<=.89,'Opened book coverage inconsistent with wide composition');
      assert(row.personHeight<.14&&row.housePixels<.12*600*480,'Foreground takes over the book');
      assert(row.door>45&&row.roundWindow>38&&row.eastWall<.028*row.housePixels,'Camera chooses the wrong side of the house');
      const minimumTown=row.connectedCoast?650:2300;
      const minimumSail=row.connectedCoast?205:280;
      assert(row.townPixels>minimumTown&&row.mill>135&&row.dome>125&&row.sail>minimumSail,'Middle ground or sail lost');
    }
  } finally {await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1});
