# vues.sh type premier dernier duree : passe les vues du poste une a une, une toutes les <duree> secondes
cd "/h/TBM 980/TBM 960/TBM projet tempo/enregistreur"; D=$(date +%s%N)
./Var.exe ecrire "CAMERA VIEW TYPE AND INDEX:0;number" $1 > /dev/null 2>&1; k=0
for i in $(seq $2 $3); do ./Var.exe ecrire "CAMERA VIEW TYPE AND INDEX:0;number" $1 > /dev/null 2>&1; ./Var.exe ecrire "CAMERA VIEW TYPE AND INDEX:1;number" $i > /dev/null 2>&1; k=$((k+1)); while [ $(( ($(date +%s%N) - D) / 1000000 )) -lt $((k * $4 * 1000)) ]; do sleep 0.1; done; done
