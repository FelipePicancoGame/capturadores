#!/usr/bin/env python3
"""Decide o que vai dentro do app (nucleo) e o que o app baixa depois, por etapa. Saida: tools/partes/partes.json
Entradas (geradas por grava.js e tab.js): pasta com ini_*.json, f_*.json e tab.json. Uso: python3 monta.py <pasta>
Arquivo que nao esta na lista vai dentro do app (seguro): rodar de novo quando entrar muita arte nova."""
import json,os,re,glob,sys,unicodedata,collections
D=sys.argv[1];R=os.path.abspath(os.path.dirname(__file__)+'/../..')+'/';T=json.load(open(D+'/tab.json'))
src=open(R+'index.html').read();L=src.split('\n')
arq={}
for pasta in('assets','blobs'):
  for r,_,fs in os.walk(R+pasta):
    for f in fs:p=os.path.join(r,f);arq[p[len(R):]]=os.path.getsize(p)
nuc=set();etapa={}
def fase(k):
  m=re.match(r'([a-z]+)(\d+)$',k)
  if not m:return 0
  i=int(m[2]);return 0 if i<=5 or m[1]=='match' and i<=10 else 2 if i<=15 else 3 if i<=30 else 4
for f in glob.glob(D+'/ini_*.json')+glob.glob(D+'/f_*.json'):
  for p,k in json.load(open(f))['R'].items():
    n=fase(k);etapa[p]=min(etapa.get(p,9),n)
    if n==0:nuc.add(p)
nz=lambda x:re.sub('[^a-z]','',unicodedata.normalize('NFD',re.sub('<[^>]+>','',x).lower()))
# vozes: idioma e menino/menina
idi=collections.defaultdict(set)
def voz(p,l,g):
  if p:idi[p].add((l,g))
for t,l in(('VOZ2','pt'),('VOZEN','en')):
  for v in T[t].values():
    if isinstance(v,str):voz(v,l,'');continue
    a,b=(v+['',''])[:2]
    if a==b or not b:voz(a,l,'')
    elif not a:voz(b,l,'')
    else:voz(a,l,'o');voz(b,l,'a')
for v in T['VOZP'].values():voz(v if isinstance(v,str) else (v or [''])[0],'pt','')
for v in T['VOZIA']:voz(v[1],'pt','o');voz(v[2],'pt','a')
# vozes da abertura ficam dentro do app
abre=set()
for m in re.finditer(r"'((?:[^'\\]|\\.){6,})'",'\n'.join(L[199:262])):abre.add(m[1].replace("\\'","'"))
tr=dict(re.findall(r'"((?:[^"\\]|\\.)+)"\s*:\s*"((?:[^"\\]|\\.)+)"','\n'.join(L[44:58])))
for s in list(abre):
  for t,k in(('VOZ2',nz(s)),('VOZEN',nz(tr.get(s,'')))):
    v=T[t].get(k)
    if v:nuc.update(x for x in ([v] if isinstance(v,str) else v) if x)
for v in list(T['VOZ2'].values())[:23]:nuc.update(x for x in v if x)
nuc.update(v[i] for v in T['VOZIA'] for i in(1,2))
nuc.update(v for v in T['C1'].values() if isinstance(v,str))
nuc.update(p for p in arq if p.startswith(('assets/fontes','assets/sfx','assets/musica','icones')))
nuc.update(p for p in arq if p.startswith('assets/outros/npc_') and 'samuel' in p)  # missao do Samuel e logo no comeco
# monstrinhos
biomas=['campo','praia','deserto','montanha','gelo','vulcao','outono','cristal','noite','pantano','ruinas','castelo','chuva','ceu','aurora']
eb={k:1 if i<3 else 2 if i<6 else 3 if i<9 else 4 for i,k in enumerate(biomas)};esp={}
for b,v in T['RGN'].items():
  for s in v['maj']+v['min']+v['cap']+[v['boss']]:esp[s]=min(esp.get(s,9),eb[b])
base=lambda k:re.split('[@_]',k)[0];mon=collections.defaultdict(set)
def anda(o,f):
  if isinstance(o,str):
    if re.match('(assets|blobs)/',o):f(o)
  elif isinstance(o,dict):[anda(x,f) for x in o.values()]
  elif isinstance(o,list):[anda(x,f) for x in o]
