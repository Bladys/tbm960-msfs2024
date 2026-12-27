# essai complet du module sieges : construit, cuit, relief, peint, finit.   usage : bash refonte/sieges/essai.sh [1024|2048|4096] [etapes : curpf]      journaux : refonte/essais/sieges/journaux
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
N=${1:-1024}; ET=${2:-curpf}; T="/h/TBM 980/TBM 960/TBM projet tempo"; J_="$RP/essais/sieges/journaux"
a=$(echo "$ET" | tr -cd 'dcu'); b=$(echo "$ET" | tr -cd 'pf')
[ -n "$a" ] && (cd "$T"; LIMITE=${LIMITE:-1500} bash refonte/outils/essai_module.sh sieges sieges S $N d$a)
case $ET in *r*) "$PY" -X utf8 -B "$SF/relief_sieges.py" "$R/essais/sieges" > "$J_/relief.log" 2>&1; tail -4 "$J_/relief.log" | cut -c1-300; echo "relief $(date +%H:%M:%S)";; esac
[ -n "$b" ] && (cd "$T"; LIMITE=${LIMITE:-1500} bash refonte/outils/essai_module.sh sieges sieges S $N $b)
echo TERMINE
