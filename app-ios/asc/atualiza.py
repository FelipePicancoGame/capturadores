# ATUALIZAÇÃO do app na App Store: cria a versão nova (se não existir), escreve as novidades e as notas da revisão, liga o build.
# Só MANDA pra revisão com ENVIAR=1 (OK final do Felipe a cada vez). Entradas: VERSAO (ex. 1.0.1), BUILD (ex. 94), ENVIAR (0/1).
import os,time,json,jwt,requests
APP_BUNDLE='com.capturadoresdovale.app';B='https://api.appstoreconnect.apple.com'
VERSAO=os.environ['VERSAO'].strip();BUILD=os.environ['BUILD'].strip();ENVIAR=os.environ.get('ENVIAR')=='1'
NOVO={'en-US':"""• Towers: a new full-screen map. Enemies now walk in from the very top of the screen.
• Monsters: corrected drawings, sizes and positions in Team, Battle, Arena, Expedition and Wall.
• Horde and Towers: the scoreboard no longer sits behind the iPhone camera.
• Other improvements and fixes.""",
'pt-BR':"""• Torres: mapa novo na tela toda. Os inimigos agora entram andando pela borda de cima.
• Monstrinhos: desenhos, tamanhos e posições corrigidos em Equipe, Batalha, Arena, Expedição e Muralha.
• Horda e Torres: o placar não fica mais atrás da câmera do iPhone.
• Outras melhorias e correções."""}
# Felipe 23/dez: o anúncio entre partidas não é opcional, então a descrição diz que contém anúncios
TROCA=[('Free to play, with optional purchases and optional ads.','Free to play. Contains ads and optional purchases.'),('Grátis, com compras e anúncios opcionais.','Grátis. Contém anúncios e compras opcionais.')]
NOTAS="""Thank you for reviewing this update of Valekin: Tame Rush.

- No account or login is needed. The game starts right away; tap NEW GAME and follow the short intro.
- New in this update: a new full-screen map in the Towers mode, corrected monster art, sizes and positions, and layout fixes around the iPhone camera area.
- Players in the EEA, UK and Switzerland can change their ad consent choices in Options > Privacy.
- Art and voice files for later parts of the game are downloaded over HTTPS from our own site as the player progresses (in advance on Wi-Fi only; a file needed right now is fetched when it is needed). Only images, audio and similar game assets are downloaded this way, no code.
- In-app purchases: on the map, tap SHOP (top left), then the Crystals tab. "Restore purchases" is at the bottom of that screen.
- Ads (Google AdMob): rewarded videos play only when the player taps a video button. A full-screen ad may also appear between matches: not in the first 3 minutes of a session, not in the player's first 4 matches, and at most once every 3 minutes. The "No Ads" purchase removes these full-screen ads. The tracking permission prompt (ATT) is shown before ads are requested.
- Camera: used only in FRIENDS > Scan QR, to add a friend. It is optional.
- Multiplayer with friends is optional and peer-to-peer; every mode can be played solo.
- The ladybug button on the left side of the screen is our in-game bug report (text + a screenshot of the game).
- Privacy policy: https://felipepicancogame.github.io/capturadores/privacidade.html
Contact: capturadoresdovale@gmail.com"""
def tok():return jwt.encode({'iss':os.environ['ASC_ISSUER_ID'],'iat':int(time.time()),'exp':int(time.time())+1100,'aud':'appstoreconnect-v1'},os.environ['ASC_KEY_P8'],algorithm='ES256',headers={'kid':os.environ['ASC_KEY_ID'],'typ':'JWT'})
def req(m,u,body=None,morre=True):
    r=requests.request(m,B+u,headers={'Authorization':'Bearer '+tok(),'Content-Type':'application/json'},data=json.dumps(body) if body else None)
    if r.status_code>=300:
        print('ERRO',m,u.split('?')[0],r.status_code,r.text[:1500])
        if morre:raise SystemExit(1)
        return None
    return r.json() if r.text else {}
