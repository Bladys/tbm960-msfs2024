# Journal condensé de la session coupée, module « roue_princ »

Heures en temps universel (ajouter 1 h). Les images vues ne sont pas reprises ici ; celles qui ont été fabriquées sont dans le dossier de travail du module.

## Début (résumé)
**10:54** Je commence par lire les documents dans l'ordre demandé.
- 10:54 lit `CONTRAT.md`
- 10:54 lit `CAHIER.md`
- 10:54 lit `roue_princ.md`
- 10:54 **Charger l'environnement et lister les dossiers de l'atelier**
  → SP=/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad W=C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad PY=/c/Users/Rays […] ocal/Temp/claude/s/422729026642/scratchpad/atelier/commun/voir.py
     5588 total
- 10:54 lit `cotes_aile.py`
- 10:54 lit `famille.py`
- 10:54 lit `surface_aile.py`
- 10:54 **Lire les faits 1 a 16 du train principal**
  → total 1336
    drwxr-xr-x 1 Rays 197121 0 Dec 23 11:39 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 09:42 ..
    -rw-r--r-- 1 Rays 197121 48612 Dec 23 11:39 faits_aileron […] ate.amazonaws.com/2026/11/C-GOWX_Salvage-Tender.pdf | confidence: third-party
- 10:54 **Lire les faits 61 a 72 (roue, jante, frein)**
  → topic: 16 fork and axle | fact: Half fork: straight beam with a flat outboard face, a slight central ridge, box section, round boss at the axle with a re […] w docs/redresse_frein30-311_corps.png (80 px per inch) | confidence: estimate
- 10:55 **Lire les faits 73 a 92**
  → topic: 18 brake | fact: Steel disc 159-02700: nine tabs at 40 deg pitch that run in the wheel notches, nine radial slots midway between them ending in ke […]  https://www.youtube.com/watch?v=cT6woMvPWWU 0:03-0:42 | confidence: estimate
- 10:55 **Lire la fin des faits (visuels, mecanisme, manquants)**
  → topic: 26 ground handling | fact: Turning circles, main wheel tracks included. | value: nose steering 19 deg: diameter 24.00 m ; with differential brakin […] ive.org, ATSB, tsb.gc.ca, regulations.gov, baspartsales.com collection pages.
- 10:55 **Lister les images de reference du train**
  → H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos:
    total 229524
    drwxr-xr-x 1 Rays 197121 0 Dec 23 11:30 .
    drwxr-xr-x 1 Rays 197121 0 Dec  […] g
    -rw-r--r-- 1 Rays 197121 1146413 Dec 23 09:02 hydroleduc_verin_de_train.png
**10:55** J'ouvre maintenant les gabarits redressés et les planches Parker.
- 10:55 lit `redresse_roue40-489_cote_frein.png`
- 10:55 lit `redresse_roue40-489_demi_exterieure.png`
- 10:55 lit `redresse_frein30-311_corps.png`
- 10:55 lit `redresse_disque_159-02700.png`
- 10:55 lit `parker_sb7109_p3.png`
- 10:55 **Lister les outils et mesures de la recherche train**
  → H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/gowx:
    total 22976
    drwxr-xr-x 1 Rays 197121 0 Dec 23 09:06 .
    drwxr-xr-x 1 Rays 197121 0 De […]  960/TBM projet tempo/ailes/recherche/equipements/whelen_71170_form14328F.pdf
- 10:55 lit `parker_awbpc0001-25_pdfp264.png`
- 10:55 lit `parker_awbpc0001-25_pdfp166.png`
- 10:55 lit `daher_trappe_basse_b.jpg`
- 10:55 lit `bas_n101nx_tbm700c2_deux_jambes_deposees_verin_frein.jpg`
- 10:55 lit `b_roue_moyeu.png`
- 10:55 lit `n101nx_roue.png`
- 10:55 **Lire les scripts de redressement des planches Parker**
  → === redresse_parker
    import sys; sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils')
    from roue_parker import *
    fro […] t in s[:60]: print(' R %.2f u %.2f v %.2f ecart %.3f tour %.0f'%(r,a,bb,e,t))
- 10:55 lit `sb7109_figure_x3.png`
- 10:55 lit `n101nx_frein_grille.png`
- 10:56 **Verifier la presence du catalogue vectoriel et les modules Python disponibles**
  → -rw-r--r-- 1 Rays 197121 9754249 Dec 22 08:36 C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results/webfetc […] path.exists(_a): print(open(_a, encoding="utf-8").read().strip(), flush=True)
