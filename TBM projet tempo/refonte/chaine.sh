# chaine de la COPIE DE TRAVAIL de la refonte (TBM projet tempo/refonte/avion). usage : bash refonte/chaine.sh <etape> [...]   journal dans refonte/avion/journaux
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"
export ATLAS=${ATLAS:-4096}; A="$W/refonte/avion"; L="$SP/refonte/avion/journaux"; mkdir -p "$L"; cd "$SP/refonte/avion"; S="$A/src"; SF="$A/src/fuselage"; TM="$A/travail_m"; TT="$A/travail"; TF="$A/travail_fus"; J="$A/projet"; mkdir -p projet/texture projet/model travail travail_fus cache_moteur cache_train cache_fus
h() { echo "$1 $(date +%H:%M:%S)"; }; B() { local att=0 dit= tr=0; while [ -e "/h/TBM 980/TBM 960/TBM projet tempo/refonte/PAUSE_JEU" ] || { att=0; read -r att < "/h/TBM 980/TBM 960/TBM projet tempo/refonte/ATTENTE"; [ "$att" = 1 ]; } 2>/dev/null || [ -d "/h/TBM 980/TBM 960/TBM projet tempo/refonte/DEPART" ] || ! mkdir "/h/TBM 980/TBM 960/TBM projet tempo/refonte/DEPART" 2>/dev/null; do tr=$((${tr:-0} + 1)); [ $((tr % 15)) = 0 ] && [ -d "/h/TBM 980/TBM 960/TBM projet tempo/refonte/DEPART" ] && [ -n "$(find "/h/TBM 980/TBM 960/TBM projet tempo/refonte/DEPART" -maxdepth 0 -mmin +1 2>/dev/null)" ] && rmdir "/h/TBM 980/TBM 960/TBM projet tempo/refonte/DEPART" 2>/dev/null; [ -n "$dit" ] || { echo "(file d'attente : le PC est partage entre tous les agents, ce calcul part tout seul des qu'une place se libere ; ne le relance pas. Calcul long : en arriere-plan, avec LIMITE=2400)" >&2; dit=1; }; sleep $((5 + RANDOM % 5)); done; local l="$L/$1.log"; shift; timeout ${LIMITE:-5400} "$B52" $O --python "$@" < /dev/null > "$l" 2>&1; local r=$?; grep -E "Error|Traceback|absentes" "$l" | grep -v "Deprecation" | head -8 | cut -c1-260; return $r; }
case $1 in
  # moteur et capot
  m_construit) B m_construit "$S/construire_moteur.py" -- "$TM"; grep -E "px/in|triangles" "$L/m_construit.log" | tail -9 | cut -c1-200;;
  m_etiquettes) "$PY" -X utf8 -B "$S/decors.py" "$TM" 2>&1 | tail -3;;
  m_cuit) B "m_cuit_$2" "$S/cuire_moteur.py" -- "$TM" "$2"; tail -1 "$L/m_cuit_$2.log" | cut -c1-200;;
  m_peint) for l in $(echo "${2:-MNKIWG}" | grep -o .); do "$PY" -X utf8 -B "$S/peindre_moteur.py" "$TM" "$J/texture" $l 2>&1 | tail -2 | cut -c1-240; done;;
  m_finit) B m_finit "$S/finaliser_moteur.py" -- "$TM" "$J"; grep -v "^00:" "$L/m_finit.log" | tail -6 | cut -c1-260;;
  m_faces) bash "$SP/essais/faces_cachees.sh" "${2:-5}" "$S/exporter_moteur.py" "$J" "$A/cache_moteur" visibles_moteur.npz > "$L/m_faces.log" 2>&1; tail -3 "$L/m_faces.log" | cut -c1-240;;
  m_exporte) B m_exporte "$S/exporter_moteur.py" -- "$J" "$A/cache_moteur"; grep -E "LOD[0-9] :" "$L/m_exporte.log" | cut -c1-200; "$PY" -X utf8 -B "$S/verifier_export_moteur.py" "$J/model" > "$L/m_verif.log" 2>&1; grep -v "^ *OK" "$L/m_verif.log" | tail -12 | cut -c1-240;;
  # train avant
  t_construit) B t_construit "$S/construire_train.py" -- "$TT"; grep -E "px/in|triangles|RESULTAT" "$L/t_construit.log" | tail -9 | cut -c1-200;;
  t_cuit) B "t_cuit" "$S/cuire_train.py" -- "$TT" "${2:-TSR}" $3; tail -1 "$L/t_cuit.log" | cut -c1-200;;
  t_peint) "$PY" -X utf8 -B "$S/peindre_train.py" "$TT" "$J/texture" "${2:-TSR}" 2>&1 | tail -4 | cut -c1-240;;
  t_finit) B t_finit "$S/finaliser_train.py" -- "$TT" "$J"; tail -4 "$L/t_finit.log" | cut -c1-260;;
  t_faces) bash "$SP/essais/faces_cachees.sh" "${2:-3}" "$S/exporter_train.py" "$J" "$A/cache_train" visibles_cache_train.npz > "$L/t_faces.log" 2>&1; tail -3 "$L/t_faces.log" | cut -c1-240;;
  t_exporte) B t_exporte "$S/exporter_train.py" -- "$J" "$A/cache_train"; grep -E "LOD[0-9] :" "$L/t_exporte.log" | cut -c1-200; "$PY" -X utf8 -B "$S/verifier_export_train.py" "$J/model" > "$L/t_verif.log" 2>&1; grep -v "^ *OK" "$L/t_verif.log" | tail -12 | cut -c1-240;;
  # fuselage
  f_dessine) "$PY" -X utf8 -B "$SF/dessiner_fus.py" "$TF" 2>&1 | tail -1;;
  f_construit) B52WIN="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" BOPT="$O" "$PY" -X utf8 -B "$SP/refonte/outils/construire_tout.py" "$SF" "$TF" places=${2:-4} $3 $4 > "$L/f_construit.log" 2>&1; grep -E "module|px/in|RESULTAT|Error|Traceback|secondes| s$" "$L/f_construit.log" | tail -26 | cut -c1-220;;
  f_cuit) B "f_cuit_${2:-ABQDC}" "$SF/cuire_fus.py" -- "$TF" "${2:-ABQDC}"; tail -1 "$L/f_cuit_${2:-ABQDC}.log" | cut -c1-200;;
  f_peint) "$PY" -X utf8 -B "$SF/peindre_fus.py" "$TF" "$J/texture" "${2:-ABQDC}" 2>&1 | tail -5 | cut -c1-240; "$PY" -X utf8 -B "$SF/etiquettes_fus.py" "$TF" "$J/texture" 2>&1 | tail -2 | cut -c1-240;;
  f_finit) B f_finit "$SF/finaliser_fus.py" -- "$TF" "$J"; grep -v "^00:" "$L/f_finit.log" | tail -6 | cut -c1-260;;
  f_faces) bash "$SP/essais/faces_cachees.sh" "${2:-4}" "$SF/exporter_fus.py" "$J" "$A/cache_fus" visibles_fuselage.npz > "$L/f_faces.log" 2>&1; tail -3 "$L/f_faces.log" | cut -c1-240;;
  f_exporte) B f_exporte "$SF/exporter_fus.py" -- "$J" "$A/cache_fus" $2; grep -E "LOD[0-9] :|seuil" "$L/f_exporte.log" | cut -c1-200; "$PY" -X utf8 -B "$SF/verifier_export_fus.py" "$J/model" > "$L/f_verif.log" 2>&1; grep -v "^ *OK" "$L/f_verif.log" | tail -14 | cut -c1-240;;
  # avion
  assemble) B assemble "$S/assembler.py" -- "$J"; grep "ASSEMBLAGE" "$L/assemble.log" | cut -c1-240;;
  *) echo "etape inconnue : $1";;
esac
h "FIN $1"; cd "$P"
