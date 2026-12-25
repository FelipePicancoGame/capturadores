# roda no app-android-teste, com o celular simulado ligado
P=com.capturadoresdovale.app
roda(){ adb logcat -c; adb shell am force-stop $P; adb shell am start -n $P/.MainActivity >/dev/null
  for i in $(seq 1 24); do adb logcat -d | grep -q 'TESTE FIM' && break; sleep 5; done
  adb logcat -d | grep -E "CVPARTES|TESTE|AndroidRuntime: (FATAL|java|Process)" | sed 's/^.\{31\}//' | cut -c1-220 | tail -40; }
adb install -r teste.apk
adb shell ping -c2 -W5 felipepicancogame.github.io | tail -3
echo "=== 0 rede como veio"; adb shell cmd netpolicy list wifi-networks; roda | grep -E "adianta|rede" | head -4; adb shell pm clear $P
for r in AndroidWifi "\"AndroidWifi\""; do adb shell cmd netpolicy set metered-network "$r" false; done; adb shell cmd netpolicy list wifi-networks; sleep 5
echo "=== 1 com internet"; roda; adb logcat -d | grep -q "TESTE FIM ok" && A=1
sleep 5; echo "guardados:"; adb shell run-as $P sh -c "'ls no_backup/partes | wc -l; du -sh no_backup/partes'"
echo "=== 2 sem internet"; adb shell svc wifi disable; adb shell svc data disable; adb shell cmd connectivity airplane-mode enable; sleep 5
adb shell ping -c1 -W3 8.8.8.8 | tail -2; roda; adb logcat -d | grep -q "TESTE FIM" && [ $(adb logcat -d | grep -cE 'TESTE (imagem|som|audio|de novo)') = 9 ] && ! adb logcat -d | grep -q 'TESTE.*ERRO' && B=1
echo "RESULTADO com internet=${A:-0} sem internet=${B:-0}"; [ "$A$B" = 11 ]
