## Mécanisme (26/12, 11 h 20) : à lire par les modeleurs « porte » et « entourage »
Marchepied replié (module escalier, il ne bouge pas) : montants x 20,0 à 22,4 ; y −10,8 à 0,4 ; a −118,3 à −124,4. S y passe à x 21,5 à 21,7, donc EN PLEIN DEDANS (jusqu'à 22 mm).
- **Garniture de porte (porte_bas)** : creux obligatoire de a −125,0 jusqu'au bord AVANT de la porte (pas de joue devant : elle balaierait le marchepied à l'ouverture), y −10 à 0,9, face à x ≥ 22,75, soit 34 mm derrière S. Congé libre au-dessus (y 0,9 à 1,8). Là, ma tranche commence à 34 mm derrière S au lieu de 6.
- **Entourage (poste_bas_g)** : échancrure dans le bord sous la porte, a −117,7 à −125,0, jusqu'à y ≤ −11,45 : les montants et mon seuil (dessus y −11,40, nez à x 19,5) y passent.
- **Raccord des chants, partout ailleurs** : ma tranche de porte part à t −2,6 mm et 6 mm derrière S ; ma feuillure de cadre à t +2,6 et 6 mm derrière S. Prévoir une retombée de 9 mm ou plus sur les deux panneaux (chants à t −2 et +2) : elle recouvre les deux départs. Le joint noir du jeu (`K.gorge`) est à l'entourage ; il doit rester fixe et ne pas descendre à plus de 5 mm.
- Clair et sombre de la tranche et du cadre changent où `ceinture_g` coupe `porte_pilote`.

## Mécanisme (26/12, 12 h) : après essai contre `sortie/pieces6_porte.blend` de 11 h 36
- **À faire côté porte (PP_GARNITURE_BAS)** : dans le renfoncement du marchepied (l 2150 à 2605), ramener la retombée de 10 à **4 mm** au plus, ou l'échancrer de l 2464 à 2492. La tige de retenue basse sort là : aujourd'hui elle traverse cette retombée pendant l'ouverture (t 0,21 à 0,46) et la chape du cadre la touche (t 0,19 à 0,21).
- Départs actuels : tranche à t −3,4 et 8 mm derrière S (36 mm dans le renfoncement, raccords l 2129–2149 et 2594–2613) ; cadre à t +3,4 et 8 mm. Ailleurs, la retombée de 10 mm les recouvre : rien à changer.
- **Place prise derrière la tranche par les pênes** (à laisser libre pour la prise de main et l'ébrasement) : logements l 465 à 570 (pêne haut) et l 150 à 250 (pêne avant), jusqu’à environ 55 mm de la courbe, 6,5 mm au moins derrière S ; arrière l 990 à 1095 ; bas l 1830 à 1925. Entre l 255 et l 460, rien derrière : place libre pour la prise de main.
- (Réglé dans la version de 12 h 03) PP_ACCOUDOIR : ses deux bouts plongent jusqu'à 16–20 mm derrière S et ressortent par la tranche ; porte ouverte on voit un éclat beige sous le pion conique (a −142, y 1 ; l'autre à a −116,4, y 1 à 1,9). Arrêter la plongée à 8 mm derrière S, ou finir l'accoudoir 6 mm avant la courbe `porte_pilote`.

## Cabine (26/12) : à lire par qui refera la porte de cabine
- `porte_cabine` : juste en haut (garniture de porte à 2 à 4 mm en dedans). Ailleurs les garnitures existantes ne la suivent pas : porte jusqu'à 18 mm en dehors (avant, y 16 à 30) ; vérins et caissons jusqu'à 22 mm devant S. La courbe n'a pas été changée ; ma paroi s'écarte à 66 mm devant et derrière pour passer sous le collet.
- `K.contour()` recule encore de jeu/2 : pour une courbe de porte déjà passée par `bord()`, donner `bord(nom, cote, 2.5)`, sinon le jeu est de 4,75 mm au lieu de 4.
- `ceinture` : la tablette des meubles était à y 10,2 à l'avant ; elle suit maintenant `ceinture` (9,45 à 10,3), donc plus haut que 9,7 devant a −172.

## Cabine (26/12, 14 h 30)
- `boite_masque_g/_d` est mal placée : la courbe est à s 21,5 à 24,5, alors que la vraie boîte du tuyau (SIE_023, poste monté) est à s 18,6 à 22,2 (a −157,4 à −161,6), soit 68 mm à côté. La paroi traversait donc la boîte et le tuyau. Je perce maintenant au vrai contour (`boite_masque(c)` dans `pieces6_cabine.py`, collerette + 1 mm). `K.decoupe("cabine_haut_*")` garde l'ancien trou : ne pas s'en servir tel quel.
- `masque_g/_d` : rien à changer côté cabine, elle passe sous la collerette. Côté poste elle en sort de quelques mm, en haut vers l'avant (a −148 à −149,5) ; mon jonc noir ferme ce filet.
- `joint_plafond` : le plafond neuf du poste (`src/poste/coque`) tombe juste. Au zèbre, son bord arrière montre des bandes serrées sur les 40 derniers mm (fondu du relief de a −169,3 à −170,9) : à voir par l'équipe poste.
