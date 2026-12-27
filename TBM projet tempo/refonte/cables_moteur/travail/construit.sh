# . construit.sh : fabrique complete de ma copie d'essai, avec le tri des faces vues (attribut vue) -> refonte/essais/cables_moteur/faces_vues.npz et le .blend brut
attends; mkdir -p "$RP/essais/cables_moteur/journaux" "$RP/essais/cables_moteur/projet"
FACES=1 ATLAS=4096 LIMITE=1500 bl "$R/essais/cables_moteur/src/construire_moteur.py" "$R/essais/cables_moteur" > "$RP/essais/cables_moteur/journaux/construit.log" 2>&1
grep -E "Error|Traceback|triangles|secondes|finie" "$RP/essais/cables_moteur/journaux/construit.log" | tail -20 | cut -c1-200
