# Journal du modeleur « mobilier » (26/12/2026)
État : fini hors jeu, pas vu dans le jeu, rien posé. Planche : `refonte/porte6/img/mobilier/planche.jpg` (modèle peint) ; contrôle zébré, facettes, dos : `controle_zebre_facette.jpg` (rendu avant la dernière retouche de la planche des meubles).
Atelier privé : `refonte/porte6/atelier_mobilier/` (src = copie de refonte/avion/src, fus = copie de refonte/assemblage/fus, résultat dans fus/projet).
## À poser
- Sources : `src/mobilier/{pieces_fus_sieges,relief_sieges,pieces_fus_cabine_meubles,pieces_fus_escalier}.py` -> `refonte/avion/src/fuselage/`
- Images : `src/mobilier/textures/TBM960_MOQUETTE_{ALBD,COMP,NORM}.png` = cartes COMMUNES de l'équipe poste, copiées telles quelles sur consigne du coordinateur (teinte 62 56 52, photo 13a). Mon générateur est retiré.
- Puis refaire : modules sieges, cabine_meubles, escalier ; faces_vues ; réunion ; cuisson S, G, T ; reliefs sièges et meubles ; peinture ; export ; intégration. Commande d'essai : `outils/chaine.sh`.
## Fait
- F1 et F4 sangles fermées, chant de 2 mm ; F3 sol uni, deux joints ; M2 assise raccourcie, bas du dos lisse ; M3 cuir de paroi, chromes, double piqûre ; L1 accoudoir élargi, chape ; L4 fond noir : finesse 0,2 -> 0,5 et grain de garniture.
- Défauts d'ombre corrigés : dos du panneau d'escalier qui partageait les coordonnées de texture du devant ; tache ovale au bas du dossier arrière.
## Mesures (outils/mesure.py, envers.py, damier.py)
- Vus de dos, modèle exporté : 8 721 -> 941 points sur 1 million ; sangles 52,3 % -> 0,3 %.
- Assise dans le dossier : arrière 19,3 -> 0 mm ; milieu 28,1 -> 6,7 mm, au fond du creux.
- Cuir : pente locale moyenne 1,53 -> 1,50 deg ; grain 0,668 -> 0,683. Triangles CABINE 148 994 -> 156 281. PORTES : 223 518, animations et nœuds identiques.
- Moquette : pas de damier depuis le siège du fond (taches de 96 mm : 0,28 %).
## Reste
- Essai en jeu ; contact de 6,7 mm au siège du milieu ; petits traits de sangle vus de dos au pli de hanche.
- Erreur commise puis corrigée : une cuisson lancée avant la fin de la réunion ; `chaine.sh` contrôle maintenant que la réunion est neuve.