- 10:56 **Lire l'exemple de roue du train avant**
  → <persisted-output>
    Output too large (43.5KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […]  angle local des trois boulons, repere de la roue [V]
    ...
    </persisted-output>
- 10:56 lit `pieces_train_roue.py`
- 10:56 lit `geo.py`
- 10:56 lit `formes.py`
- 10:56 lit `fonte.py`
- 10:56 **Lire les outils voir.py et controle.py**
  → # -*- coding: utf-8 -*-
    """Images de controle d'une famille de pieces, dans n'importe quel etat, vues libres ou cameras calees sur des photos.
    blender -- […] et")
    print("RESULTAT :", "conforme" if not faute else "%d defaut(s)" % faute)
- 10:56 **Lire construire.py, collisions.py, dessiner.py, etiquettes.py**
  → # -*- coding: utf-8 -*-
    """Construit le fichier maitre d'une famille de pieces (variable FAMILLE), toutes les pieces dans l'etat de repos.
    blender --back […] , echelle %.2f" % (len(R), cote, k))
    
    
    if __name__ == "__main__": principal()
- 10:56 **Lire les finitions communes**
  → # -*- coding: utf-8 -*-
    """Finitions du moteur, de son entourage et du capot.
    nom : couleur lineaire, rugosite, metal, variation de couleur, variation de […] ((.900, .860, .760), .40, 0, 0, .02, ((.9, .9, .9), 0), .02, "plafonnier"),
    }
- 10:56 **Reduire les grandes photos pour les lire**
  → TBM960_N4MD_2024-11-09_6000.jpg (6000, 4000)
    TBM960_N14NX_2025-04-12_5184.jpg (5184, 3888)
    TBM960_F-HAHF_2022-10-20_6000.jpg (6000, 4000)
    TBM700A_XO12 […] -_petit.jpg
    TBM960_N4MD_2024-11-09_petit.jpg
    TBM960_N961PG_2024-04-_petit.jpg
- 10:56 lit `b2_roue.png`
- 10:56 lit `gowx_jambe_roue.png`
- 10:57 lit `TBM960_N4MD_2024-11-09_petit.jpg`
- 10:57 lit `TBM700A_XO125_RIAT2019_petit.jpg`
- 10:57 lit `TBM960_N14NX_2025-04-1_petit.jpg`
- 10:57 lit `TBM960_F-HAHF_2022-10-_petit.jpg`
- 10:57 lit `TBM930_N11MA_2023-10-1_petit.jpg`
- 10:57 **Recadrer les roues principales des grandes photos**
  → n4md_g (1100, 1100)
    n11ma_g (973, 1100)
    xo125_g (1100, 628)
    n4md_d (850, 1100)
- 10:57 lit `TBM960_N330KT_2024-04-_petit.jpg`
- 10:57 lit `TBM960_N961PG_2024-04-_petit.jpg`
- 10:57 **Recadrer d'autres roues principales**
  → n961pg_g (1100, 1100)
    n961pg_d (1100, 1100)
    n330kt_d (1100, 776)
- 10:57 lit `n4md_g.png`
- 10:57 lit `n11ma_g.png`
- 10:57 lit `xo125_g.png`
- 10:57 **Eclaircir les roues sombres des photos**
  → n4md_g_zoom (1000, 1100)
    n11ma_g_zoom (900, 1100)
    n961pg_g_zoom (1100, 1100)
- 10:57 lit `n4md_g_zoom.png`
- 10:57 lit `n11ma_g_zoom.png`
- 10:57 lit `n961pg_g_zoom.png`
- 10:58 **Extraire les traits vectoriels du catalogue Parker et tracer les vues redressees agrandies**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ/ref/v_roue_frein.png (1590, 1740)
    C:/Users/Rays/AppDat […] 9.07175078]
    frein_plateau [-4.50992684 9.68818098] [ 4.67914093 29.30297935]
- 10:58 lit `v_roue_frein.png`
- 10:58 lit `v_roue_fus.png`
- 10:58 lit `v_frein_corps.png`
- 10:59 **Ajuster des cercles aux arcs des dessins du frein et de la demi-jante cote frein**
  → == frein_corps r, centre u, centre v, z=-v/1.4142 vers l'observateur, ecart, longueur, angles
     r 7.786 u -8.462 v -3.662 z 2.589 e 0.017 L 2.32 52 35
      […] 004 L 1.19 178 538
     r 0.189 u -2.908 v 1.708 z -1.208 e 0.004 L 1.19 178 538
- 10:59 **Ajuster des cercles aux arcs de la demi-jante cote fuselage et du disque**
  → == roue_fus r, centre u, centre v, z=-v/1.4142 vers l'observateur, ecart, longueur, angles
     r 7.439 u 4.954 v 3.248 z -2.297 e 0.000 L 0.55 -164 -159
      […] 005 L 0.67 148 392
     r 0.158 u -2.247 v 8.898 z -6.291 e 0.005 L 0.67 149 391
- 11:03 **Lister les fichiers des voisins et mesurer le tube de couple et le plateau de pression**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile:
    total 156
    drwxr-xr-x 1 Rays 197121 0 Dec 23 12:02 .
    drwxr-xr-x 1 Rays 197 […] 719 z -8.994 L 1.38 0 360
    [-4.50992684 8.02151431] [ 4.67914093 27.63631268]
- 11:04 **Tracer le tube de couple et le plateau redresses**
  → Python 3.11.9 (tags/v3.11.9:de54cf5, Apr 2 2024, 10:12:12) [MSC v.1938 64 bit (AMD64)] on win32
    Type "help", "copyright", "credits" or "license" for more […] 642/scratchpad/atelier/travail/aile/roue_princ/ref/v_plateau.png (1300, 1560)
- 11:04 lit `v_couple.png`
- 11:04 lit `v_plateau.png`
- 11:04 lit `v_disque.png`
- 11:04 **Retracer le tube de couple et le plateau redresses**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ/ref/v_couple.png (1300, 1365)
    C:/Users/Rays/AppData/Lo […] 642/scratchpad/atelier/travail/aile/roue_princ/ref/v_plateau.png (1300, 1365)
- 11:04 **Lister les mesures du train**
  → ls: cannot access '/h/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/docs/mesures/': No such file or directory
- 11:04 lit `v_couple.png`
- 11:04 lit `v_plateau.png`
- 11:04 **Lister les references du train principal**
  → tempo/ailes/recherche/train_jambe/:
    
    c 23 09:10 .
    c 23 08:54 ..
    c 23 10:23 docs
    c 23 09:06 gowx
    c 23 08:52 manuel
    c 23 10:39 mesures
    c 23 10:40 outils
    c  […]  Dec 23 09:51 .
     0 Dec 23 09:10 ..
    905 Dec 23 09:08 avex_banc_essai_verin.png
- 11:04 **Relire les cotes de la roue et trouver les faits**
  → 302-Y_ESSIEU_POSE = Y_PEAU_JAMBE - 26.1; ESSIEU = P3(X_JAMBE, Y_ESSIEU_POSE - COURSE_POSE, A_JAMBE) # essieu avion pose [M] ; essieu au repos (detendu)
    3 […] rive ici par le haut et l'avant ; le coude bleu et l'etrier sont a roue_princ
- 11:04 lit `aopa_g_roue_x9.png`
- 11:04 lit `aopa_d_roue_x9.png`
- 11:04 lit `sirocco_jambe_gauche_bas.png`
- 11:05 lit `gowx_jambe_roue.png`
- 11:05 lit `n101nx_roue.png`
- 11:05 lit `n101nx_frein_grille.png`
- 11:07 **Chercher les faits sur la fourche et le coude bleu**
  → /h/TBM 980/TBM 960/TBM projet tempo/ailes/faits/faits_train_jambe.txt
    76:topic: 18 brake | fact: Brake system: one disc brake per main wheel, toe master  […] 0 | source: PIM TBM 960 Ed.0 pdf p.733-736 (fig 7.5.5) | confidence: official
- 11:08 lit `faits_train_jambe.txt` (1…)
- 11:08 lit `faits_train_jambe.txt` (55…)
- 11:08 **Recadrer la photo Daher autour du frein et du pneu**
  → (1500, 1001)
    sirocco_jambe_gauche.png (918, 1666)
    n11ma_gauche_dedans.png (1495, 1885)
    gowx_bas_fut.png (1482, 1144)
    n101nx_fourche.png (1776, 1440)
    dfbnv_gauche_bas.png (1296, 1872)
    xo125_axe_g.png (1400, 1260)
- 11:08 lit `b_droite.png`
- 11:08 lit `b_pneu.png`
- 11:08 **Tourner le dessin du corps de frein en position montee**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ/ref/inst_z0.png (1650, 1617)
    C:/Users/Rays/AppData/Loc […] 6642/scratchpad/atelier/travail/aile/roue_princ/ref/inst_z09.png (1650, 1617)
- 11:08 lit `inst_z0.png`
- 11:09 **Lister les contours du corps de frein en position montee**
  → 143 2303 22536 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ/liste_corps.txt
     0 L 7.66 n 2 (-1.01,-4. […] .25,0.40) (2.49,0.61)
     88 L 1.45 n 10 (0.70,2.54) (0.67,2.51) (0.51,2.34) (0
- 11:09 lit `inst_z09.png`
- 11:12 **Superposer les six secteurs des voiles pour lire le contour des fenetres**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ/ref/fen_fus.png (1470, 1380)
    C:/Users/Rays/AppData/Loc […] 642/scratchpad/atelier/travail/aile/roue_princ/ref/fen_frein.png (1470, 1380)
- 11:12 lit `fen_fus.png`
- 11:12 lit `fen_frein.png`
- 11:12 **Relire la bibliotheque de fonderie**
  → 269 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/fonte.py
     487 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642 […] ts, %.1f s" % (nom, n0, len(F), ni, time.time() - t0), flush=True)
     return ob
- 11:12 **Relire la bibliotheque de geometrie**
  → # -*- coding: utf-8 -*-
    """Petite bibliotheque de solides pour Blender : maillages propres, UV en pouces."""
    import math
    import bpy, bmesh
    import numpy a […] =False, margin=0.0)
     bpy.ops.object.mode_set(mode="OBJECT")
     return n, fendus
- 11:12 **Relire la bibliotheque de quincaillerie et le controle**
  → # -*- coding: utf-8 -*-
    """Formes communes au moteur, a son entourage et au capot : tubes coudes, gaines, colliers, connecteurs, boulonnerie.
    
    Repere  […] et")
    print("RESULTAT :", "conforme" if not faute else "%d defaut(s)" % faute)
- 11:13 **Relire l'exemple de la roue de nez, premiere partie**
  → # -*- coding: utf-8 -*-
    """Roue du train avant du TBM 960 : jante Cleveland en deux moities, pneu Goodyear Flight Eagle 5.00-5 a 10 plis, boulons, valve, […] oule en polaire [P]
    def _ovale(cx, cy, a, b, n, d0=-180.0, d1=180.0, p=2.35):
- 11:13 **Relire l'exemple de la roue de nez, seconde partie**
  → def _ovale(cx, cy, a, b, n, d0=-180.0, d1=180.0, p=2.35):
     """Ovale un peu carre, comme les O moules du flanc."""
     plein = abs(d1 - d0) >= 360; T = [math […]  rapport à la valve ; largeur [E]", "PNEU", densite=.8, angle=50.0)
     return L
- 11:13 **Relire la famille et les finitions**
  → # -*- coding: utf-8 -*-
    """Famille « ailes » du TBM 960 : ailes, volets et leur mecanisme, ailerons, spoilers, winglets, train principal. Noms, planches  […] 5, .07, ((.78, .66, .40), .4), .18, "alliage d'aluminium, protection dorée"),
