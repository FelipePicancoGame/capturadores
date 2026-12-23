// Imita o iPhone: serve so o pacote pequeno; o que falta "baixa" do repositorio com atraso. Uso: node simula.js <pasta www> <porta> [semwifi|offline]
const http=require('http'),fs=require('fs'),path=require('path');const [,,W,PORT='8791',MODO='']=process.argv,R=path.resolve(__dirname,'../..');
const J=JSON.parse(fs.readFileSync(W+'/partes.json')),F=new Map(J.arquivos.map(a=>[a[0],a]));const tem=new Set(),log={pre:[],hora:[]};
const T={html:'text/html',js:'text/javascript',json:'application/json',webp:'image/webp',png:'image/png',mp3:'audio/mpeg',mp4:'audio/mp4',woff2:'font/woff2',woff:'font/woff',webmanifest:'application/json'};
http.createServer((q,r)=>{const u=new URL(q.url,'http://x'),p=decodeURIComponent(u.pathname).slice(1)||'index.html';if(p==='__log'){r.end(JSON.stringify({pre:log.pre,hora:log.hora}));return;}
const manda=f=>{let b;try{b=fs.readFileSync(f);}catch(e){r.statusCode=404;return r.end();}r.setHeader('content-type',T[p.split('.').pop()]||'application/octet-stream');const g=/bytes=(\d+)-(\d*)/.exec(q.headers.range||'');if(g){const a=+g[1],z=g[2]?+g[2]:b.length-1;r.statusCode=206;r.setHeader('content-range',`bytes ${a}-${z}/${b.length}`);return r.end(b.subarray(a,z+1));}r.end(b);};
const pre=u.searchParams.get('pre');if(!F.has(p))return pre?r.end():manda(path.join(W,p));
if(pre){if(MODO){r.statusCode=503;return r.end();}if(tem.has(p))return r.end();return setTimeout(()=>{tem.add(p);log.pre.push(p);r.end();},120);}
if(tem.has(p))return manda(path.join(R,p));log.hora.push(p);if(MODO==='offline')return setTimeout(()=>{r.statusCode=500;r.end();},8000);setTimeout(()=>{tem.add(p);manda(path.join(R,p));},250);}).listen(+PORT);
