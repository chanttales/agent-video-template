// Shared by every scene type: loading, word timing, scene order, transitions. The look itself lives in player.html.
const {min,max,abs,floor,round,pow,sin,cos,PI,hypot}=Math;
export const cl=x=>min(1,max(0,x)),eo=x=>1-pow(1-cl(x),4),ei=x=>pow(cl(x),3),io=x=>{x=cl(x);return x*x*(3-2*x)},back=x=>{x=cl(x);return 1+2.4*pow(x-1,3)+1.4*pow(x-1,2)},rnd=n=>{const v=sin(n*127.1+31.7)*43758.5453;return v-floor(v)},lerp=(a,b,k)=>a+(b-a)*k;
export const cv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')]},pad=n=>String(n).padStart(5,'0');
export const load=async u=>{const i=new Image();i.src=u;await i.decode();return i};
const J=async u=>(await fetch('/project/'+u)).json();
export const P=await J('project.json'),WD=(await J(P.words||'words.json')).words,fps=P.fps||30,IM={},cues=[...(P.sfx||[])];
export const use=async s=>IM[s]??=await load(s.startsWith('skill:')?'/skill/assets/'+s.slice(6):'/project/'+s);
// picture filling a box; fx,fy = which part stays when it is cropped
export const cover=(g,im,x,y,w,h,s=1,fx=.5,fy=.5)=>{const k=max(w/im.width,h/im.height)*s,a=w/k,b=h/k;g.drawImage(im,(im.width-a)*fx,(im.height-b)*fy,a,b,x,y,w,h)};
// numbered frames: film = the recording, cut = the speaker without background. `crop` [x,y,w,h] in pixels of that frame
const cache=new Map();export const has=n=>!!P[n]?.n;
export const frame=async(n,f)=>{const c=P[n],k=n+(f=max(0,min(f,c.n-1)));if(!cache.has(k)){if(cache.size>8)cache.delete(cache.keys().next().value);cache.set(k,await load(`/project/${c.dir||n}/${pad(f)}.${c.ext||(n=='cut'?'webp':'jpg')}`))}return cache.get(k)};
export const crop=(g,im,c,x,y,w,h,s=1,fx=.5,fy=.5)=>{const[a,b,p,q]=c||[0,0,im.width,im.height],k=max(w/p,h/q)*s,m=w/k,n=h/k;g.drawImage(im,a+(p-m)*fx,b+(q-n)*fy,m,n,x,y,w,h)};
export const tint=(im,c='#fff')=>{const[q,g]=cv(im.width,im.height);g.drawImage(im,0,0);g.globalCompositeOperation='source-in';g.fillStyle=c;g.fillRect(0,0,q.width,q.height);return q};
export const clean=w=>w.replace(/[.,]+$/,'');
// spoken text: l.w=[first,last] word index, l.t = other wording. l.ts = when each shown word appears
function prepare(l,s){const ws=l.w?WD.slice(l.w[0],l.w[1]+1):null;if(l.w&&l.t==null)l.t=ws.map(w=>clean(w.w)).join(' ');l.at??=ws?ws[0].s-.05:s.at;if(typeof l.t=='string'){if(l.up)l.t=l.t.toUpperCase();const q=l.t.split(' ');l.q=q;l.ts=q.map((_,i)=>ws?ws.length==q.length?max(l.at,ws[i].s-.05):max(l.at,ws[min(ws.length-1,round(i*ws.length/q.length))].s-.05):l.at+i*(l.gap??.08))}}
export const grain=(()=>{const q=[0,1,2,3].map(j=>{const[c,g]=cv(270,480),d=g.createImageData(270,480);for(let i=0;i<d.data.length;i+=4){const v=rnd(i*.37+j*99)*255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}g.putImageData(d,0,0);return c});return(g,t,a=.06)=>{g.save();g.globalAlpha=a;g.globalCompositeOperation='overlay';g.imageSmoothingEnabled=false;g.drawImage(q[floor(t*12)%4],0,0,1080,1920);g.restore()}})();
/* S: {fonts:{name:z=>css}, size:{type:z}, T:{type:(g,item,u,t,f)}, BG:{name:(g,scene,u,t,f)}, TR:{name:[seconds,(g,k,A,B)]}, over:(g,scene,u,t,f), ends:(g,u,logo,wordmark), cue:{type:'sound'}, cueIn:{transition:'sound'}} */
export async function boot(S){const main=document.getElementById('c').getContext('2d'),SC=P.scenes;
  await Promise.all(Object.values(S.fonts).map(f=>document.fonts.load(f(40),'Aa0%')));
  for(const[i,s]of SC.entries()){s.to=SC[i+1]?.at??P.endcard?.at??P.duration;s.items??=[];for(const u of[s.src,...(s.srcs||[])])if(u)await use(u);
    for(const l of s.items){if(l.src)await use(l.src);prepare(l,s);if(S.size?.[l.type])l.z=l.size||S.size[l.type];S.layout?.[l.type]?.(main,l,s);const c=l.sound??S.cue?.[l.type];if(c)cues.push({at:l.at,type:c,gain:l.gain??1})}
    const c=s.sound??S.cueIn?.[s.in];if(i&&c)cues.push({at:s.at-.1,type:c})}
  const logo=P.logo?await use(P.logo):null,wm=P.endcard?.wordmark?await use(P.endcard.wordmark):null;
  if(P.endcard&&S.cueEnd)cues.push({at:P.endcard.at+.15,type:S.cueEnd});
  const item=async(g,l,t,f)=>{const u=t-l.at;if(u<0||t>=(l.to??9e9))return;g.save();if(l.to&&!l.hard)g.globalAlpha=1-io((t-l.to+.14)/.14);await S.T[l.type](g,l,u,t,f);g.restore()};
  const draw=async(g,i,t,f)=>{g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';g.fillStyle='#000';g.fillRect(0,0,1080,1920);if(i>=SC.length){g.save();await S.ends(g,t-P.endcard.at,logo,wm,t);g.restore();return}
    const s=SC[i],u=t-s.at;g.save();await S.BG[s.bg](g,s,u,t,f);g.restore();g.save();S.cam?.(g,s,u,t);for(const l of s.items)await item(g,l,t,f);g.restore();if(S.over){g.save();await S.over(g,s,u,t,f);g.restore()}};
  const[A,ag]=cv(1080,1920),[B,bg]=cv(1080,1920);window.meta={frames:round(P.duration*fps),fps,cuts:[],sfx:cues};
  window.seek=async f=>{const t=f/fps;let i=SC.findLastIndex(s=>t>=s.at-1e-6);if(P.endcard&&t>=P.endcard.at-1e-6)i=SC.length;
    for(const j of[i,i+1]){const s=j<SC.length?SC[j]:j==SC.length&&P.endcard?{at:P.endcard.at,in:P.endcard.in??S.endIn}:null,q=s&&j&&S.TR[s.in];if(!q)continue;const k=(t-s.at)/q[0]+(q[2]??.5);if(k<=0||k>=1)continue;
      await draw(ag,j-1,min(t,s.at-.001),f);await draw(bg,j,max(t,s.at),f);main.setTransform(1,0,0,1,0,0);main.globalAlpha=1;main.filter='none';main.save();q[1](main,k,A,B,t);main.restore();return}
    await draw(main,i,t,f)};
  window.ready=true}
