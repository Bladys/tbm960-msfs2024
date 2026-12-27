# Casquette (dessus de planche) : retours de la copie 6. Reprise après le refus du contrôle, 27/12/2026, 1 h 55

ÉTAT : forme, maille, cartes et grain refaits et POSÉS à 1 h 46 dans les sources de la zone coque. Rien de cuit, d'exporté, de compilé ni d'installé. Toutes les images sont des aperçus HORS JEU. Planche : `planche.png` (photo, copie 6, version refusée, version reprise). Journal de la première équipe : `reprise/JOURNAL_v1.md`.

## Les neuf points du contrôle (tous vérifiés, tous réels ; aucun rejeté comme faux)
1. Bout en pointe : CORRIGÉ des deux côtés. Contact redessiné, la lèvre glisse jusqu'au nez et arrive perpendiculaire à la paroi. Regardé en grand, œil pilote et œil copilote.
2. Grain anguleux : CORRIGÉ hors jeu. Galets ronds, un tous les 1,74 mm (spectre), sans direction (0,98), pente moyenne 7,1 degrés, creux 0,12 mm. Rugosité 0,80. À juger en jeu.
3. Pli horizontal, zébrures cassées : CORRIGÉ. Le pli venait de la forme, le reste de l'allègement de la maille. Maille en grille régulière, sans allègement. Il reste un reflet doux sous la lèvre, qui existe sur l'image réelle 14.
4. Contour en dents contre la paroi : CORRIGÉ. Les colonnes suivent le contact ; joint de 1,4 à 1,75 mm le long du montant. Exceptions : au coin du pare-brise il se resserre de 1,3 à 0,1 mm sur environ 1 cm (là où le cuir passe du montant au verre), et le dernier centimètre du bas se ferme sur la planche.
5. Tache sombre des montants : RÉELLE, TOUJOURS LÀ, pas sur la casquette. Elle est peinte dans la carte des parois. Je n'y touche pas (équipe lumière). À regarder après `tout.sh` ; je n'ai pas prouvé qu'il l'enlève.
6. Fin de la descente à gauche : RÉEL, NON CHANGÉ, à trancher par le coordinateur. Notre bout finit à y = 11,5 pouces (0,29 m), au niveau du bas du cadre CB LIGHT. Pour : 11,6 pouces, mesuré par l'équipe planche_centre sur photos calées. Contre : la FICHE dit « bas de SEATS HTRS », soit y = 9,9 pouces chez nous ; il faudrait 1,6 pouce (4 cm) de plus.
7. Marches sur la bosse HOMESAFE : TRÈS RÉDUIT, pas nul. Bandes continues vues du siège, silhouette lisse. En vue rasante (cadrage p11), le mode zébré montre encore quelques petites cassures au flanc droit ; rien ne s'en voit sur l'image éclairée.
8. Maille : CORRIGÉ. Les deux boucles près de la plaque étaient un triangle isolé et caché de chaque côté (enlevés) ; le petit trou du bas à droite a disparu. Bords libres restants : le tour de la pièce et le tour de la plaque. Aucune normale contraire à sa face (pire cosinus 0,51) ; pour cela, 32 coins ont été redressés au pied arrière de la bosse. Il y reste 5 petits triangles repliés de chaque côté (0,5 à 5 mm2, x 2,5 à 3,6 pouces), non vus sur les images.
9. Jonc du pare-brise qui s'arrête court : RÉEL, mais ce sont CABINE_PAROIS (le jonc et l'habillage, finis vers a -115,4) et CABINE_FOND_TOLE (le noir derrière). Le nouveau lobe le cache depuis les deux sièges ; on le voit encore en se penchant au-dessus de la planche. À l'équipe des parois.

