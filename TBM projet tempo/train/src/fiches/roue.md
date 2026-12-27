# Module `roue` : jante et pneu (tout en ROUE, atlas R). Cible 18 000 triangles, maximum 24 000

Roue Cleveland 40-262A : deux demi-jantes de magnésium peintes argent, trois boulons de ¼ in, pas de frein. Pneu Goodyear Flight Eagle 5.00-5, 10 plis. Axe de rotation : X, par `K.AXE` = (0 ; 0 ; 0,286) en T.

## Pièces à faire
1. **ROUE_JANTE_INT** (demi-jante côté fourche, gauche de l'avion) et **ROUE_JANTE_EXT** (côté droit) (`jante_argent`) : cotes du dessin du fabricant : largeur totale 113 mm (demi-jante intérieure 55, extérieure 58), entre rebords 3,50 in, rebords r 3,25 à |X| 2,18, siège du pneu r 2,50, creux du voile Ø 115 mm, bossage du moyeu Ø 67, cuvette de roulement Ø 58,8, cercle des boulons Ø 93, trois petits trous à r 71 mm. Face visible à droite sur le 960 : anneaux Ø 115 / 67 / 45 / 30 mm, anneau conique du rebord jusqu'à r 2,35, gorge sombre à r 2,2, anneau plat de r 2,05 à 1,3 qui porte les trois boulons, anneau sombre r 1,35.
2. **ROUE_BOULONS** : trois boulons à 120°, têtes douze pans côté fourche, écrous côté droit, rondelles, bouts filetés cadmium jaune, traits bleus de contrôle ; valve de gonflage avec bouchon jaune dans la demi-jante extérieure, masses d'équilibrage collées, rangs en relief « PARKER HANNIFIN USA » (facultatif, en décor).
3. **ROUE_ROULEMENTS** : cuvettes, joints feutre, joncs d'arrêt, bagues d'étanchéité (noir, acier). L'axe fixe (r 0,625) et l'écrou sont au module `bas` : laisse un alésage r 0,66.
4. **ROUE_PNEU** (`pneu`, bande de roulement `pneu_use`) : rayon libre 6,94, demi-largeur 2,46, épaules r 6,2 à |X| 2,1, trois nervures, **deux larges rainures** à X ±0,83 (largeur 0,30, profondeur 0,22), flancs galbés, bourrelet au rebord, petites barbes de moulage (niv 1, objet à part `ROUE_BARBES`), cordons concentriques du flanc. Le pneu est modélisé rond (non écrasé) : son bas descend de 0,54 in sous le plan du sol, c'est voulu.
   Décors des deux flancs, dans l'atlas : « GOODYEAR », « FLIGHT EAGLE », « 5.00-5 », « 10 PLY RATING », « TUBELESS » ou « TUBE TYPE » (vérifie sur les photos ; sinon n'écris que ce qui est lisible), en relief discret noir sur noir : dessine des décors en arc (forme disque, une image par flanc) ou un relief léger.
5. **ROUE_REPERES** : repère rouge de glissement à cheval sur le rebord et le pneu, repère jaune.
6. Expose aussi `profil_pneu()` et `profil_jante()` : listes [(x, rayon)] du contour extérieur, pour construire la roue floue des grandes vitesses.

## Règles
- Un tour complet de roue : aucune pièce ne doit toucher la fourche (bras X 2,84 et au-delà ; coude au-dessus de Y 7,5) ni l'entretoise (X 2,24 à 2,75).
- 64 segments pour le pneu et les rebords de jante, 48 pour les anneaux du voile. Le pneu : 7 000 à 9 000 triangles.

## Photos à ouvrir
`W/train/vues/ia07gt.jpg`, `W/bas/war_wheel.jpg`, `W/train/g5.jpg`, `g6.jpg`, `W/train/photos/ru9pla.jpg`, `h39atp.jpg`, `gyf0g3.jpg`, `ndnrym.jpg`, `5hmzjd.jpg`, `h949rw.jpg`, `2hp7xy.jpg` (côté droit), `idnsu7.jpg`, `66arq8.jpg`, `W/bas/wheel.jpg`, `wheel_z1.jpg` à `wheel_z3.jpg`, `W/bas/xi_wh.jpg`, `bnv_hub.jpg`, `W/bas/f42_w.jpg`, `f42_w1.jpg`, `f42_w2.jpg`, `W/nlg_navigabilite/img/cleveland_wheel_big.png` (dessin coté), `gy_p7.png`, `gy_p16.png`, `W/train/ctl_jante1087.jpg`, `ctl_pneu1087.jpg` (mesures sur la vidéo).
Comparer avec : `photos=ia07gt,gar_bas,lksn93,ydy4d3,wg3kyn`, et des vues libres perpendiculaires aux deux faces.
