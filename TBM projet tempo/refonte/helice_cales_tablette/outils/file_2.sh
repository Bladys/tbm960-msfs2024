# helice : scene des faces vues (nouvelle regle), puis en meme temps calcul des faces vues et essai e2 des matieres
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; H="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; E="$RP/essais/helice/journaux"; C=refonte/helice_cales_tablette/outils/chaine_helice.sh
export LIMITE=2400
bash $C "$H/essais/helice" 2048 w > "$E/chaine_e3w.log" 2>&1 || exit 1
( bash $C "$H/essais/helice" 2048 va > "$E/chaine_e3.log" 2>&1 ) &
bash $C "$H/essais/helice" 2048 upfe > "$E/chaine_e2.log" 2>&1 && { cd "/h/TBM 980/TBM 960/TBM projet tempo"; cp -r refonte/essais/helice/projet refonte/essais/helice/projet_e2; bash refonte/helice_cales_tablette/outils/vues_tout.sh e2 "$H/essais/helice/projet_e2/model" "$H/essais/helice/projet_e2/texture"; }
wait
