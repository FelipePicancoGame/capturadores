"""So no app-iphone-teste e no app-android-teste: poe no index.html um teste que pede arquivos que ficaram fora do app e escreve o resultado no log."""
import sys
W=sys.argv[1]+'/';s=open(W+'index.html').read()
t='''<script>setTimeout(async()=>{const o=m=>console.log('TESTE '+m);let bom=0;try{const j=await(await fetch('partes.json')).json(),A=j.arquivos,pg=e=>A.filter(a=>a[0].endsWith(e));o('lista '+A.length);
const im=p=>new Promise(r=>{const i=new Image(),t=performance.now();i.onload=()=>r(i.naturalWidth+'x'+i.naturalHeight+' em '+Math.round(performance.now()-t)+'ms');i.onerror=()=>r('ERRO');i.src=p;});
for(const a of pg('.webp').slice(0,4)){const r=await im(a[0]);o('imagem '+a[0]+' '+r);if(r!=='ERRO')bom++;}
{const a=pg('.webp')[0],r=await im(a[0]+'?x=2');o('de novo '+r);if(r!=='ERRO')bom++;}
for(const a of pg('.mp3').slice(0,3)){const b=await(await fetch(a[0])).arrayBuffer();o('som '+a[0]+' '+b.byteLength+' esperado '+a[1]);if(b.byteLength===a[1])bom++;}
{const a=pg('.mp3')[5],u=new Audio();const r=await new Promise(z=>{u.onloadedmetadata=()=>z('dura '+u.duration.toFixed(1)+'s');u.onerror=()=>z('ERRO');setTimeout(()=>z('ERRO tempo'),15000);u.src=a[0];u.load();});o('audio '+r);if(!/ERRO/.test(r))bom++;}
for(const a of pg('.webp').slice(10,16)){const r=await fetch(a[0]+'?pre=1'),x=await r.text();o('adianta '+r.status+' '+x);if(r.status===200&&x!=='0')bom++;}
{const r=await fetch('assets/fx/hq_pack2.webp?pre=1');o('ja no app '+r.status);if(r.status===200)bom++;}
o('FIM '+(bom===16?'ok':'RUIM')+' '+bom+'/16');}catch(e){o('FIM ERRO '+e);}},9000);</script>'''
k='const P=window.Capacitor&&Capacitor.Plugins&&Capacitor.Plugins.AdMob;'
assert k in s;s=s.replace(k,'const P=null;')  # sem anuncio: o aviso de rastreamento da Apple para o jogo no simulador
i=s.index('<script')
open(W+'index.html','w').write(s[:i]+t+s[i:])
