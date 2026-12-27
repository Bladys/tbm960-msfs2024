# copie les sources partagees du moment dans ma copie d'essai, puis pose mes fonctions par-dessus.  usage : . synchro.sh
E="$RP/essais/cables_moteur/src"; W="$R/cables_moteur/travail"; AV="$R/cables_moteur/avant"
cp "$AP/src/"*.py "$AP/src/"*.json "$AP/src/"*.npz "$AP/src/"*.exe "$AP/src/"*.cs "$E/" 2>/dev/null
cat "$RP/cables_moteur/travail/"neuf_moteur*.py > "$RP/essais/cables_moteur/neuf_moteur.py"
"$PY" -X utf8 -B "$W/pose.py" "$S/pieces_moteur.py" "$R/essais/cables_moteur/neuf_moteur.py" "$R/essais/cables_moteur/src/pieces_moteur.py" reference="$AV/pieces_moteur.py" deja="$R/essais/cables_moteur/pose_moteur.py" || echo "ECHEC pieces_moteur"
cat "$RP/cables_moteur/travail/"neuf_alentour_*.py > "$RP/essais/cables_moteur/neuf_alentour.py"
"$PY" -X utf8 -B "$W/pose.py" "$S/pieces_alentour.py" "$R/essais/cables_moteur/neuf_alentour.py" "$R/essais/cables_moteur/src/pieces_alentour.py" reference="$AV/pieces_alentour.py" deja="$R/essais/cables_moteur/pose_alentour.py" || echo "ECHEC pieces_alentour"
grep -q '"NEZ_REDUCTEUR"' "$AP/src/construire_moteur.py" && { "$PY" -X utf8 -B "$W/lignes_construire.py" "$S/construire_moteur.py" "$R/essais/cables_moteur/src/construire_moteur.py" || echo "ECHEC construire_moteur"; } || echo 'table deja posee'
