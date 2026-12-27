# Module `equipements` : antennes, prises, grilles, petites trappes, plaques, marquages de service. Cible 48 000 triangles, maximum 60 000

Groupe FUSELAGE. Atlas `Q` (petites pièces : `densite` 1,2 à 1,5). Rapports à lire en entier : `faits_antennes.txt` ; et `faits_trappes.txt` faits 50 à 75, `faits_manuel.txt` (placards extérieurs 1 à 30). Conversion `F.de_antennes(bras, profondeur)` ; les coordonnées ci-dessous sont déjà en H. Sur la peau, le x (ou le y) exact vient de S.

## 1. Toit (sur l'axe sauf mention ; hauteur de peau `S.toit(x, a)`)
| Pièce | Place (a) | Forme |
|---|---|---|
| Transpondeur KA 61 | −147,6 à −151,8 | lame 122 × 31 × 86 mm, semelle à 4 vis |
| GPS (deux GA 36/37) | −158,7 à −164,1, x ±1,77 | galettes 119 × 76 × 20 mm, 4 vis |
| TAS GA 58 | −184,1 à −190,1, x ±1,18 | deux nageoires parallèles sur une embase, 102 l × 75 h × 143 L mm |
| Iridium | centre −213,3, y 35,0 | pastille Ø 90, h 20 mm |
| VHF COM2 Chelton 16-21B-P3 | embase relevée −224,8 à −229,8 (y 34,9 / 34,5) | lame inclinée vers l'arrière, coudée, bout de tube à a −239,4, hauteur 0,25 m |
| ELT 110-338 | à DROITE : base −275,5 à −278,3, x −7,7 ; bout (−9 ; 44,8 ; −289,2) | fouet blanc à pied conique, collerette à 3 vis |
Photo calée `oe_toit` et `kt_hublots`, `kt_cabine` ; antennes/img : c_n14nx_*, c_oeemh_toit*, c_fhahf_toit*, chelton_16_21_p.jpg, ga58_p.jpg, elt_110_338_p.jpg, at575_126_p.jpg.

## 2. Ventre (`S.ventre(x, a)`)
Marker : bande blanche 381 × 47,6 mm sur le flanc bas DROIT, a −75,7 à −92,4, y −21,7 à −23,9 ; COM3 : fouet coudé vers l'arrière, embase a −103,2 à −105,2, bout −119,4, 0,19 m sous la peau ; deux transpondeurs a −112,4 à −115,0, x ±11, inclinés de 8° ; deux radioaltimètres 92,7 × 88,9 × 3,8 mm à a −138,8 et −162,6 ; DME lame a −194,9 à −196,9 ; TAS bas a −214,2 à −220,1 ; COM1 renversée a −233,1 à −239,0, bout −242,2, y −32. Options absentes (ADF, stormscope, HF) : ne pas les mettre. Purges, sortie d'eau, points de levage : fait par fait.
Laisse libre : puits du train (a > −92), panneau du filtre (gauche, a −81 à −93,5, module `coffre`), carénages (module `karman` : bord intérieur, faits 69 à 71 de `faits_empennage.txt`).

## 3. Flancs
- **Prises statiques** : disques d'aluminium Ø 1,75 à deux trous Ø 0,12 l'un sur l'autre (pas 0,55) : droite (−14,81 ; 7,39 ; −312,10), gauche a −312,6, y 7,9, texte KEEP CLEAN en arc ; deuxième petit disque Ø 1,2 des deux côtés à a −254,5, y 2,7.
- **Trappe de balise (ELT)** à droite : joint arrondi un peu plus étroit en haut, 6,3 × 5,1 in, centre a −304,5, y 17,5 environ ; loquet brillant horizontal a −306,1 à −308,2, y 18,1 ; triangle rouge pointe en bas a −303,1 à −305,9, y 16,8 à 18,7 (ELT LOCATED HERE). Vrai panneau affleurant avec son trou dans la peau.
- **Grille du condenseur** à droite : plaque polie à coins arrondis, a −279,93 à −291,70, y −3,78 à −0,51 (photo `W/fuselage/pointage/vues/cond.png` : bord haut suivant la peau, coin avant très arrondi), dix ailettes en deux groupes de cinq avec fentes sombres ; vrai trou et caisson noir derrière.
- Plaque constructeur en aluminium à GAUCHE sous le stabilisateur, a −349,7 à −352,8 : pas de numéro inventé.
- Points jaunes : (25,64 ; 3,57 ; −74,92), (−25,61 ; 3,63 ; −74,34), (26,1 ; 1,0 ; −194,6). Autocollant « TBM 960 » a −189,65 à −196,04, y 14,2 à 16,05 : marquage de démonstrateur, facultatif, ne le mets pas.
- Repère de cric jaune a −76,4, y −17,2 ; plaque d'appui d'échelle a −120,3 à −124,2 ; ailette (strake) GAUCHE a −110,1 à −117,8, y −23 à −25,6.
- Placards extérieurs n° 1, 14, 28 à 30 et ceux du fuselage non attribués aux portes : textes exacts dans le manuel, pages pdf 82 à 92.

## 4. Dessus du nez
- **Grille ronde RAM AIR** Ø 2,4 in perforée, juste devant le cadre du pare-brise DROIT, x −7, a ≈ −91,5 (repère : photo `850_top.jpg`, `g_850_top.jpg`, `g_900air_top.jpg`, `W/fuselage/recherche/antennes/img/c_330_devant.jpg`) ; **deux grilles rectangulaires** du circuit de froid devant elle, a −78 à −89 (taille et écart non trouvés : estime d'après les photos et dis-le). Vrais trous, caissons noirs.
- Tout ce que montrent les photos entre le joint du capot et le pare-brise.

## 5. Trous
`trous_fus_equipements.py` (numpy seul) : grilles, trappe ELT. Contrôle : la peau se reconstruit (`modules=peau,equipements`) et annonce chaque trou.

## Photos à ouvrir
`W/fuselage/vues_fus/` : oe_toit, kt_av, kt_hublots, kt_cabine, pg_av, pg_arriere, pg_queue, hf_arriere, hf_av. `W/fuselage/recherche/antennes/img/` : planche_f1.jpg, planche_f2.jpg, planche_f3.jpg, planche_ah.jpg, puis celles citées et c_961_*, c_14_*, c_330_*, c_fhahf_ventre*, c_980_*. `W/fuselage/recherche/trappes/ph/` : 850_belly1.jpg, 850_belly2.jpg, hahf_belly_strip.jpg, hahf_elt.jpg, lc_hf_rear.png, belly700_*.jpg. `W/fuselage/pointage/vues/` : elt.png, cond.png.
Comparer avec : `photos=oe_toit,kt_hublots,kt_cabine,pg_arriere,pg_av,hf_arriere`.
