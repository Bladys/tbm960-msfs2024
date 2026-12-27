# Casquette (dessus de planche) : retours de la copie 6, 27/12/2026, 0 h 20

ETAT : maille, cartes et grain POSES dans les sources de la zone coque. Rien de cuit, d'exporte, de compile ni d'installe. Toutes les images sont des apercus hors jeu. Planche : `planche.png`.

## Ce qui est fait et regarde en grand (hors jeu)
- Deux bouts : un seul volume ; le lobe s'elargit vers la porte, s'arrondit, descend en s'effilant et finit rond. Pose contre la paroi PP6 des deux cotes, gorge noire dessinee a 1,5 mm (bord replie, rayon 4,5 mm).
- Bosse HOMESAFE : hauteur ajoutee au dessus, donc une seule peau ; naissance et extinction a pente nulle. Rayon de courbure le plus petit calcule : 73 mm (creux 76 mm ; demande 25). Vue de l'arriere : pas de trait au milieu, borde la plaque. Bandes du mode zebre continues sur le dessus et la bosse. Au flanc droit, vu en rasant (p11, `vf.jpg`), elles restent cassees par endroits, comme des facettes fines, sans ligne de raccord ; rien ne s'en voit sur l'image eclairee.
- Grain CASQUETTE propre au dessus : plis 0,95 mm, pente 0,084 contre 0,152 pour CUIR (55 %), sans direction (1,02) ; rugosite 0,88. Meme grain partout. Repetition que calculera l'export (`GR.echelle`) : 38,8, celle de l'apercu. Etirement : 95 % de la surface sous 1,02 (bouts : 1,12 ; 1 % des bouts au-dela de 1,54, au pied contre la planche). `coque_bas` garde CUIR.
- Porte du pilote (`porte.py`, avion assemble copie 6, 17 instants) : 14,0 mm au plus pres, porte fermee ; jamais moins en ouvrant.
- Pare-brise : ecart au verre inchange ; pas de jour vu.
- Pose : 12 660 triangles (7 428 avant) ; coque 59 797. Autres pieces de coque_bas.blend inchangees ; aucun pixel change hors de la casquette.

## Fichiers changes (sauvegardes : `refonte/porte6/avant_montage/retours6_casquette/`)
- `cockpit_d/zones/coque/sortie/coque_bas.blend` (COQ_CASQUETTE seule) et `sortie/texture/CKP_COQUE_{ALBD,COMP,NORM}.png`
- `cockpit_d/zones/coque/travail/monte_tex.py` (finition et grain de la casquette)
- PARTAGES, un seul ajout chacun : `cockpit_d/socle/grains.py` (CASQUETTE=1.0), `refonte/commun/details/details.json` (CASQUETTE)
- Neuf : `refonte/commun/details/TBM960_DETAIL_CASQUETTE_NORM.png`

## NE PLUS LANCER sur la casquette
`cockpit_d/zones/coque/travail/` : exporte.py, textures.py, cuit.sh, depose.sh ; `PO.retouche_casquette` de `refonte/porte6/src/poste/coque/src/final_blend.py`. Ils remettraient l'ancienne piece. Si l'un d'eux a tourne, relancer `pose.sh`.

## Ensuite, simulateur FERME (Git Bash)
    cd "/h/TBM 980/TBM 960/TBM projet tempo"
    # 0. seulement si coque_bas.blend ou ses cartes ont ete refaits
    bash refonte/retours_copie6/casquette/pose.sh
    # 1. lumiere d'ensemble de la coque : OBLIGATOIRE avant l'export (ma pose a perime celle de TOUTE la zone ; sans cela l'export ecrit "perimee" et sort la coque entiere sans lumiere d'ensemble, sans s'arreter)
    LIMITE=1500 bash refonte/retours_copie6/lumiere/bl_gpu.sh "$PWD/refonte/retours_copie6/casquette/ensemble.txt" "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/ensemble.py" zones=coque taille=2048 ech=20
    # 2. ombres des parois (voir Reste)
    bash refonte/porte6/cuissons.sh C P
    # 3. export, par le coordinateur, quand toutes les zones sont pretes
    bash refonte/retours_copie6/console/suite.sh export
Commandes 1 a 3 lues dans les scripts, PAS essayees. Si l'equipe lumiere livre `lumiere/tout.sh`, il remplace 1 et 2. Attention : `refonte/retours_copie6/lumiere/zones/coque_bas.blend` est la copie de 17 h 51, avec l'ancienne casquette ; a rafraichir avant toute cuisson qui lit ce dossier.

## Reste
- Tache sombre a bord franc encore cuite sur les montants, sous le lobe, plus visible a droite. Cause probable, NON etablie : l'ancien poste simple (atlas K de fus1.blend), que `cuire_fus.py` n'utilise plus comme ecran. Dans ce cas l'etape 2 l'enleve ; a regarder apres cuisson. La casquette neuve n'est pas dans fus1.blend : son ombre sur les parois ne viendra que de `refonte/porte6/src/ensemble_fus.py` (equipe lumiere).
- Au coin du montant, de tres pres (oeil a 20 cm, au-dessus de la planche) : le bord du cuir est a 1,0 a 2,5 mm de la paroi (mesure, demande 1 a 2) et le contour fait un petit cran, des deux cotes. Il se devine encore en gros plan depuis le siege (oeil avance) ; pas vu des yeux du pilote et du copilote.
- Ajustement fait contre les parois de la copie 6 assemblee (`cockpit_d/integration/final/projet`). L'equipe porte reconstruit la porte du pilote : apres assemblage, relancer `. env_local.sh; py porte.py` dans ce dossier et revoir les joints.
- Couleur, matite et grain a juger en jeu : l'apercu n'a ni la lumiere ni les ombres du jeu.

## Refaire la piece
`bash dern.sh` (maille.py, habille.py, uvc.py, vues, porte ; environ 4 min, processeur seul), puis `pose.sh`. Forme : `forme.py` ; grain : `grain.py`.
