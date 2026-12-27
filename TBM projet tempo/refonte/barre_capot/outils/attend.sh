# attend au moins 4 Go libres et la fin d'un essai dans le jeu, puis lance :  bash attend.sh <commande...>
p="/h/TBM 980/TBM 960/TBM projet tempo/refonte/PAUSE_JEU"
for i in $(seq 400); do
  if [ ! -e "$p" ]; then l=$(powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)" | tr -d '\r'); [ "${l:-0}" -ge ${MINI:-4000} ] && break; fi
  sleep 8
done
echo "lance $(date +%H:%M:%S), $l Mo libres"; "$@"; c=$?; echo "fini $(date +%H:%M:%S), code $c"; exit $c
