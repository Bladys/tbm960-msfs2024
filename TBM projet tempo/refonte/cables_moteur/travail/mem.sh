# attend 4 Go libres avant de lancer un Blender (machine partagee) ; . mem.sh
libre() { powershell -NoProfile -Command "[math]::Floor((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1KB)" | tr -d '\r'; }
attends() { for i in $(seq 1 40); do m=$(libre); [ "$m" -ge 4096 ] && { echo "memoire $m Mo"; return 0; }; sleep 12; done; echo "toujours moins de 4 Go : $m Mo"; return 1; }
