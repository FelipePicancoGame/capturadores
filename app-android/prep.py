# Ajusta o projeto Android que o Capacitor gerou (rodar dentro de app-android, depois do "cap sync android").
# - Manifesto: código do AdMob e câmera do QR.
# - Recursos grandes (assets, blobs) saem do app e vão para um pacote de recursos "na instalação" (limite da Google: 500 MB no app, 1,5 GB por pacote).
# - Versão, tela cheia (sem barras) e ícone.
# Variáveis: ADMOB_APP (código do app no AdMob), VCODE (número da versão), VNAME.
import os, re, shutil
from PIL import Image
A='android'; APP=A+'/app'
ADMOB=os.environ.get('ADMOB_APP') or 'ca-app-pub-3940256099942544~3347511713'  # padrão = código de TESTE do Google
VCODE=os.environ.get('VCODE') or '1'; VNAME=os.environ.get('VNAME') or '1.0'
# 1 manifesto
p=APP+'/src/main/AndroidManifest.xml'; s=open(p).read()
if 'com.google.android.gms.ads.APPLICATION_ID' not in s:
    s=s.replace('</application>','    <meta-data android:name="com.google.android.gms.ads.APPLICATION_ID" android:value="%s"/>\n    </application>'%ADMOB,1)
if 'android.permission.CAMERA' not in s:
    s=s.replace('</manifest>','    <uses-permission android:name="android.permission.CAMERA"/>\n    <uses-feature android:name="android.hardware.camera" android:required="false"/>\n</manifest>',1)
if 'ACCESS_NETWORK_STATE' not in s:
    s=s.replace('</manifest>','    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE"/>\n</manifest>',1)
if 'android:screenOrientation' not in s:
    s=s.replace('<activity','<activity android:screenOrientation="fullUser"',1)
open(p,'w').write(s)
# 2 pacote de recursos (só quando o jogo vai inteiro; com PARTES=1 o app é pequeno e tudo fica no próprio app)
PARTES=os.environ.get('PARTES')=='1'
pub=APP+'/src/main/assets/public'; dst=A+'/gameassets/src/main/assets/public'
if not PARTES:
    os.makedirs(dst,exist_ok=True)
    for d in ('assets','blobs'):
        if os.path.isdir(pub+'/'+d): shutil.move(pub+'/'+d,dst+'/'+d)
    open(A+'/gameassets/build.gradle','w').write('''plugins { id 'com.android.asset-pack' }
assetPack {
    packName = "gameassets"
    dynamicDelivery { deliveryType = "install-time" }
}
''')
    p=A+'/settings.gradle'; s=open(p).read()
    if "':gameassets'" not in s: open(p,'w').write(s.rstrip()+"\ninclude ':gameassets'\n")
# 3 app/build.gradle: pacote, versão, assinatura (quando houver chave)
p=APP+'/build.gradle'; s=open(p).read()
s=re.sub(r'versionCode\s+\d+','versionCode '+VCODE,s,1); s=re.sub(r'versionName\s+"[^"]*"','versionName "'+VNAME+'"',s,1)
if 'assetPacks' not in s and not PARTES:
    s=s.replace('android {','android {\n    assetPacks = [":gameassets"]',1)
if os.environ.get('CHAVE_ARQ') and 'signingConfigs' not in s:
    s=s.replace('    buildTypes {','''    signingConfigs {
        envio {
            storeFile file(System.getenv("CHAVE_ARQ"))
            storeType "pkcs12"
            storePassword System.getenv("CHAVE_SENHA")
            keyAlias System.getenv("CHAVE_NOME")
            keyPassword System.getenv("CHAVE_SENHA")
        }
    }
    buildTypes {''',1)
    s=s.replace('        release {','        release {\n            signingConfig signingConfigs.envio',1)
open(p,'w').write(s)
# 4 tela cheia: esconde a barra de cima e a de baixo (voltam com um deslize)
p=APP+'/src/main/java/com/capturadoresdovale/app/MainActivity.java'
open(p,'w').write('''package com.capturadoresdovale.app;

import android.os.Bundle;
import android.view.WindowManager;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    private void telaCheia() {
        WindowInsetsControllerCompat c = WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
        c.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        c.hide(WindowInsetsCompat.Type.systemBars());
    }
    @Override public void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        telaCheia();
    }
    @Override public void onWindowFocusChanged(boolean f) {
        super.onWindowFocusChanged(f);
        if (f) telaCheia();
    }
}
''')
# 5 ícone (o mesmo do iPhone): o desenho a 80% sobre o laranja do fundo, para o recorte redondo do Android não mostrar borda
ic=Image.open('../app-ios/icone/AppIcon-1024.png').convert('RGB'); cor=ic.getpixel((12,12))
res=APP+'/src/main/res'
for dens,px in (('mdpi',48),('hdpi',72),('xhdpi',96),('xxhdpi',144),('xxxhdpi',192)):
    d=res+'/mipmap-'+dens; os.makedirs(d,exist_ok=True)
    ic.resize((px,px),Image.LANCZOS).save(d+'/ic_launcher.png'); ic.resize((px,px),Image.LANCZOS).save(d+'/ic_launcher_round.png')
    f=px*108//48; fg=Image.new('RGBA',(f,f),cor+(255,)); m=int(f*.8); fg.paste(ic.resize((m,m),Image.LANCZOS),((f-m)//2,(f-m)//2)); fg.save(d+'/ic_launcher_foreground.png')
v=res+'/values/ic_launcher_background.xml'
open(v,'w').write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#%02X%02X%02X</color>\n</resources>\n'%cor)
for n in ('ic_launcher','ic_launcher_round'):
    q=res+'/mipmap-anydpi-v26/'+n+'.xml'
    if os.path.exists(q):
        open(q,'w').write('<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n    <background android:drawable="@color/ic_launcher_background"/>\n    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n</adaptive-icon>\n')
for q in (res+'/drawable/ic_launcher_background.xml',res+'/drawable-v24/ic_launcher_foreground.xml'):
    if os.path.exists(q): os.remove(q)
# 6 mais memória para montar (o pacote de recursos tem ~800 MB; com a memória padrão a montagem não terminava)
p=A+'/gradle.properties'; g=open(p).read() if os.path.exists(p) else ''
g=re.sub(r'(?m)^org\.gradle\.jvmargs=.*\n?','',g)+'\norg.gradle.jvmargs=-Xmx6g -XX:MaxMetaspaceSize=1g\n'
open(p,'w').write(g)
def tam(d):
    return sum(os.path.getsize(os.path.join(r,f)) for r,_,fs in os.walk(d) for f in fs)
print('prep ok | versão',VNAME,'(%s)'%VCODE,'| AdMob',ADMOB,'| no app: %d MB | no pacote de recursos: %d MB'%(tam(pub)//2**20,tam(dst)//2**20))