## Mesures
- Dépliage : allongement p95 1,03 (bouts 1,06), p99 1,04 (bouts 1,12).
- Porte du pilote de la copie 6, 17 positions : 11,6 mm au plus près, porte fermée (14,0 avant). Porte neuve de l'équipe porte, FERMÉE seulement : 8,7 mm de la garniture, 6,9 mm du joint.
- Verre du pare-brise : 1,0 mm, inchangé.
- Parois : ajusté à celles du module de l'équipe porte tel que copié cette nuit dans `reprise/mod_porte_pilote.npz` (le montant droit y diffère de la copie 6 vers le bas). S'il est reconstruit : `reprise/fus1.py`, puis « Refaire la pièce ».
- Triangles : 17 860 (12 660 pour la version refusée) ; coque 64 997 (59 797).
- Autres pièces de coque_bas.blend : mêmes nombres de sommets et de faces. Aucun pixel changé hors de la casquette. Fichier posé relu : identique à `pose.npz`, à 8 triangles écrasés près. `pose.sh` relancé une deuxième fois : mêmes UV, mêmes pixels.

## Fichiers changés
Sauvegarde juste avant cette reprise : `refonte/porte6/avant_montage/retours6_casquette_v1/`. État d'avant la première équipe : `.../retours6_casquette/`.
- `cockpit_d/zones/coque/sortie/coque_bas.blend` (COQ_CASQUETTE seule) et `sortie/texture/CKP_COQUE_{ALBD,COMP,NORM}.png`
- `cockpit_d/zones/coque/travail/monte_tex.py` (rugosité 0,88 -> 0,80)
- `refonte/commun/details/TBM960_DETAIL_CASQUETTE_NORM.png`
- Ici : `forme.py`, `maille.py`, `habille.py`, `grain.py`, `pose.sh`, `pose_blend.py`, `planche.py`, `planche_vues.sh`. `forme.py` et `maille.py` sont ÉCRITS par `reprise/ecrit_forme.py` et `reprise/ecrit_maille.py` : modifier `reprise/forme_corps.py` et `reprise/nappe_corps.py`.
- `grains.py` et `details.json` : non changés par cette reprise.

## NE PLUS LANCER sur la casquette
`cockpit_d/zones/coque/travail/` : exporte.py, textures.py, cuit.sh, depose.sh ; `PO.retouche_casquette` de `refonte/porte6/src/poste/coque/src/final_blend.py`. Ils remettraient l'ancienne pièce. Si l'un d'eux a tourné, relancer `pose.sh`.

## Ensuite, par le coordinateur, simulateur FERMÉ (Git Bash)
    cd "/h/TBM 980/TBM 960/TBM projet tempo"
    # 0. seulement si coque_bas.blend ou ses cartes ont été refaits par quelqu'un d'autre
    bash refonte/retours_copie6/casquette/pose.sh
    # 1. ma pose est une « nouvelle livraison de la coque » : la commande de l'équipe porte (platine du copilote) est à passer APRÈS
    bash refonte/retours_copie6/porte/poser_porte.sh
    # 2. après montage.sh puis reunion.sh : toute la lumière (OBLIGATOIRE, ma pose a périmé celle de la coque), puis pose et export
    bash refonte/retours_copie6/lumiere/tout.sh
    bash refonte/retours_copie6/lumiere/tout.sh pose
Commandes 1 et 2 : lues dans les journaux et scripts des autres équipes, PAS lancées par moi. `refonte/retours_copie6/lumiere/zones/coque_bas.blend` est une copie du 26/12 à 17 h 51, avec l'ancienne casquette : ne rien cuire avec.

## Reste
- Points 5, 6 et 9 ci-dessus.
- Ombre de contact : `habille.py` la PEINT (distance vraie à la paroi). Aucune recuisson de la zone coque n'est donc à faire pour la casquette ; `cuit.sh` ne doit pas tourner.
- Couleur, matité et force du grain : à juger en jeu.
- Le nez du lobe reste un peu plus fin que sur la photo modèle 08.
- Point 7 de la FICHE (porte-à-faux de la casquette au-dessus des écrans) : non touché, il déplacerait toute la lèvre.
- Après assemblage avec la porte neuve : relancer `. env_local.sh; py porte.py` ici, pour l'ouverture complète.

## Refaire la pièce (processeur seul, environ 4 min)
    cd refonte/retours_copie6/casquette; . env_local.sh
    py reprise/ecrit_forme.py; py reprise/ecrit_maille.py; py forme.py; py maille.py; py grain.py; py habille.py
    bash pose.sh; bash planche_vues.sh; py planche.py
