# Deixa a versão pronta pra revisão na App Store Connect (NÃO manda pra revisão):
#  1) direitos de conteúdo, 2) contato e notas pra revisão, 3) preço grátis, 4) países (todos menos China), 5) liga o build.
# Respostas do Felipe em 20/dez: contato Felipe Picanco; grátis; todos os países menos China; "tem conteúdo de terceiros e tem os direitos".
# Segredos: ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8. Entrada: BUILD (número do build pra ligar; vazio = não liga).
import os,time,json,jwt,requests
APP_BUNDLE='com.capturadoresdovale.app';B='https://api.appstoreconnect.apple.com';BUILD=(os.environ.get('BUILD') or '').strip()
FORA=['CHN']
NOTAS="""Thank you for reviewing Valekin: Tame Rush.

- No account or login is needed. The game starts right away; tap NEW GAME and follow the short intro.
- In-app purchases: on the map, tap SHOP (top left), then the Crystals tab. All 16 products are listed there. "Restore purchases" is at the bottom of that screen.
- Ads (Google AdMob): rewarded videos play only when the player taps a video button (for example "VIDEO: DOUBLE PRIZE" at the end of a stage). A full-screen ad may also appear between stages, never in the first 10 minutes and at most once every 4 minutes; the "No Ads" purchase removes it. The tracking permission prompt (ATT) is shown before ads are requested.
- Camera: used only in FRIENDS > Scan QR, to add a friend. It is optional.
- Multiplayer (Wall Duo and Arena with friends) is optional and peer-to-peer; every mode can be played solo.
- The ladybug button on the left side of the screen is our in-game bug report (text + a screenshot of the game).
- Privacy policy: https://felipepicancogame.github.io/capturadores/privacidade.html
Contact: capturadoresdovale@gmail.com"""
def tok():return jwt.encode({'iss':os.environ['ASC_ISSUER_ID'],'iat':int(time.time()),'exp':int(time.time())+1100,'aud':'appstoreconnect-v1'},os.environ['ASC_KEY_P8'],algorithm='ES256',headers={'kid':os.environ['ASC_KEY_ID'],'typ':'JWT'})
H=lambda:{'Authorization':'Bearer '+tok(),'Content-Type':'application/json'}
def req(m,u,body=None,quiet=False):
    r=requests.request(m,B+u,headers=H(),data=json.dumps(body) if body else None)
    if r.status_code>=300:
        if not quiet:print('ERRO',m,u.split('?')[0],r.status_code,r.text[:600])
        return None
    return r.json() if r.text else {}
app=req('GET',f'/v1/apps?filter[bundleId]={APP_BUNDLE}')['data'][0];AID=app['id']
V=[v for v in req('GET',f'/v1/apps/{AID}/appStoreVersions?limit=10')['data'] if v['attributes'].get('appStoreState') in ('PREPARE_FOR_SUBMISSION','DEVELOPER_REJECTED','REJECTED','METADATA_REJECTED')]
if not V:raise SystemExit('nenhuma versão em preparação')
vid=V[0]['id'];print('versão',V[0]['attributes']['versionString'],V[0]['attributes']['appStoreState'])
# 1) direitos de conteúdo
r=req('PATCH',f'/v1/apps/{AID}',{'data':{'type':'apps','id':AID,'attributes':{'contentRightsDeclaration':'USES_THIRD_PARTY_CONTENT'}}})
print('1 direitos:',r and r['data']['attributes'].get('contentRightsDeclaration'))
# 2) contato + notas
C={'contactFirstName':'Felipe','contactLastName':'Picanco','contactPhone':'+1 912 800 1864','contactEmail':'capturadoresdovale@gmail.com','demoAccountRequired':False,'notes':NOTAS}
rd=req('GET',f'/v1/appStoreVersions/{vid}/appStoreReviewDetail',quiet=True)
if rd and rd.get('data'):r=req('PATCH',f"/v1/appStoreReviewDetails/{rd['data']['id']}",{'data':{'type':'appStoreReviewDetails','id':rd['data']['id'],'attributes':C}})
else:r=req('POST','/v1/appStoreReviewDetails',{'data':{'type':'appStoreReviewDetails','attributes':C,'relationships':{'appStoreVersion':{'data':{'type':'appStoreVersions','id':vid}}}}})
print('2 contato e notas:','ok' if r else 'FALHOU')
# 3) preço grátis
ps=req('GET',f'/v1/apps/{AID}/appPriceSchedule?include=manualPrices',quiet=True)
if ps and [x for x in ps.get('included',[]) if x['type']=='appPrices']:print('3 preço: já definido')
else:
    pp=None;u=f'/v1/apps/{AID}/appPricePoints?filter[territory]=USA&limit=200'
    d=req('GET',u) or {'data':[]}
    for x in d['data']:
        if float(x['attributes'].get('customerPrice') or 1)==0:pp=x['id'];break
    if not pp:print('3 preço: não achei o ponto de preço grátis')
    else:
        r=req('POST','/v1/appPriceSchedules',{'data':{'type':'appPriceSchedules','relationships':{'app':{'data':{'type':'apps','id':AID}},'baseTerritory':{'data':{'type':'territories','id':'USA'}},'manualPrices':{'data':[{'type':'appPrices','id':'${p0}'}]}}},'included':[{'type':'appPrices','id':'${p0}','attributes':{'startDate':None},'relationships':{'appPricePoint':{'data':{'type':'appPricePoints','id':pp}}}}]})
        print('3 preço grátis:','ok' if r else 'FALHOU')
