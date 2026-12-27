# Journal condensé de la session coupée, module « saumon »

Heures en temps universel (ajouter 1 h). Les images vues ne sont pas reprises ici ; celles qui ont été fabriquées sont dans le dossier de travail du module.

## Début (résumé)
**10:54** Je commence par lire les documents dans l'ordre demandé.
- 10:54 lit `CONTRAT.md`
- 10:54 lit `CAHIER.md`
- 10:54 lit `cotes_aile.py`
- 10:54 lit `surface_aile.py`
- 10:54 lit `famille.py`
- 10:54 lit `saumon.md`
**10:54** Lecture des faits cités et de l'environnement.
- 10:54 **Afficher l'environnement et la liste des fichiers communs**
  → # a lire au debut de chaque commande bash : . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu (ou aile)
    export FAM […]  197121 0 Dec 23 10:13 ..
    drwxr-xr-x 1 Rays 197121 0 Dec 23 11:33 _essai_peau
- 10:54 **Lire les faits équipements 4 à 34**
  → total 1336
    drwxr-xr-x 1 Rays 197121 0 Dec 23 11:39 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 09:42 ..
    -rw-r--r-- 1 Rays 197121 48612 Dec 23 11:39 faits_aileron […] .tbm.aero/medias_front/documents/153549PIM-TBM-960.pdf | confidence: official
- 10:55 **Lire les faits sur mèches, cotes et photos**
  → === equipements 57-61
    topic: static wicks count | fact: 2 on each winglet, 1 on each aileron, 1 on each flap, 2 on the elevator, 1 on the rudder = 11. |  […] /retriever/a0856ca85719834b1287ae27af08574ce0539c9a | confidence: third-party
- 10:55 **Lister les images et mécanismes des faits équipements**
  → ##### faits_equipements
    1:== facts (106)
    108:== visuals (36)
    145:== mechanism
    161:== notFound (21)
    ##### faits_cotes
    1:== facts (53)
    55:== visuals (18)
    7 […] om, product pages of baspartsales.com (only their direct pictures were used).
- 10:55 **Lister les images de référence disponibles**
  → ailerons
    cotes
    equipements
    groupe_de_parc
    photos_videos
    train_jambe
    train_puits
    volets_documents
    volets_photos
    == equipements
     
    0 . 
    0 .. 
    0 _vues 
    52163 […] jpg 
    190631 winglet_gauche_TBM960_face_AOPA2024.jpg 
    22919 winglet_hf554.json
**10:55** Je regarde les images principales du compartiment des feux.
- 10:55 lit `n2pd_930_left_lamp_bay_1920.jpg`
- 10:55 lit `n2pd_930_left_landing_taxi_unit.jpg`
- 10:55 lit `n2pd_930_left_navstrobe_unit.jpg`
- 10:55 lit `pim980_p774_detailC.png`
- 10:55 lit `fhahf_ebace_lamp_left.jpg`
- 10:55 lit `n960dh_left_tip.jpg`
- 10:55 lit `TBM930_N2PD_2018-04_winglet_gauche_face_interieure.jpg`
- 10:55 **Créer un outil de recadrage et lire la taille des images**
  → photos_videos/TBM910_F-HEGM_2018-04-18_winglet_gauche_cote_ext_6720.jpg (6720, 4480)
    equipements/guide900_p08_winglet_wicks.png (1266, 2010)
    photos_vid […]  (1836, 2376)
    equipements/guide900_p35_navstrobe_whelen71170.png (1266, 812)
- 10:56 lit `guide900_p08_winglet_wicks.png`
- 10:56 lit `whelen_71674_landing_taxi_unit.jpg`
- 10:56 lit `whelen_71170_form14327G.png`
- 10:56 lit `guide900_p35_navstrobe_whelen71170.png`
- 10:56 **Recadrer les dessins du feu et les photos de winglet**
  → nav_cote.png (1600, 781)
    nav_dessus.png (1600, 620)
    nav_dessus2.png (1600, 528)
    hegm.jpg (1900, 1266)
    hahf651.jpg (1900, 1266)
    usine.jpg (1900, 1265)
- 10:56 lit `nav_cote.png`
- 10:56 lit `nav_dessus.png`
- 10:56 lit `nav_dessus2.png`
- 10:56 lit `hegm.jpg`
- 10:56 lit `hahf651.jpg`
- 10:56 lit `usine.jpg`
- 10:56 **Agrandir les détails de winglet**
  → hegm_w.jpg (2000, 1718)
    hegm_f.jpg (2000, 883)
    hahf651_w.jpg (2000, 848)
    usine_g.jpg (1800, 878)
    usine_d.jpg (1800, 972)
- 10:56 lit `hegm_w.jpg`
- 10:56 lit `hegm_f.jpg`
- 10:56 lit `hahf651_w.jpg`
- 10:56 lit `usine_g.jpg`
- 10:56 lit `usine_d.jpg`
- 10:56 lit `TBM930_F-WWRR_2018-09-15_phare_LED.jpg`
- 10:56 lit `gmussot_tbm_lamp_bay_closeup_1023.jpg`
- 10:56 lit `TBM930_F-WWRR_2018-09-15_winglet_externe.jpg`
- 10:56 lit `usine_Tarbes_2019_phare_LED_winglet.jpg`
- 10:57 lit `winglet_feux_N694PB.jpg`
- 10:57 lit `n694pb_900_left_wing_top.jpg`
- 10:57 **Agrandir les blocs de feux**
  → wwrr_nav.jpg (1700, 1200)
    wwrr_ph.jpg (1700, 1151)
    mussot_nav.jpg (1700, 1535)
    mussot_ph.jpg (1700, 1227)
