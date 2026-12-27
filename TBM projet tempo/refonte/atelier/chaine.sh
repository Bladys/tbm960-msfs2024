# chaine commune d'une famille. usage : bash chaine.sh <famille> <etape> [arguments]      etapes : construit [places] [modules=] | dessine | cuit [lettres] | peint [lettres] | etiquettes | finit | faces [n] | exporte [tout] | verifie
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/atelier/env.sh" "$1"; ETAPE=$2; shift 2; export ATLAS=${ATLAS:-4096}; L="$TR/journaux"; PJ="${PROJET:-$TR/projet}"; mkdir -p "$L" "$PJ/texture" "$PJ/model" "$TR/cache"
B() { local att=0 dit= tr=0; while [ -e "/h/TBM 980/TBM 960/TBM projet tempo/refonte/PAUSE_JEU" ] || { att=0; read -r att < "/h/TBM 980/TBM 960/TBM projet tempo/refonte/ATTENTE"; [ "$att" = 1 ]; } 2>/dev/null || [ -d "/h/TBM 980/TBM 960/TBM projet tempo/refonte/DEPART" ] || ! mkdir "/h/TBM 980/TBM 960/TBM projet tempo/refonte/DEPART" 2>/dev/null; do tr=$((${tr:-0} + 1)); [ $((tr % 15)) = 0 ] && [ -d "/h/TBM 980/TBM 960/TBM projet tempo/refonte/DEPART" ] && [ -n "$(find "/h/TBM 980/TBM 960/TBM projet tempo/refonte/DEPART" -maxdepth 0 -mmin +1 2>/dev/null)" ] && rmdir "/h/TBM 980/TBM 960/TBM projet tempo/refonte/DEPART" 2>/dev/null; [ -n "$dit" ] || { echo "(file d'attente : le PC est partage entre tous les agents, ce calcul part tout seul des qu'une place se libere ; ne le relance pas. Calcul long : en arriere-plan, avec LIMITE=2400)" >&2; dit=1; }; sleep $((5 + RANDOM % 5)); done; local l="$L/$1.log"; shift; timeout "${LIMITE:-5400}" "$B52" $O --python "$@" < /dev/null > "$l" 2>&1; local r=$?; grep -E "Error|Traceback|absentes" "$l" | grep -v Deprecation | head -8 | cut -c1-260; return $r; }
case $ETAPE in
  dessine) for m in $("$PY" -X utf8 -c "import sys;sys.path.insert(0,r'$CO');import chemin,famille;print(' '.join(famille.MODULES))"); do "$PY" -X utf8 -B "$CO/dessiner.py" $m 2>&1 | tail -1 | cut -c1-200; done;;
  construit) "$PY" -X utf8 -B "$CO/construire_tout.py" "$TR" places=${1:-4} $2 $3 > "$L/construit.log" 2>&1; grep -E "module|px/in|RESULTAT|Error|Traceback|secondes| s$" "$L/construit.log" | tail -26 | cut -c1-220;;
  cuit) B "cuit_${1:-tout}" "$CO/cuire.py" -- "$TR" $1; tail -2 "$L/cuit_${1:-tout}.log" | cut -c1-200;;
  peint) "$PY" -X utf8 -B "$CO/peindre.py" "$TR" "$PJ/texture" $1 2>&1 | tail -6 | cut -c1-240;;
  etiquettes) "$PY" -X utf8 -B "$CO/etiquettes.py" "$TR" "$PJ/texture" 2>&1 | tail -3 | cut -c1-240;;
  finit) B finit "$CO/finaliser.py" -- "$TR" "$PJ"; grep -v "^00:" "$L/finit.log" | tail -7 | cut -c1-260;;
  faces) bash "$SP/essais/faces_cachees.sh" "${1:-4}" "$CO/exporter.py" "$PJ" "$TR/cache" "visibles_$FAMILLE.npz" > "$L/faces.log" 2>&1; tail -3 "$L/faces.log" | cut -c1-240;;
  exporte) B exporte "$CO/exporter.py" -- "$PJ" "$TR/cache" $1 $2; grep -E "LOD[0-9] :|^seuil" "$L/exporte.log" | cut -c1-200;;
  verifie) "$PY" -X utf8 -B "$CO/verifier_famille.py" "$PJ/model" > "$L/verifie.log" 2>&1; grep -E "ECHEC|triangles|RESULTAT|Error" "$L/verifie.log" | cut -c1-240;;
  *) echo "etape inconnue : $ETAPE";;
esac
echo "FIN $ETAPE $(date +%H:%M:%S)"; cd "$P"
