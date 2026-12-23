const {chromium}=require('playwright');const fs=require('fs');const OUT=process.argv[2];const ONLY=process.argv[3]?process.argv[3].split(','):null;fs.mkdirSync(OUT,{recursive:true});
const SV=JSON.parse(fs.readFileSync(__dirname+"/../audit/save2.txt",'utf8'));
(async()=>{const br=await chromium.launch();const pg=await br.newPage({viewport:{width:390,height:844}});pg.on('pageerror',e=>console.log('ERR',String(e).slice(0,150)));
await pg.route('https://script.google.com/**',r=>r.fulfill({status:200,contentType:'application/json',headers:{'access-control-allow-origin':'*'},body:'{"ok":1}'}));
await pg.addInitScript(s=>{localStorage.setItem('capturadores-vale-v1',s);localStorage.setItem('cv.lang','pt');},JSON.stringify(SV));
await pg.goto('http://localhost:8790/audit.html#semsom');for(let i=0;i<60;i++){await pg.waitForTimeout(700);if(await pg.evaluate(()=>window.__GM&&__GM()==='title'))break;}
await pg.waitForTimeout(3000);const X=c=>pg.evaluate(c=>__X(c),c);
const LIST=ONLY||await X("DEXLIST.filter(k=>SP[k])");const info=await X("JSON.stringify(Object.fromEntries(DEXLIST.filter(k=>SP[k]).map(k=>[k,{n:SP[k].name,st:MONIMGST[k]||1,nm:!!MONNOMIR[k]}])))");
fs.writeFileSync(OUT+'/info.json',info);const RES={};
for(const sp of LIST){
 // aquece
 for(let t=0;t<40;t++){const w=await X(`(()=>{let n=0;for(const k in MONANIM)if(k==='${sp}'||k.startsWith('${sp}@'))for(const a in MONANIM[k]){const A=MONANIM[k][a];if(!A.ok)n++;}return n})()`);if(!w)break;await pg.waitForTimeout(150);if(t===39)console.log(sp,'nao carregou',w);}
 const r=await X(`(()=>{const sp='${sp}',CW=150,N=8,rows=[];
 const D=['s','se','e','ne','n','nw','w','sw'];
 for(const d of D)rows.push(['walk',d]);for(const d of D)rows.push(['idle',d]);rows.push(['idle','costas'],['attack','s'],['attack','costas'],['attack','e'],['attack','w'],['attack','n'],['damage','s']);
 const C=document.createElement('canvas');C.width=CW*N;C.height=CW*rows.length;const X=C.getContext('2d',{willReadFrequently:true});const ob=b,opn=performance.now,om=MONDIR,oc=MONWALKCTX,ow=MONWD;const out={};const T0=opn.call(performance);
 rows.forEach(([act,d],ri)=>{let used=null,ms=[];
  for(let f=0;f<N;f++){X.setTransform(1,0,0,1,0,0);X.fillStyle=(ri%2)?'#5d7a52':'#6b8a5e';const cx=f*CW,cy=ri*CW;const t=document.createElement('canvas');t.width=t.height=CW;const q=t.getContext('2d',{willReadFrequently:true});q.setTransform(1.15,0,0,1.15,CW/2,CW*.60);const od=q.drawImage.bind(q);q.drawImage=function(im,...a){used=(im.src||'canvas').replace(/^.*8790./,'').slice(-60)+'#'+(a.length===8?Math.round(a[0]/a[2]):'');return od(im,...a);};
   MONDIR=d==='s'?null:d;MONWALKCTX=(act==='walk'||(act==='idle'&&d!=='costas'))?1:0;
   const S=MONANIM[sp+'@'+d]||MONANIM[sp],A=S&&S[act];const n=(A&&A.n)||8,fps=(A&&A.fps)||8;
   const tt=(f+.02)*n/N/fps*1000;performance.now=()=>tt+0;MONWD=null;let ok=false;b=q;try{ok=monAnimDraw(sp,act,-44,0);}catch(e){used='ERR '+e}finally{b=ob;delete performance.now;}
   const im=q.getImageData(0,0,CW,CW).data;let x0=1e9,x1=-1,y0=1e9,y1=-1,sx=0,c=0;for(let y=0;y<CW;y++)for(let x=0;x<CW;x++)if(im[(y*CW+x)*4+3]>60){c++;sx+=x;if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}
   ms.push(ok&&c?[x0,y0,x1,y1,Math.round(sx/c*10)/10,c]:null);X.fillRect(cx,cy,CW,CW);X.fillStyle='#ffffff55';X.fillRect(cx,cy+CW*.60+33*1.15,CW,1);X.fillRect(cx+CW/2,cy,1,CW);X.drawImage(t,cx,cy);}
  X.fillStyle='#fff';X.font='bold 14px sans-serif';X.fillText(act+' '+d,4,ri*CW+15);X.font='9px sans-serif';X.fillText(String(used).slice(-38),4,ri*CW+CW-4);out[act+'@'+d]={used,ms};});
 MONDIR=om;MONWALKCTX=oc;MONWD=ow;window.__C=C;return JSON.stringify(out)})()`);
 RES[sp]=JSON.parse(r);const u=await pg.evaluate(()=>__C.toDataURL('image/jpeg',.85));fs.writeFileSync(OUT+'/'+sp+'.jpg',Buffer.from(u.split(',')[1],'base64'));process.stdout.write(sp+' ');}
fs.writeFileSync(OUT+'/med'+(ONLY?'_p':'')+'.json',JSON.stringify(RES));await br.close();console.log('ok',LIST.length);})();
