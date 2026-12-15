const {chromium}=require('playwright');const {spawn}=require('child_process');
const [,,html,out,secsArg]=process.argv;const FPS=30;const SECS=+secsArg;const N=Math.round(SECS*FPS);
(async()=>{
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
 await p.clock.install({time:0});
 await p.addInitScript(()=>{addEventListener('DOMContentLoaded',()=>{const st=document.createElement('style');st.textContent='.ctrl,.dots{display:none!important}';document.head.appendChild(st)})});
 await p.goto('file://'+html);await p.evaluate(()=>document.fonts.ready);
 // wait for images
 await p.evaluate(()=>Promise.all([...document.images].map(i=>i.complete?1:new Promise(r=>{i.onload=i.onerror=r}))));
 await p.clock.pauseAt(await p.evaluate(()=>Date.now())+500);
 await p.evaluate(()=>{go(0);elapsed=0;t0=performance.now()});
 const fade=`fade=t=in:st=0:d=0.8,fade=t=out:st=${SECS-1.5}:d=1.5`;
 const ff=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate',String(FPS),'-i','-','-vf',fade,'-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',out],{stdio:['pipe','ignore','inherit']});
 let prev=0;
 for(let f=0;f<N;f++){
   const t=Math.round(f*1000/FPS);const dt=t-prev;prev=t;
   if(dt>0)await p.clock.runFor(dt);
   await p.evaluate(dt=>{const s=window.__seen||(window.__seen=new WeakSet());
     for(const a of document.getAnimations()){if(!s.has(a)){s.add(a);a.pause();a.currentTime=0}else{a.pause();a.currentTime=(a.currentTime||0)+dt}}},dt);
   const buf=await p.screenshot({type:'jpeg',quality:93});
   if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
   if(f%300==0)console.log('frame',f,'/',N);
 }
 ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('done',out);
})();
