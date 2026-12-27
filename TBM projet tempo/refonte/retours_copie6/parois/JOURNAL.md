# Parois du poste : les trois défauts de la copie 6 (27/12/2026)

Tout a été vérifié HORS JEU, sur une copie d'essai (teinte unie, ombres pas cuites). Rien n'est reconstruit, posé, compilé ni installé. Images : `planche.png`.

## 1. Haut du montant central déchiré
**Cause prouvée.** Le retour crème existe dans le module, mais `faces_vues.py` en retirait 381 faces sur 2104 à gauche et 389 sur 2107 à droite, « jamais vues ». Elles étaient cachées par VITRE_PB_MONTANT_INT et VITRE_PB_CADRE_INT, que l'intégration retire ensuite de l'avion. Il restait la tôle noire (CABINE_FOND_TOLE au rendu par pièce) et, en dents de scie, la limite du retrait face par face.
**Correction.**
- `refonte/outils/faces_vues.py` : liste RETIREES, ces pièces ne cachent plus rien.
- `refonte/porte6/src/pieces6_porte.py`, `levre_retour()` : petit rebord noir au départ du retour. Il ferme un jeu de 0,75 mm entre le retour et le montant, par où le ciel dessinait un filet clair.

## 2. Joint et garniture du pare-brise arrêtés trop tôt
**Cause prouvée.** `pare_brise()` s'arrêtait à une ancienne ligne de casquette et retirait des faces entières.
**Correction.** `pieces6_porte.py` : le retour et le joint continuent jusqu'à a = -113,6 (gauche) et -113,7 (droite), coupés net (`rogne()`) le long du contact mesuré avec la casquette neuve (CONTACT_CASQUETTE).
**Jeu mesuré avec la casquette**, partie prolongée (a > -115,2) : 1,20 mm à gauche, 1,15 mm à droite. Plus en arrière (vers a = -116), le retour traverse le cuir de la casquette comme avant : le minimum de 1 mm n'y est pas tenu. La casquette n'est pas modifiée.

## 3. Trait clair en pointillé au sol
**C'est la forme, pas le rendu.** Le plancher du poste finit à a = -151,60 et la moquette de cabine commence à -151,62 : fente de 0,5 mm, sans rien dessous sur 84,7 % de la largeur.
**Correction.** `cockpit_d/integration/outils/cabine.py` (SOUS6, PENTE6) : la moquette passe sous le plancher jusqu'à -151,3 en plongeant de 0,7 mm au plus. Après : 0,6 %, soit quatre points au bord des rails, qui existaient déjà.

## Contrôles
- Module porte_pilote reconstruit dans mon dossier, puis `faces_vues` avec le même `repart` que `reunion.sh`. Il retire encore 93 faces à gauche et 72 à droite : des bandes de 0,8 mm derrière le rebord neuf. Rendu avec et sans elles : 0 pixel différent sur 11 vues.
- Un premier essai de ce contrôle montrait des trous : il était faux (faces appariées au plus proche). `exact.py` prend les triangles dans le module.
- Les faces RETIRÉES des autres pièces ne changent pas. Des codes de visibilité changent pour PP6_MONTANT_D (planche C, 89 faces), PP_VOYANTS_BAGUES (4) et PP_SEUIL (9), planche P.
- Noms des pièces à l'intégration, essai simulé (`essai_noms.py`) : le retour neuf est reconnu et gardé entier des deux côtés.
- Sol : `cabine.tout` passé dans mon dossier aux niveaux 0 et 1, sans erreur ; trait disparu à l'image.

## Suite, pour le coordinateur (simulateur fermé, dans cet ordre)
    cd "/h/TBM 980/TBM 960/TBM projet tempo"
    bash refonte/porte6/montage.sh porte_pilote
    bash refonte/porte6/reunion.sh
    bash refonte/retours_copie6/lumiere/tout.sh
    bash refonte/retours_copie6/lumiere/tout.sh pose
**La planche C de fus1.blend CHANGE** : une cuisson de C faite sur le fus1.blend de 1 h 54 est à refaire. `reunion.sh` finit par la liste des planches changées. La correction du sol n'entre qu'avec `pose`.

## Reste
- À revoir après la pose, puis en jeu : couleur et ombres du retour neuf (sa cuisson n'existe pas encore).
- Triangle noir d'environ 1 cm entre le bout du joint et la casquette ; la photo 06 du vrai montre aussi du noir à cet endroit.
- Filet clair d'un pixel au bord du montant, vu du milieu du poste : reflet rasant, pas un trou (image par pièce) ; il existait avant.
- Quatre petits jeux au bord des rails de sièges, pas traités.
- Si la forme de la casquette change, remesurer CONTACT_CASQUETTE (`jeu3.py`).
- Photos du vrai : pas exactement au même cadrage, et aucune pour le sol.
- `modules/` (17 Mo) et `v/` (52 Mo) sont mes essais, effaçables.

Originaux : `refonte/porte6/avant_montage/retours6_parois/`.
