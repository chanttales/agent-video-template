// Render the built-in greyscale 3D props to WebP.
// usage: node broll.mjs OUTDIR THREE_DIR [name:WxH ...]   (no names = all)
import {createRequire} from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const {chromium}=createRequire(import.meta.url)('playwright');
const [out,three,...want]=process.argv.slice(2), here=path.dirname(new URL(import.meta.url).pathname);
fs.mkdirSync(out,{recursive:true});
const srv=http.createServer((q,r)=>{const u=q.url.split('?')[0];const f=u.startsWith('/three/')?path.join(three,path.normalize(u.slice(6))):path.join(here,'broll.html');
  fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.js')?'text/javascript':'text/html'});r.end(b)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));
const size={room:[1080,1920],archive:[1080,1920],chip:[1200,1100],sheet0:[640,640],sheet1:[640,640],sheet2:[640,640]};
const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const one=async n=>{let [name,wh]=n.split(':');const [w,h]=wh?wh.split('x').map(Number):size[name]||[1200,1200];
  const p=await br.newPage();p.on('pageerror',e=>console.error(name,e.message));await p.goto(`http://127.0.0.1:${srv.address().port}/`);await p.waitForFunction('window.ready');
  const u=await p.evaluate(([n,w,h])=>window.shot(n,w,h),[name,w,h]);fs.writeFileSync(`${out}/${name}.webp`,Buffer.from(u.split(',')[1],'base64'));await p.close()};
const q=want.length?want:['robot','briefcase','stopwatch','chip','room','archive','sheet0','sheet1','sheet2'];
await Promise.all([0,1].map(async()=>{while(q.length)await one(q.shift())}));
await br.close();srv.close();
