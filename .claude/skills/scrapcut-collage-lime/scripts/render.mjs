// usage: node render.mjs PROJECT_DIR SOURCE_VIDEO OUT.mp4 [--stills 0.5,1.2 DIR] [--jobs 4] [--page showcase.html]
import {createRequire} from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path'; import os from 'os'; import {spawn} from 'child_process';
const {chromium}=createRequire(import.meta.url)('playwright');
const av=process.argv.slice(2),opt=n=>{const i=av.indexOf(n);return i<0?null:av[i+1]};
const [proj,src,out]=av,here=path.dirname(new URL(import.meta.url).pathname),jobs=+(opt('--jobs')||Math.min(4,os.cpus().length));
const type={html:'text/html',js:'text/javascript',json:'application/json',webp:'image/webp',woff2:'font/woff2',png:'image/png',svg:'image/svg+xml',jpg:'image/jpeg'};
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);const f=u.startsWith('/skill/')?path.join(here,'..',path.normalize('/'+u.slice(7))):u.startsWith('/project/')?path.join(proj,path.normalize('/'+u.slice(9))):path.join(here,opt('--page')||'player.html');
  fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':type[f.split('.').pop()]||'application/octet-stream','cache-control':'max-age=60'});r.end(b)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));
const open=async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});let bad;p.on('pageerror',e=>bad=e);p.on('response',r=>{if(r.status()==404&&!r.url().includes('favicon'))console.error('missing',r.url())});
  await p.goto(`http://127.0.0.1:${srv.address().port}/`);await p.waitForFunction('window.ready',null,{timeout:30000}).catch(e=>{throw bad||e});return{b,p}};
const snap=async(p,f,file)=>{await p.evaluate(f=>window.seek(f),f);return p.screenshot({type:'jpeg',quality:95,path:file})};
const first=await open(),meta=await first.p.evaluate('window.meta');
if(opt('--stills')){const dir=av[av.indexOf('--stills')+2];fs.mkdirSync(dir,{recursive:true});
  for(const t of opt('--stills').split(','))await snap(first.p,Math.round(t*meta.fps),`${dir}/${(+t).toFixed(2).padStart(5,'0')}.jpg`);
  await first.b.close();srv.close();process.exit()}
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'scrapcut-'));
const run=(c,a)=>new Promise((y,n)=>spawn(c,a,{stdio:'inherit'}).on('close',k=>k?n(new Error(c+' '+k)):y()));
let next=0,t0=Date.now();
await Promise.all(Array.from({length:jobs},async(_,k)=>{const{b,p}=k?await open():first;while(next<meta.frames){const f=next++;await snap(p,f,`${tmp}/${String(f).padStart(5,'0')}.jpg`);if(f%200==0)console.log(f,'/',meta.frames,((Date.now()-t0)/1000).toFixed(0)+'s')}await b.close()}));
srv.close();
fs.writeFileSync(tmp+'/cuts.json',JSON.stringify({...meta,duration:meta.frames/meta.fps}));
await run('python3',[here+'/sfx.py',src,tmp+'/cuts.json',tmp+'/mix.wav']);
await run('ffmpeg',['-v','error','-y','-framerate',String(meta.fps),'-i',tmp+'/%05d.jpg','-i',tmp+'/mix.wav','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','192k','-movflags','+faststart',out]);
fs.rmSync(tmp,{recursive:true});console.log('done',out,((Date.now()-t0)/1000).toFixed(0)+'s');
