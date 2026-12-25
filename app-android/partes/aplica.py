"""Põe o CVPartes.java dentro do Capacitor do Android (rodar em app-android depois do npm install e antes do cap sync)."""
import os,shutil
D='node_modules/@capacitor/android/capacitor/src/main/java/com/getcapacitor/';A=D+'WebViewLocalServer.java';s=open(A).read()
if 'CVPartes' in s:raise SystemExit('ja aplicado')
a='''    private WebResourceResponse handleLocalRequest(WebResourceRequest request, PathHandler handler) {
        String path = request.getUrl().getPath();
'''
assert s.count(a)==1,'o Capacitor mudou, revisar'
s=s.replace(a,a+'''
        WebResourceResponse parte = CVPartes.atende(bridge.getContext(), request, handler.buildDefaultResponseHeaders());
        if (parte != null) return parte;
''')
open(A,'w').write(s);shutil.copy(os.path.join(os.path.dirname(__file__),'CVPartes.java'),D+'CVPartes.java');print('partes: ok')
