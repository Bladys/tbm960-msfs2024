cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null; export LIMITE=2400 PYTHONDONTWRITEBYTECODE=1; unset PP_CACHE; C="$R/porte_pilote/travail/creux"; S="$C/src/fuselage"; mkdir -p "$C/essai"
"$PY" -X utf8 -B "$C/prepare.py"
bl "$S/construire_fus.py" "$C/essai" modules=porte_pilote,vitrage nom=fus1.blend > "$C/construit.log" 2>&1; echo "construit $?"
bl "$R/porte_pilote/outils/compte.py" "$C/essai/fus1.blend" porte_pilote > "$C/compte.log" 2>&1
bl "$S/controle_fus.py" "$C/essai/fus1.blend" porte_pilote > "$C/controle.log" 2>&1
bl "$S/collisions_fus.py" "$C/essai/fus1.blend" module=porte_pilote min=.04 etats=pilote > "$C/collisions.log" 2>&1
date; tail -3 "$C/construit.log"; tail -6 "$C/compte.log"; tail -25 "$C/controle.log" | cut -c1-220; tail -40 "$C/collisions.log" | cut -c1-200