- 11:14 **Agrandir les clavettes et le corps du frein, regarder le style du module peau**
  → H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos\bas_n101nx_tbm700c2_deux_jambes_deposees_verin_frein.jpg (1077, 807)
    # -*- coding […] 9026642/scratchpad/atelier/aile/pieces_aile_puits.py
    Wed Dec 23 12:14:48 2026
- 11:14 lit `n101_cles.png`
- 11:14 lit `n101_corps.png`
- 11:16 **Relire les regles des etiquettes dans le contrat**
  → 33: eclate=(dx, dy, da), atlas="P", densite=1.0, niv=0) # + ouvert=1 ou creux=1 si le maillage n'est pas fermé, à justifier
    39:- `densite` : 1 par défaut […] , echelle %.2f" % (len(R), cote, k))
    
    
    if __name__ == "__main__": principal()
- 11:16 **Lister les autres finitions et lire le mouvement ecrit par la jambe**
  → "or_verin": ((.640, .385, .075), .31, 1, .05, .07, ((.78, .66, .40), .4), .18, "alliage d'aluminium, protection dorée"),
     "bronze": ((.450, .270, .095),  […]  np.round(P[P[:, 2].argmax()], 2), "max u", np.round(P[P[:, 0].argmax()], 2))
**11:17** Je reprends par la lecture exacte des bibliothèques dont j'ai besoin, puis j'écris le module.
- 11:17 **Relire la bibliotheque de geometrie**
  → 487 21736 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/geo.py
     374 20824 C:/Users/Rays/AppData/Local/Temp/claude/s/42 […] =False, margin=0.0)
     bpy.ops.object.mode_set(mode="OBJECT")
     return n, fendus