# 4) países
T=[];u='/v1/territories?limit=200'
while u:
    d=req('GET',u) or {'data':[]};T+=[x['id'] for x in d['data']];nx=(d.get('links') or {}).get('next');u=nx.replace(B,'') if nx else None
av=req('GET',f'/v1/apps/{AID}/appAvailabilityV2',quiet=True)
if av and av.get('data'):
    TA=[];u=f"/v2/appAvailabilities/{av['data']['id']}/territoryAvailabilities?include=territory&limit=200"
    while u:
        d=req('GET',u) or {'data':[]};TA+=d['data'];nx=(d.get('links') or {}).get('next');u=nx.replace(B,'') if nx else None
    n=0;on=0
    for x in TA:
        tid=((x.get('relationships') or {}).get('territory') or {}).get('data',{}).get('id')
        if not tid:continue
        want=tid not in FORA
        if x['attributes'].get('available')!=want:
            if req('PATCH',f"/v1/territoryAvailabilities/{x['id']}",{'data':{'type':'territoryAvailabilities','id':x['id'],'attributes':{'available':want}}}):n+=1
        if want:on+=1
    print('4 países: já definido,',on,'de',len(TA),'disponíveis; ajustei',n,'| novos países automáticos:',av['data']['attributes'].get('availableInNewTerritories'))
else:
    inc=[{'type':'territoryAvailabilities','id':'${t'+t+'}','attributes':{'available':t not in FORA},'relationships':{'territory':{'data':{'type':'territories','id':t}}}} for t in T]
    r=req('POST','/v2/appAvailabilities',{'data':{'type':'appAvailabilities','attributes':{'availableInNewTerritories':True},'relationships':{'app':{'data':{'type':'apps','id':AID}},'territoryAvailabilities':{'data':[{'type':'territoryAvailabilities','id':i['id']} for i in inc]}}},'included':inc})
    print('4 países:',('ok, '+str(len(T)-len(FORA))+' de '+str(len(T))) if r else 'FALHOU')
# 5) build
if BUILD:
    b=req('GET',f'/v1/builds?filter[app]={AID}&filter[version]={BUILD}&limit=5') or {'data':[]}
    if not b['data']:print('5 build',BUILD,': ainda não apareceu na Apple')
    else:
        x=b['data'][0];st=x['attributes'].get('processingState')
        if st!='VALID':print('5 build',BUILD,': ainda processando (',st,')')
        else:
            r=req('PATCH',f'/v1/appStoreVersions/{vid}/relationships/build',{'data':{'type':'builds','id':x['id']}})
            print('5 build',BUILD,'ligado:','ok' if r is not None else 'FALHOU')
print('FIM')
