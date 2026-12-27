# essai du juge : version livree des sources, en 2048, tout dans juge/essai (rien ailleurs)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
export ATLAS=2048; D="$R/porte_cabine/juge"; DP="$RP/porte_cabine/juge"; E="$D/essai"; EP="$DP/essai"; Z=../porte_cabine/juge/essai; M=porte_cabine,karman,escalier; cd "$RP/.."
bash "$RP/outils/essai_module.sh" $Z $M PDBCT 2048 d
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
LIMITE=2400 bl "$R/porte_cabine/suite.py" "$D/la.txt" > "$DP/la.log" 2>&1
grep -E "Traceback|ECHEC" "$DP/la.log" && { echo "ARRET construction"; exit 1; }
echo "construit $(date +%H:%M:%S)"
bash "$RP/outils/essai_module.sh" $Z $M PDBCT 2048 p
cat > "$DP/lf.txt" <<FIN
$SF/finaliser_fus.py $E $E/projet
$SF/collisions_fus.py $E/fus1.blend module=porte_cabine min=.04 etats=cabine
FIN
LIMITE=2400 bl "$R/porte_cabine/suite.py" "$D/lf.txt" > "$DP/lf.log" 2>&1
ls -la "$EP/projet"; echo "ESSAI JUGE FINI $(date +%H:%M:%S)"
