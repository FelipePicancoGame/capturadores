# Partes: app pequeno, o resto baixa depois (22/dez/2026)
- `partes.json` = o que fica FORA do app: `[caminho, {n: etapa 1-4 (9 = só se o jogo pedir), l: pt|en, g: o|a (menino|menina), f: parceiro, m: [monstrinhos]}]`. Arquivo que não está na lista vai dentro do app (seguro).
- Refazer quando entrar muita arte: servir `audit.html` em localhost:8790, `node grava.js` (começo pt/en; com `SALVO=` e `FASES=` para cada jogo), `node tab.js`, `python3 monta.py <pasta>`.
- `simula.js` imita o iPhone com o pacote pequeno (com internet, `semwifi` ou `offline`).
- `mobile-pack.cjs` com `PARTES=1` separa e grava `www/partes.json` com os tamanhos e o commit; o arquivo vem do site e, se o tamanho não bater (arte trocada no site), vem do commit exato no GitHub.
- iPhone: `app-ios/partes/Partes.swift` (colado no Capacitor por `aplica.py`). Guarda em Application Support/partes, fora do backup do iCloud. Adiantado = só Wi-Fi; pedido na hora = qualquer internet.
- Jogo: bloco PARTES22DEZ no index.html. Teste sem enviar nada: workflow `app-iphone-teste`.
- Android: `app-android/partes/CVPartes.java` (posto no Capacitor por `aplica.py`), guarda em no_backup/partes. Teste: workflow `app-android-teste`. `app-android` com partes=1 (padrão) monta o pequeno.
