# suite de travaux de fond, a la file (verrou de blj.sh)
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; H="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; E="$RP/essais/helice/journaux"
LIMITE=2400 bash refonte/helice_cales_tablette/outils/chaine_helice.sh "$H/essais/helice" 2048 cupfe > "$E/chaine_e2.log" 2>&1
cp -r "$RP/essais/helice/projet" "$RP/essais/helice/projet_e2" 2>/dev/null
"$PY" -X utf8 -B "$H/helice_cales_tablette/outils/corrige_construire3.py" > "$E/patch3.log" 2>&1
LIMITE=3600 bash refonte/helice_cales_tablette/outils/chaine_helice.sh "$H/essais/helice" 2048 wva > "$E/chaine_e3.log" 2>&1
