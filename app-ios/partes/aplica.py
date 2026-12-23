"""Cola o Partes.swift no WebViewAssetHandler.swift do Capacitor (rodar em app-ios depois do npm install e antes do cap sync)."""
import os
A='node_modules/@capacitor/ios/Capacitor/Capacitor/WebViewAssetHandler.swift';s=open(A).read()
if 'CVPartes' in s:raise SystemExit('ja aplicado')
def troca(a,b):
    global s
    assert s.count(a)==1,('o Capacitor mudou, revisar',s.count(a),a);s=s.replace(a,b)
troca('        guard let startPath = startPath(for: stringToLoad) else {','        if partesAtende(webView, urlSchemeTask) { return }\n\n        guard let startPath = CVPartes.shared.deFora(stringToLoad) ? CVPartes.shared.local(stringToLoad).path : startPath(for: stringToLoad) else {')
s+='\n'+open(os.path.join(os.path.dirname(__file__),'Partes.swift')).read()
open(A,'w').write(s);print('partes: ok')