- 10:57 lit `fhahf_right_lamp.jpg`
- 10:57 lit `fhahf_right_tip.jpg`
- 10:57 lit `n961pg_right_lamp.jpg`
- 10:57 lit `n961pg_right_tip.jpg`
- 10:57 lit `wwrr_nav.jpg`
- 10:57 lit `wwrr_ph.jpg`
- 10:57 lit `mussot_nav.jpg`
- 10:57 lit `mussot_ph.jpg`
- 10:57 lit `winglet_gauche_TBM960_face_AOPA2024.jpg`
- 10:57 lit `winglet_FHAHF_TBM960_cote.jpg`
- 10:57 lit `tolerie.py`
- 10:57 lit `geo.py`
- 10:57 lit `formes.py`
- 10:57 lit `fonte.py`
- 10:57 lit `finitions.py`
- 10:57 lit `construire.py`
- 10:57 lit `controle.py`
- 10:57 lit `voir.py`
- 10:57 lit `etiquettes.py`
- 10:57 lit `dessiner.py`
- 10:57 lit `patine.py`
- 10:57 lit `atlas.py`
- 10:57 lit `peindre.py`
- 10:57 **Lire les outils de file d'attente, collisions, mouvement**
  → # -*- coding: utf-8 -*-
    """Chemins de l'atelier : le dossier de la famille de pieces (variable d'environnement FAMILLE : gpu ou aile) passe devant les fi […] au_ventre.py
    peindre_fus.py
    peindre_moteur.py
    photos_fus.json
    pieces_capot.py
- 10:57 **Lire un exemple de module de bon niveau**
  → # -*- coding: utf-8 -*-
    """Empennage du TBM 960 : dérive et arête dorsale, direction, plan horizontal, profondeurs, tabs, cône de queue, quilles ventrale […]  * d[1]) - BOUDIN_AR(s[0] + k * d[0]); k0 = 0.0; k1 = .6
     for _ in range(50):