- 11:17 **Relire les formes et les fonderies par champ de distance**
  → <persisted-output>
    Output too large (35.6KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] volution autour de l'axe moteur, profil [(e, R)]."""
    ...
    </persisted-output>
- 11:17 **Relire l'exemple de la roue de nez**
  → <persisted-output>
    Output too large (43.5KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […]  angle local des trois boulons, repere de la roue [V]
    ...
    </persisted-output>
- 11:17 lit `b5cday0f6.txt`
- 11:17 lit `bv8elhu5o.txt`
- 11:17 **Etat des fichiers des voisins et de mon dossier**
  → -rw-r--r-- 1 Rays 197121 3769 Dec 23 12:13 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/mouv_aile_jambe.py
    -rw-r--r-- 1 […] , e) for e, a, b in G.FOURCHE], [(b - G.X_JAMBE, e) for e, a, b in G.FOURCHE]
- 11:18 **Relire le contrat en entier**
  → # Contrat commun des auteurs de pièces (atelier 2 : groupe de parc, puis ailes)
    
    But général : des modèles 3D pour Microsoft Flight Simulator 2024 et pou […] changer. Ne déclare « conforme » que ce que `controle.py` a vraiment accepté.
- 11:18 **Relire les cotes communes de l'aile**
  → <persisted-output>
    Output too large (46.1KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […]  matrices 4x4 (points en colonnes)
    def rot(axe, deg):
    ...
    </persisted-output>
- 11:18 **Lire le module jambe ecrit par le voisin**
  → # -*- coding: utf-8 -*-
    """Module jambe du train principal gauche : fut forge a deux bras, tourillons, tube chrome, demi-fourche et essieu, compas, veri […] , .085), (.15, .07), (.19, .075), (.225, .05), (.235, 0)], 10, fin, seuil=50)
- 11:18 **Relire la partie train des cotes communes**
  → AILERON_COURSE = (-20.0, 15.0) # degres [O] : + = bord de fuite vers le HAUT
    def axe_aileron(x): f = (np.asarray(x, float) - AILERON_I[0]) / (AILERON_E[0 […] f angle_jambe(e): return ANGLE_TRAIN * float(lisse(e["train"], *ORDRE_TRAIN))
- 11:18 lit `b_droite.png`
- 11:18 lit `v_roue_fus.png`
- 11:18 lit `v_roue_frein.png`
- 11:18 lit `inst_z0.png`
- 11:18 lit `b_pneu.png`
- 11:18 lit `n11ma_g_zoom.png`
- 11:18 **Relister les references et relire les faits**
  → <persisted-output>
    Output too large (47.3KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] sse_e.jpg
    hydroleduc_verin_de_train.png
    == facts (96)
    ...
    </persisted-output>
- 11:18 **Agrandir la jante cote fuselage sur la photo Daher**
  → (1500, 1001)
    (1500, 1443)
    500 0.999899232500817 560 520
    600 0.8223565910336602 512 424
    750 0.6603979404311665 440 280
    1000 0.3566092838329035 320 40 […] 333333333334), np.float64(863.3333333333333), np.float64(880.0)]
    (685, 1400)
- 11:19 lit `b_jante.png`
- 11:19 **Relire les faits sur la roue, le frein a oreilles, la valve**
  → topic: 15 weight-on-wheels switch | fact: Probable location (my reading, no source names the part): a light-grey trapezoidal housing bolted on the OUTBOA […] tor valve built into each, up to 110 pump strokes, below 150 KIAS (official).
- 11:19 **Chercher une camera deja calee sur la photo Daher**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/famille.py:21: PHOTO=((138, -4, -155), (.35, .42, 1), 225), PHOTO_AR=((130 […] erieure_redressee.png
    roue40489_interieure_redressee.png
    sb7109_figure_x3.png
- 11:20 **Relire la construction des planches et des objets**
  → __pycache__
    articulation.py
    atlas.py
    chemin.py
    collisions.py
    comportements.py
    construire.py
    construire_tout.py
    contexte_avion.py
    controle.py
    cuire.py
    cui […] h=f, compress=True); print("enregistre", f, "en %.1f s" % (time.time() - T0))
- 11:20 **Relire atlas, controle et voir**
  → 2:"""Rangement des ilots UV du moteur, de son entourage et du capot dans les atlas 4096 / 2048.
    3:Les pieces arrivent avec des UV en pouces ; les ilots i […] ieces_aile_peau.py
    pieces_aile_puits.py
    racine.npy
    references
    surface_aile.py
- 11:22 **Chercher un calage de camera existant pour la photo Daher b**
  → ./cotes/aile_off.py
    ./cotes/bords.py
    ./cotes/camera.py
    ./cotes/crop.py
    ./cotes/extract3v.py
    ./cotes/face960.json
    ./cotes/face960.py
    ./cotes/face960b.py
    . […] pe_basse_b.jpg',pb,-2.2,-6,10,-9,13,70,'b_cote_xm220.png',gauche_avant=False)
- 11:22 **Lire le calage de camera de la photo Daher b**
  → b_jante.npy
    b_pneu_brut.npy
    bords_b.py
    bords_dfbnv.py
    bords_rendu.npz
    bords_rendu.py
    bords_rendu2.py
    cam_b.npz
    cam_gowx2_2300.npy
    cam_gowx2_3500.npy
    cam_ […] 56.6,v),x=0)[2]; print(nom,'f',f,'diam %.2f po'%(2*w*z/f),end=' ; ')
     print()
