const {chromium}=require('playwright-core'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),path=require('node:path');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||chromium.executablePath()});
 try{
  const p=await b.newPage({viewport:{width:800,height:640}});
  await p.goto(pathToFileURL(path.resolve(process.argv[2])).href+'?frame=0');
  await p.waitForFunction(()=>window.livingPage);
  const rows=await p.evaluate(()=>Array.from({length:17},(_,i)=>{
   livingPage.frame(livingPage.grow+i*livingPage.period/16);
   return {expected:LIVING_BOOK.island.height,...livingPage.audit()};
  }));
  if(rows[0].harbor?.cottage){
    const {cottage:g}=rows[0].harbor;
    assert(g.corners.every(Boolean)&&g.supported&&g.walls.length===7,'Open corner or unsupported wall');
    assert(g.sill<.005&&g.doorAxis<.005&&g.doorPlane<=.005&&g.doorPlane>-.17,'Door detached from wall');
    assert(Math.abs(g.width-2.24)<.002&&Math.abs(g.depth-2.18)<.002);
    const {maxX,maxY}=await p.evaluate(()=>livingPage.houseFrameLimits());
    assert(maxX<.982&&maxY<.982,'Roof leaves frame');
    console.log('All roof samples in frame',maxX,maxY);
  }
  if(rows[0].harbor){
    for (const t of [.48,.55,.65,.8,.92]){
      const {person,harbor}=await p.evaluate(t=>{livingPage.frame(livingPage.grow*t);return livingPage.audit()},t);
      if(!harbor.bay)assert(Math.abs(harbor.door[1]/harbor.boat[0]-2.10/2.313)<.003);
      assert(Math.abs(person.metres/harbor.door[1]-rows[0].expected/2.10)<.002);
    }
    console.log("5 opening samples passed");
  }
  for(const {person,arch,rail,expected,shoreX,clearance,harbor} of rows){
   if(harbor){
    const {door,boat,skin,pose,cat,footOffset,crown,wallEnd}=harbor;
    assert(Math.abs(door[1]-2.10)+Math.abs(door[0]-1.10)<.001 && Math.abs(footOffset)<.004);
    if(harbor.bay){
      const {units,boatMeters,present}=harbor.bay;
      assert(units.length>=5&&units.every(h=>Math.abs(h-2.10)<.01));
      assert(Math.abs(boatMeters[0]-9)<.12&&['town','dome','mill','sail','cliff','isle'].every(name=>present.includes(name)));
    }else assert(Math.abs(boat[0]-2.31)<.015 && Math.abs(boat[2]-1.09)<.02);
    assert(Math.abs(pose[1]-expected)<.045 && pose[1]<door[1]);
    assert(clearance>0 && wallEnd<0 && person.frame>0);
    if(skin){
      assert(crown/skin[1]>6.8 && crown/skin[1]<7.7);
      assert(skin[1]>.185 && skin[1]<.255 && skin[0]<.198);
      if(cat)assert(cat[0]>.125 && cat[0]<.211);
    }
    continue;
   }
   if(!arch){
     assert(Math.abs(person.metres-expected)<1e-5 && Math.abs(rail.metres-.78)<1e-5);
     assert(Math.abs(person.floor-rail.floor)<1e-5 && person.frame>0 && rail.frame>0);
     assert(shoreX<0 && clearance>=0, 'Village intrudes on the water. NDC margin '+clearance);
     continue;
   }
   assert(Math.abs(person.metres-expected)<1e-5 && person.metres<arch.metres);
   assert(Math.abs(arch.metres-2.1)<1e-5 && Math.abs(rail.metres-.78)<1e-5);
   assert(Math.abs(person.floor-arch.floor)+Math.abs(rail.floor-arch.floor)<1e-5);
   assert(person.frame>0 && person.frame<arch.frame,'Check depth and projected doorway');
  }
  console.log('17 samples passed',rows[0]);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
