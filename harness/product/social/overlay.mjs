// Social clip, step 5: text and graphics.  node overlay.mjs DIR OUT.mp4 [frames 10,50,90]   draws overlay.html frame by frame in the installed Chrome (or Edge) with a clear background, three pages side by side,
// and lays it over base.mp4 with ffmpeg.  With a frame list it only writes DIR/still_N.png
import {spawn,execFileSync} from 'node:child_process';import fs from 'node:fs';import os from 'node:os';import path from 'node:path';
const [dir,out,list]=process.argv.slice(2),here=path.dirname(process.argv[1]),tl=JSON.parse(fs.readFileSync(dir+'/tl.json')),html=fs.readFileSync(here+'/overlay.html','utf8');
const exe=['C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(f=>fs.existsSync(f)),prof=fs.mkdtempSync(path.join(os.tmpdir(),'ov-'));
const c=spawn(exe,['--headless=new','--remote-debugging-port=0','--user-data-dir='+prof,'--no-first-run','--hide-scrollbars','--window-size=1080,1920','about:blank'],{stdio:['ignore','ignore','pipe']});
const url=await new Promise(r=>{let b='';c.stderr.on('data',d=>{b+=d;const m=b.match(/ws:\/\/\S+/);if(m)r(m[0])})}),port=new URL(url).port;
async function page(){const p=await(await fetch(`http://127.0.0.1:${port}/json/new?about:blank`,{method:'PUT'})).json(),s=new WebSocket(p.webSocketDebuggerUrl);await new Promise(r=>s.onopen=r);let id=0;const w={};s.onmessage=e=>{const m=JSON.parse(e.data);if(w[m.id]){w[m.id](m);delete w[m.id]}};
 const q=(method,params={})=>new Promise((r,j)=>{w[++id]=m=>m.error||m.result?.exceptionDetails?j(new Error(JSON.stringify(m.error||m.result.exceptionDetails).slice(0,600))):r(m.result);s.send(JSON.stringify({id,method,params}))});
 await q('Emulation.setDeviceMetricsOverride',{width:1080,height:1920,deviceScaleFactor:1,mobile:false});await q('Emulation.setDefaultBackgroundColorOverride',{color:{r:0,g:0,b:0,a:0}});
 await q('Page.setDocumentContent',{frameId:(await q('Page.getFrameTree')).frameTree.frame.id,html});await q('Runtime.evaluate',{expression:`init(${JSON.stringify(tl)});document.fonts.ready`,awaitPromise:true});
 return async i=>{await q('Runtime.evaluate',{expression:`draw(${i})`});return Buffer.from((await q('Page.captureScreenshot',{format:'png',optimizeForSpeed:true})).data,'base64')}}
try{
 if(list){const s=await page();for(const i of list.split(',').map(Number)){fs.writeFileSync(`${dir}/ov_${i}.png`,await s(i));execFileSync('ffmpeg',['-y','-v','error','-ss',String(i/tl.fps+.001),'-i',dir+'/base.mp4','-i',`${dir}/ov_${i}.png`,'-filter_complex','overlay','-frames:v','1',`${dir}/still_${i}.png`]);fs.unlinkSync(`${dir}/ov_${i}.png`)}}
 else{const t0=Date.now(),ps=await Promise.all([page(),page(),page()]);
  const f=spawn('ffmpeg',['-y','-v','error','-i',dir+'/base.mp4','-f','image2pipe','-c:v','png','-framerate',String(tl.fps),'-i','-','-i',dir+'/mix.wav','-filter_complex','[0][1]overlay=format=auto,format=yuv420p[v]','-map','[v]','-map','2:a','-c:v','libx264','-preset','medium','-crf','18','-c:a','aac','-b:a','192k','-movflags','+faststart','-frames:v',String(tl.n),out],{stdio:['pipe','inherit','inherit']});
  const done=new Promise(r=>f.on('close',r)),B=new Map();let next=0,want=0;
  await Promise.all(ps.map(async s=>{while(next<tl.n){const i=next++;B.set(i,await s(i));while(B.has(want)){const b=B.get(want);B.delete(want++);if(!f.stdin.write(b))await new Promise(r=>f.stdin.once('drain',r))}}}));
  f.stdin.end();const rc=await done;if(rc)throw new Error('ffmpeg '+rc);console.log(tl.n,'frames',((Date.now()-t0)/1000).toFixed(1),'s ->',out)}
}finally{c.kill();await new Promise(r=>setTimeout(r,500));try{fs.rmSync(prof,{recursive:true,force:true})}catch{}}
