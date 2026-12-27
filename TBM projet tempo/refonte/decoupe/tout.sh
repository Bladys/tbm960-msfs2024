#!/bin/bash
# Toute la suite de la decoupe du fuselage en quatre modules, depuis le fichier maitre refonte/avion/projet/TBM960_FUSELAGE.blend. Ne compile pas, n'installe pas, ne touche pas au jeu.
#   bash "H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/tout.sh"            export, controle, paquet (deux passages), preuves
#   bash "H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/tout.sh" paquet     sans l'export
#   bash "H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/tout.sh" preuves    seulement les comparaisons, les trous et les images
#   ... court     le paquet sans les preuves
#   ... maitre    le fichier maitre a ete refait : export, controle, paquet, puis chaque niveau juge contre son propre niveau 0 (l'ancien modele n'est plus un temoin). Journaux et tableau dans journaux_maitre, images maitre_*.png ; COMPTE_RENDU.md n'est pas touche
# Journaux dans refonte/decoupe/journaux ; arret au premier controle en echec. Duree sur une machine chargee : 12 min d'export quand la geometrie a change (4 min sinon), 3 min de paquet, 15 min de preuves.
cd "$(cygpath -u 'H:\TBM 980\TBM 960\TBM projet tempo')" || exit 1; . refonte/env.sh; D=refonte/decoupe; DE=${1:-tout}; G=$D/journaux; [ "$DE" = maitre ] && G=$D/journaux_maitre; mkdir -p $G; P=("$PY" -X utf8 -B); VIEUX="$W/refonte/avion/reference_model"
R_="/h/TBM 980/TBM 960/TBM projet tempo/refonte"; pause_() { while [ -e "$R_/PAUSE_JEU" ]; do sleep 5; done; }      # essai dans le jeu : aucun calcul ne demarre
place_() { local i a; for i in $(seq 1 1200); do a=0; read -r a 2>/dev/null < "$R_/ATTENTE"; [ ! -e "$R_/PAUSE_JEU" ] && [ "$a" != 1 ] && [ "$(awk '/^MemFree/ {print int($2 / 104857.6)}' /proc/meminfo)" -ge 50 ] && return 0; sleep 2; done; return 1; }      # un Blender ne demarre qu'avec une place dans la file commune (garde_jeu.ps1) et 5 Go libres
etape() { local n=$1 attendu=$2; shift 2; pause_; local t=$SECONDS; "$@" > "$G/$n.log" 2>&1; local c=$?; if [ $c -eq 0 ] && { [ -z "$attendu" ] || grep -q "$attendu" "$G/$n.log"; }; then echo "ok     $n  ($((SECONDS - t)) s)  $(grep -h "^TOTAL\|^RESULTAT\|^COMPORTEMENTS\|octet pour octet" "$G/$n.log" | tail -1 | cut -c1-230)"; else echo "ECHEC  $n : voir $G/$n.log"; grep -h "ECHEC\|Error\|Traceback" "$G/$n.log" | head -5; exit 1; fi; }
# niveaux melanges, comme dans le jeu : les quatre modules changent de niveau a des distances differentes (fuselage, empennage, portes, cabine)
melanges() { local x n l; for x in 0,0,1,0:ouvert 0,0,1,0:ferme 1,0,1,0:ouvert 1,0,2,0:ouvert 2,0,2,0:ferme 2,1,3,1:ouvert; do n=${x%:*}; l=; [ $n = 0,0,1,0 ] && l=limite=.1; etape melange_${n//,/}_${x#*:} "^TOTAL" "${P[@]}" $D/trous.py "$J/model" $n etat=${x#*:} $l "$@"; done; }
if [ "$DE" = tout ] || [ "$DE" = maitre ]; then
  place_ || { echo 'ECHEC  ni place ni memoire (5 Go) pour un Blender depuis plus de quarante minutes : export non lance'; exit 1; }
  export LIMITE=${LIMITE:-1500}; etape export "" bash refonte/chaine.sh f_exporte
  etape verifie "RESULTAT : tout est conforme" "${P[@]}" "$SF/verifier_export_fus.py" "$J/model"
fi
if [ "$DE" != preuves ]; then
  etape coupe_paquet "" "${P[@]}" $D/coupe_paquet.py "$J"
  etape paquet_1 "RESULTAT : tout est conforme" "${P[@]}" "$S/paquet.py" "$J"
  etape paquet_2 "^0 fichiers copies ou mis a jour" "${P[@]}" "$S/paquet.py" "$J"
fi
[ "$DE" = court ] && exit 0
if [ "$DE" = maitre ]; then
  "${P[@]}" $D/compare_comportements.py "$J/model" > $G/comportements.log 2>&1 && echo "ok     comportements : ceux d'aujourd'hui" || echo "a voir comportements : differents de ceux d'aujourd'hui, voir $G/comportements.log"
  (
    etape compare "RESULTAT : 0 echec" "${P[@]}" $D/compare_decoupe.py "$VIEUX" "$J/model" json="$W/$G/tableau.json" refait=1
    etape noms "NOMS : tout est conforme" "${P[@]}" $D/verifie_noms.py "$J"
    etape niveau1_de_pres "" "${P[@]}" $D/niveau1_de_pres.py "$J/model" "$J/model" nom=maitre_de_pres
    etape images_13m "" "${P[@]}" $D/images_13m.py "$VIEUX" "$J/model" moyen "$W/$D/maitre_13m.png"
    etape trous_4_ferme "^TOTAL" "${P[@]}" $D/trous.py "$J/model" 4 etat=ferme temoin="$J/model"
    melanges temoin="$J/model"
  ) & UN=$!
  (
    for e in ouvert ferme; do
      etape niveau1_8_10_13_$e "^TOTAL" "${P[@]}" $D/trous.py "$J/model" 1 etat=$e dist=8,10,13 n=9 limite=.1 temoin="$J/model"
      etape trous_1_$e "^TOTAL" "${P[@]}" $D/trous.py "$J/model" 1 etat=$e limite=.1 temoin="$J/model"
      etape trous_2_$e "^TOTAL" "${P[@]}" $D/trous.py "$J/model" 2 etat=$e temoin="$J/model"
    done
    etape trous_3_ouvert "^TOTAL" "${P[@]}" $D/trous.py "$J/model" 3 temoin="$J/model"
  ) & DEUX=$!
  wait $UN; a=$?; wait $DEUX; b=$?; grep -h "^a voir" $G/compare.log | cut -c1-300; sed -n '/^       module/,/^RESULTAT/p' $G/compare.log; [ $a -eq 0 ] && [ $b -eq 0 ]; exit $?
fi
vieux() { [ -s "$G/$1.log" ] && grep -q "^TOTAL" "$G/$1.log" && echo "garde  $1 : l'ancien modele ne change pas" || etape "$@"; }
(
  etape compare "RESULTAT : 0 echec" "${P[@]}" $D/compare_decoupe.py "$VIEUX" "$J/model" json="$W/$D/tableau.json"
  etape yeux "^TOTAL" "${P[@]}" $D/yeux.py "$J/model" limite=50      # aucune face qu'un oeil peut voir ne manque au niveau 0
  etape comportements "COMPORTEMENTS : identiques" "${P[@]}" $D/compare_comportements.py "$J/model"
  etape noms "NOMS : tout est conforme" "${P[@]}" $D/verifie_noms.py "$J"
  etape collisions "9 fichiers sur 9 identiques" "${P[@]}" $D/compare_collisions.py "$W/avion/projet" "$J" "$VIEUX"
  etape niveau1_de_pres "" "${P[@]}" $D/niveau1_de_pres.py "$VIEUX" "$J/model"
  etape images_13m "" "${P[@]}" $D/images_13m.py "$VIEUX" "$J/model" moyen "$W/$D/avant_apres_13m.png"
  etape trous_3_ouvert "^TOTAL" "${P[@]}" $D/trous.py "$J/model" 3
  etape trous_4_ferme "^TOTAL" "${P[@]}" $D/trous.py "$J/model" 4 etat=ferme
  melanges
) & UN=$!
(
  for e in ouvert ferme; do
    etape niveau1_8_10_13_$e "^TOTAL" "${P[@]}" $D/trous.py "$J/model" 1 etat=$e dist=8,10,13 n=9 limite=.1
    etape trous_1_$e "^TOTAL" "${P[@]}" $D/trous.py "$J/model" 1 etat=$e limite=.1
    etape trous_0_$e "^TOTAL" "${P[@]}" $D/trous.py "$J/model" 0 etat=$e limite=.01
    etape trous_2_$e "^TOTAL" "${P[@]}" $D/trous.py "$J/model" 2 etat=$e
    vieux trous_1_${e}_ancien "^TOTAL" "${P[@]}" $D/trous.py "$VIEUX" 1 etat=$e
  done
  vieux trous_2_ouvert_ancien "^TOTAL" "${P[@]}" $D/trous.py "$VIEUX" 2
  vieux trous_3_ouvert_ancien "^TOTAL" "${P[@]}" $D/trous.py "$VIEUX" 3
  vieux trous_4_ferme_ancien "^TOTAL" "${P[@]}" $D/trous.py "$VIEUX" 4 etat=ferme
) & DEUX=$!
wait $UN; a=$?; wait $DEUX; b=$?; [ $a -eq 0 ] && [ $b -eq 0 ] || exit 1
sed -n '/^       module/,/^RESULTAT/p' $G/compare.log; grep -h "^avant\|^apres" $G/images_13m.log
etape compte_rendu "" "${P[@]}" $D/compte_rendu.py
