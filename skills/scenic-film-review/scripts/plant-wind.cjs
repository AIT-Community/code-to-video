const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright-core');

async function main() {
  const [file,output,...samples] = process.argv.slice(2);
  assert(file && output, 'Usage: node scripts/plant-wind.cjs preview.html output [seconds...]');
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH || chromium.executablePath()
  });
  try {
    const page = await browser.newPage({viewport:{width:1920,height:1536}});
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('console', message => {
      if(message.type()==='error')errors.push(message.text());
    });
    await page.context().setOffline(true);
    await page.goto(pathToFileURL(path.resolve(file)).href+'?frame=0');
    await page.waitForFunction(()=>window.livingPage?.vegetationWind);
    const times=samples.length?samples.map(Number):await page.evaluate(()=>{
      const {grow,period} = livingPage;
      return [.041,.082,.137,.178,.225,.33].map(p=>grow+p*period);
    });
    await fs.mkdir(output,{recursive:true});
    for(const time of times){
      assert(Number.isFinite(time) && time>=0,'Sample times must be nonnegative');
      const pair=await page.evaluate(time=>{
        const canvas=document.querySelector('canvas');
        const capture=enabled=>{
          livingPage.vegetationWind(enabled);
          livingPage.frame(time);
          return canvas.toDataURL().split(',')[1];
        };
        const calm=capture(false),active=capture(true);
        return {calm,active};
      },time);
      for(const [label,data] of Object.entries(pair)){
        await fs.writeFile(path.join(output,time.toFixed(2)+'-'+label+'.png'),Buffer.from(data,'base64'));
      }
      console.log(time.toFixed(2),pair.active===pair.calm?'no visible difference':'vegetation wind differs');
    }
    assert.deepEqual(errors,[]);
  } finally {
    await browser.close();
  }
}

main().catch(error=>{console.error(error);process.exitCode=1;});