- 10:57 **Lire les fiches des modules voisins**
  → ##### peau
    # Module `peau` (préfixe `AILE_`, atlas `W` dehors, `X` dedans) : peaux, boudins, cloison, logements. Maximum 34 000 triangles
    
    Faits : `faits […]  11:33 references
    -rw-r--r-- 1 Rays 197121 19907 Dec 23 10:32 surface_aile.py
- 11:03 **Voir l'heure, les fichiers voisins et la surface**
  → Wed Dec 23 12:03:07 2026
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile:
    total 156
    drwxr-xr-x 1 Rays 197121 0 Dec 23 12:0 […]  * w; b = V[i + 1, j] * (1 - w) + V[i + 1, j + 1] * w; return a + u * (b - a)
- 11:03 **Relever les cotes utiles au saumon**
  → 22:def droite(A, B):
    28:def rot(axe, deg):
    33:def tra(v): M = np.eye(4); M[:3, 3] = v; return M
    36:def matrice(P, Q, deg):
    41:def applique(M, P): P = np. […] t(AILERON_H(239)), "; bas", float(AILERON_B1(201.6)), float(AILERON_B1(239)))
- 11:03 **Lire la fin de la surface et les cotes du joint**
  → def _long(q): return np.interp(q, _QG, _SU), np.interp(q, _QG, _SL)
    
    
    class CarteAile:
     """carte de la peau entiere, vue de l'exterieur : u = -q, v = lon […] sseur des plaques, largeur de la glissiere, diametre des galets (joues de 42)
- 11:03 **Lire le module voisin peau pour le raccord**
  → # -*- coding: utf-8 -*-
    """Ailes du TBM 960, module « peau » : peaux d'extrados et d'intrados, boudins de degivrage et leurs vis, plaques de visite, cloi […] du panneau dans le plan perpendiculaire a l'axe du volet a t (in) de AXE_I"""
- 11:03 **Etudier les sections du bout d'aile**
  → q LE(x,y,a) TE(x,y,a) ep max su sl | hauteur a 1,2,3,4,5 in derriere BA
    228.0 [ 228. 2.15 -133.05] [ 228. -0.31 -178.61] 6.17 48.04 45.78 [2.64 3.53 4.1 […] ]
     [ 236.36 1.13 -142.23]
     [ 237.78 1.27 -143.8 ]
     [ 239.99 1.18 -177.54]]
- 11:03 **Relire les scripts de recadrage**
  → import sys
    from PIL import Image
    Image.MAX_IMAGE_PIXELS=None
    R="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"
    def crop(src, box, out, w=1600):
     i […] 3 11:57 wwrr_nav.jpg
    -rw-r--r-- 1 Rays 197121 365058 Dec 23 11:57 wwrr_ph.jpg
- 11:04 **Lister les photos de référence**
  → _vues
    an5812_rev7_p1.png
    bas_tbm700_fuel_drain_valve_TB1052050001.jpg
    bas_tbm700_landing_light_lens_cover_T700A3340004100.jpg
    bas_tbm700_wing_access_pane […] 910.txt
    pim930.txt
    pim940.txt
    pim960_p614.png
    pim960_p616.png
    pim960_p694.png
- 11:04 lit `n2pd_930_left_lamp_bay_1920.jpg`
- 11:04 lit `n961pg_right_lamp.jpg`
- 11:04 lit `n960dh_left_tip.jpg`
- 11:04 lit `fhahf_ebace_lamp_left.jpg`
- 11:04 **Agrandir la photo N2PD avec une graduation**
  → z_n2pd_a.jpg (1890, 1029)
    z_n2pd_b.jpg (1885, 1127)
- 11:04 lit `z_n2pd_a.jpg`
- 11:04 lit `z_n2pd_b.jpg`
- 11:05 **Calculer la caméra de la photo N2PD et la place des deux blocs**
  → 25 30 0 cout 81.5
    25 30 8 cout 81.5
    25 60 0 cout 81.6
    25 60 8 cout 81.6
    40 30 0 cout 81.5
    40 30 8 cout 81.5
    40 60 0 cout 81.6
    40 60 8 cout 81.6
    5 […] 3.27 -135.82]
     [ 237.05 -139.92]
     [ 237.24 -140.73]]
    qj 233.44774452366195
- 11:10 **Refaire le calcul avec le bon coin du boudin et les silhouettes**
  → BOUDIN_H(230.7) -136.55532992125987 BOUDIN_B -134.82252377952756
    40 40 2 cout 63.5
    30 60 4 cout 63.5
    50 30 0 cout 63.5
     boud [-0.2 -0.18 0.6 0.3 2.19 […] 3.11 -136.04]
     [ 237.47 -139.83]
     [ 236.58 -141.44]]
    qj 233.65973194563014
- 11:11 **Ouvrir la photo de face et sa caméra calculée**
  → (6590, 4472)
    (1500, 1500)
    """camera reelle de la photo de face AOPA (perspective) : points du fuselage, de la queue et des roues ; repere bras m, Y dro […] nt(' %-14s bras %.3f y %.3f z %.3f (+-%.3f) px %.1f %.1f'%(k,*q,e[2],*(a-b)))
- 11:11 lit `face_wl.png`
- 11:11 lit `face_ens.jpg`
- 11:11 lit `fhahf_960_left_wing_top.jpg`
- 11:11 lit `n694pb_900_left_wing_top.jpg`
- 11:11 **Relire les faits sur la forme du winglet**
  → 12:topic: line equations, lower surface | fact: Underside photo, camera solved (residual <= 2 px, sd of lines <= 1.5 mm): fixed lower lip in front of the […] he\cotes\g960_p06_dessus.png | quality: good, camera solved | size: 1524x1052
- 11:12 **Assembler une planche des bouts d'aile**
  → (Bash completed with no output)
- 11:12 lit `planche_bouts.jpg`
- 11:12 **Projeter les contours de la photo sur la surface commune**
  → fenetre
     px (440.5, 738.6) q 234.38 v -0.29 x 234.38 y 2.71 a -133.40 derriere BA 0.01 err 0.0
     px (447.6, 700.5) q 234.45 v -0.74 x 234.45 y 3.18 a -1 […] .5, 857.6) q 233.42 v 5.62 x 233.42 y 1.12 a -138.74 derriere BA 5.50 err 0.0
- 11:13 **Chercher la place des deux blocs sous la peau**
  → phare lacet 4.0 t -1.0 centre [ 234.85 3.53 -139.66] marge -0.48 a dy 0.50
    phare lacet 4.0 t -0.5 centre [ 235.21 3.53 -139.31] marge -0.33 a dy 0.40
    p […]  avant [ 238.52 3.81 -141.01] marge -0.74 dy -0.00 point 21 [ 1.2 -0.82 1.19]
- 11:13 **Situer la cloison entre les deux blocs**
  → photo : (995,535) (955,590) (940,650) (945,700) (965,745) (1018,793)
    237.0 0.15 
     (781,540) (754,565) (729,594) (706,627) (689,664) (682,705) (694,741) […]  (1003,682) (1016,708) (1045,718) (1077,724) (1109,730) (1139,736) (1170,742)
- 11:14 **Relire les caméras déjà calculées**
  → import json, numpy as np
    W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"
    CAMS=json.load(open(W+'src/photos_fus.json'))['c […] ignes900.npy
    riat_cam.npy
    riat_cam2.npy
    riat_panneaux.json
    winglet_hf554.json
- 11:14 **Lister les caméras calées du fuselage**
  → fhahf554 3840 2560 f 4763 pos [609. 10. -84.] axe [-0.99 -0.05 -0.16]
    fhahf651 3840 2560 f 3541 pos [453. 6. -35.] axe [-0.95 -0.04 -0.3 ]
    n330kt 6000  […] .7 else 0); print('bout',a,sg,np.round(proj(x[:9],[[a,sg*6.405,z]])[0]-uv,1))
- 11:14 **Projeter le bout d'aile dans les photos aux caméras calées**
  → n960dh [[3161.0, 1337.0], [3387.0, 1323.0], [3822.0, 1041.0], [3899.0, 1050.0], [3683.0, 1365.0]]
    fhahf651 [[2324.0, 1185.0], [2516.0, 1169.0], [3051.0, […] 0.0], [3347.0, 1568.0], [3596.0, 1394.0], [3647.0, 1395.0], [3521.0, 1593.0]]
- 11:14 **Superposer la surface commune aux quatre photos calées**
  → v_n960dh.jpg (1804, 1144)
    v_hf651.jpg (1908, 900)
    v_hf554.jpg (1911, 1008)
    v_n961pg.jpg (1860, 960)
- 11:14 lit `v_n960dh.jpg`
- 11:14 lit `v_hf651.jpg`
- 11:14 lit `v_hf554.jpg`
- 11:14 lit `v_n961pg.jpg`
- 11:15 **Ouvrir la vue de dessus de F-HAHF**
  → Wed Dec 23 12:15:10 2026
    (6000, 4000)
- 11:15 lit `hf22.jpg`
- 11:15 **Ouvrir les vues aériennes de dessus**
  → (2560, 1707)
    (4299, 3071)
    (1524, 1052)
- 11:15 lit `hf_air.jpg`
- 11:15 lit `g06.jpg`
- 11:15 **Agrandir les bouts d'aile de la vue aérienne**
  → (2560, 1707)
    za1.jpg (1860, 1380)
    (2560, 1707)
    za2.jpg (1200, 1200)
    (2560, 1707)
    za3.jpg (1120, 880)
    (2560, 1707)
    za4.jpg (1200, 800)
- 11:15 lit `za1.jpg`
- 11:15 lit `za2.jpg`
- 11:15 lit `za3.jpg`
- 11:15 lit `za4.jpg`
- 11:16 **Caler la vue aérienne et comparer le bord d'attaque**
  → C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\atelier\travail\aile\saumon\etude\air.py:19: RuntimeWarning: All-NaN slice encountered […] 094.98 -20.52]
     [2368. 1104. 1085.47 -18.53]
     [2380. 1088. 1068.41 -19.59]]
- 11:16 **Reprendre le calage avec le roulis de la prise de vue**
  → 700 25 -15 cout 2334.7
    700 25 0 cout 161.6
    700 25 15 cout 1808.4
    700 45 -15 cout 161.6
    700 45 0 cout 2042.9
    700 45 15 cout 3049.4
    1200 25 -15 cout  […] 1096.47 -19.03]
     [2368. 1104. 1086.98 -17.02]
     [2380. 1088. 1069.9 -18.1 ]]
- 11:17 **Corriger les relevés et refaire le calage**
  → 700 25 -15 cout 2451.8
    700 25 0 cout 34.2
    700 25 15 cout 1768.4
    700 45 -15 cout 34.2
    700 45 0 cout 1654.8
    700 45 15 cout 2857.1
    1200 25 -15 cout 21 […] .5 1214.29 -1.21]
     [2368. 1204. 1204.39 0.39]
     [2380. 1188. 1185.68 -2.32]]
- 11:17 lit `v_air.jpg`
- 11:17 **Mesurer le vrai bord d'attaque au bout de l'aile**
  → noeuds [[232.5 0.07]
     [234.5 0.29]
     [236.5 1.42]
     [238.5 3.36]
     [240.5 5.84]
     [242.5 7.35]
     [244.5 6.34]
     [246.5 4.31]
     [248.5 2.37]
     [251. -0.3 […] 37 -164.62 -133.94
    255.0 -164.4 -164.4 -133.97
    256.0 -165.38 -165.38 -134.0
- 11:18 **Vérifier avec la vue de dessus du guide officiel**
  → import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
    import json, io, contextlib, importlib.util, numpy as np
    from  […] ches [ 0.93 0.09 -0.02]
    v_over_d.jpg (1680, 1540)
    v_over_g.jpg (1440, 1560)
- 11:18 lit `v_over_d.jpg`
- 11:18 lit `v_over_g.jpg`
- 11:20 **Agrandir les bouts d'aile de la vue de dessus**
  → Wed Dec 23 12:20:28 2026
    (1395, 900)
- 11:20 lit `over_z.jpg`
- 11:20 **Ajuster le nez du bout d'aile sur deux photos à la fois**
  → commun : air [ 0.3 -0.2 -0.8 -2.9 -5.6 -8.6 -10.2 -9.9 -9.2 -7.9 -5.9 -4.9 -3.6 -2.6 -1.6 -0.1 2.3 1.4] 
     dessus [ 0.4 2.6 2.9 2.4 1.8 0.4 -0.9 -1.8 -1. […]  -1. -0.3 2. 1.3] 
     dessus [ 0. -0. -0.1 -0.2 0. 0. -0.1 -0.2 0.2 -0.1 -2.3]
- 11:21 **Écrire la surface du bout et contrôler limite et silhouette**
  → Exit code 1
    Traceback (most recent call last):
     File "C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\atelier\travail\aile\saumon\etud […] ne repeated 992 more times]
    RecursionError: maximum recursion depth exceeded
- 11:21 **Corriger la récursion et relancer le contrôle**
  → ecart max a la limite (in): 0.1658
    angle des normales a la limite max 6.33 deg en [-237.78 8.15]
    commune exterieur, mm (+ = dehors) [-2 0 -1 1 1 3 4 2  […] BA [ 247.92 7.98 -158.87] epaisseur a .5 1 2 3 4 in [1.03 1.4 1.84 2.11 2.27]
- 11:22 **Relire mes scripts d'étude**
  → Wed Dec 23 12:22:57 2026
    total 2236
    drwxr-xr-x 1 Rays 197121 0 Dec 23 12:21 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 12:03 ..
    -rw-r--r-- 1 Rays 197121 177 Dec […]  11:33 references
    -rw-r--r-- 1 Rays 197121 19907 Dec 23 10:32 surface_aile.py
- 11:22 **Relire la fiche et le module peau voisin**
  → <persisted-output>
    Output too large (47.2KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] .35 in du joint, sur l'extrados ; autant dessous [E].
    ...
    </persisted-output>
- 11:23 lit `saumon.md`
- 11:23 **Faire disparaître la correction avant la limite et recontrôler**
  → ecart max a la limite (in): 0.0000
    angle des normales a la limite max 0.00 deg en [-239.04 -32.83]
    commune exterieur, mm (+ = dehors) [-2 0 -1 1 1 3 4  […] ,v+6],outline=(255,0,0),width=2)
    cr.save(sys.argv[2]+"/v_air.jpg",quality=92)
- 11:23 **Recalculer la caméra N2PD avec la surface corrigée**
  → BOUDIN_H(230.7) -136.55532992125987 BOUDIN_B -134.82252377952756
    40 40 2 cout 54.9
    30 60 4 cout 54.9
    50 30 0 cout 54.9
     boud [ 0.05 0.04 0.88 0.41 2. […]  -139. ]
     [ 240.07 -137.92]]
    qj 234.3511144808888
    Wed Dec 23 12:23:56 2026
- 11:24 **Reporter les contours des deux photos sur la surface corrigée**
  → joint interieur N2PD N
     px (612, 500.5) q 234.90 v -4.58 | x 234.90 y 5.73 a -135.80 | derriere BA 2.81 
     px (533, 553) q 234.89 v -3.24 | x 234.89 y 5 […] .11)
    rayon aerien (2281.7, 1266) a -139 x 241.04 y 6.01 (y sans fleche 3.58)
- 11:25 **Superposer la surface corrigée à la photo N2PD**
  → (Bash completed with no output)
- 11:25 lit `v_n2pd.jpg`
- 11:25 **Revoir le dessin officiel du bout d'aile**
  → (2233, 1067)
    (1800, 860)
    _vues
    an5812_rev7_p1.png
    bas_tbm700_fuel_drain_valve_TB1052050001.jpg
    bas_tbm700_landing_light_lens_cover_T700A3340004100.jpg
     […] mm(59.0))) # bloc Whelen 71170 : rouge a gauche, vert a droite, eclats blancs
- 11:25 lit `pim.png`
- 11:25 **Voir le rendu officiel de dessus**
  → top render (4724, 2657) RGB
    (1500, 844)
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/fiches/peau.md:16:10. **Dos des  […]  volet à 34° et aileron à −20 et +15, qu'on ne voit jamais le vide ni le jour
- 11:25 lit `top_ens.jpg`
- 11:25 **Agrandir les bouts d'aile du rendu officiel**
  → (1770, 1320)
- 11:25 lit `top_z.jpg`
- 11:27 **Relever le contour du bout sur le rendu officiel de dessus**
  → LE {1050: np.float64(951.76), 1100: np.float64(950.46), 1150: np.float64(948.82), 1200: np.float64(947.74), 1250: np.float64(946.34), 1300: np.float64(94 […] , np.float64(958.0)), (3740, np.float64(961.25)), (3743, np.float64(964.87))]
- 11:27 **Caler la caméra du rendu officiel de dessus**
  → 900 cout 13.7 [ 0.12 1389.96 -158.88 7909.66 1.66 -0.01 -0.02]
    1700 cout 13.7 [ 0.12 1389.96 -158.88 7909.66 1.66 -0.01 -0.02]
    4000 cout 13.7 [ 0.12 13 […] 1 -0. 0. 0. 0. 0.2 0.1 0.3 0.3 0.5 0.5 0.3 0.3 0.2]
    prior [ 0. 1.7 -0. -0. ]
- 11:27 **Ajuster le bord d'attaque sur le rendu officiel et la photo aérienne**
  → commune droite x px [-27.4 -25.7 -24.3 -23.2 -21.5 -19.7 -17.9 -15.6 -13.2 -5.4 -4.8 -4.5 -4.1 -4.4 -3.8 -3.6 0.4 -1.6 -1.4 -0.8] haut [-0.2 0.2 2.4 8.2  […] 0.3 -0.1 0. -0.1 0.3 0.3 0.2 -0.4 -0.8 0.3 2.6 3.1]
    Wed Dec 23 12:28:09 2026
- 11:28 **Essayer un tableau lissé du nez**
  → a 
     droite [[956.0, -1.9], [962.0, -0.6], [968.0, -0.4], [974.0, -0.3], [980.0, -0.3], [986.0, -0.1], [992.0, -0.3], [998.0, -0.3], [1004.0, -0.4], [101 […] 4.76 -148.88 -152.56 -155.51 -157.75 -159.44 -160.88 -162.18 -163.31 -164.37]
- 11:28 **Adopter le bord d'attaque mesuré et recaler N2PD**
  → ecart max a la limite (in): 0.0000
    angle des normales a la limite max 0.00 deg en [-239.04 -32.83]
    commune exterieur, mm (+ = dehors) [-2 0 -1 1 1 3 4  […] 3.87 -135.41]
     [ 239.21 -137.56]
     [ 239.08 -138.71]]
    qj 233.81074824971117
- 11:29 **Préparer les photos des vrais TBM 960**
  → fhahf_ebace_lamp_left.jpg (1900, 700)
    n960dh_left_tip.jpg (1776, 864)
    fhahf_right_lamp.jpg (1848, 704)
    n961pg_right_lamp.jpg (1836, 884)
    gmussot_tbm_lamp_bay_closeup_1023.jpg (1023, 694)
    fhahf_right_tip.jpg (1870, 1190)
- 11:30 lit `a1.jpg`
- 11:30 lit `a2.jpg`
- 11:30 **Placer les blocs de feux sous la peau corrigée**
  → rayon [0.69 0.04 0.72]
    phare lacet 4.0 roulis 5.0 t 1.5 [ 236.78 3.81 -137.62] marge -0.53 a dy 0.20
    phare lacet 4.0 roulis 5.0 t 2.0 [ 237.13 3.83 -13 […] .8 t 3.0 [ 241.68 4.34 -136.99] marge 0.32 dy -0.45
    Wed Dec 23 12:30:47 2026
- 11:31 **Agrandir les joints sur le rendu officiel**
  → (1810, 810)
- 11:31 lit `top_z2.jpg`

## Dernières étapes (en détail)
- 11:31 **Reporter joints, vis et fenêtre des trois vues sur la surface**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
cd "$TR/saumon/etude"; cat > leve3.py <<'EOF'
import sys; src=open(sys.argv[2]+"/leve2.py",encoding="utf-8").read(); exec(src[:src.index('if __name__')])
s2=open(sys.argv[2]+"/top2.py",encoding="utf-8").read(); exec(s2[s2.index("def pj("):s2.index("M=np.array(")].replace("W[0]","4724").replace("W[1]","2657")); ct=np.array(json.load(open(sys.argv[2]+"/topcam.json")))
CAM["T"]=(lambda X: pj(ct,X),ct[:3]); MI=np.array([-1,1,1.]); CAM["TD"]=(lambda X: pj(ct,np.asarray(X,float).reshape(-1,3)*MI),ct[:3]*MI)
if __name__=="__main__":
 table("rendu gauche : bord arriere, marche, diagonale",[(1040,981),(1030,981),(1018,981.3),(1005,981.5),(992,981.7),(989,984),(988.8,992),(988.6,1000),(987,1004),(980,1006.5),(970,1009.5),(963,1012.5),(960.5,1017)],"T")
 table("rendu gauche joint 1018",[(1018,953),(1018,960),(1018,970),(1018,981)],"T"); table("limite rendu",[(1038,989),(1010,1000),(986,1010),(985.5,1040),(98 […] TD")
 src=open(sys.argv[2]+"/leve.py",encoding="utf-8").read(); i=src.index("FEN=["); k=src.index('if __name__'); exec(src[i:k])
 table("joint interieur N2PD",JI,"N"); table("joint exterieur N2PD",JE,"N"); table("vis N2PD",VI,"N"); table("fenetre N2PD",FEN,"N")
 s4=open(sys.argv[2]+"/leve2.py",encoding="utf-8").read(); i=s4.index("AIR=dict("); exec(s4[i:s4.index("\n",i)].strip())
 for k_,L in AIR.items(): table(k_+" AIR",L,"A")
EOF
"$PY" leve3.py "$FD" "$TR/saumon/etude"; cd "/h/TBM 980/TBM 960"
  ```
  → rendu gauche : bord arriere, marche, diagonale T
     px (1040, 981) q 230.97 v -6.96 | x 230.97 y 5.92 a -138.24 | derriere BA 4.99 
     px (1030, 981) q 232.69 v -6.89 | x 232.69 y 6.09 a -138.24 | derriere BA 4.95 
     px (1018, 981.3) q 234.76 v -6.73 | x 234.76 y 6.27 a -138.30 | derriere BA 4.99 
     px (1005, 981.5) q 237.02 v -6.10 | x 237.02 y 6.37 a -138.33 | derriere BA 4.88 
     px (992, 981.7) q 239.32 v -5.85 | x 239.24 y 6.68 a -138.37 | derriere BA 4.72 
     px (989, 984) q 239.91 v -5.91 | x 239.74 y 6.78 a -138.77 | derriere BA 4.85 
     px (988.8, 992) q 239.94 v -6.86 | x 239.77 y 6.89 a -140.17 | derriere BA 6.23 
     px (988.6, 1000) q 239.99 v -7.70 | x 239.81 y 6.91 a -141.57 | derriere BA 7.60 
     px (987, 1004) q 24 […] .37 | derriere BA 1.89 
     px (2293.3, 1252.5) q 243.67 v -3.03 | x 242.55 y 6.39 a -140.26 | derriere BA 2.16 
     px (2300, 1251.7) q 244.69 v -2.17 | x 243.41 y 6.16 a -141.71 | derriere BA 1.37 
     px (2306.7, 1254.2) q 245.44 v -0.80 | x 244.47 y 5.47 a -142.73 | derriere BA 0.18 
     px (2310.8, 1258.3) q 245.59 v 0.31 | x 245.21 y 4.54 a -143.29 | derriere BA 0.24
