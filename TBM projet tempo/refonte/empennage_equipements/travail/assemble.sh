# assemble le module de la queue : etat « bandes » (m_A.py) puis les retouches dans l'ordre ; s'arrete a la premiere erreur.  assemble.sh pC pD ...
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; Q="$RP/empennage_equipements"; cp "$Q/travail/m_A.py" "$Q/travail/m_B.py"
for p in "$@"; do "$PY" -X utf8 "$Q/outils/blocs.py" "$Q/travail/m_B.py" "$Q/travail/$p.py" > "$Q/travail/assemble.log" 2>&1 || { tail -2 "$Q/travail/assemble.log" | cut -c1-300; echo "ECHEC $p"; exit 1; }; done
cp "$Q/travail/m_B.py" "$Q/src/fuselage/pieces_fus_empennage.py"; echo assemble
