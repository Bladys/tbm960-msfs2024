# photos reelles, jours porte fermee, rendu a une face : bash fin.sh <prefixe>
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; D="$R/porte_cabine/reprise"; DP="$RP/porte_cabine/reprise"; E="$D/essai"; B=$E/projet/TBM960_FUSELAGE.blend; X="contexte=$J/TBM960_FUSELAGE.blend remplace=porte_cabine,karman,escalier"
cat > "$DP/lj.txt" <<FIN
$R/outils/regarde.py $B $D/img/$1x.png photos=ho_cabine,dh_cabine,hf_cabine passes=24 $X
$R/porte_cabine/juge/vues_juge.py $B $D/img/$1 lot=jours $X
$D/vues5.py $B $D/img/$1jeu_ noms=face_1m,bas_1m,tablette_dessous jeu=1 passes=16 $X
$SF/collisions_fus.py $E/fus1.blend module=porte_cabine min=.04 etats=cabine
FIN
LIMITE=2400 bl "$R/porte_cabine/suite.py" "$D/lj.txt" > "$DP/lj.log" 2>&1; grep -E "Traceback|Error|ECHEC|CONTACT|RESULTAT" "$DP/lj.log" | cut -c1-200; echo "FIN FINI $(date +%H:%M:%S)"