- 11:32 **Agrandir la pièce peinte sur les deux TBM 960**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
"$PY" - "$TR/saumon/ref" <<'EOF'
import sys; from PIL import Image, ImageDraw, ImageEnhance
D="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/equipements/"
im=Image.open(D+"fhahf_ebace_lamp_left.jpg").convert("RGB"); c=im.crop((720,120,1000,370)).resize((1400,1250),Image.LANCZOS); c=ImageEnhance.Contrast(c).enhance(1.25); c.save(sys.argv[1]+"/b1.jpg",quality=92)
im=Image.open(D+"n960dh_left_tip.jpg").convert("RGB"); c=im.crop((190,270,470,540)).resize((1400,1350),Image.LANCZOS); c=ImageEnhance.Contrast(c).enhance(1.2); c.save(sys.argv[1]+"/b2.jpg",quality=92)
A=Image.open(sys.argv[1]+"/b1.jpg"); B=Image.open(sys.argv[1]+"/b2.jpg"); P=Image.new("RGB",(1900,900)); P.paste(A.resize((940,839)),(0,0)); P.paste(B.resize((940,906)),(960,0)); P.save(sys.argv[1]+"/b12.jpg",quality=92)
EOF
  ```
  → (Bash completed with no output)
- 11:32 lit `b12.jpg`
- 11:32 **Relire la bibliothèque de tôlerie**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
sed -n 1,400p "$CO/tolerie.py" | cut -c1-1200
  ```
  → # -*- coding: utf-8 -*-
    """Tolerie : panneaux, cadres, joints et vis poses sur une surface de reference.
    
    Tout se dessine a plat sur une Carte : (u, v) en pouces, vu de l'EXTERIEUR, u vers la droite de l'observateur, v vers le haut. La carte sait placer un point plat dans l'espace :
     carte.point(P, d) -> points (n, 3) dans H, a la hauteur d hors de la surface ; carte.normale(P) -> normales sortantes.
    Cartes fournies : CartePlane(origine, u, v) (panneau plat) et CarteFonction(point, normale) (surface quelconque) ; l'aile a la sienne dans cotes_aile.py.
    
     c = CartePlane((x, y, a), u=(..), v=(..))
     tole("PANNEAU", c, C, trous=[...], d0=-.06) # objet Blender : face, dos, chants, normales exactes, UV en pouces
     moulure(c, C, [(e […]  * (c[0] - a[0])
     if abs(s) > 1e-12:
     f = f if s > 0 else f[::-1]; F.append(tuple(o4 + i for i in f)); U.append([(G[i][0] + 12, G[i][1]) for i in f])
     return p.ajoute(V, F, U, [fond if max(f) >= o4 else fin for f in F])
    
    
    def seme(piece, matrices):
     """repete une piece sur une liste de reperes."""
     from geo import somme
     return somme([piece.T(M) for M in matrices])
- 11:32 **Relire le module peau du voisin**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
sed -n 1,140p "$FD/pieces_aile_peau.py" | cut -c1-1100
  ```
  → # -*- coding: utf-8 -*-
    """Ailes du TBM 960, module « peau » : peaux d'extrados et d'intrados, boudins de degivrage et leurs vis, plaques de visite, cloison de decrochage, marche, talon d'emplanture,
    logement du volet, longeron arriere, nervures, doublures la ou l'interieur se voit. Tout est decrit pour l'aile GAUCHE (x > 0), au repos ; groupe AILE (fixe).
    
    LOGEMENT DU VOLET [M] ailes demontees de N101NX vues de dessous (images 2066681, 2066624 a 2066635), N940ZA et N960SA volets sortis : le panneau blanc est colle sous l'extrados, de la levre au longeron arriere ; il porte un long raidisseur
    « en chapeau » (flanc arriere en pente, crete, flanc avant raide) interrompu en pyramide a chaque ferrure. Son bord bas est OUVERT :  […] )[-1, 2]), float(av_b(X0)), 14), "b"), autour(X0, av_b, "b", -1)[1:]]); return np.concatenate([av, bout] + R + [kar[1:]])
    
    
    R_LEVRE = .13 # rayon de la levre avant roulee du logement du spoiler : le trou de la peau recule d'autant vers l'avant
    def trou_spoiler(): O = G.ouverture_spoiler(); return [(x, a + R_LEVRE) if i < 6 else (x, a) for i, (x, a) in enumerate(O)]