- 11:22 **Mesurer moyeu, ecrou, oreilles, valve sur la photo calee**
  → axe du bouchon (np.float64(-0.25), np.float64(0.24943526222299137))
    bouchon (np.float64(0.026449873434658988), np.float64(-0.25), np.float64(0.738159133 […] 5) d=0 [ 3.48 -1.12] d=.5 [ 2.54 -1.35] d=1 [ 1.6 -1.58] d=1.77 [ 0.16 -1.94]
- 11:23 lit `parker_awbpc0001-25_pdfp264.png`
- 11:23 lit `fen_fus.png`
- 11:24 **Rayon du moyeu et cercles du dessin projetes sur la photo**
  → silhouette du moyeu : rayon du cylindre sur l axe tangent au rayon visuel
    (450, 445) R 1.76 d 1.24
    (500, 440) R 1.76 d 1.66
    (540, 440) R 1.73 d 1.99
     […] 
    (420, 840) R 1.11 d 0.63
    (385, 528) R 1.20 d 0.63
    (395, 845) R 1.13 d 0.42
- 11:24 lit `b_grille_h.png`
- 11:24 lit `b_grille_b.png`
- 11:24 **Redresser le voile de la jante a partir de la photo**
  → (2396, 792)
- 11:24 lit `b_plan.png`
- 11:25 **Derouler le flanc et la bande du pneu sur la photo**
  → creux [(-2.48, 32.6), (-1.7, 25.5), (-1.23, 52.9), (-0.48, 29.7), (-0.03, 57.2), (0.55, 31.6), (1.54, 32.0), (2.53, 58.0)]
    (1900, 1522)
- 11:25 lit `b_pneu_deroule.png`
- 11:28 **Suivre le module jambe et situer le coude bleu sur la photo**
  → Wed Dec 23 12:28:16 2026
    60066 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_jambe.py
    2:"""Module jambe du t […] .07, 3.67])), ('x80.4', array([4.41, 3.53])), ('x80.8', array([3.72, 3.39]))]
- 11:29 **Lire l'essieu, la fourche et le flexible bas de la jambe**
  → # ================================================================== 2. demi-fourche exterieure (repere essieu : u, e = hauteur, d)
    EB = float(G.COMPAS_B […]  .54, "Plaque d'identification de la jambe", "[P] C-GOWX", plat="mediane"),
    ]
- 11:31 **Lister les finitions disponibles et le calcul des normales**
  → 126
    acier_aube acier_chaud acier_nu acier_phosphate acier_poli acier_sombre acier_usine alu_brosse alu_brut alu_coule alu_noir_fond alu_poli_ext anodise […] nd(99.0 * len(K) if q[0] is None else q[3])
     if np.ptp(K) < .003: nx = ny = 1

## Dernières étapes (en détail)
- 11:31 **Lire les outils de tournage de la roue de nez**
  ```
  W="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sed -n 1,140p "$W/avion/src/pieces_train_roue.py"
  ```
  → # -*- coding: utf-8 -*-
    """Roue du train avant du TBM 960 : jante Cleveland en deux moities, pneu Goodyear Flight Eagle 5.00-5 a 10 plis, boulons, valve, roulements, inscriptions.
    
    Repere de la roue : origine au centre, Z local = X de la jambe (vers la gauche de l'avion), X local = vers le haut le long de la jambe, Y local = vers l'avant.
    Repere d'une face (p, q, s) : s vers l'exterieur de la roue. Face gauche = repere de la roue ; face droite = le meme, tourne de 180 deg autour de X local.
    Dans les deux cas un observateur place devant la face voit p vers le haut et q vers sa gauche ; un angle horaire phi (0 = haut) correspond a l'angle local t = -phi.
    
    Sources : [P] profil du pneu releve sur le TBM 960 de 2024 vu de face ( […] def g(r, lisse_=True):
     e = .06 if lisse_ else 1e-3; a = math.atan2(-(f(r + e) - f(r - e)), 2 * e); return f(r), (math.cos(a), math.sin(a))
     return g
    
    
    NOEUDS = PNEU_EXT[14:22]; FLANC = _surface(NOEUDS)
    CONE = _surface([GORGE[-1][0], LEVRE[0][0]]); VOILE = lambda r: (S_VOILE, (1.0, 0.0))
    
    
    # ================================================================== lettres
- 11:31 **Lire les outils de lettres en relief**
  ```
  W="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sed -n 141,270p "$W/avion/src/pieces_train_roue.py"
  ```
  → def ligne(chaine, larg, H, r, phi0, phi1):
     """Repartit une ligne de lettres de hauteur H entre deux angles horaires, au rayon r : [(caractere, angle)]. larg : largeur de chaque caractere, en hauteurs."""
     w = [larg(c) * H for c in chaine]; L = (phi1 - phi0) * RAD * r; e = (L - sum(w)) / max(len(chaine) - 1, 1); u, out = 0.0, []
     for c, x in zip(chaine, w):
     if c != " ": out.append((c, phi0 + (u + x / 2) / r / RAD))
     u += x + e
     return out
    
    
    # lettres au trait (caracteres coules ou moules de petite taille) : largeur, puis polylignes dans une boite de hauteur 1
    TRAITS = {
     "A": (.62, [[(0, 0), (.31, 1), (.62, 0)], [(.11, .34), (.51, .34)]]), "B": (.55, [[(0, .53), (0, 1), (.40, 1), (.52, .77), (.40, .53), (0, .53), (0, 0), ( […] .90, 0), (.90, .78), (1.44, .78), (1.44, 1), (0, 1), (0, .78), (.54, .78)], []),
     "E": ([(0, 0), (1.15, 0), (1.15, .21), (.36, .21), (.36, .40), (1.02, .40), (1.02, .60), (.36, .60), (.36, .79), (1.15, .79), (1.15, 1), (0, 1)], []), "A": ([(0, 0), (.38, 0), (.50, .20), (1.10, .20), (1.22, 0), (1.60, 0), (1.05, 1), (.55, 1)], [[(.62, .39), (.98, .39), (.80, .72)]])}
- 11:31 **Lire la valve, les roulements et la liste des pieces**
  ```
  W="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sed -n 271,470p "$W/avion/src/pieces_train_roue.py"
  ```
  → # ================================================================== pneu
    def pneu():
     """Coque fermee : gomme exterieure, talons, paroi interieure. Deux demi-tours identiques partagent leurs UV."""
     e, t, c = PNEU_EXT[1:], PNEU_TALON, PNEU_CAVITE; D = [(q, 96, 0) for q in e[:-1]] + [(q, NC, 0) for q in e[-1:] + t] + [(q, NC, 1) for q in c]; D += [((-x, r), n, z) for (x, r), n, z in D[::-1]]; P, N, Z = zip(*D); k = len(P); fins = []
     for i in range(k):
     (x0, r0), (x1, r1) = P[i], P[(i + 1) % k]; xm, rm = abs(x0 + x1) / 2, (r0 + r1) / 2
     fins.append("interieur_noir" if Z[i] or Z[(i + 1) % k] else "pneu_use" if N[i] == N[(i + 1) % k] == 96 and rm > 6.44 and (i == k - 1 or abs(xm - K.PNEU["rainures"][1]) > .12) else "pneu")
     r […]  la valve ; largeur [E]", "JANTE_D", densite=.8, angle=50.0)
     S = NOEUDS[3:][::-1]; ajoute(bande(S, .03, .62, 148.0, .55, "rouge_brique").T(FACE[-1]), "ROUE_REPERE_PNEU", "Repère rouge de glissement, partie peinte sur le pneu, en face de celle de la jante", "[P] TBM 960 n° 1469 : place par rapport à la valve ; largeur [E]", "PNEU", densite=.8, angle=50.0)
     return L
- 11:31 lit `b_jante.png`
- 11:31 lit `n101_corps.png`
- 11:31 lit `n101_cles.png`
- 11:31 lit `inst_z0.png`
- 11:31 **Lister les images de reference deja preparees**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; ls -la "$TR/roue_princ/ref" | awk '{print $5,$9}'; cat "$TR/roue_princ/vecteur.py" | head -60; "$PY" -c "
from PIL import Image
import sys
d=sys.argv[1]
for n in ('v_roue_frein','v_roue_fus','v_disque','v_couple','v_plateau'):
 im=Image.open(d+'/'+n+'.png'); print(n,im.size)
" "$TR/roue_princ/ref" < /dev/null
  ```
  → 0 .
    0 ..
    76364 TBM700A_XO125_RIAT2019_petit.jpg
    232339 TBM930_N11MA_2023-10-1_petit.jpg
    129111 TBM940_D-FBNV_2025-09-_petit.jpg
    266465 TBM960_F-HAHF_2022-10-_petit.jpg
    324091 TBM960_N14NX_2025-04-1_petit.jpg
    238025 TBM960_N330KT_2024-04-_petit.jpg
    321234 TBM960_N4MD_2024-11-09_petit.jpg
    235550 TBM960_N961PG_2024-04-_petit.jpg
    1182489 b_droite.png
    1849518 b_grille.png
    1260426 b_grille_b.png
    1266220 b_grille_h.png
    806282 b_jante.png
    1540222 b_plan.png
    1111516 b_pneu.png
    1477269 b_pneu_deroule.png
    291154 fen_frein.png
    306007 fen_fus.png
    93942 inst_z0.png
    94315 inst_z09.png
    1526924 n101_cles.png
    1976901 n101_corps.png
    582019 n11ma_g.png
    804014 n11ma_g_zoom.png
    675029 n330kt_d.png
    991572 n4md_d.png
    800640 n4md_g.png
    970341 n4md_ […] (traits('frein_corps'),(-5,5,-5,6.5),150,S+'v_frein_corps.png')
     image(traits('frein_disque'),(-5.3,5.3,-5.3,5.6),150,S+'v_disque.png')
     for n in ('frein_couple','frein_plateau'):
     L=traits(n,v0=0); P=np.concatenate(L); print(n,P.min(0),P.max(0))
    v_roue_frein (1590, 1740)
    v_roue_fus (1590, 1620)
    v_disque (1590, 1634)
    v_couple (1300, 1365)
    v_plateau (1300, 1365)
- 11:31 lit `v_roue_frein.png`
- 11:31 lit `v_roue_fus.png`
- 11:32 **Relire la bibliotheque des fonderies**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cat "$CO/fonte.py"
  ```
  → # -*- coding: utf-8 -*-
    """Pieces de fonderie et de forge : volumes simples reunis par des conges, comme une vraie piece moulee.
    
    Un volume est un champ : fonction f(P) -> distance signee en pouces (negative dedans), P = tableau (n, 3) dans le repere choisi (T ou H).
     primitives : boule, capsule, cylindre, pave, prisme, tourne, tore, plan, boudin
     combinaisons : union(f, g, ..., r=conge), moins(f, g, ..., r=arrondi), inter(f, g, r=arrondi), gonfle(f, d), place(f, M), miroir(f, axe)
    Puis coule(f, lo, hi, nom, triangles=..., fin=..., M=...) rend un objet Blender : maillage OpenVDB, reduction au budget demande,
    normales exactes lues sur le champ (les conges restent lisses, les aretes vives restent nettes), UV depliees par regi […] / np.linalg.norm(D, axis=1, keepdims=True)) @ (W[:3, :3] / IN).T; ni = _depliage(ob, D)
     RN = W[:3, :3] / IN; me.normals_split_custom_set((N @ RN.T).tolist()); me.update(); ob["normales"] = "champ"; ob.name = nom; me.name = nom
     if bavard:
     print(" fonte %-24s %7d -> %6d triangles, %3d ilots, %.1f s" % (nom, n0, len(F), ni, time.time() - t0), flush=True)
     return ob
- 11:32 **Lire l'outil de forge du module jambe**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; sed -n 1,140p "$FD/pieces_aile_jambe.py"
  ```
  → # -*- coding: utf-8 -*-
    """Module jambe du train principal gauche : fut forge a deux bras, tourillons, tube chrome, demi-fourche et essieu, compas, verin de train, contacteur, flexible de frein, valves, visserie.
    Repere jambe : u = x - X_JAMBE (vers l'exterieur), h = hauteur au-dessus du bas du fut, d = a - A_JAMBE (vers l'avant). Repere fourche : meme orientation, origine au centre de l'essieu.
    Formes relevees sur : photo Daher « trappe basse » b (vrai 960, camera calee), jambe deposee C-GOWX (jambe renforcee, camera calee), photo de face AOPA du 960 (projection droite), verin AVEX (vue de profil), jambes deposees N101NX."""
    import math, os, hashlib, inspect
    import numpy as np
    import bpy, bmesh
    from geo import *
    from forme […] ] C-GOWX redressee
    CONT = [(.2, FRONT(.2)), (14.55, FRONT(14.55)), (15.20, 12.72), (15.38, 13.35), (15.38, 15.27), (.2, 15.27)] # silhouette des deux bras, de cote
    D_TETE = (13.42, 15.40) # tete : faces planes, le long de l'axe des tourillons
    OUV = 65.0 # l'ouverture du haut du fut regarde vers l'arriere et l'exterieur (degres depuis l'exterieur) [M] C-GOWX, N101NX
- 11:32 **Relire les primitives geometriques**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cat "$CO/geo.py"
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
     sel […] v_layers.new(name="UVMap")
     bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
     bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
     bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=True, correct_aspect=False, margin=0.0)
     bpy.ops.object.mode_set(mode="OBJECT")
     return n, fendus
- 11:32 **Relire la petite quincaillerie**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cat "$CO/formes.py"
  ```
  → # -*- coding: utf-8 -*-
    """Formes communes au moteur, a son entourage et au capot : tubes coudes, gaines, colliers, connecteurs, boulonnerie.
    
    Repere commun avec l'helice : x droite vu de face (= cote gauche de l'avion), y haut, z = a vers le nez.
     s = distance derriere le bord arriere du cone (a = -3,85 - s)
     e = distance derriere la face de la bride d'helice (a = -3,66 - e)
    Angle theta antihoraire vu de face : 0 = cote gauche de l'avion, 90 = haut, 180 = cote droit, 270 = bas."""
    import math
    import numpy as np
    from geo import *
    
    A_S, A_E = -3.85, -3.66
    
    
    def ps(x, y, s):
     """Point donne par sa distance s derriere le cone."""
     return (x, y, A_S - s)
    
    
    def pe(x, y, e):
     """Point donne par sa distance e d […] // 8]
     for z in [c] + [c + .88 * (a - c) for a in q] + [c + .45 * (a - c) for a in q[::2]]:
     z = Vector(z + nn * eps * .25)
     if any(t.ray_cast(z, Vector(d), portee)[0] is None for d in W):
     vu = True; break
     if not vu:
     mort.append(f)
     n = len(mort)
     if n:
     bmesh.ops.delete(bm, geom=mort, context="FACES"); bm.to_mesh(me); me.update()
     bm.free()
     return n
- 11:35 lit `n4md_g_zoom.png`
- 11:35 lit `n961pg_g_zoom.png`
- 11:35 **Regarder deux photos de la roue cote fuselage et les teintes**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; date; "$PY" - <<'EOF' "$TR/roue_princ/ref" "$CO"
import sys
from PIL import Image
d=sys.argv[1]
a=Image.open(d+'/n961pg_g.png').convert('RGB'); print(a.size)
b=Image.open(d+'/n11ma_g.png').convert('RGB'); print(b.size)
a.thumbnail((900,900)); b.thumbnail((900,900))
W=Image.new('RGB',(a.width+b.width+10,max(a.height,b.height)),'white'); W.paste(a,(0,0)); W.paste(b,(a.width+10,0)); W.save(d+'/duo.png'); print(W.size)
sys.path.insert(0,sys.argv[2]); from finitions import F
for n in ('anodise_brun','acier_chaud','fonte_grise','or_anodise','jaune_vif','rouge_brique','rouge_peint','rouge_vif','jante_argent','pneu','pneu_use','caoutchouc_noir','mastic_noir','acier_poli','alu_coule'): print(n,F[n])
EOF
  ```
  → Wed Dec 23 12:35:48 2026
    (1100, 1100)
    (973, 1100)
    (1706, 900)
    anodise_brun ((0.088, 0.08, 0.07), 0.4, 0.35, 0.1, 0.07, ((0.42, 0.41, 0.38), 0.4), 0.25, 'plaque traitée')
    acier_chaud ((0.215, 0.165, 0.13), 0.46, 1, 0.3, 0.12, ((0.42, 0.36, 0.3), 0.4), 0.45, 'acier réfractaire bruni')
    fonte_grise ((0.3, 0.31, 0.312), 0.46, 0, 0.05, 0.06, ((0.5, 0.5, 0.49), 0.3), 0.45, 'fonderie de magnésium peinte gris')
    or_anodise ((0.56, 0.335, 0.075), 0.34, 1, 0.06, 0.07, ((0.76, 0.62, 0.36), 0.4), 0.22, 'aluminium anodisé or')
    jaune_vif ((0.7, 0.48, 0.015), 0.4, 0, 0.05, 0.05, ((0.75, 0.6, 0.2), 0.2), 0.1, 'ruban jaune')
    rouge_brique ((0.33, 0.042, 0.029), 0.46, 0, 0.08, 0.06, ((0.45, 0.15, 0.1), 0.3), 0.12, 'repère de braquage pe […] , ((0.04, 0.04, 0.04), 0.2), 0.08, 'caoutchouc')
    mastic_noir ((0.013, 0.013, 0.0132), 0.46, 0, 0.15, 0.1, ((0.03, 0.03, 0.03), 0.1), 0.05, "mastic d'étanchéité noir")
    acier_poli ((0.68, 0.68, 0.68), 0.15, 1, 0.03, 0.06, ((0.8, 0.8, 0.8), 0.3), 0.15, 'acier rectifié')
    alu_coule ((0.5, 0.5, 0.5), 0.5, 1, 0.08, 0.08, ((0.7, 0.7, 0.7), 0.3), 0.32, 'aluminium moulé')
- 11:35 lit `duo.png`
- 11:36 lit `fen_fus.png`
- 11:36 lit `b_plan.png`
- 11:38 **Verifier comment les ilots UV sont remis a l'echelle**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; sed -n 1,194p "$CO/atlas.py" | cut -c1-900
  ```
  → # -*- coding: utf-8 -*-
    """Rangement des ilots UV du moteur, de son entourage et du capot dans les atlas 4096 / 2048.
    Les pieces arrivent avec des UV en pouces ; les ilots identiques d'une meme piece (vis, colliers) sont empiles."""
    import math, time
    import bpy, bmesh
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from geo import IN, deplie, matiere
    from formes import repere, norme, A_S
    
    CELLULE = 400.0 # pouces par case de travail, avant rangement
    DENSITE = {"echappement_int": .55, "interieur_noir": .6} # finitions peu visibles : moins de pixels
    
    
    def coins(me):
     """Tableaux du maillage : sommet et UV de chaque coin, premier coin et nombre de coins par face, face de chaque coin."""
     n […] l[0], p.normal[2], -p.normal[1]]); P = co[list(p.vertices)]; c = P.mean(0); lu = [R.lit(q, R.vers(q, c)) for q in P]
     if max(x[3] for x in lu) < 1.6 and min(abs(float(n @ x[5])) for x in lu) > .6 and not any(x[2] != (1 if c[0] > 0 else -1) for x in lu if abs(c[0]) > .01):
     for li, x in zip(p.loop_indices, lu):
     uv[li] = (-x[2] * x[1] + 6000, x[0])
     ecrit_uv(me, uv)
- 11:38 **Relire l'assemblage des pieces**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cat "$CO/construire.py" | cut -c1-1200
  ```
  → # -*- coding: utf-8 -*-
    """Construit le fichier maitre d'une famille de pieces (variable FAMILLE), toutes les pieces dans l'etat de repos.
    blender --background --python construire.py -- <dossier de travail> [brut] [modules=peau,coffre,...] [nom=ens0.blend]
    brut : pas de rangement des UV ; matieres d'apercu, pour les controles de forme.
    module=<nom> dans=<dossier> : construit un seul module et le range dans <dossier> (mod_<nom>.blend et .json) ; plusieurs peuvent tourner ensemble.
    pieces=<dossier> : reprend les modules ainsi ranges au lieu de les reconstruire."""
    import sys, os, math, json, time, importlib
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import chemin, famille as  […] bpy.data.objects.get("ETIQUETTE_" + d["nom"].upper())], open(os.path.join(SORTIE, "decors.json"), "w", encoding="utf-8"))
    bpy.context.preferences.filepaths.save_version = 0
    f = os.path.join(SORTIE, OPT.get("nom", "ens0.blend" if BRUT else "ens1.blend")); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("enregistre", f, "en %.1f s" % (time.time() - T0))
- 11:39 **Relire les cotes communes de la roue**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; grep -n "PNEU\|ROUE\|ESSIEU\|FOURCHE\|RACCORD\|X_JAMBE" "$FD/cotes_aile.py" | cut -c1-600; grep -n "roue\|pneu\|PNEU\|ROUE" "$FD/pieces_aile_puits.py" "$FD/CAHIER.md" | cut -c1-300 | head -40; ls "$FD"; date
  ```
  → 299:X_JAMBE, A_JAMBE = 76.26, -161.08 # axe de la jambe, VERTICAL dans H [M] ; voie 3,874 m, bras 5,190 m [O] ; il passe par l'essieu et par le milieu du pneu
    300:Y_PEAU_JAMBE = y_bas(X_JAMBE, A_JAMBE) # peau d'intrados au droit de la jambe : les hauteurs de la jambe s'en deduisent
    302:Y_ESSIEU_POSE = Y_PEAU_JAMBE - 26.1; ESSIEU = P3(X_JAMBE, Y_ESSIEU_POSE - COURSE_POSE, A_JAMBE) # essieu avion pose [M] ; essieu au repos (detendu)
    305:R_PNEU, R_PNEU_CHARGE, L_PNEU = 8.80, 7.50, 5.60 # pneu 18 x 5,5 : rayon libre, rayon sous charge, largeur [O]
    306:PNEU = [(4.88, 2.10), (5.5, 2.45), (6.3, 2.74), (6.9, 2.78), (7.5, 2.70), (8.1, 2.48), (8.5, 2.10), (8.72, 1.50), (8.80, .80), (8.80, 0.0)] # profil : (rayon, demi-largeur), sans  […] ipement.py
    dessins_aile_jambe.py
    famille.py
    fiches
    mouv_aile_gauchissement.py
    mouv_aile_jambe.py
    mouv_aile_mecavolet.py
    pieces_aile_equipement.py
    pieces_aile_gauchissement.py
    pieces_aile_jambe.py
    pieces_aile_mecavolet.py
    pieces_aile_peau.py
    pieces_aile_puits.py
    pieces_aile_saumon.py
    pieces_aile_volet.py
    racine.npy
    references
    surface_aile.py
    Wed Dec 23 12:39:19 2026
