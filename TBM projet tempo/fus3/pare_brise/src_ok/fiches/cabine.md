# Module `cabine` : intérieur vu par les portes ouvertes et les vitres. Cible 80 000 triangles, maximum 90 000

Groupe FUSELAGE partout. Atlas `C` (4096). Ce n'est pas le poste de pilotage interactif du simulateur : c'est l'intérieur que l'on découvre du dehors, portes ouvertes, et dans la visionneuse. Il doit être juste, complet et propre : silhouettes, matières, coutures, petits accessoires.
Rapports : `faits_photos.txt` et `faits_structure.txt` (« cabin interior », « seat », « floor »), `faits_manuel.txt` (sièges, équipement, placards intérieurs), `faits_videos.txt`. Manuel : pages pdf 608 à 700 (`W/refs/pim_txt.txt`, figures dans `W/refs/pim960/pim960.pdf`).

## 1. Coque intérieure
- Limites : contrat, section 7. Garniture haute à d −2,6 (épaisseur 0,1 vers l'extérieur), du bord de tablette au plafond ; plafond y 34,3 au milieu à a −196, il descend vers l'arrière comme le toit (24 mm entre les cadres C11 et C14) ; tablette latérale dessus y 11,6, bord à |x| 19,7, placage et liseré ; garniture basse à |x| 18,9 jusqu'au plancher.
- Trous : `F.contour(nom, +F.BORD_GARNI)` pour chaque hublot, vitre et porte (la collerette du voisin recouvre le bord). Rien devant la porte de cabine (a −195,8 à −241), rien devant la porte pilote : les portes portent leur propre garniture.
- Plancher y −13,8, |x| ≤ 18,9, moquette (`moquette`), deux paires de rails de siège au pas de 10,1 in ; devant la porte de cabine il s'arrête à x = `F.X_PLANCHER` ; marche de 6,8 in à a −244 puis plancher arrière surélevé ; **filet de séparation** au cadre C14 (a −246,3) ; soute arrière jusqu'à la cloison (a −273,4), verticale puis penchée vers l'avant en haut. Plancher du poste devant a −114.
- Plafond : gaine centrale avec bouches d'air orientables, liseuses, plafonniers (atlas `L`), poignées ; masques à oxygène fermés.
- Placards : hublots et sorties côté cabine, « no smoking / seat belts », plaque de chargement arrière (placards intérieurs du manuel).

## 2. Sièges (cuir, coutures, appui-tête, accoudoirs, ceintures, pieds sur rails)
- Deux sièges avant centrés à a −135,3 (bras 4,534 m), |x| ≈ 10,5, dossier et appui-tête hauts, harnais. Quatre sièges passagers en club : intermédiaires à a −181,6 (bras 5,710) **tournés vers l'arrière**, arrière à a −223,9 (bras 6,785) tournés vers l'avant ; petites armoires au bras 5,175 (a −160,5) derrière les pilotes ; tablettes repliées dans les parois. Teintes d'après les photos officielles du 960 (cuir clair, bas foncé, surpiqûres).
- Un siège = une fonderie (`fonte.coule`) pour les coussins, avec plis et passepoils, plus piètement ; 7 000 à 9 000 triangles par siège passager, 9 000 par siège pilote.
- Rien à x > 16,4 entre a −199 et −221 (escalier rangé et déplié, passage).

## 3. Poste de pilotage
- **Planche de bord** Garmin G3000 : trois grands écrans noirs côte à côte, deux contrôleurs tactiles, casquette noire mate (dessus vers a −98 à −112, y ≈ 16 à 18, sous les glaces), instruments de secours, rangées d'interrupteurs, coffret de commandes au plafond (entre C6 et C7, a ≈ −146 à −158), manette unique du moteur (EPECS) sur le pylône central, volants de tab, levier de train à roulette, levier de volets, deux **volants** (demi-volant en M ou U du TBM), palonniers, compas. Écrans éteints (`ecran`).
- Consoles latérales, bouches d'air, poches, extincteur, casques facultatifs.
- La casquette et l'habillage doivent se voir juste à travers le pare-brise (vues `kt_av`, `hf_av`).

## Photos à ouvrir
`W/fuselage/recherche/photos/vues/` : guide_cabine.jpg, guide_planche.jpg, guide_interieur_1.png à _51.png (figures de l'intérieur du guide Daher), guide_porte_int.png, hahf_cabine.png, hahf_pilote.png, n960dh_cabine.png. `W/fuselage/recherche/portes/` : cab960_porte.jpg, tbm910_cockpit.jpg, n330kt_ml.jpg, n330kt_XF_grand.jpg, n964bl_30_porte.jpg, n964bl_46_pilote.jpg, n960tl_5535_porte.jpg, p980_641.png, p980_644.png, img_088_547.jpx et voisins si lisibles. `W/fuselage/recherche/structure/img/` : tbm960_cabine_peinture.jpg, hls_1194.png à hls_1219.png, ain_grand.jpg. Images du manuel : pages 577, 596, 608 à 640, à rendre avec pymupdf (`import fitz`) dans ton dossier de travail.
Comparer avec : vues libres par la porte de cabine ouverte (angle de `ho_cabine`, `dh_cabine`), par la porte pilote (`ho_pilote`, `dh_pilote`), à travers le pare-brise ; utilise `modules=cabine,peau`.
