# Manda as fotos da página da loja (App Store Connect) da versão que está em preparação.
# Fotos: app-ios/asc/fotos/<idioma>/<iphone|ipad>/NN_nome.jpg (artes "7 GAMES IN 1" do Buchecha, 15/nov). Troca as que já estiverem lá.
# Segredos: ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8.
import os,time,json,hashlib,glob,jwt,requests
APP_BUNDLE='com.capturadoresdovale.app';B='https://api.appstoreconnect.apple.com'
DIR=os.path.join(os.path.dirname(__file__),'fotos');TIPO={'iphone':'APP_IPHONE_67','ipad':'APP_IPAD_PRO_3GEN_129'}
def tok():return jwt.encode({'iss':os.environ['ASC_ISSUER_ID'],'iat':int(time.time()),'exp':int(time.time())+1100,'aud':'appstoreconnect-v1'},os.environ['ASC_KEY_P8'],algorithm='ES256',headers={'kid':os.environ['ASC_KEY_ID'],'typ':'JWT'})
H=lambda:{'Authorization':'Bearer '+tok(),'Content-Type':'application/json'}
def req(m,u,body=None):
    r=requests.request(m,B+u,headers=H(),data=json.dumps(body) if body else None)
    if r.status_code>=300:print('ERRO',m,u.split('?')[0],r.status_code,r.text[:500]);return None
    return r.json() if r.text else {}
AID=req('GET',f'/v1/apps?filter[bundleId]={APP_BUNDLE}')['data'][0]['id']
V=[v for v in req('GET',f'/v1/apps/{AID}/appStoreVersions?limit=10')['data'] if v['attributes'].get('appStoreState') in ('PREPARE_FOR_SUBMISSION','DEVELOPER_REJECTED','REJECTED','METADATA_REJECTED')]
if not V:raise SystemExit('nenhuma versão em preparação')
vid=V[0]['id'];print('versão',V[0]['attributes']['versionString'],V[0]['attributes']['appStoreState'])
LOC={l['attributes']['locale']:l['id'] for l in req('GET',f'/v1/appStoreVersions/{vid}/appStoreVersionLocalizations')['data']}
falhas=0
for loc in sorted(os.listdir(DIR)):
    if loc not in LOC:print('idioma sem página na loja:',loc);continue
    sets={s['attributes']['screenshotDisplayType']:s['id'] for s in (req('GET',f'/v1/appStoreVersionLocalizations/{LOC[loc]}/appScreenshotSets?limit=50') or {'data':[]})['data']}
    for dev,tipo in TIPO.items():
        fs=sorted(glob.glob(os.path.join(DIR,loc,dev,'*.jpg'))+glob.glob(os.path.join(DIR,loc,dev,'*.png')))
        if not fs:continue
        sid=sets.get(tipo)
        if not sid:
            r=req('POST','/v1/appScreenshotSets',{'data':{'type':'appScreenshotSets','attributes':{'screenshotDisplayType':tipo},'relationships':{'appStoreVersionLocalization':{'data':{'type':'appStoreVersionLocalizations','id':LOC[loc]}}}}})
            if not r:falhas+=1;continue
            sid=r['data']['id']
        for old in (req('GET',f'/v1/appScreenshotSets/{sid}/appScreenshots?limit=50') or {'data':[]})['data']:req('DELETE',f"/v1/appScreenshots/{old['id']}")
        ids=[]
        for f in fs:
            raw=open(f,'rb').read();nome=os.path.basename(f)
            r=req('POST','/v1/appScreenshots',{'data':{'type':'appScreenshots','attributes':{'fileName':nome,'fileSize':len(raw)},'relationships':{'appScreenshotSet':{'data':{'type':'appScreenshotSets','id':sid}}}}})
            if not r:falhas+=1;continue
            pid=r['data']['id'];ok=True
            for op in r['data']['attributes']['uploadOperations']:
                hd={h['name']:h['value'] for h in op.get('requestHeaders',[])}
                rr=requests.request(op['method'],op['url'],headers=hd,data=raw[op['offset']:op['offset']+op['length']])
                if rr.status_code>=300:print('ERRO upload',nome,rr.status_code);ok=False
            req('PATCH',f'/v1/appScreenshots/{pid}',{'data':{'type':'appScreenshots','id':pid,'attributes':{'uploaded':True,'sourceFileChecksum':hashlib.md5(raw).hexdigest()}}})
            ids.append((pid,nome));print('enviada',loc,dev,nome,'ok' if ok else 'COM ERRO')
        for k in range(30):  # espera a Apple processar
            time.sleep(6);st={}
            for pid,nome in ids:
                g=req('GET',f'/v1/appScreenshots/{pid}');st[nome]=((g or {}).get('data',{}).get('attributes',{}).get('assetDeliveryState') or {})
            if all(s.get('state') in ('COMPLETE','FAILED') for s in st.values()):break
        for nome,s in st.items():
            print('  ',loc,dev,nome,s.get('state'),s.get('errors') or '')
            if s.get('state')!='COMPLETE':falhas+=1
print('FIM · falhas:',falhas)
