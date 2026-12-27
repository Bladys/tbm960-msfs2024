. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
D="$R/porte_cabine/juge"; DP="$RP/porte_cabine/juge"; B="$D/essai/projet/TBM960_FUSELAGE.blend"; X="contexte=$J/TBM960_FUSELAGE.blend remplace=porte_cabine,karman,escalier"
while ! grep -q "ESSAI JUGE FINI" "$DP/essai.log" 2>/dev/null; do grep -q "ARRET" "$DP/essai.log" 2>/dev/null && exit 1; sleep 30; done
cat > "$DP/v1.txt" <<FIN
$D/mesh.py $D/essai/fus1.blend
$D/vues_juge.py $B $D/images/ lot=photos930 passes=32 $X
$R/outils/regarde.py $B $D/images/x.png photos=ho_cabine,dh_cabine,hf_cabine passes=32 $X
$D/vues_juge.py $B $D/images/ lot=pres passes=24 $X
FIN
cat > "$DP/v2.txt" <<FIN
$D/vues_juge.py $B $D/images/ lot=cadre passes=24 $X
$D/vues_juge.py $B $D/images/ lot=etats passes=24 $X
$D/vues_juge.py $B $D/images/ lot=jours $X
$D/vues_juge.py $B $D/images/ lot=dos $X
FIN
LIMITE=2400 bl "$R/porte_cabine/suite.py" "$D/v1.txt" > "$DP/v1.log" 2>&1; echo "V1 $(date +%H:%M:%S)"
LIMITE=2400 bl "$R/porte_cabine/suite.py" "$D/v2.txt" > "$DP/v2.log" 2>&1; echo "V2 $(date +%H:%M:%S)"
