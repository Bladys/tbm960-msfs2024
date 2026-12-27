. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; D="$R/porte_cabine/reprise"; E="$D/essai"
LIMITE=2400 bl "$D/vues5.py" $E/projet/TBM960_FUSELAGE.blend $D/img/$1 noms=$2 photos930=$3 passes=${N:-24} $4 "contexte=$J/TBM960_FUSELAGE.blend" remplace=porte_cabine,karman,escalier 2>&1 | grep -E "Trace|Error|inconnue|line" ; echo VUES FINIES $(date +%H:%M:%S)
