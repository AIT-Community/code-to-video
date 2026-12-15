// Verify real-time playback of a local movie in a fresh, offline Chromium.
const {chromium}=require('playwright-core'),{pathToFileURL}=require('node:url');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,headless:true,args:['--autoplay-policy=no-user-gesture-required']});
 try{
  const page=await b.newPage({viewport:{width:960,height:540}});
  await page.context().setOffline(true);
  await page.goto(pathToFileURL(require('path').resolve(process.argv[2])).href);
  const result=await page.evaluate(async()=>{
    const v=document.querySelector('video');
    v.pause();v.currentTime=0;v.playbackRate=1;v.muted=false;
    const ended=new Promise((ok,fail)=>{v.onended=ok;v.onerror=()=>fail(Error('decode'));});
    const start=performance.now();await v.play();await ended;
    const q=v.getVideoPlaybackQuality();
    return {duration:v.duration,elapsed:(performance.now()-start)/1000,ended:v.ended,rate:v.playbackRate,total:q.totalVideoFrames,dropped:q.droppedVideoFrames};
  });
  console.log(result);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
