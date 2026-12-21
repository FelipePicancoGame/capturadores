# Cria a chave de ENVIO do app Android (a que assina o pacote mandado para a Google Play).
# A chave não fica guardada em arquivo: é recriada, sempre igual, a partir do segredo ANDROID_SEMENTE do repositório
# (um texto comprido qualquer que o Felipe cria em GitHub > Settings > Secrets; serve só para isso).
# A chave que os jogadores recebem é outra, guardada pela Google (Play App Signing). Se a semente se perder,
# é só pedir na Play Console para trocar a chave de envio.
# Saída: arquivo envio.p12 + CHAVE_ARQ/CHAVE_SENHA/CHAVE_NOME no ambiente do GitHub. Só mostra a impressão digital (pública).
import os, sys, hmac, hashlib, datetime
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs12
sem=(os.environ.get('SEMENTE') or '').strip().encode()
if len(sem)<40: sys.exit('ANDROID_SEMENTE não existe ou é curta demais (mínimo 40 letras): não dá para assinar')
# Chave RSA de 2048 bits (o tipo que a Google Play pede), sempre a mesma para a mesma semente:
# os números aleatórios saem de um gerador alimentado só pela semente.
fluxo=hashlib.shake_256(b'tame-rush-android-envio-v2/'+sem).digest(1<<20); pos=[0]
def pega(n):
    b=fluxo[pos[0]:pos[0]+n]; pos[0]+=n
    if len(b)<n: sys.exit('gerador esgotado')
    return b
def primo_provavel(n):
    for q in (3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97):
        if n%q==0: return n==q
    dd=n-1; r=0
    while dd%2==0: dd//=2; r+=1
    for a in (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71):
        x=pow(a,dd,n)
        if x in (1,n-1): continue
        for _ in range(r-1):
            x=x*x%n
            if x==n-1: break
        else: return False
    return True
def primo():
    while True:
        c=int.from_bytes(pega(128),'big')|(3<<1022)|1
        if c%65537!=1 and primo_provavel(c): return c
P=primo(); Q=primo()
while Q==P: Q=primo()
if P<Q: P,Q=Q,P
E=65537; D=pow(E,-1,(P-1)*(Q-1))
key=rsa.RSAPrivateNumbers(P,Q,D,D%(P-1),D%(Q-1),pow(Q,-1,P),rsa.RSAPublicNumbers(E,P*Q)).private_key()
nome=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'Tame Rush upload'),x509.NameAttribute(NameOID.ORGANIZATION_NAME,'Fpimpulse LLC'),x509.NameAttribute(NameOID.COUNTRY_NAME,'US')])
cert=(x509.CertificateBuilder().subject_name(nome).issuer_name(nome).public_key(key.public_key()).serial_number(2026122101)
      .not_valid_before(datetime.datetime(2026,12,21)).not_valid_after(datetime.datetime(2056,12,21))
      .sign(key,hashes.SHA256()))
senha=hmac.new(sem,b'tame-rush-android-envio-v2/senha',hashlib.sha256).hexdigest()[:40]
arq=os.path.abspath('envio.p12')
open(arq,'wb').write(pkcs12.serialize_key_and_certificates(b'envio',key,cert,None,serialization.BestAvailableEncryption(senha.encode())))
ge=os.environ.get('GITHUB_ENV')
if ge:
    print('::add-mask::'+senha)
    open(ge,'a').write('CHAVE_ARQ=%s\nCHAVE_SENHA=%s\nCHAVE_NOME=envio\n'%(arq,senha))
fp=cert.fingerprint(hashes.SHA256()).hex().upper()
print('chave de envio pronta | SHA-256 do certificado:',':'.join(fp[i:i+2] for i in range(0,64,2)))
