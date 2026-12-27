# attend.sh <fichier> <motif> [secondes] : attend le motif puis montre la file et la fin du fichier
f="/h/TBM 980/TBM 960/TBM projet tempo/refonte/escalier_coffre/images/$1"; t=0; while ! grep -qE "$2" "$f" 2>/dev/null && [ $t -lt ${3:-585} ]; do sleep 8; t=$((t+8)); done; date +%H:%M:%S; ls "/h/TBM 980/TBM 960/TBM projet tempo/refonte/PAUSE_JEU" 2>/dev/null
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='blender.exe'\" | sort CreationDate | % { \$p=Get-Process -Id \$_.ProcessId -EA SilentlyContinue; '{1:HH:mm} cpu {3:n0} {2}' -f \$_.ProcessId,\$_.CreationDate,\$_.CommandLine.Substring([Math]::Max(0,\$_.CommandLine.Length-70)),\$p.CPU }"
tail -n ${4:-8} "$f" | cut -c1-300
