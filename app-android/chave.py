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
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import pkcs12
sem=(os.environ.get('SEMENTE') or '').strip().encode()
if len(sem)<40: sys.exit('ANDROID_SEMENTE não existe ou é curta demais (mínimo 40 letras): não dá para assinar')
d=lambda r: hmac.new(sem,r,hashlib.sha256).digest()
N=0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
k=int.from_bytes(d(b'tame-rush-android-envio-v1/a')+d(b'tame-rush-android-envio-v1/b'),'big')%(N-1)+1
key=ec.derive_private_key(k,ec.SECP256R1())
nome=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'Tame Rush upload'),x509.NameAttribute(NameOID.ORGANIZATION_NAME,'Fpimpulse LLC'),x509.NameAttribute(NameOID.COUNTRY_NAME,'US')])
cert=(x509.CertificateBuilder().subject_name(nome).issuer_name(nome).public_key(key.public_key()).serial_number(2026122101)
      .not_valid_before(datetime.datetime(2026,12,21)).not_valid_after(datetime.datetime(2056,12,21))
      .sign(key,hashes.SHA256(),ecdsa_deterministic=True))
senha=hmac.new(sem,b'tame-rush-android-envio-v1/senha',hashlib.sha256).hexdigest()[:40]
arq=os.path.abspath('envio.p12')
open(arq,'wb').write(pkcs12.serialize_key_and_certificates(b'envio',key,cert,None,serialization.BestAvailableEncryption(senha.encode())))
ge=os.environ.get('GITHUB_ENV')
if ge:
    print('::add-mask::'+senha)
    open(ge,'a').write('CHAVE_ARQ=%s\nCHAVE_SENHA=%s\nCHAVE_NOME=envio\n'%(arq,senha))
fp=cert.fingerprint(hashes.SHA256()).hex().upper()
print('chave de envio pronta | SHA-256 do certificado:',':'.join(fp[i:i+2] for i in range(0,64,2)))
