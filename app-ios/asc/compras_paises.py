# Põe as compras do jogo à venda em todos os países (menos os de FORA) pela API da App Store Connect.
# Motivo: produtos.py criou a disponibilidade com a lista de países vazia (0 de 175 = "removida da venda").
# Segredos: ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8. Uso: python compras_paises.py   (SO_LER=1 só mostra)
import os, time, json, jwt, requests
APP_BUNDLE='com.capturadoresdovale.app'; FORA=['CHN']; SO_LER=os.environ.get('SO_LER')=='1'
B='https://api.appstoreconnect.apple.com'
def tok():
    k=os.environ['ASC_KEY_P8'];return jwt.encode({'iss':os.environ['ASC_ISSUER_ID'],'iat':int(time.time()),'exp':int(time.time())+1100,'aud':'appstoreconnect-v1'},k,algorithm='ES256',headers={'kid':os.environ['ASC_KEY_ID'],'typ':'JWT'})
H=lambda:{'Authorization':'Bearer '+tok(),'Content-Type':'application/json'}
def req(m,u,body=None,quiet=False):
    r=requests.request(m,B+u,headers=H(),data=json.dumps(body) if body else None)
    if r.status_code>=300:
        if not quiet: print('ERRO',m,u,r.status_code,r.text[:400])
        return None
    return r.json() if r.text else {}
def conta(iid):
    d=req('GET',f'/v2/inAppPurchases/{iid}/inAppPurchaseAvailability?include=availableTerritories&limit[availableTerritories]=200',quiet=True)
    if not d: return None
    return len([x for x in d.get('included',[]) if x['type']=='territories'])
app=req('GET',f'/v1/apps?filter[bundleId]={APP_BUNDLE}')['data'][0];AID=app['id']
T=[x['id'] for x in req('GET','/v1/territories?limit=200')['data']]
ALVO=[t for t in T if t not in FORA]
print('países na Apple:',len(T),'| alvo:',len(ALVO),'| fora:',FORA)
iaps=req('GET',f'/v1/apps/{AID}/inAppPurchasesV2?limit=200')['data']
print('compras:',len(iaps))
ok=0
for x in sorted(iaps,key=lambda x:x['attributes']['productId']):
    iid=x['id'];a=x['attributes'];antes=conta(iid)
    linha=f"{a['productId'].split('.')[-1]:16} {a['inAppPurchaseType']:26} {a['state']:18} países antes: {antes}"
    if SO_LER or antes==len(ALVO): print(linha); ok+=antes==len(ALVO); continue
    r=req('POST','/v1/inAppPurchaseAvailabilities',{'data':{'type':'inAppPurchaseAvailabilities','attributes':{'availableInNewTerritories':True},'relationships':{'inAppPurchase':{'data':{'type':'inAppPurchases','id':iid}},'availableTerritories':{'data':[{'type':'territories','id':t} for t in ALVO]}}}})
    depois=conta(iid);print(linha,'-> depois:',depois,'' if r else '(FALHOU)');ok+=depois==len(ALVO)
print('FIM: com',len(ALVO),'países:',ok,'de',len(iaps))
