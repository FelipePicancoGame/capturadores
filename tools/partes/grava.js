// Grava quais arquivos o jogo pede no começo e em cada fase. Uso: node grava.js <saida.json> <pt|en> <menino|menina> [so_inicio]
// Precisa do audit.html (tools/checkup) servido em localhost:8790.
const {chromium}=require('playwright');const fs=require('fs');const FASES=process.env.FASES;const [,,OUT,LANG='pt',GEN='menino',SO]=process.argv;
(async()=>{const br=await chromium.launch(),ctx=await br.newContext({viewport:{width:393,height:852},deviceScaleFactor:3,userAgent:'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148  CapturadoresApp',hasTouch:true}),pg=await ctx.newPage();
const R={};let fase='boot';const er=[];pg.on('pageerror',e=>er.push(String(e).slice(0,150)));
pg.on('request',r=>{const u=new URL(r.url());if(u.host!=='localhost:8790')return;const p=decodeURIComponent(u.pathname).slice(1);if(/^(assets|blobs|icones)\//.test(p)&&!R[p])R[p]=fase;});
await pg.route('https://script.google.com/**',r=>r.fulfill({status:200,contentType:'application/json',headers:{'access-control-allow-origin':'*'},body:'{"ok":1}'}));
const SAVE=process.env.SALVO?fs.readFileSync(process.env.SALVO,'utf8'):null; // jogo salvo cheio, para gravar as fases
await pg.addInitScript(([l,s])=>{localStorage.setItem('cv.lang',l);if(s)localStorage.setItem('capturadores-vale-v1',s);},[LANG,SAVE]);
await pg.goto('http://localhost:8790/audit.html');
const X=c=>pg.evaluate(c=>__X(`(()=>{try{return String(${c})}catch(e){return 'E '+e}})()`),c);
for(let i=0;i<80;i++){await pg.waitForTimeout(700);if(await pg.evaluate(()=>window.__GM&&__GM()==='title'))break;}
const conta=t=>console.log(t,Object.keys(R).length,'erros',er.length);conta('titulo');
await pg.waitForTimeout(6000);conta('titulo+6s');
const quer=GEN==='menina'?/MENINA|GIRL/:/MENINO|BOY/;
fase='historia';let ini=Date.now(),mod='';
while(Date.now()-ini<(SAVE?20e3:SO?150e3:110e3)){const r=await X(`(()=>{const u=ui[ui.length-1];if(u){const o=u.opts;let k=0;if(Array.isArray(o)){const q=o.findIndex(x=>${quer}.test(String(x)));if(q>=0)k=q;const n=o.findIndex(x=>/^CONTINUAR$|^CONTINUE$|NOVO JOGO|NEW GAME|PULAR|SKIP/.test(String(x)));if(n>=0)k=n;}ui.pop();u.res&&u.res(k);return G.mode+' ui '+(Array.isArray(o)?o.join('/').slice(0,60):'fala')}return G.mode})()`);
 if(r!==mod){mod=r;if(!/fala/.test(r))console.log(((Date.now()-ini)/1000|0)+'s',r);}
 const p=await pg.evaluate(()=>{const e=[...document.querySelectorAll('button')].find(b=>/pular|skip|continuar|continue|começar|start/i.test(b.textContent)&&b.offsetParent);if(e){e.click();return e.textContent.slice(0,30);}return '';});
 await pg.mouse.click(196,700);await pg.waitForTimeout(500);}
conta('historia');
if(!SO){await X("(()=>{party.length=0;while(party.length<3)party.push(mk(['fagulho','brotim','marolo'][party.length],6));flags.tut={world:1,battle:1,wall:1,surv:1,td:1,exp:1,match:1,arena:1};return 1})()");
 for(const [m,L] of [['wall',[0,5,10,15,20,25,30,35,40,45,50,55]],['td',[0,5,10,15,20,25,30,35,40]],['surv',[0,5,10,15,20,25,30,35,40]],['match',[0,10,20,30,40]],['exp',[0,10,20,30,40]],['arena',[0,3,6,9,14]]])for(const i of L){if(FASES&&!m.match(FASES))continue;fase=m+i;const n0=Object.keys(R).length;const a=await X(`(ui.length=0,G.mode='world',stgLaunch('${m}',${i}),1)`);await pg.waitForTimeout(6500);for(let j=0;j<6;j++){await X("(()=>{const u=ui[ui.length-1];if(u){ui.pop();u.res&&u.res(0)}})()");await pg.waitForTimeout(350);}await pg.waitForTimeout(2500);console.log(fase,a,await X('G.mode'),'+'+(Object.keys(R).length-n0));}}
fs.writeFileSync(OUT,JSON.stringify({R,er}));console.log('erros',er.slice(0,5));await br.close();})();