D=lambda t,i=None,a=None,rel=None:{'data':{k:v for k,v in dict(type=t,id=i,attributes=a,relationships=rel).items() if v}}
R=lambda t,i:{'data':{'type':t,'id':i}}
AID=req('GET',f'/v1/apps?filter[bundleId]={APP_BUNDLE}')['data'][0]['id']
ED=('PREPARE_FOR_SUBMISSION','DEVELOPER_REJECTED','REJECTED','METADATA_REJECTED')
L=req('GET',f'/v1/apps/{AID}/appStoreVersions?filter[platform]=IOS&limit=20')['data']
V=[v for v in L if v['attributes']['appStoreState'] in ED]
if V:
    v=V[0]
    if v['attributes']['versionString']!=VERSAO:req('PATCH','/v1/appStoreVersions/'+v['id'],D('appStoreVersions',v['id'],{'versionString':VERSAO}))
else:
    if any(v['attributes']['versionString']==VERSAO for v in L):raise SystemExit('a versão '+VERSAO+' já existe e não está em preparação')
    v=req('POST','/v1/appStoreVersions',D('appStoreVersions',None,{'platform':'IOS','versionString':VERSAO,'releaseType':'AFTER_APPROVAL','copyright':'2026 FPimpulse LLC'},{'app':R('apps',AID)}))['data']
vid=v['id'];print('versão',VERSAO,vid)
for l in req('GET',f'/v1/appStoreVersions/{vid}/appStoreVersionLocalizations')['data']:
    lc=l['attributes']['locale'];t=NOVO.get(lc) or NOVO['en-US']
    d=l['attributes'].get('description') or '';n=d
    for x,y in TROCA:n=n.replace(x,y)
    at={'whatsNew':t}
    if n!=d:at['description']=n
    req('PATCH','/v1/appStoreVersionLocalizations/'+l['id'],D('appStoreVersionLocalizations',l['id'],at));print('novidades',lc,'ok | descrição','corrigida' if n!=d else 'igual')
A={'contactFirstName':'Felipe','contactLastName':'Picanco','contactPhone':'+1 912 800 1864','contactEmail':'capturadoresdovale@gmail.com','demoAccountRequired':False,'notes':NOTAS}
rd=req('GET',f'/v1/appStoreVersions/{vid}/appStoreReviewDetail',morre=False)
if rd and rd.get('data'):req('PATCH','/v1/appStoreReviewDetails/'+rd['data']['id'],D('appStoreReviewDetails',rd['data']['id'],A))
else:req('POST','/v1/appStoreReviewDetails',D('appStoreReviewDetails',None,A,{'appStoreVersion':R('appStoreVersions',vid)}))
print('contato e notas ok')
for k in range(40):
    b=req('GET',f'/v1/builds?filter[app]={AID}&filter[version]={BUILD}&filter[preReleaseVersion.version]={VERSAO}&limit=5')['data'];st=b[0]['attributes']['processingState'] if b else 'não apareceu'
    print('build',BUILD,st)
    if st=='VALID':break
    if st in('FAILED','INVALID'):raise SystemExit(1)
    time.sleep(30)
else:raise SystemExit('build ainda não ficou pronto')
req('PATCH',f'/v1/appStoreVersions/{vid}/relationships/build',R('builds',b[0]['id']));print('build',BUILD,'ligado')
if not ENVIAR:print('NÃO enviado pra revisão (ENVIAR=0)');raise SystemExit
S=[s for s in req('GET',f'/v1/reviewSubmissions?filter[app]={AID}&filter[platform]=IOS&limit=50')['data'] if s['attributes']['state']=='READY_FOR_REVIEW']
s=S[0] if S else req('POST','/v1/reviewSubmissions',D('reviewSubmissions',None,{'platform':'IOS'},{'app':R('apps',AID)}))['data']
it=req('GET',f"/v1/reviewSubmissions/{s['id']}/items?limit=50")['data'];print('itens já no rascunho:',len(it))
if not it:req('POST','/v1/reviewSubmissionItems',D('reviewSubmissionItems',None,None,{'reviewSubmission':R('reviewSubmissions',s['id']),'appStoreVersion':R('appStoreVersions',vid)}))
r=req('PATCH','/v1/reviewSubmissions/'+s['id'],D('reviewSubmissions',s['id'],{'submitted':True}))
print('ENVIADO:',r['data']['attributes'].get('state'),r['data']['attributes'].get('submittedDate'))
