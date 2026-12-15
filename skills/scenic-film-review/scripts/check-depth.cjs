const { chromium }=require('playwright-core');
const assert=require('node:assert/strict');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
 try{
   const totals=[];
   const [baseline,candidate]=process.argv.slice(2);
   assert(baseline && candidate,'Provide baseline and updated preview HTML paths');
   for(const file of [baseline,candidate]){
     const page=await browser.newPage({viewport:{width:960,height:768}});
     const errors=[];
     page.on('pageerror',error=>errors.push(error.message));
     page.on('console',message=>{if(message.type()==='error')errors.push(message.text())});
     await page.goto(pathToFileURL(path.resolve(file)).href+'?frame=0');
     await page.waitForFunction(()=>window.livingPage);
     const results=await page.evaluate(()=>[0,.33,.8125].map(q=>{
       const t=livingPage.grow+livingPage.period*q;
       livingPage.frame(t);
       const v=livingPage.visibility();
       const mid=['town','cliff','mill','dome'];
       const pixels=mid.reduce((total,k)=>total+v[k].count,0);
       const center=mid.reduce((total,k)=>total+v[k].count*v[k].x,0)/pixels;
       return {time:t,mid:pixels,town:v.town.count,cottage:v.arch.count,
        center,boat:v.sail.x, boatPixels:v.sail.count, isle:v.isle.count};
     }));
     assert.deepEqual(errors,[],'Preview rendering errors');
     console.log(file,JSON.stringify(results));totals.push(results);
     await page.close();
   }
   for(let i=0;i<3;i++){
     const before=totals[0][i], after=totals[1][i];
     assert(after.town>1.4*before.town&&after.mid>1.32*before.mid,'Town lost to clutter');
     assert(after.boat-after.center>.18&&after.boatPixels>.79*before.boatPixels,'Offshore sail overlaps center');
     assert(Math.abs(after.cottage-before.cottage)/before.cottage<.07,'Changes unduly obscure cottage');
   }
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
