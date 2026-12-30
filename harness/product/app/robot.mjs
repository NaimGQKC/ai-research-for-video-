// A pretend user for tests: clicks where the button really is, types, waits, takes pictures.  Needs a browser started with --remote-debugging-port=PORT.
// node robot.mjs PORT PICTURE_FOLDER  click:Text  type:#id=words  file:#id=C:/film.mp4  wait:Text@seconds  gone:Text@seconds  shot:name  open:URL  size:1180x860  js:code  key:Enter  keys:words (one real key press after the other, wherever the cursor is)
import fs from 'node:fs';
const [port,dir,...steps]=process.argv.slice(2),t0=Date.now(),say=(...a)=>console.log(((Date.now()-t0)/1000).toFixed(1).padStart(6),...a);
const tab=(await(await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t=>t.type=='page'&&!/^(edge|chrome)/.test(t.url)),ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);
let id=0;const w={},bad=[];ws.onmessage=e=>{const m=JSON.parse(e.data);if(w[m.id]){w[m.id](m);delete w[m.id]}else if(m.method=='Runtime.exceptionThrown')bad.push(m.params.exceptionDetails.exception?.description?.slice(0,300)||m.params.exceptionDetails.text);else if(m.method=='Runtime.consoleAPICalled'&&m.params.type=='error')bad.push('console: '+m.params.args.map(a=>a.description||a.value).join(' ').slice(0,300));else if(m.method=='Network.responseReceived'&&m.params.response.status>=400)bad.push(m.params.response.status+' '+m.params.response.url)};
const q=(method,params={})=>new Promise((r,j)=>{const z=setTimeout(()=>j(new Error('browser silent: '+method)),3e4);w[++id]=m=>{clearTimeout(z);m.error?j(new Error(JSON.stringify(m.error))):r(m.result)};ws.send(JSON.stringify({id,method,params}))}),sleep=ms=>new Promise(r=>setTimeout(r,ms));
const js=async(expression)=>{const r=await q('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true,userGesture:true});if(r.exceptionDetails)throw new Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value};
await q('Runtime.enable');await q('Network.enable');await q('Page.enable');
const FIND=`(t=>{const top=document.querySelector('dialog[open]')||document,v=e=>{const r=e.getBoundingClientRect();return r.width&&r.height&&getComputedStyle(e).visibility!='hidden'};const L=t[0]=='#'||t[0]=='.'?[...top.querySelectorAll(t)]:(L=>[...L.filter(e=>e.innerText.trim()==t),...L.filter(e=>e.innerText.trim()!=t&&e.innerText.includes(t))])([...top.querySelectorAll('button,a,label,summary')]);const e=L.find(v);if(!e)return null;e.scrollIntoView({block:'center',inline:'center'});const r=e.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2,o=document.elementFromPoint(x,y);return{x,y,off:!!e.disabled,covered:!(e==o||e.contains(o)||o?.contains(e)&&o.tagName=='LABEL')&&(o?.outerHTML||'nothing').slice(0,120)}})`;
async function click(t){let r;for(let i=0;i<20&&!(r=await js(`${FIND}(${JSON.stringify(t)})`));i++)await sleep(250);if(!r)throw new Error('no button: '+t);if(r.off)throw new Error('button is off: '+t);if(r.covered)throw new Error(`"${t}" is covered by ${r.covered}`);for(const type of['mouseMoved','mousePressed','mouseReleased'])await q('Input.dispatchMouseEvent',{type,x:r.x,y:r.y,button:type=='mouseMoved'?'none':'left',clickCount:1})}
const cut=s=>{const i=s.lastIndexOf('@');return i>0&&/^\d+$/.test(s.slice(i+1))?[s.slice(0,i),+s.slice(i+1)]:[s,10]},has=t=>js(`document.body.innerText.includes(${JSON.stringify(t)})`);
// real key presses: pasted text hid that the picture search took no typing at all (31 December)
async function press(t){for(const c of t){const l=/[a-z0-9]/i.test(c),o={key:c,text:c,unmodifiedText:c,windowsVirtualKeyCode:l||c==' '?c.toUpperCase().charCodeAt(0):0,code:c==' '?'Space':l?(/\d/.test(c)?'Digit':'Key')+c.toUpperCase():''};await q('Input.dispatchKeyEvent',{type:'keyDown',...o});await q('Input.dispatchKeyEvent',{type:'keyUp',...o});await sleep(15)}}
let rc=0;
for(const s of steps){const k=s.slice(0,s.indexOf(':')),v=s.slice(k.length+1);try{
 if(k=='click'){await click(v);await sleep(350)}
 else if(k=='type'){const i=v.indexOf('=');await click(v.slice(0,i));await js('document.activeElement.select?.()');const w=v.slice(i+1);if(w.length>60)await q('Input.insertText',{text:w.slice(0,-1)});await press(w.length>60?w.slice(-1):w);await sleep(200)}
 else if(k=='keys')await press(v);
 else if(k=='file'){const i=v.indexOf('='),n=await q('Runtime.evaluate',{expression:`document.querySelector(${JSON.stringify(v.slice(0,i))})`});await q('DOM.setFileInputFiles',{objectId:n.result.objectId,files:[v.slice(i+1)]});await sleep(300)}
 else if(k=='wait'||k=='gone'){const[t,n]=cut(v);let ok;for(let i=0;i<n*4&&!(ok=(await has(t))==(k=='wait'));i++){if(i%8==7&&await has("That didn't work"))break;await sleep(250)};if(!ok)throw new Error((k=='wait'?'never appeared: ':'still there: ')+t+'\n   on the page: '+(await js('document.body.innerText')).replace(/\s+/g,' ').slice(0,420))}
 else if(k=='shot'){fs.writeFileSync(`${dir}/${v}.png`,Buffer.from((await q('Page.captureScreenshot',{format:'png'})).data,'base64'))}
 else if(k=='open'){await q('Page.navigate',{url:v});await sleep(200);await q('Page.reload',{ignoreCache:true});await sleep(900)}
 else if(k=='size'){const[a,b]=v.split('x').map(Number);await q('Emulation.setDeviceMetricsOverride',{width:a,height:b,deviceScaleFactor:1,mobile:false});await sleep(300)}
 else if(k=='key')for(const type of['rawKeyDown','keyUp'])await q('Input.dispatchKeyEvent',{type,key:v,code:v,windowsVirtualKeyCode:{Enter:13,Escape:27}[v]});
 else if(k=='js')say('js',JSON.stringify(await js(v)));
 say('ok  ',s.slice(0,110));
}catch(e){say('FAIL',s.slice(0,110),'|',e.message);rc=1;try{fs.writeFileSync(`${dir}/fail.png`,Buffer.from((await q('Page.captureScreenshot',{format:'png'})).data,'base64'))}catch{}break}}
for(const b of new Set(bad))say('PAGE ERROR',b);ws.close();process.exit(rc);
