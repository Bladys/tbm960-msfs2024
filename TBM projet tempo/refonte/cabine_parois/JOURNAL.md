# Journal de la zone cabine_parois (25/12/2026)

T = `H:/TBM 980/TBM 960/TBM projet tempo`. Tout mon travail se fait dans un arbre d'essai privé (`T/refonte/cabine_parois/arbre`), copié des sources partagées et complété par mes fichiers. Rien n'est publié avant d'être contrôlé.

## Outils à moi
- `outils/arbre.py` : recopie les sources partagées dans l'arbre d'essai et y pose mes retouches.
- `outils/rustines.py` : mes seules retouches dans les fichiers partagés, sous forme « remplace ou s'arrête ».
- `outils/essai.sh` : essai d'un module dans l'arbre privé (mêmes étapes que `essai_module.sh`).
- `outils/vues_cabine.py` : `regarde.py` complété par les caméras des photos calées de la cabine (`cams=01,02,04…`), des vues à l'œil (`oeil1=nom;œil;point visé;focale`) et le rendu en terre grise (`terre=1`).
- `outils/publie.py` : publication d'un coup, avec relecture et copie d'avant.

## Étapes
1. Lecture du contrat, de la consigne, du cahier des sièges et des cotes ; neuf vues de départ (`images/avant_*`).
2. Pièce maîtresse : le cadre de hublot. Embrasure en nappe à normales exactes, congé doux en bas et sur les côtés, arête vive en haut, jonc poli, commande de teinte en relief 25 mm plus près du verre. Banc d'essai : 0 normale fausse, superposition juste sur les photos 02, 04 et 07.
3. Mesures sur trois photos : trappes des masques (209 × 133 mm), sections de l'arche, joncs des joints de la porte et de l'issue.
4. Module complet écrit : garnitures, trappes, plafond, rubans lumineux, bouches d'air à liseuse, plafonniers, porte-casques, arche, coupelles, joncs, coutures.
5. Première construction (e2) : 11 objets, 16 891 triangles. Une étiquette débordait dans le trou du porte-casque : trou supprimé, il ne servait à rien.
6. Contre-examen 2 lu (05 h 10) : la consigne « ébrasement clair et lisse » oublie les gradins, vrais sur N960MR, sur l'avion de Daher et dans le guide. Vérifié par moi sur les photos 08 et 18 : l'embrasure est bien lisse, mais quatre gradins clairs longent le verre. Je garde les deux : embrasure lisse, puis gradins (marche blanche, contremarche grise, marche blanche, bourrelet gris).
7. Tour 1 en terre (f1) : les bords coupés par la porte et par l'issue tiraient des cordes droites au lieu de suivre la paroi, d'où des fentes noires où l'on voyait l'apprêt vert. Corrigé par des points ajoutés le long des grands côtés (`serre_u`). Bord du panneau central affiné, ruban lumineux rendu visible sur 7 mm.
8. 05 h 26 : `pieces_fus_vitrage.py` republié par son auteur (bord extérieur refait). Ma retouche reposée sur sa version : je garde sa tranche grise et son bord noir, vus du dehors, et mes gradins clairs commencent derrière.
9. Tour 2 en terre (f3) : plus aucune fente, joints qui suivent la paroi, contrôle du maillage conforme (0 défaut, 15 541 triangles). Vues 04 et 05 superposables aux vraies photos. Reste : porte-casques trop épais, coupelles raides sur une paroi courbe, arche trop plate.
10. L'auteur des meubles a reconstruit le filet : ses tiges arrivent à x 13,45, y 26,5, a −240,35 (sa constante `COUPE`). Coupelles déplacées de la paroi de soute sur le bandeau de l'arche, à cet endroit, et courbées avec elle ; nervure de l'arche refaite, 10 mm devant son bandeau, coupée net au ras du ruban lumineux.

> **Coordinateur, 25/12, 7 h 10** : lire la fin de `refonte/CONTRAT.md` (« ce que le jeu a montré ») et relire `cabine_parois/A_LIRE_MAINTENANT.md` avant le compte rendu ; dire dans le compte rendu ce qui a été appliqué.

## Reprise du 25/12 (après le changement de réglage des agents)
11. Fichiers relus : tout compile, l'essai f5 est entier (15 413 triangles, contrôle conforme, planche C à 2,14 px/mm). Mes retouches passent sur l'arbre partagé du moment.
12. Allègement des pièces rondes ; bourrelet de pied ajouté sous les garnitures (vu sur N960MR 08 et Daher 11) ; fentes du haut-parleur élargies, étiquette de poids en gras 0,090 pouce : le jeu réduit les textures de moitié au réglage du joueur.
13. Passe de relief des cuirs (`outils/relief_parois.py`, mêmes lois que les sièges et les meubles), entre la cuisson et la peinture.
14. File d'attente très longue (une heure par Blender) : `outils/chaine.py` et `outils/tour2.sh` font tout un tour dans un seul Blender.
15. Premier tour f6 arrêté par moi à 9 h 30 après une heure sans aucune carte écrite. Cause non établie : la cuisson était lancée à la suite d'autres scripts dans le même Blender. `chaine.py` écrit maintenant un journal par étape et la pile d'appels toutes les 150 s. Deuxième lancement raté par ma faute (contexte perdu après l'ouverture d'un fichier vide) ; corrigé, relancé à 10 h 26.