- 11:33 lit `z_n2pd_a.jpg`
- 11:33 lit `z_n2pd_b.jpg`
- 11:34 **Relire les règles des lumières et finitions**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
grep -n -i "lumiere\|éteint\|eteint\|allum\|atlas\b.*L\|\`L\`\|FEUX\|ouvert" "$W/atelier/CONTRAT.md" | cut -c1-700 | head -40; echo ----; grep -n -i "lumiere\|led_jaune\|pcb_noir\|lentille\|meche\|pion_raye" "$FD/famille.py" | cut -c1-600; echo ---; grep -n "verre_feu\|phare_optique\|phare_fond\|jante_argent\|alu_brosse\|interieur_noir\|noir_mat\|composite_noir\|plaque_alu\|'visserie'\|\"visserie\"\|fond_vis\|vis_peinte\|anodise_noir\|joint_noir\|mastic_noir\|alu_coule\|cuivre\|inox\|composite_blanc" "$CO/finitions.py" | cut -c1-260
  ```
  → 33: eclate=(dx, dy, da), atlas="P", densite=1.0, niv=0) # + ouvert=1 ou creux=1 si le maillage n'est pas fermé, à justifier
    38:- `atlas` : lettre d'une planche de texture de la famille (cahier) ; `"V"` pièces transparentes (finitions `vitre`, `verre_feu`, `glace_...`) ; `"L"` pièces lumineuses (`diode_blanche`, `eclairage`, `lumiere_...`). Un objet ne mélange pas V ou L avec d'autres finitions.
    46:- `FEUX` : sources de lumière, `dict(nom="...", genre="...", p=(x,y,a), dir=(dx,dy,da), piece="...")` (genres dans le cahier).
    85:- `tolerie.py` (= `T`) : tôles et panneaux sur une surface. `T.CartePlane(origine, u, v)` (panneau plat) ou une carte de la famille ; `T.tole(nom, carte, contour, trous=(), d0=-.06, d1=0, maille=(1.4,3. […] .3), .18, "aluminium brossé"),
    115: "plaque_alu": ((.620, .620, .620), .30, 1, .02, .05, ((.75, .75, .75), .2), .10, "plaque signalétique en aluminium"),
    117: "composite_blanc": ((.740, .740, .725), .30, 0, .02, .04, ((.6, .6, .58), .2), .12, "composite peint en blanc"),
    136: "verre_feu": ((.500, .510, .520), .05, 0, 0, .01, ((.6, .6, .6), 0), .02, "glace de feu"),
