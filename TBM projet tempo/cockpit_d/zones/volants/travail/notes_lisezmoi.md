- Fente des pédales : fermée, vérifiée sur les images au repos et palonnier et freins enfoncés ; aucun rayon parti de l'œil du pilote ne passe entre les deux semelles, dans 12 positions.

## Refait le 25/12

- **Cuir des poignées**, remesuré à plat sur onze vues de photos calées : couture à sa vraie place (l'ancienne s'en écartait jusqu'à 8 mm à mi-hauteur), points tous les 3,0 mm (2,45 avant), deux rangs à 3,0 mm de l'axe, pince du coude, laçage côté nez au pas de 5,2 mm. Grain à petits points (cellules d'environ 2 mm, même échelle que le cuir commun de la cabine), avec quelques plis au coude.
- **Fil** plus clair que le cuir, comme sur les photos 08a et 09a (avion à garniture beige). Sur F-HAHF, à garniture noire, il est noir : une seule ligne à changer (`fil_poignee` dans `src/construit.py`).
- **Platines des boutons** d'un noir brillant uni.
- **Pédales** : stries plus fines, côtes plus claires que la plaque, bords usés, traces sombres de semelles au-dessus de la lèvre (photo 09a) ; celles du haut, sous la bande striée, se voient à peine sur nos images.

## Limites connues

- Vu de très près (33 cm), le contour des têtes des cornes montre encore des facettes de 0,3 mm (0,9 mm au pire). Un affinage de 900 triangles a été essayé : il ne gagne que 0,02 mm, il n'est pas retenu.
- La ligne de couture varie de ± 0,7 mm d'une photo à l'autre ; la forme prend la moyenne.
- **Grain du cuir posé après la cuisson** : la première version cuite était trop fripée par rapport à la photo 01b. `src/grain_doux.py` l'a corrigée dans les passes de relief et d'ombre (plis ramenés à 15 %, grain à petits points, coutures et bords inchangés). `volants_haut.blend` garde donc l'ancien grain. **Après toute nouvelle cuisson, relancer `grain_doux.py ecrit`, puis `cuire.py finit`** (supprimer d'abord `travail/cuisson_2512_plis`, qui garde les passes d'origine de ce jour).
- Sur l'arête haute du patin strié des pédales, l'usure laisse quelques petites marques carrées, visibles à 40 cm, pas depuis le siège.

## Contrôle des croisements avec les zones voisines (25/12, 9 h)

- Aucun croisement avec planche, console, coque et sièges, butées combinées comprises.
- Le contrôle a été éprouvé avec trois déplacements faux exprès : il voit le volant trop avancé et la pédale trop écartée ; la pédale reculée de 150 mm ne rencontre aucune pièce, elle ne prouve rien.
