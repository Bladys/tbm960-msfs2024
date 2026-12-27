# assemble le module des equipements : module de depart (avant/) puis les retouches dans l'ordre ; s'arrete a la premiere erreur.  assemble_q.sh qA qB ...
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; Q="$RP/empennage_equipements"; cp "$Q/avant/pieces_fus_equipements.py" "$Q/travail/m_Q.py"
for p in "$@"; do "$PY" -X utf8 "$Q/outils/blocs.py" "$Q/travail/m_Q.py" "$Q/travail/$p.py" > "$Q/travail/assemble_q.log" 2>&1 || { tail -2 "$Q/travail/assemble_q.log" | cut -c1-300; echo "ECHEC $p"; exit 1; }; cut -c1-400 "$Q/travail/assemble_q.log"; done
cp "$Q/travail/m_Q.py" "$Q/src/fuselage/pieces_fus_equipements.py"; echo assemble