- 11:34 **Relire les primitives géométriques**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
sed -n 1,200p "$CO/geo.py" | cut -c1-900; echo =====; grep -n "^def \|^ \"\"\"" "$CO/formes.py" | cut -c1-420 | head -70
  ```
  → # -*- coding: utf-8 -*-
    """Petite bibliotheque de solides pour Blender : maillages propres, UV en pouces."""
    import math
    import bpy, bmesh
    import numpy as np
    from mathutils import Matrix, Vector
    from mathutils.geometry import tessellate_polygon
    
    RAD = math.pi / 180
    
    
    def rot(axe, deg):
     return np.array(Matrix.Rotation(deg * RAD, 4, axe))
    
    
    def tra(x=0.0, y=0.0, z=0.0):
     return np.array(Matrix.Translation((x, y, z)))
    
    
    def polaire(R, deg):
     return R * math.cos(deg * RAD), R * math.sin(deg * RAD)
    
    
    class Piece:
     """Sommets (pouces), faces, UV par coin (pouces), finition par face."""
    
     def __init__(self):
     self.v = np.zeros((0, 3)); self.f = []; self.uv = []; self.m = []
    
     def ajoute(self, V, F, UV, fin):
     o = len(self.v)
     sel […] , d, r, l=.32, fin="inox", tete=(0, 1, 0), ep=.03):
    327: """Collier metallique a vis tangente."""
    331:def collier_v(p, d, r, l=.62, tete=(0, 1, 0), fin="inox_poli"):
    332: """Collier en V : anneau profile, tirant et goupille de securite rouge."""
    341:def rotule(p, d, r, l=1.5, fin="inox_poli"):
    342: """Joint a rotule de conduite d'air : deux levres et une sphere."""
- 11:34 **Relire bloc, rect et le rendu des lumières**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
sed -n 80,152p "$CO/formes.py" | cut -c1-700; echo ====VOIR; grep -n -i "lumi\|allum\|verre\|transp\|alpha\|emis" "$CO/voir.py" "$CO/construire.py" "$CO/patine.py" "$CO/geo.py" "$CO/finitions.py" | cut -c1-300 | head -40; sed -n 1,30p "$CO/voir.py" | cut -c1-900
  ```
  → def adouci(poly, R, pas=22.5):
     """Arrondit les coins d'un polygone ; R : rayon unique ou un par coin."""
     m = len(poly); out = []
     for i in range(m):
     r = R[i] if hasattr(R, "__len__") else R
     a, b, c = (np.array(poly[(i + k) % m], float) for k in (-1, 0, 1)); u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u /= lu; v /= lv
     ang = math.acos(np.clip(u @ v, -1, 1))
     if r < 1e-4 or ang > math.pi - .02:
     out.append(tuple(b)); continue
     d = min(r / math.tan(ang / 2), .49 * lu, .49 * lv); r = d * math.tan(ang / 2)
     o = b + norme(u + v) * r / math.sin(ang / 2); p0, p1 = b + u * d - o, b + v * d - o; t0 = math.atan2(p0[1], p0[0]); dt = (math.atan2(p1[1], p1[0]) - t0 + math.pi) % (2 * math.pi) - math.pi
     k = max […]  and "os" in o]; REPOS = {o.name: o.matrix_world.copy() for o in PIECES}
    
    
    for f in [f for f in Q.get("avec", "").split(",") if f]: # pieces de contexte
     with bpy.data.libraries.load(f, link=False) as (src, dst): dst.objects = [n for n in src.objects]
     for o in dst.objects:
     if o and o.type == "MESH" and not o.hide_render: SC.collection.objects.link(o)
    SOUPLES = {}
