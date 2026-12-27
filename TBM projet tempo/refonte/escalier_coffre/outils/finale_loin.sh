# mes pieces finies, allegees comme dans le jeu (niveaux 1 et 2), vues de 8, 10 et 13 m
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export LIMITE=12000; Z=refonte/escalier_coffre; IP="$RP/escalier_coffre/images"; I="$R/escalier_coffre/images"; E="$R/essais/escalier_coffre"; O_="$R/escalier_coffre/outils"; S="$IP/_suite_l.txt"; L=$Z/images/finale_loin.log
mkdir -p "$RP/essais/escalier_coffre/loin"; for f in "$AP/projet/"*.json; do cp "$f" "$RP/essais/escalier_coffre/loin/"; done; mkdir -p "$RP/essais/escalier_coffre/loin/texture"; 
for q in 1 2; do grep -E "^L;" $Z/outils/vues.txt | sed -E "s#^.;#$I/n${q}_#; s#^([^;]*);#\\1.png;#" > "$IP/_vues_n$q.txt"; done
cat > "$S" <<F
"$O_/ensemble.py" "$J/TBM960_FUSELAGE.blend" "$E/projet/TBM960_FUSELAGE.blend" "$R/essais/issue/projet/TBM960_FUSELAGE.blend" "$E/loin/TBM960_FUSELAGE.blend"
"$O_/niveau1.py" "$E/loin" "$E/n1.blend" niveaux=1
"$O_/niveau1.py" "$E/loin" "$E/n2.blend" niveaux=2
"$O_/regarde2.py" "$E/n1.blend" "$I/_n1.png" "liste=$I/_vues_n1.txt" passes=48 taille=1400x900 brut=1 "contexte2=$J/TBM960_MOTEUR.blend" avec2=CAPOT,VIS_CAPOT,CLOISON
"$O_/regarde2.py" "$E/n2.blend" "$I/_n2.png" "liste=$I/_vues_n2.txt" passes=48 taille=1400x900 brut=1 "contexte2=$J/TBM960_MOTEUR.blend" avec2=CAPOT,VIS_CAPOT,CLOISON
F
bl "$O_/suite.py" "$I/_suite_l.txt" 2>&1 | grep --line-buffered -vE "^\(|^$" | cut -c1-500 > $L; echo "FIN LOIN" >> $L
