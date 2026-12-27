# saumon : etat (23/12, 14 h 54) : module fini, 16 973 triangles (budget 17 000), controle « RESULTAT : conforme » ; rien d'obligatoire ne reste
Sources : etude/partie1_surface.py (surface et corrections) + partie2.py (peaux, compartiment, cloison) + partie3.py (phare, feu, meches, nervure, FEUX, DECORS) + partie4.py (liste) ; `. "$TR/saumon/fait.sh" 4 8` assemble, construit, controle. assemble.py lit la partie 1 depuis 14 h 37 (avant, il gardait la surface deja dans le module).
Corrections de surface propres au module : NEZ (bord d'attaque, 232,5 a 268), ARR (bord de fuite, 246 a 268), COUDE (dessous, 240 a 250) ; a vider si surface_aile.py les recoit.
Cameras calees dans etude/photos_saumon.json : n2pd, hahf651, n960dh, hegm (winglet droit retourne) ; rendu par etude/voir_photo.py puis cote_a_cote.py ; images vues/cmp_*.jpg.
Mesure : silhouette de face 1,6 mm en moyenne dehors, 2,2 mm dedans ; x maxi 252,525 in ; limite avec la peau exacte.
Mesure : phare centre (238.073, 3.910, -137.254) ; feu origine (241.563, 4.396, -138.725) ; logo exterieur centre (261.48, 3.89), 8.55 in, 40.1 deg.
Voisins (etude/traverse.py) : restent guignol d'aileron x nervure a -20 deg, axe exterieur du guignol x nervure et joints ; a regler dans gauchissement (relever de 1,5 mm environ).
Approximatif : depart du bord de fuite vers 240-242 (.2 a .6 in trop haut, tenu par le bout de l'aileron), place laterale du phare (+-.9 in), optiques du phare contrastees de pres.
