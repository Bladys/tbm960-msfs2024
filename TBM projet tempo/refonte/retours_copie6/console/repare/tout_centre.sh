#!/bin/bash
# planche_centre : cuisson, lumiere, export d'essai, projet de vue ; s'arrete a la premiere erreur ou si le simulateur tourne
cd "/h/TBM 980/TBM 960/TBM projet tempo"; T="H:/TBM 980/TBM 960/TBM projet tempo"; E=refonte/retours_copie6/console/repare
libre() { ! tasklist | grep -qi flightsim; }
libre && bash $E/etape.sh planche "$T/cockpit_d/zones/planche_centre/src/construit.py" tout range grav controle sauve_haut cuire4096 sauve_bas && grep -q "== sauve_bas" $E/planche.txt || { echo ARRET planche; exit 1; }
libre && bash $E/etape.sh lumiere "$T/refonte/retours_copie6/console/lumiere_mobiles.py" zones=planche_centre,console taille=2048 ech=32 && grep -q "deux cuissons terminee" $E/lumiere.txt || { echo ARRET lumiere; exit 1; }
libre && bash $E/etape.sh exporte_essai "$T/$E/exporte_essai.py" sortie=jeu niveaux=0 && grep -q "EXPORT TERMINE" $E/exporte_essai.txt || { echo ARRET export; exit 1; }
nice -n 15 venv/Scripts/python.exe -X utf8 -B $E/monte_essai.py | cut -c1-60; echo TOUT FINI