for k,v in T['MON'].items():anda(v,lambda p:mon[p].add(base(k)))
SPS=sorted(T['SP'],key=len,reverse=True)
mapa={}
for k,v in T['SVP'].items():anda(v,lambda p:mapa.__setitem__(p,eb.get(k,2)))
AREA={'town':0,'route2':1,'floresta':1,'bosque':1,'lago':1,'serra':2,'mirante':2,'gruta':2,'mare':2,'farol':2,'dunas':3,'oasis':3,'geleira':3,'pico':3,'cratera':4,'templo':4,'lunaria':4}
# menino/menina e ingles
gen={}
for m in re.finditer(r'["\']?([\w/]*menin([oa])[\w/]*)["\']?\s*:\s*["\']((?:assets|blobs)/[^"\']+)',src):gen.setdefault(m[3],set()).add(m[2])
for p in T['NVM'].values():gen.setdefault(p,set()).add('a')
en={v for v in T['ENIMG'].values()}|{p for p in arq if re.search(r'^assets/en(_limpo)?/|_en\.',p)}
pt={k for k in T['ENIMG'] if k in arq}|{p[:-8]+p[-5:] for p in arq if p.endswith('_en.webp') and p[:-8]+p[-5:] in arq}
PAR={'brotim':'brotim','arvorito':'brotim','florestao':'brotim','fagulho':'fagulho','fornalho':'fagulho','infernalho':'fagulho','marolo':'marolo','maremoto':'marolo','tsunamor':'marolo'}
# as linhas abaixo sao tabelas do index.html (missoes novas, telas de amigos/combina); se mudarem de lugar o arquivo so muda de etapa, nada quebra
MORTO=set(json.load(open(R+'tools/mobile-exclusions.json')))
NOVAS={p for p in re.findall('(?:assets|blobs)/[\\w/.-]+',L[290]+L[95])}
TELAS={p for i in(2349,2351,9335,9338,9186) for p in re.findall('(?:assets|blobs)/[\\w/.-]+',L[i])}
fora=[];dentro=0;cont=collections.Counter()
for p,z in sorted(arq.items()):
  if p in nuc or z<15000 and not p.endswith('.mp3'):dentro+=z;continue
  t={};n=etapa.get(p) or 2
  if p in idi:
    s=idi[p];n=1;ls={l for l,_ in s};gs={g for _,g in s}
    if len(ls)==1:t['l']=ls.pop()
    if len(gs)==1 and '' not in gs:t['g']=gs.pop()
  elif p in en:t['l']='en'
  elif p in pt:t['l']='pt'
  m=re.match(r'assets/vinc/ep(\d+)_([a-z]+)(_menina)?\.',p)
  if m:
    n=1 if int(m[1])<=2 else 2 if int(m[1])<=5 else 3 if int(m[1])<=9 else 4;t['g']='a' if m[3] else 'o'
    if m[2] in PAR:t['f']=PAR[m[2]]
    if not m[3] and p.replace('.webp','_menina.webp') not in arq:t.pop('g')
  elif 'g' not in t and p in gen and len(gen[p])==1:t['g']=next(iter(gen[p]))
  if p in mon:
    ss=mon[p];t['m']=sorted(ss);n=min(esp.get(s,4) for s in ss)
  elif p in mapa:n=mapa[p]
  elif not p in idi and not m:
    b=os.path.basename(p)
    s=next((s for s in SPS if b.startswith(s+'_') or b.startswith(s+'.')),None)
    a=next((k for k in AREA if b.startswith(k+'_')),None);bi=next((k for k in biomas if re.search('(^|_|/)'+k+r'(_|\.|/)',p)),None);r=re.search(r'regioes/r(\d+)\.',p)
    if s:t['m']=[s];n=esp.get(s,4)
    elif r:n=min(4,(int(r[1])-1)//3+1)
    elif a:n=AREA[a] or 1
    elif bi:n=eb[bi]
  if '/sam_' in p or p.endswith('.js'):n=1 # código nunca baixa depois (regra 2.5.2 da Apple)
  if p in NOVAS:n=max(n,3)
  if p in TELAS or 'combina_' in p:n=1
  if etapa.get(p):n=min(n,etapa[p])
  # sem uso conhecido: so baixa se o jogo pedir
  if p not in etapa and (p in MORTO or p.endswith('.mp3') and p not in idi or os.path.basename(p) not in src and os.path.splitext(os.path.basename(p))[0] not in src and not m and not t.get('m') and n==2):n=9
  t['n']=max(1,n);fora.append([p,t]);cont[t['n'],t.get('l','')+t.get('g','')]+=z
json.dump(fora,open(R+'tools/partes/partes.json','w'),separators=(',',':'),ensure_ascii=False)
print('dentro do app MB',round(dentro/1e6,1),'fora',round(sum(arq[p] for p,_ in fora)/1e6,1),len(fora))
for k,v in sorted(cont.items()):print(k,round(v/1e6,1))
def quanto(l,g,f,n):return sum(arq[p] for p,t in fora if t['n']<=n and t.get('l',l)==l and t.get('g',g)==g and t.get('f',f)==f)/1e6
for n in range(1,5):print('ate etapa',n,'menino pt fagulho MB',round(quanto('pt','o','fagulho',n),1),'menina en brotim',round(quanto('en','a','brotim',n),1))
