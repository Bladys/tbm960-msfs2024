#!/bin/bash
# suite.sh etat | cuit | lumiere | export     (sans argument : etat). Un calcul a la fois, par la file commune (bl). Ne compile rien, n'installe rien.
#   etat    : dit si les cartes de console et planche_centre peuvent partir a l'export
#   cuit    : recuit les deux zones PUIS leur lumiere (jamais l'un sans l'autre)
#   lumiere : refait la lumiere des deux zones, en deux cuissons (a relancer si quelqu'un a passe socle/ensemble.py sur elles)
#   export  : coordinateur seulement. Export de toutes les zones, bord du plafond, puis integration et controles
cd "/h/TBM 980/TBM 960/TBM projet tempo" || exit 1; T="H:/TBM 980/TBM 960/TBM projet tempo"; C=refonte/retours_copie6/console; E=$C/repare; PY=venv/Scripts/python.exe; q="${1:-etat}"
libre() { ! tasklist | grep -qi flightsim || { echo "simulateur ouvert : aucun calcul"; exit 9; }; }
etat() { local r=0 z b n; for z in console planche_centre; do b=cockpit_d/zones/$z/sortie/${z}_bas.blend; n=cockpit_d/socle/ensemble/$z.npy; if [ "$n" -nt "$b" ]; then echo "$z : lumiere plus recente que la cuisson, bon"; else echo "$z : ARRET, zone recuite sans sa lumiere (suite.sh lumiere)"; r=1; fi; done
  grep -q '"deux_cuissons": true' cockpit_d/socle/ensemble/console.json && echo "console : ombre du levier ecartee, bon" || { echo "console : ARRET, lumiere refaite par socle/ensemble.py, la tache noire reviendrait (suite.sh lumiere)"; r=1; }; return $r; }
lumiere() { libre; bash $E/etape.sh lumiere "$T/$C/lumiere_mobiles.py" zones=planche_centre,console taille=2048 ech=32 > /dev/null; grep -q "deux cuissons terminee" $E/lumiere.txt || { echo "ECHEC lumiere, voir $E/lumiere.txt"; exit 1; }; grep "ecrit\|relevee" $E/lumiere.txt; }
case $q in
etat) etat ;;
cuit) libre; bash $E/etape.sh console "$T/cockpit_d/zones/console/outils/construit.py" cuit 4096 > /dev/null; grep -q "^fini en" $E/console.txt || { echo "ECHEC console, voir $E/console.txt"; exit 1; }
  libre; bash $E/etape.sh planche "$T/cockpit_d/zones/planche_centre/src/construit.py" tout range grav controle sauve_haut cuire4096 sauve_bas > /dev/null; grep -q "^== sauve_bas" $E/planche.txt || { echo "ECHEC planche_centre, voir $E/planche.txt"; exit 1; }
  lumiere; etat ;;
lumiere) lumiere; etat ;;
export) libre; etat || exit 1; I=cockpit_d/integration; N=$I/travail/jeu_neuf      # le bord du plafond se corrige dans l'export, AVANT l'integration : elle lie ensuite la meme carte dans final/projet et final/essai
  bash $E/etape.sh export "$T/$I/outils/exporte.py" sortie=jeu_neuf > /dev/null; cp $E/export.txt $I/journaux/exporte.txt; grep -q "EXPORT TERMINE" $E/export.txt || { echo "ECHEC export, voir $E/export.txt"; exit 1; }
  nice -n 15 $PY -X utf8 -B $C/borde_plafond.py "$T/$N/model/TBM960_COCKPIT_LOD0.gltf" "$T/$N/texture/CKP_COQUE_ALBD.png" "$T/$N/texture/CKP_COQUE_COMP.png" "$T/$N/texture" || { echo "ECHEC bord du plafond : integration non lancee"; exit 1; }
  cd $I && TBM960_COPIE=final SANS_EXPORT=1 bash outils/reprend.sh ;;
*) echo "etat | cuit | lumiere | export"; exit 1 ;;
esac
