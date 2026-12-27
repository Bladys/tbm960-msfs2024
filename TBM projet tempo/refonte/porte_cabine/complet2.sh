# essai complet de la zone en deux passages de Blender seulement (la file est longue) : meme resultat que essai_module.sh puis tour.sh
# usage : bash refonte/porte_cabine/complet.sh <prefixe des images> <vues> <photos> [definition=2048] [passes=24]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
P=$1; V=$2; PH=$3; export ATLAS=${4:-2048}; N=${5:-24}; D="$R/porte_cabine"; DP="$RP/porte_cabine"; E="$R/essais/porte_cabine"; EP="$RP/essais/porte_cabine"; B="$E/projet/TBM960_FUSELAGE.blend"; M=porte_cabine,karman,escalier; X="contexte=$J/TBM960_FUSELAGE.blend"; cd "$RP/.."
bash "$RP/outils/essai_module.sh" porte_cabine $M PDBCT $ATLAS d
cat > "$DP/la.txt" <<FIN
$SF/construire_fus.py $E modules=$M nom=fus1.blend
$SF/controle_fus.py $E/fus1.blend porte_cabine
$SF/controle_fus.py $E/fus1.blend karman
$D/compte.py $E/fus1.blend PC_
$SF/cuire_fus.py $E P
$SF/cuire_fus.py $E D
$SF/cuire_fus.py $E B
$SF/cuire_fus.py $E C
$SF/cuire_fus.py $E T
FIN
LIMITE=2400 bl "$D/suite.py" "$D/la.txt" ${REPRISE:+reprise=1} > "$DP/la.log" 2>&1; echo "construit et cuit $(date +%H:%M:%S)"; grep -E "Traceback|Error|ECHEC|DEFAUT|RESULTAT|TOTAL|module " "$DP/la.log" | grep -v Deprecation | tail -20 | cut -c1-200
grep -q "^Traceback" "$DP/la.log" && { echo "ARRET : une etape de la.txt a echoue"; echo "COMPLET FINI en echec"; exit 1; }
bash "$RP/outils/essai_module.sh" porte_cabine $M PDBCT $ATLAS p
cat > "$DP/lb.txt" <<FIN
$SF/finaliser_fus.py $E $E/projet
$D/vues.py $B $D/images/$P vues=$V large_img=1300 passes=$N $X remplace=$M expo=${EXPO:-1}
$R/outils/regarde.py $B $D/images/${P}x.png photos=$PH passes=$N $X remplace=$M
$SF/collisions_fus.py $E/fus1.blend module=porte_cabine min=.04 etats=cabine
FIN
LIMITE=2400 bl "$D/suite.py" "$D/lb.txt" ${REPRISE:+reprise=1} > "$DP/lb.log" 2>&1; grep -E "Traceback|Error|ECHEC|ecart|CONTACT|RESULTAT" "$DP/lb.log" | grep -v Deprecation | tail -24 | cut -c1-220
for v in $(echo $PH | tr , ' '); do mv -f "$DP/images/r_$v.png" "$DP/images/${P}r_$v.png" 2>/dev/null; done; echo "COMPLET FINI $(date +%H:%M:%S)"
