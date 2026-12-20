# Só LÊ a situação do app na App Store Connect (não muda nada). Mostra o que falta pra mandar pra revisão.
# Segredos: ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8.
import os,time,json,jwt,requests
APP_BUNDLE='com.capturadoresdovale.app';B='https://api.appstoreconnect.apple.com'
def tok():return jwt.encode({'iss':os.environ['ASC_ISSUER_ID'],'iat':int(time.time()),'exp':int(time.time())+1100,'aud':'appstoreconnect-v1'},os.environ['ASC_KEY_P8'],algorithm='ES256',headers={'kid':os.environ['ASC_KEY_ID'],'typ':'JWT'})
def get(u):
    r=requests.get(B+u,headers={'Authorization':'Bearer '+tok()})
    if r.status_code>=300:print('  (erro',r.status_code,u.split('?')[0],r.text[:200].replace('\n',' '),')');return None
    return r.json()
def S(x,n=70):
    x='' if x is None else str(x).replace('\n',' ');return x[:n]+('…' if len(x)>n else '')
app=get(f'/v1/apps?filter[bundleId]={APP_BUNDLE}')['data'][0];AID=app['id'];A=app['attributes']
print('== APP',A.get('name'),'| sku',A.get('sku'),'| idioma principal',A.get('primaryLocale'),'| direitos de conteúdo:',A.get('contentRightsDeclaration'))
print('== INFO DO APP')
for i in (get(f'/v1/apps/{AID}/appInfos') or {'data':[]})['data']:
    a=i['attributes'];print(' estado',a.get('appStoreState') or a.get('state'),'| idade',a.get('appStoreAgeRating'),'| ',{k:v for k,v in a.items() if 'ating' in k or 'ids' in k})
    for l in (get(f"/v1/appInfos/{i['id']}/appInfoLocalizations") or {'data':[]})['data']:
        x=l['attributes'];print('  ',x['locale'],'| nome:',x.get('name'),'| subtítulo:',x.get('subtitle'),'| privacidade:',x.get('privacyPolicyUrl'))
    for rel in ('primaryCategory','primarySubcategoryOne','primarySubcategoryTwo'):
        c=get(f"/v1/appInfos/{i['id']}/{rel}");print('  ',rel,(c or {}).get('data') and c['data']['id'])
    ar=get(f"/v1/appInfos/{i['id']}/ageRatingDeclaration")
    if ar and ar.get('data'):print('   idade (respostas diferentes de NONE/false):',{k:v for k,v in ar['data']['attributes'].items() if v not in (None,'NONE',False)})
print('== VERSÕES')
for v in (get(f'/v1/apps/{AID}/appStoreVersions?limit=10') or {'data':[]})['data']:
    a=v['attributes'];vid=v['id'];print(' versão',a.get('versionString'),'|',a.get('platform'),'| estado',a.get('appStoreState'),'/',a.get('appVersionState'),'| lançamento',a.get('releaseType'),'| copyright',a.get('copyright'))
    b=get(f'/v1/appStoreVersions/{vid}/build')
    print('   build ligado:',(b or {}).get('data') and (b['data']['attributes'].get('version'),b['data']['attributes'].get('processingState')))
    for l in (get(f'/v1/appStoreVersions/{vid}/appStoreVersionLocalizations') or {'data':[]})['data']:
        x=l['attributes'];print('  ',x['locale'],'| descrição',len(x.get('description') or ''),'letras | palavras-chave:',S(x.get('keywords'),40),'| suporte:',x.get('supportUrl'),'| promo:',bool(x.get('promotionalText')),'| novidades:',S(x.get('whatsNew'),30))
        for ss in (get(f"/v1/appStoreVersionLocalizations/{l['id']}/appScreenshotSets?include=appScreenshots&limit=50") or {'data':[]})['data']:
            n=len(((ss.get('relationships') or {}).get('appScreenshots') or {}).get('data') or []);print('      fotos',ss['attributes']['screenshotDisplayType'],':',n)
        for ps in (get(f"/v1/appStoreVersionLocalizations/{l['id']}/appPreviewSets?limit=50") or {'data':[]})['data']:print('      vídeo',ps['attributes'].get('previewType'))
    rd=get(f'/v1/appStoreVersions/{vid}/appStoreReviewDetail')
    if rd and rd.get('data'):
        x=rd['data']['attributes'];print('   revisão: contato',bool(x.get('contactFirstName')),bool(x.get('contactLastName')),'| e-mail',bool(x.get('contactEmail')),'| telefone',bool(x.get('contactPhone')),'| precisa de conta de teste:',x.get('demoAccountRequired'),'| notas:',S(x.get('notes'),200))
    else:print('   revisão: SEM dados de contato para a revisão')
    pr=get(f'/v1/appStoreVersions/{vid}/appStoreVersionPhasedRelease');print('   lançamento em fases:',(pr or {}).get('data') and pr['data']['attributes'])
