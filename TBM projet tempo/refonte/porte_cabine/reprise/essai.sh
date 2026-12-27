# essai complet de la reprise : bash essai.sh <definition> <vues> [photos930=1] ; tout dans reprise/essai
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
export ATLAS=$1; V=$2; P9=$3; PRE=$4; D="$R/porte_cabine/reprise"; DP="$RP/porte_cabine/reprise"; E="$D/essai"; EP="$DP/essai"; Z=../porte_cabine/reprise/essai; M=porte_cabine,karman,escalier; X="contexte=$J/TBM960_FUSELAGE.blend remplace=$M"; cd "$RP/.."
bash "$RP/outils/essai_module.sh" $Z $M PDBCT $ATLAS d
cat > "$DP/la.txt" <<FIN
$SF/construire_fus.py $E modules=$M nom=fus1.blend
$SF/controle_fus.py $E/fus1.blend porte_cabine
$SF/controle_fus.py $E/fus1.blend karman
$R/porte_cabine/compte.py $E/fus1.blend PC_
$SF/cuire_fus.py $E P
$SF/cuire_fus.py $E D
$SF/cuire_fus.py $E B
$SF/cuire_fus.py $E C
$SF/cuire_fus.py $E T
FIN
LIMITE=2400 bl "$R/porte_cabine/suite.py" "$D/la.txt" > "$DP/la.log" 2>&1; grep -E "Traceback|Error|ECHEC|DEFAUT|RESULTAT|TOTAL|module " "$DP/la.log" | tail -20 | cut -c1-220; grep -q "^Traceback" "$DP/la.log" && { echo ESSAI ARRETE; exit 1; }
bash "$RP/outils/essai_module.sh" $Z $M PDBCT $ATLAS p
cat > "$DP/lf.txt" <<FIN
$SF/finaliser_fus.py $E $E/projet
$D/croise.py $E/fus1.blend
$D/vues5.py $E/projet/TBM960_FUSELAGE.blend $D/img/$PRE noms=$V photos930=$P9 passes=${N:-24} $X
FIN
LIMITE=2400 bl "$R/porte_cabine/suite.py" "$D/lf.txt" > "$DP/lf.log" 2>&1; grep -E "Traceback|Error|CROIS|inconnue" "$DP/lf.log" | cut -c1-200; echo "ESSAI FINI $(date +%H:%M:%S)"