- 11:36 **Relire la carte de la surface commune et les plans**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
sed -n 176,260p "$FD/surface_aile.py" | cut -c1-900; grep -n "def plan_bout\|def x_plan\|def x_bout\|^PLANS\|^AILERON_E\|^VIS_SAUMON\|^MECHES\|^FEUX_BOUT\|def LONGERON_AR\|LONGERON_AR =\|^U_VOLET\|^RAIL_E\|class.*Rail\|def pt" "$FD/cotes_aile.py" | cut -c1-500; ls "$FD" | grep pieces; date
  ```
  → def normale_brute(q, tau, dq=.02, dt=.0008):
     q, tau = np.broadcast_arrays(np.asarray(q, float), np.asarray(tau, float)); t0, t1 = np.maximum(tau - dt, -1), np.minimum(tau + dt, 1); a = brut(q + dq, tau) - brut(q - dq, tau); b = brut(q, t1) - brut(q, t0); n = np.cross(b, a); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)
    
    
    # ------------------------------------------------------------------ carte a plat (u, v) = (-q, longueur de section)
    _QG = np.r_[np.arange(X_RACINE, VIRAGE["x0"] - 2, 2.0), np.arange(VIRAGE["x0"] - 2, Q_SOMMET + 1.0, .2)]
    
    
    def _tables():
     P = brut(_QG[:, None], _TAU[None]); s = np.concatenate([np.zeros((len(_QG), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); […] dict(aileron=(227.5, -178.4), volet=(192.2, -180.6), l=mm(165.0), piquee=25.0) # meches d'electricite statique sous le bord de fuite ; deux autres au winglet
    pieces_aile_equipement.py
    pieces_aile_gauchissement.py
    pieces_aile_jambe.py
    pieces_aile_mecavolet.py
    pieces_aile_peau.py
    pieces_aile_puits.py
    pieces_aile_saumon.py
    pieces_aile_volet.py
    Wed Dec 23 12:36:52 2026
- 11:36 **Chercher les raccords des voisins avec le saumon**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
grep -n -i "saumon\|nervure de bout\|niche\|AILERON_E\|triangul" "$FD/pieces_aile_gauchissement.py" "$FD/mouv_aile_gauchissement.py" "$FD/pieces_aile_peau.py" "$FD/fiches/gauchissement.md" "$FD/fiches/peau.md" "$FD/CAHIER.md" "$FD/fiches/equipement.md" "$FD/pieces_aile_equipement.py" "$FD/famille.py" | cut -c1-900; sed -n 100,140p "$FD/cotes_aile.py" | cut -c1-500
  ```
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_gauchissement.py:31: """triangule une boucle plane de l'espace ; rend les triangles et les coordonnees a plat"""
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_gauchissement.py:84:def nappe_plans(f, st=STATIONS, pi="aileron_i", pe="aileron_e"):
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_gauchissement.py:126: a, b = G.axe_tab(201.0), G.axe_tab(239.0); u = uni(b - a); a = a + u * ((float(x_plan("aileron_i", a[1], a[2])) + .04 - a[0]) / u[0]); b = b + u * ((float(x_plan("aileron_e", b[1], b[2])) - .04 - b[0]) / u[0]); l = float(np.linalg.norm(b -  […]  x = np.full(a.shape, 236.0 if nom in ("aileron_e", "saumon") else (31.0 if nom.endswith("_i") and nom != "aileron_i" else 200.0))
     for _ in range(12): x = x_plan(nom, (y_haut if face == "h" else y_bas)(x, a), a)
     return x
    
    
    def plan_bout(nom):
     """(point, normale unitaire vers le bout d'aile) du plan nomme"""
     rail, t = PLANS[nom]; return rail.pt(0, 0, t), U_VOLET
- 11:38 **Compléter la carte du bout d'aile**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
"$PY" - "$FD/pieces_aile_saumon.py" <<'EOF'
import sys
f=sys.argv[1]; s=open(f,encoding="utf-8").read()
# prolongement tangent au-dela du bord de fuite, comme la carte commune
a=s.index("class Carte:"); b=s.index("BOUT = Carte()")
s=s[:a]+'''class Carte:
 """carte a plat (u = -q, v) du bout d'aile, meme usage que G.PEAU ; prolongee par sa tangente au-dela du bord de fuite. meplat : pan coupe du bas du bord de fuite, face exterieure"""

 def __init__(self, meplat=False): self.meplat = meplat

 def _biseau(self, q, v): # (creux, pente) du pan coupe
 w = np.interp(q, MEPLAT[:, 0], MEPLAT[:, 1]); e = S._long(q)[1] - v; m = self.meplat & (e < w) & (w > 1e-3); return np.where(m, P_MEPLAT * (1 - e / np.maximum(w, 1e-3)) * w / MEPLAT[:, 1].max(), 0.0), np.where(m, P_MEPLAT / MEPLAT[:, 1].max(), 0.0)

 def _n(self, q, t, v):
 n = normale_brute(q, t)
 if not self.meplat: return n
 p = self._biseau(q, v)[1]; […] e, axis=1, keepdims=True), 1e-9)
 if self.meplat: d = d - self._biseau(q, P[:, 1])[0]
 return X + d[:, None] * normale_brute(q, t) if np.any(d != 0) else X


MEPLAT = np.array([(240.4, 0), (242, .62), (248, .66), (250.5, .5), (253, 0)]); P_MEPLAT = .055 # q, largeur (in) du pan coupe au bas du bord de fuite [M] F-HEGM : 15 a 19 mm, s'efface vers la meche basse ; creux 1,4 mm [E]
'''+s[b:]
open(f,"w",encoding="utf-8").write(s)
EOF
"$PY" "$TR/saumon/etude/ctl.py" "$FD" "$TR/saumon/etude" | head -3
  ```
  → ecart max a la limite (in): 0.0000
    angle des normales a la limite max 0.00 deg en [-239.04 -32.83]
    commune exterieur, mm (+ = dehors) [-2 0 -1 1 1 3 4 2 1 0 0 0 -1 -1 -4 -4 -5 -8 -7 -7 -5 -6]
- 11:39 **Écrire la partie peaux, compartiment et vis**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
cat > "$TR/saumon/etude/partie2.py" <<'EOF'
import tolerie as T
from geo import Piece, somme, revolution, extrusion, boite, cercle, courbe, tessellate_polygon, Vector
from formes import repere, bloc, rect, adouci, rentre, balaye, propre
from cotes_aile import mm

PEINT, NOIR = "fuselage_ext", "interieur_noir"
RAD = math.pi / 180
lin = np.linspace
RV = np.array([0, .2, .42, .68, 1.0, 1.4, 1.9, 2.6, 3.5, 4.7, 6.1, 7.6]) # rangs autour du bord d'attaque


# ================================================================== 2. CONTOURS (q, v)
def v_a(q, a, face):
 """v du point de la peau situe au bras axial a dans la section q"""
 s = lin(0, 1, 321) * (-17 if face == "h" else 17); q = np.atleast_1d(np.asarray(q, float)); a = np.broadcast_to(np.asarray(a, float), q.shape); A = pt(q[:, None], s[None])[..., 2]; return np.array([np.interp(-x, -r[r.argmax():], s[r.argmax():]) for r, x in zip(A, a)])


def […] .65), (235.12, 5.35), (243.55, 2.95), (238.55, 5.35), (240.35, 6.05)]


def vis_joint():
 a = np.asarray(G.VIS_SAUMON); P = []
 for f in "hb":
 L = LIM_H if f == "h" else LIM_B; X = pt(L[:, 0], L[:, 1]); o = np.argsort(X[:, 2]); q = np.interp(a, X[o, 2], L[o, 0]) + .35; P += list(zip(q, v_a(q, a, f)))
 return T.seme(tete(.30, "vis_noire", .0165, 10), pose(P))
EOF
sed -n 1,42p "$FD/famille.py" | cut -c1-260; grep -n "def objet\|def lisse\|def garde_sens" -A12 "$CO/geo.py" | cut -c1-260 | head -60
  ```
  → # -*- coding: utf-8 -*-
    """Famille « ailes » du TBM 960 : ailes, volets et leur mecanisme, ailerons, spoilers, winglets, train principal. Noms, planches de texture, commandes et budgets lus par les outils communs."""
    import numpy as np
    NOM, TITRE, RACINE, COLLECTION = "aile", "Ailes et train principal du TBM 960", "AILE", "AILES"
    MODULES = "peau saumon volet mecavolet gauchissement jambe roue_princ puits equipement".split()
    ATLAS = (("W", "AILE", 4096), ("Y", "VOILURE", 4096), ("J", "TRAIN_PRINCIPAL", 4096), ("X", "MECANISME_AILE", 4096)) # planches de texture, communes aux deux ailes ; "E" etiquettes, "V" transparents et "L" lumineux n'en ont pas
    MINI = dict(W=.13, Y=.09, J=.06, X=.06) # largeur minimale d'un ilot, en pouc […] ult("angle", getattr(piece, "angle", 35.0))
    354- o = bpy.data.objects.new(nom, en_maillage(piece, nom, **kw))
    355- (coll or bpy.context.scene.collection).objects.link(o)
    356- return o
    357-
    358-
    359-_prim = [0]
    360-
    361-
    362-def marque(o):
    363- """Numero de primitive par face : sert a poser les coutures apres les booleens."""
    364- if "prim" not in o.data.attributes:
