# suit un vol de l'utilisateur sans rien commander : donnees du vol, variables des sons, son du jeu par morceaux de 4 min. usage : suit_le_vol.sh <pid> <minutes>
cd "$(dirname "$0")"; D=../sons/ecoute/vol_2412; FIN=$(( $(date +%s) + $2 * 60 ))
./SuitSon.exe $D/variables_$(date +%H%M%S).csv $2 & A=$!
timeout $(( $2 * 60 )) ../../mesures_vol/EnregistreurVol.exe "$(cygpath -w "$PWD/../../mesures_vol/vols")" > $D/enregistreur.txt 2>&1 & B=$!
while [ $(date +%s) -lt $FIN ] && tasklist //FI "PID eq $1" 2>/dev/null | grep -q FlightSim; do ./Ecoute.exe $1 $D/son_$(date +%s%3N).wav 240 > /dev/null 2>&1 || sleep 5; done
kill $A $B 2>/dev/null; echo "suivi termine $(date +%H:%M:%S)"; ls -la $D | tail -20
