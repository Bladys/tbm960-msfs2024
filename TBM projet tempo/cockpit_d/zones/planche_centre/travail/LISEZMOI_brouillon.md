# planche_centre : écrans, bandeau, pilote automatique, logement de la tablette

Avion copié : 2025, après MOD70-0800-00, disposition C. Les pièces « avant » (BARO du bandeau CEN-004, ancien LVL CEN-003, ancienne plaque CEN-007) ne sont pas construites.

## Ce qui est livré

- **Structure** : tôle des écrans avec sa nervure, jusqu'à x = ±19,30 et y = 9,11 (retour caché de 5 mm derrière le bord), bandeau et son retour, 25 trous de micro et de vis compris dans la peau.
- **Trois écrans GDU 1250W** : cadre, languette GARMIN en relief, douze touches mobiles, deux fentes de carte (une carte de données dans celle du haut de l'écran central, vue sur les photos 01a et 01c), quatre puits de vis, cellules de lumière. Vitre à part, un seul rectangle plat de 261 × 164 mm, coordonnées 0 à 1 : `GAU_009_VERRE`, `CEN_029_VERRE`, `DRO_001_VERRE`, matières `TBM960_ECRAN_G`, `_C`, `_D`.
- **GMC 711** : quatorze touches, cinq boutons (tournent et s'enfoncent), couronne FMS / MAN, molette DN / UP, barres lumineuses et flèches de XFR.
- **MD302** : cadre, quatre vis, molette, deux vitres sur une seule page (`TBM960_ECRAN_SEC`, 1280 × 480 : moitié gauche `GAU_007_01_VERRE`, moitié droite `GAU_007_02_VERRE`).
- **MASTER WARNING, MASTER CAUTION, LVL, HOMESAFE** (plaque, bouton dans son puits, anneau, pictogramme), étiquette HOMESAFE, plaque d'immatriculation, micro.
- **Logement de la tablette** au-dessus de l'écran droit : bourrelet, parois, fond avec sa fente, fourreau, aux places de `tablette/sortie/config/logement.json`.

## Fichiers

`planche_centre_bas.blend`, `planche_centre_haut.blend`, `texture/` (trois cartes 4096), `mouvements.json`, `gravures.json`, `voyants.json` (avec ce qui allume chaque voyant), `noms_kit.json` (nos nœuds et les noms attendus par le kit), `contours.json` (bord du bandeau et de la plaque HOMESAFE, pour la casquette), `controle.json`, `images/`.