print('== BUILDS (últimos)')
for b in (get(f'/v1/builds?filter[app]={AID}&sort=-uploadedDate&limit=6') or {'data':[]})['data']:
    a=b['attributes'];print(' build',a.get('version'),'|',a.get('processingState'),'| enviado',a.get('uploadedDate'),'| vencido',a.get('expired'),'| criptografia',a.get('usesNonExemptEncryption'),'| iOS mín',a.get('minOsVersion'))
print('== PREÇO E PAÍSES')
ps=get(f'/v1/apps/{AID}/appPriceSchedule?include=manualPrices,baseTerritory')
if ps:print(' território base:',((ps['data'].get('relationships') or {}).get('baseTerritory') or {}).get('data'),'| preços manuais:',len([x for x in ps.get('included',[]) if x['type']=='appPrices']))
else:print(' SEM preço definido')
av=get(f'/v2/appAvailabilities/{AID}?include=territoryAvailabilities&limit[territoryAvailabilities]=200') or get(f'/v1/apps/{AID}/appAvailabilityV2?include=territoryAvailabilities&limit[territoryAvailabilities]=200')
if av:
    T=[x for x in av.get('included',[]) if x['type']=='territoryAvailabilities'];print(' novos países automáticos:',av['data']['attributes'].get('availableInNewTerritories'),'| países:',len(T),'| disponíveis:',len([x for x in T if x['attributes'].get('available')]))
else:print(' SEM países definidos')
print('== COMPRAS')
d=get(f'/v1/apps/{AID}/inAppPurchasesV2?limit=200') or {'data':[]}
for x in d['data']:
    a=x['attributes'];iid=x['id']
    loc=get(f'/v2/inAppPurchases/{iid}/inAppPurchaseLocalizations?limit=50') or {'data':[]}
    sc=get(f'/v2/inAppPurchases/{iid}/appStoreReviewScreenshot')
    pr=get(f'/v2/inAppPurchases/{iid}/iapPriceSchedule?include=manualPrices')
    print(' ',a['productId'].replace(APP_BUNDLE+'.',''),'|',a.get('inAppPurchaseType'),'| estado',a.get('state'),'| idiomas',[l['attributes']['locale'] for l in loc['data']],'| foto',bool(sc and sc.get('data')),'| preço',bool(pr and [i for i in pr.get('included',[]) if i['type']=='inAppPurchasePrices']),'| nota revisão',bool(a.get('reviewNote')))
print(' total de compras:',len(d['data']))
sg=get(f'/v1/apps/{AID}/subscriptionGroups?limit=50') or {'data':[]};print(' grupos de assinatura:',len(sg['data']))
print('== ENVIOS PARA REVISÃO')
for r in (get(f'/v1/reviewSubmissions?filter[app]={AID}&limit=10') or {'data':[]})['data']:print(' ',r['attributes'].get('state'),r['attributes'].get('submittedDate'),r['attributes'].get('platform'))
print('== TESTFLIGHT grupos')
for g in (get(f'/v1/apps/{AID}/betaGroups?limit=20') or {'data':[]})['data']:print(' ',g['attributes'].get('name'),'| interno',g['attributes'].get('isInternalGroup'),'| link público',g['attributes'].get('publicLinkEnabled'))
print('FIM')
