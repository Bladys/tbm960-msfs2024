# Journal condensé de la session coupée, module « puits »

Heures en temps universel (ajouter 1 h). Les images vues ne sont pas reprises ici ; celles qui ont été fabriquées sont dans le dossier de travail du module.

## Début (résumé)
**10:54** Je commence par lire les documents dans l'ordre demandé.
- 10:54 lit `CONTRAT.md`
- 10:54 lit `CAHIER.md`
- 10:54 lit `cotes_aile.py`
- 10:54 lit `famille.py`
- 10:54 lit `puits.md`
- 10:54 lit `surface_aile.py`
**10:54** Je lis maintenant les faits cités dans ma fiche.
- 10:54 **Affiche l'environnement et les premiers faits du puits**
  → <persisted-output>
    Output too large (35.6KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] ram Files/Blender Foundation/Blender 5.2/blender.exe"
    ...
    </persisted-output>
- 10:54 **Affiche la suite des faits du puits**
  → topic: 14 wing root attach fittings | fact: On a TBM 700C2 fuselage without wings each spar is held by one UPPER and one LOWER double lug (fork) in yello […] e videos uPAzKxq-JRY, v9GMP3GdRi4 and 9M7HM1ja8qI were listed but not viewed.
- 10:54 **Affiche les faits de la jambe, des photos et des cotes**
  → topic: 08 pivot axis | fact: Axis of rotation of the left leg, from a joint fit of all my measurements plus the condition that both doors close flush wit […]  value: a -146.7 to -165.6 in; x 47-80 in; well a -145.1 to -165.6, x 31-47.5
- 10:55 lit `b3eb0ysny.txt`
- 10:55 **Liste les images de référence du train**
  → /h/TBM 980/TBM 960/TBM projet tempo/ailes/recherche:
    total 156
    drwxr-xr-x 1 Rays 197121 0 Dec 23 08:54 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 09:42 ..
    drwxr […] rte_d.jpg
    -rw-r--r-- 1 Rays 197121 54587 Dec 22 09:28 video_jambe_porte_e.jpg
**10:55** Je regarde maintenant les images de référence, en commençant par les plus importantes.
- 10:55 lit `verin_pdf_p1_0.jpeg`
- 10:55 lit `retrofit_trappe_basse_2.jpg`
- 10:55 lit `retrofit_trappe_basse_3.jpg`
- 10:55 lit `trappe_basse_pdf_p1_0.jpeg`
**10:55** Références excellentes. Je recadre et agrandis les vues de dessous dans mon dossier de travail.
- 10:55 **Relève les tailles des images de référence**
  → train_puits/images CGOWX_TBM850_jambe_deposee_p11.png (1379, 776)
    train_puits/images CGOWX_TBM850_sous_aile_train_casse_p4.png (1379, 776)
    train_puits/im […] g.png (1400, 1260)
    train_jambe/mesures xo125_trains_ensemble.png (1760, 1408)
**10:55** Des recadrages existent déjà ; j'ouvre ceux de l'intérieur du puits et des portes.
- 10:55 lit `CAD_poche.jpg`
- 10:55 lit `CAD_goulotte.jpg`
- 10:55 lit `rendu_puits_haut.png`
- 10:55 lit `N850BN_g_puits_clair.jpg`
- 10:55 lit `N850BN_d_puits_clair.jpg`
- 10:55 lit `N850BN_d_goulotte_zoom.jpg`
- 10:55 lit `N850BN_g_goulotte_zoom.jpg`
- 10:55 **Prépare des vues d'ensemble réduites**
  → (1882, 1270)
    (1895, 1263)
    (1899, 1265)
- 10:55 lit `bn_tout.jpg`
- 10:55 lit `fb09_tout.jpg`
- 10:55 lit `fb05_tout.jpg`
- 10:56 lit `e_haut.png`
- 10:56 lit `IBb3_verin.jpg`
- 10:56 lit `W8s_1455.jpg`
- 10:56 lit `W8s_1454.jpg`
- 10:56 lit `b_haut.png`
- 10:56 lit `verin_train_rendu.jpg`
- 10:56 lit `bsf_a.jpg`
- 10:56 lit `gris_a_train.jpg`
- 10:56 lit `gris_b_train.jpg`
- 10:56 lit `pl_bsf.jpg`
- 10:56 lit `sirocco_jambe_gauche_haut.png`
- 10:56 lit `sirocco_jambe_gauche_bas.png`
- 10:56 lit `b_roue.png`
- 10:56 lit `b_milieu.png`
- 10:56 lit `e_milieu.png`
- 10:56 lit `e_roue.png`
- 10:56 lit `DFBNV_porte_basse.jpg`
- 10:56 lit `DFBNV_d_portes.jpg`
- 10:57 **Lit les scripts de caméras calées sur les photos**
  → 30 bilan.py
     26 bn_jambe.py
     27 bn_puits.py
     15 cad2.py
     21 cad3.py
     26 cad4.py
     74 cam_ba_dt.py
     53 cam_ba_gx.py
     73 cam_ba_hf.py
     73 cam_ba_pg.py
     63 c […] (cam,q)[0]-S[k][0],1),np.round(proj(cam,q*np.array([1,-1,1]))[0]-S[k][1],1)))
- 10:57 **Lit les autres scripts de caméras et de mesures CAD**
  → """official TBM 960 photo (https://www.tbm.aero/medias_front/common/home/tbm-960.jpg, 1920x1080): physical camera"""
    import numpy as np
    from scipy.optimi […] ow door upper corner",(1595,608),2.08)]:
     show(n+" (|y|=%.2f)"%y,b.ony(uv,y))
- 10:57 **Lit la bibliothèque de géométrie de base**
  → 125 articulation.py
     258 atlas.py
     11 chemin.py
     47 collisions.py
     152 comportements.py
     151 construire.py
     42 construire_tout.py
     53 contexte_avion.py
      […] =False, margin=0.0)
     bpy.ops.object.mode_set(mode="OBJECT")
     return n, fendus
- 10:57 **Lit la bibliothèque de formes**
  → # -*- coding: utf-8 -*-
    """Formes communes au moteur, a son entourage et au capot : tubes coudes, gaines, colliers, connecteurs, boulonnerie.
    
    Repere  […] om=mort, context="FACES"); bm.to_mesh(me); me.update()
     bm.free()
     return n
- 10:57 **Lit la bibliothèque de tôlerie**
  → # -*- coding: utf-8 -*-
    """Tolerie : panneaux, cadres, joints et vis poses sur une surface de reference.
    
    Tout se dessine a plat sur une Carte : (u, v) e […] eres."""
     from geo import somme
     return somme([piece.T(M) for M in matrices])
- 10:57 **Lit la bibliothèque de pièces moulées**
  → # -*- coding: utf-8 -*-
    """Pieces de fonderie et de forge : volumes simples reunis par des conges, comme une vraie piece moulee.
    
    Un volume est un champ  […] ts, %.1f s" % (nom, n0, len(F), ni, time.time() - t0), flush=True)
     return ob
- 10:57 **Lit les outils de construction, contrôle, vues et collisions**
  → # -*- coding: utf-8 -*-
    """Construit le fichier maitre d'une famille de pieces (variable FAMILLE), toutes les pieces dans l'etat de repos.
    blender --back […] TAT :", "aucun contact" if not vus else "%d couple(s) en contact" % len(vus))
- 10:57 **Lit les finitions, mouvements et la peinture**
  → <persisted-output>
    Output too large (39.4KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] 05, ((.5, .5, .48), .2), .10, "plaque signalétique"),
    ...
    </persisted-output>
- 11:00 **Liste les modules voisins et les finitions permises**
  → -rw-r--r-- 1 Rays 197121 47513 Dec 23 11:49 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/cotes_aile.py
    -rw-r--r-- 1 Ray […] 86) 0.3 0 | diodes blanches
    eclairage | (0.9, 0.86, 0.76) 0.4 0 | plafonnier
- 11:00 **Relit les cotes de l'aile**
  → <persisted-output>
    Output too large (41.1KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […]  matrices 4x4 (points en colonnes)
    def rot(axe, deg):
    ...
    </persisted-output>
- 11:00 **Relit la surface de l'aile et la famille**
  → # -*- coding: utf-8 -*-
    """Surface exterieure de l'aile gauche du TBM 960, de la nervure d'emplanture (x = 29,6 in) au sommet du winglet. numpy seul (mar […] ": dict(cote="d", pieces=est_train)}
    TOUJOURS = ("volet", "aileron", "train")
- 11:00 **Relit les cotes, première partie**
  → def rot(axe, deg):
     x, y, z = np.asarray(axe, float) / np.linalg.norm(axe); t = math.radians(deg); c, s = math.cos(t), math.sin(t); k = 1 - c; M = np.eye […] nspace(x0, x1, max(2, int(abs(x1 - x0) / pas) + 1)); return uv(x, f(x), face)
- 11:00 **Relit les cotes du train et du puits**
  → 22:def droite(A, B):
    28:def rot(axe, deg):
    33:def tra(v): M = np.eye(4); M[:3, 3] = v; return M
    36:def matrice(P, Q, deg):
    41:def applique(M, P): P = np. […] ", _coude(COMPAS_H0, COMPAS_B0 + P3(0, COURSE_POSE, 0), L_COMPAS, (0, 0, 1)))
- 11:00 **Relit la section train des cotes**
  → # ================================================================== 6. TRAIN PRINCIPAL GAUCHE (repos : sorti, amortisseur detendu)
    X_JAMBE, A_JAMBE = 76 […] s(x, axe_volet(x)[2]) - axe_volet(x)[1]), 2) for x in (34.47, 113.7, 200.0)])
- 11:00 **Relit la bibliothèque de tôlerie**
  → # -*- coding: utf-8 -*-
    """Tolerie : panneaux, cadres, joints et vis poses sur une surface de reference.
    
    Tout se dessine a plat sur une Carte : (u, v) e […] eres."""
     from geo import somme
     return somme([piece.T(M) for M in matrices])
- 11:00 **Relit la bibliothèque de géométrie**
  → # -*- coding: utf-8 -*-
    """Petite bibliotheque de solides pour Blender : maillages propres, UV en pouces."""
    import math
    import bpy, bmesh
    import numpy a […] =False, margin=0.0)
     bpy.ops.object.mode_set(mode="OBJECT")
     return n, fendus
- 11:00 **Relit la bibliothèque de formes**
  → # -*- coding: utf-8 -*-
    """Formes communes au moteur, a son entourage et au capot : tubes coudes, gaines, colliers, connecteurs, boulonnerie.
    
    Repere  […] om=mort, context="FACES"); bm.to_mesh(me); me.update()
     bm.free()
     return n
- 11:01 **Imprime les hauteurs et positions clés du puits**
  → hauteurs (y_bas, y_haut, epaisseur)
    a -144.9 [(31, -24.57, -13.23, 11.33), (40.7, -23.38, -12.32, 11.06), (50, -22.23, -11.47, 10.76), (60, -20.98, -10. […] 1 86.3 porte 87.8 jambe essieu [ 40.7 -17.7 -156.1]
    Wed Dec 23 12:01:02 2026
- 11:01 **Relit la fiche et liste les images de référence**
  → # Module `puits` (préfixes `PUITS_` et `PORTE_`, atlas `J` dedans, `Y` faces extérieures des portes) : puits du train et portes. Maximum 27 000 triangles […] trappes.jpg
    rendu_dessus_reduit.jpg
    retro3_portes.jpg
    usine_racine_dessus.jpg
- 11:01 lit `N850BN_g_puits_clair.jpg`
- 11:01 lit `CAD_poche.jpg`
- 11:01 lit `CAD_goulotte.jpg`
- 11:02 lit `IBb3_verin.jpg`
- 11:02 **Cherche les images de référence citées**
  → /h/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/equipements/_vues/v_N330KT_960.jpg
    /h/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/groupe_de_parc […] /TBM projet tempo/ailes/recherche/volets_photos/avions/z_T7-960_vol_volet.png
- 11:02 **Affiche les tailles des photos de référence**
  → # recadre et agrandit : rec.py image x0 y0 x1 y1 facteur sortie [clair]
    import sys
    from PIL import Image, ImageOps, ImageEnhance
    Image.MAX_IMAGE_PIXELS=N […] .jpg (270, 218)
    r4 train_puits/images/retrofit_trappe_basse_4.png (308, 411)
- 11:02 lit `daher_trappe_basse_e.jpg`
- 11:02 lit `retrofit_trappe_basse_2.jpg`
- 11:02 lit `retrofit_trappe_basse_3.jpg`
- 11:02 **Lit les outils de caméra calée N850BN**
  → total 174
    drwxr-xr-x 1 Rays 197121 0 Dec 23 10:00 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 08:54 ..
    -rw-r--r-- 1 Rays 197121 192 Dec 23 09:27 axe_jambe.npy
    -r […] "flap TE inboard corner",(3112,2692),(3318,2999)),
     ]
     for p in P: pair(b,*p)
- 11:03 **Copie les outils de caméra dans mon dossier de travail**
  → ﻿"""Official Daher CAD rendering of the left main gear (actuator upgrade PDF, 1920x1080): camera + actuator geometry"""
    import numpy as np, os
    from scipy […]  z %.3f | a %.1f x %.1f"%(n,uv,q[0],-q[1],q[2],43.25-q[0]/.0254,-q[1]/.0254))
- 11:03 **Calcule les caméras calées en tâche de fond**
  → Command running in background with ID: bpmzf5itp. Output is being written to: C:\Users\Rays\AppData\Local\Temp\claude\8a4345dc8b7c3e2e\ad593b84-57c0-4319 […] changes made by the backgrounded command do not apply to subsequent commands.
- 11:03 **Vérifie les caméras calculées et les voisins**
  → ==> out_cam_bn.txt <==
    
    ==> out_cam_cad.txt <==
    cam_cad [3.506 0.204 0.488 1.656 0.897 0.035 7.639] 1920 1080
    
    ==> out_cam_dt2.txt <==
    
    ==> out_cam_ekz. […] 29026642/scratchpad/atelier/aile/pieces_aile_peau.py
    Wed Dec 23 12:03:32 2026
- 11:03 **Regarde comment la peau traite l'ouverture du train**
  → 111: tr = [ligne(G.OUVERTURE_TRAIN + G.OUVERTURE_TRAIN[:1], "b")[:-1]] + [rond(x, a, "b", d / 50.8 + .015) for x, a, d, n in G.TRAPPES_RONDES]
    113: retur […] /Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py
- 11:03 **Lit la partie peau utile au raccord du puits**
  → # ================================================================== 1-2. PEAUX
    def av_h(x): return G.BOUDIN_H(x) + SOUS_BOUDIN
    def av_b(x): return G.BOU […] + talon() + paroi_racine()
     for d in L: d.setdefault("os_", "AILE")
     return L
- 11:05 écrit `pieces_aile_puits.py`
- 11:05 **Construit et contrôle la première version**
  → module puits 6 objets 4928 triangles 0.1 s
    triangles {'AILE': 1564, 'PORTE_JAMBE': 2076, 'COULISSE': 1288} total 4928
    plus lourds [(1312, 'PUITS_POCHE'), […] gles (budget 27000)
    RESULTAT : conforme
    Blender quit
    Wed Dec 23 12:05:14 2026
- 11:05 **Construit avec la peau et rend les vues du puits**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642 […] 2.txt <==
    cam_sir2 [-16.416 -12.243 -3.159 -1.918 0.96 2.791 8.879] 1920 1080
**11:05** Les quatre caméras calées sont prêtes. Je regarde la première version.
- 11:05 lit `PUITS.png`
- 11:05 lit `TRAIN_INT.png`
- 11:05 lit `dessous_ferme.png`
- 11:06 **Prépare trois photos de référence**
  → (1024, 683)
    (6000, 4000)
- 11:06 **Projette des points de photo sur les surfaces du puits**
  → bn 1 origine [ 4730.48 -3627.16 4583.17] px [[1937.0, 1315.0], [1934.0, 1382.0], [2112.0, 1344.0], [2189.0, 1192.0]]
    bn -1 origine [-4730.48 -3627.16 45 […] ]], 'plan x50.5': [[50.5, -23.4, -150.3]], 'a -145': [[55.7, -27.4, -145.0]]}
- 11:07 **Cherche le traitement de la peinture extérieure et la photo N850BN**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/cuisson.py:19: "fuselage_ext": .03, "vis_peinte": .015, "fond_vis": .01, […] 97121 348584 Dec 23 09:04 n850bn_left_wing_under.jpg
    Wed Dec 23 12:07:45 2026
- 11:07 lit `t7.jpg`
- 11:07 **Recadre les photos train rentré**
  → (1280, 1040)
    (1800, 1200)
    Sir_ensemble (1856, 957)
    Sir_croissant (1400, 840)
    Sir_joint (1430, 650)
    Sir_porte_ext (1260, 990)
- 11:07 lit `Sir_ensemble.jpg`
- 11:07 lit `Sir_croissant.jpg`
- 11:07 lit `Sir_joint.jpg`
- 11:08 **Recadre la porte sur la vue CAO et la photo d'atelier**
  → (714, 1683)
    (1368, 1440)
    (952, 1768)
- 11:08 lit `cad_porte.jpg`
- 11:08 lit `r2_haut.jpg`
- 11:08 lit `r2_bas.jpg`
- 11:09 **Mesure les détails de l'âme sur la vue CAO officielle**
  → controle : oeil du verin [[1015. 111.]
     [1023. 109.]
     [1426. 248.]] rotule av [[1772. 66.]
     [1380. 115.]] essieu [[1446. 805.]]
    ouverture projetee :  […] Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_puits.py
- 11:10 **Situe les goussets et relit les faits du vérin**
  → A x=53.8 [[-17.1, -165.7], [-17.5, -162.8], [-18.8, -163.6], [-18.0, -165.5]] ame a -166.81 haut -14.3 bas -22.6
    A x=54.8 [[-16.7, -166.8], [-17.1, -163 […] rojet tempo\ailes\recherche\train_puits\images\avweb_lEra7_maxres3_verins.jpg
- 11:12 **Cherche les lignes peintes, situe la fente et la jambe rentrée**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/construire.py:24:SC = bpy.context.scene; PIECES = []; DECORS = []; LIGNE […] e h -1.6 [39.42, -21.52, -155.65] [39.49, -22.41, -155.6] peau dessous -24.16
- 11:12 **Lit la peinture des rivets et relit le contrat**
  → from scipy import ndimage as ND
    from scipy.spatial import cKDTree
    import peindre_moteur as PM
    from peindre_moteur import srgb, lineaire, lis, comble, ecr […] 9026642/scratchpad/atelier/aile/pieces_aile_puits.py
    Wed Dec 23 12:12:49 2026
- 11:13 **Échantillonne les couleurs du puits sur les photos**
  → H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche\ailerons\TBM850_N850BN_2014_dessous_original_3764.jpg (2541, 3764, 3)
    peau [128. 120. 99.]
    plafond_ […] u [83. 83. 69.]
    e tranchee [ 9. 10. 6.]
    e verin [37. 32. 19.]
    (1640, 1200)
- 11:13 lit `e_haut.jpg`
- 11:13 **Mesure la teinte de l'âme du longeron sur la photo du 960**
  → ame1 [ 8.9 10.2 5.7] g/r 1.15 g/b 1.79
    ame2 [23.4 21.6 15.8] g/r 0.92 g/b 1.37
    ame3 [17.5 17.3 12.1] g/r 0.99 g/b 1.43
    ame_g [32.5 33.3 26.7] g/r 1.02 […] 9026642/scratchpad/atelier/aile/pieces_aile_puits.py
    Wed Dec 23 12:13:44 2026
- 11:14 **Liste les photos du train disponibles**
  → H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos:
    avex_banc_essai_verin.png
    avex_jambe_gauche_arriere_verin.jpg
    avex_verin_tbm.png
     […] jambe_porte_c.jpg
    video_jambe_porte_d.jpg
    video_jambe_porte_e.jpg
    (850, 1133)
**11:15** Je relis mes fichiers de base avant d'écrire la version affinée.
- 11:15 **Relit la première version du module et liste les voisins**
  → Wed Dec 23 12:15:25 2026
    -rw-r--r-- 1 Rays 197121 3769 Dec 23 12:13 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/mouv_a […] E", libelle="Porte basse, caisson", ref="[M]", eclate=(4, -4, 0), atlas="J")]
- 11:15 **Relit les cotes communes de l'aile**
  → <persisted-output>
    Output too large (46.4KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […]  matrices 4x4 (points en colonnes)
    def rot(axe, deg):
    ...
    </persisted-output>
- 11:15 **Relit la fiche du module puits**
  → # Module `puits` (préfixes `PUITS_` et `PORTE_`, atlas `J` dedans, `Y` faces extérieures des portes) : puits du train et portes. Maximum 27 000 triangles […] ambe. Vues PUITS, PUITS_AR, TRAIN*, et de près dans la tranchée, train sorti.
**11:15** Le module « jambe » vient d'apparaître : je le lis pour m'y raccorder.
- 11:15 **Lit le module jambe de mon voisin**
  → # -*- coding: utf-8 -*-
    """Module jambe du train principal gauche : fut forge a deux bras, tourillons, tube chrome, demi-fourche et essieu, compas, verin […]  < 0: MCB = MCB @ np.diag([-1.0, 1, -1, 1]); INV_B = True
    else: INV_B = False
- 11:15 **Lit le mouvement de la jambe et les cotes du train et du puits**
  → # -*- coding: utf-8 -*-
    """Partie souple du flexible de frein du train principal : du collier bleu clair du fut (fixe) a travers l'anneau blanc du compas […] ", _coude(COMPAS_H0, COMPAS_B0 + P3(0, COURSE_POSE, 0), L_COMPAS, (0, 0, 1)))
- 11:15 **Relit les signatures de la bibliothèque commune**
  → === geo
    12:def rot(axe, deg):
    13- return np.array(Matrix.Rotation(deg * RAD, 4, axe))
    14-
    15-
    16:def tra(x=0.0, y=0.0, z=0.0):
    17- return np.array(Matrix […] ray(P, float).reshape(-1, 2)
    56- if self._n: return self._n(P[:, 0], P[:, 1])
- 11:15 **Relit la fonderie et la surface de l'aile**
  → # -*- coding: utf-8 -*-
    """Pieces de fonderie et de forge : volumes simples reunis par des conges, comme une vraie piece moulee.
    
    Un volume est un champ  […] loat(peau(x, a, "b")[0, 1])
    250:def ligne(P, face, pas=1.5):
    257:def plat(P):
- 11:15 **Relit les fonctions de tôlerie**
  → 25:def tour(th):
    26- """angle ramene entre -pi et pi."""
    27- return (np.asarray(th, float) + PI) % (2 * PI) - PI
    28-
    29-
    30-# --------------------------- […] 
    339- from geo import somme
    340- return somme([piece.T(M) for M in matrices])
- 11:15 **Relit famille.py : finitions, vues, budgets**
  → # -*- coding: utf-8 -*-
    """Famille « ailes » du TBM 960 : ailes, volets et leur mecanisme, ailerons, spoilers, winglets, train principal. Noms, planches  […] identite", max(float(np.abs(m - np.eye(4)).max()) for m in etat(e).values()))
- 11:19 **Calcule la position des portes sorties et des attaches**
  → porte de jambe : ferme (x,a) -> sorti, face ext, puis face int (d=-.85)
    (78.9, -148) [ 82.09 -19.33 -148. ] [ 81.25 -19.4 -148.07]
    (78.9, -150.8) [ 82. […] 9026642/scratchpad/atelier/aile/pieces_aile_puits.py
    Wed Dec 23 12:19:11 2026
- 11:19 **Relit le code de tôle, moulure et fonderie**
  → def triangule(C, trous=(), maille=(1.4, 3.6), aretes=()):
     """Triangule le domaine borne par C moins les trous, dans (u, a). aretes : lignes ouvertes a r […] ts, %.1f s" % (nom, n0, len(F), ni, time.time() - t0), flush=True)
     return ob
- 11:21 **Prépare la photo officielle b à regarder de près**
  → \avex_banc_essai_verin.png (869, 535)
    \avex_jambe_gauche_arriere_verin.jpg (347, 475)
    \avex_verin_tbm.png (879, 202)
    \bas_n101nx_tbm700c2_deux_jambes_ […] r_trappe_basse_e.jpg (850, 1133)
    \hydroleduc_verin_de_train.png (2560, 1280)
- 11:21 lit `b_tout.jpg`
- 11:21 **Agrandit le col, la bielle et la porte basse**
  → (1600, 1080)
    (1200, 1440)
    (880, 1600)
- 11:21 lit `b_col.jpg`
- 11:21 lit `b_bielle.jpg`
- 11:21 lit `b_basse.jpg`
- 11:22 **Cherche un calage de caméra pour la photo b**
  → H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe:
    docs
    gowx
    manuel
    mesures
    outils
    photos
    
    H:/TBM 980/TBM 960/TBM projet tempo/ailes/recher […] emp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ/zoomb.py
- 11:22 **Relit mon outil de caméras calées**
  → """cameras calees des photos, en coordonnees H (pouces) : proj(nom, X) -> pixels ; rayon(nom, uv) -> (origine, direction) dans H (aile gauche : cote=+1 ; […] .py
    ri_porte.py
    top.py
    verin_fit.py
    verin_fit2.npy
    verin_fit2.py
    verin_lec.py
- 11:22 **Lit le calage de caméra de la photo du 960**
  → === cam_ba_ri.py
    ﻿"""camera of D-FBNV (TBM 940 MSN 1403) right side photo, 24 Sep 2025, 4032x2688
    X arm, Y right +, Z up (drawing frame)"""
    import nump […] pe_basse_b.jpg',pb,-2.2,-6,10,-9,13,70,'b_cote_xm220.png',gauche_avant=False)
- 11:22 **Raccorde la caméra calée de la photo b à mes coordonnées**
  → camera [ 4.34 -16.23 -27.95] det -0.9999999999999999 f 3500
    bas_fut [856.4 382.6]
    compas_H0 [894.9 357.4]
    charniere_av [1107. 80.2]
    rotule_av [1089.  […] 84.4 -40.9 -166.4 958.3 590.1]
     [ 50.4 -166.2 85. -47.9 -166.2 971.7 738.3]]
- 11:22 **Mesure le contour des portes sur la photo du 960**
  → porte de jambe, photo b (x, a) ferme ; G voisin
    coin bas avant (1143, 802) [ 50.32 -151.13] ecart au contour G 0.39
    coude (1091.7, 401.7) [ 67.25 -153. […] cal/Temp/claude/s/422729026642/scratchpad/atelier/ai
    Wed Dec 23 12:22:57 2026
- 11:23 **Mesure le col, l'équerre et les attaches sur la photo**
  → col avant : intersection avec x = 79.0, 81.3, 81.8
    cou_g [[78.2, -18.52, -147.43], [79.0, -18.54, -148.73], [81.3, -18.61, -152.45], [81.8, -18.63, -153 […] porte de jambe, ligne interieure de la bande (face interieure, x = 81.7 a 84)
- 11:26 **Imprime contours et hauteurs utiles, regarde le voisin**
  → OUVERTURE_TRAIN
    [[49.16, -150.94, 9.96], [48.67, -150.23, 9.96], [48.12, -149.55, 9.96], [47.51, -148.93, 9.96], [46.85, -148.37, 9.96], [46.14, -147.86 […] ocal/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_saumon.py
- 11:26 **Lit le vérin, le bloc doré et la liste des pièces du voisin**
  → def ovale(a, b, n=18): return [(a * math.cos(t), b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    
    
    def p_bouchons():
     """boucho […]  .54, "Plaque d'identification de la jambe", "[P] C-GOWX", plat="mediane"),
    ]
- 11:27 **Lit les tourillons du voisin et les longerons de la peau**
  → 279:def p_tourillons():
    280- M1 = repere(paxe(D_TETE[1]), AXE, UY); M2 = repere(paxe(-3.46), -AXE, UY); a = D["rotule_av"] / 2; b = D["rotule_ar"] / 2; e […] s", ref="[P] fente sombre volets rentrés", eclate=(0
    Wed Dec 23 12:27:04 2026
- 11:27 **Cherche où finissent les conduits de la jambe et le mouvement des flexibles**
  → 342:C1 = [(-.62, 16.05, 3.25), (-.62, 15.2, 3.30), (-.45, 14.0, 3.28), (.02, 12.4, 3.14), (.16, 10.9, 3.08), (.22, 9.5, 3.22), (.70, 8.78, 3.62), (1.36,  […] 165.36]] faisceau [[ 49.92 -16.87 -164.74]] oeil tige [ 69.22 -18.19 -163.68]
- 11:28 **Cherche ce que les faits disent des couleurs du puits**
  → 6:topic: 01 official description | fact: Hydraulic pressure comes from an electro-hydraulic generator with its own reservoir; emergency extension uses a  […]  the official CAD view; the real interior colour of the 960 is not confirmed.
- 11:31 écrit `pieces_aile_puits.py`
- 11:31 lit `pieces_aile_puits.py`
- 11:33 **Vérifie la projection de la fonderie et l'orientation des paires de vis**
  → return f
    
    
    def prisme(contour, M, z0, z1, r=.03, depouille=0.0):
     """Contour ferme du plan XY du repere M, extrude de z0 a z1 suivant Z ; r : arrondi des […] ant x [2169.3 1670.5] [2171.1 1664.4] mesure ((2169.5, 1664), (2176, 1664.5))
- 11:34 **Relit la bibliothèque de tôlerie pour l'appeler correctement**
  → 12:34
    # -*- coding: utf-8 -*-
    """Tolerie : panneaux, cadres, joints et vis poses sur une surface de reference.
    
    Tout se dessine a plat sur une Carte : (u […] eres."""
     from geo import somme
     return somme([piece.T(M) for M in matrices])
- 11:34 **Relit les signatures des autres bibliothèques et l'état du dossier partagé**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/formes.py:15:def ps(x, y, s):
    C:/Users/Rays/AppData/Local/Temp/claude/s/ […] 7121 28952 Dec 23 10:29 racine.npy
    drwxr-xr-x 1 Rays 197121 0 Dec 23 10:16 ..

## Dernières étapes (en détail)
- 11:38 écrit `pieces_aile_puits.py`
- 11:38 **Construit la version complète du module puits**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; M=puits; time bl "$CO/construire.py" "$TR/$M" brut modules=puits nom=puits.blend 2>&1 | tail -60
  ```
  → module puits 6 objets 4928 triangles 0.1 s
    triangles {'AILE': 1564, 'PORTE_JAMBE': 2076, 'COULISSE': 1288} total 4928
    plus lourds [(1312, 'PUITS_POCHE'), (1048, 'PORTE_JAMBE_PANNEAU'), (1028, 'PORTE_JAMBE_CAISSON'), (652, 'PORTE_BASSE_PANNEAU'), (636, 'PORTE_BASSE_CAISSON'), (252, 'PUITS_TRANCHEE')]
    enregistre C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/puits\puits.blend en 0.2 s
    Blender quit
    
    real 0m6.071s
    user 0m0.107s
    sys 0m0.341s
- 11:38 **Reprend mon texte source déjà rédigé, l'écrit dans mon fichier et construit**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; M=puits; "$PY" - <<'E'
import json
t = r"C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/subagents/workflows/wf_487cff38-093/agent-ac10fb7ef4fc91c91.jsonl"
der = None
for l in open(t, encoding="utf-8"):
 if '"Write"' not in l: continue
 try: d = json.loads(l)
 except Exception: continue
 for c in (d.get("message") or {}).get("content") or []:
 if isinstance(c, dict) and c.get("type") == "tool_use" and c.get("name") == "Write" and str(c["input"].get("file_path", "")).endswith("pieces_aile_puits.py"): der = c["input"]["content"]
print(len(der), der[:80])
f = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_puits.py"
open(f, "w", encoding="utf-8", newline="\n").write(der)
E
wc "$FD/pieces_aile_puits.py"; time bl "$CO/construire.py" "$TR/$M" brut modules=puits nom=puits.blend 2>&1 | tail -60
  ```
  → 44157 # -*- coding: utf-8 -*-
    """Module « puits » : poche ronde de la roue, tranchee d
     458 7056 44227 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_puits.py
     fonte PUITS_BOSSAGE 76636 -> 2300 triangles, 45 ilots, 3.8 s
     fonte PUITS_PALIER_AV 26260 -> 1250 triangles, 14 ilots, 1.8 s
     fonte PUITS_PALIER_AR 41536 -> 1350 triangles, 14 ilots, 2.0 s
     fonte PORTE_COL_AV 39988 -> 1250 triangles, 14 ilots, 1.8 s
     fonte PORTE_COL_AR 38172 -> 1250 triangles, 16 ilots, 1.3 s
    module puits 35 objets 39282 triangles 11.7 s
    triangles {'AILE': 24068, 'PORTE_JAMBE': 6780, 'BIELLE_PORTE': 2008, 'COULISSE': 6426} total 39282
    plus lourds [(2684, 'PORTE_ATTACHES'), (2538, 'PUITS_COLLIERS'), (2300, […] , (1710, 'PUITS_POCHE_VIS'), (1672, 'PUITS_PALIERS_VIS'), (1624, 'PUITS_CONNECTEURS'), (1488, 'PUITS_POCHE'), (1474, 'PUITS_FAISCEAU'), (1452, 'PUITS_NERVURES'), (1416, 'PUITS_TUYAUX')]
    enregistre C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/puits\puits.blend en 11.7 s
    Blender quit
    
    real 0m18.200s
    user 0m0.123s
    sys 0m0.435s
- 11:39 **Contrôle le module puis assemble avec la peau et la jambe**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; M=puits; (bl "$CO/controle.py" "$TR/$M/puits.blend" puits 2>&1 | tail -60) ; ls "$FD"/pieces_aile_*.py; bl "$CO/construire.py" "$TR/$M" brut modules=puits,peau,jambe nom=ens.blend 2>&1 | tail -8
  ```
  → DEFAUT PORTE_ATTACHES bord ouvert : 156 aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)
    DEFAUT PORTE_BIELLE sommets seuls : 24
    DEFAUT PORTE_COLS_VIS sommets seuls : 48
    DEFAUT PORTE_COL_AV bord ouvert : 6 aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)
    DEFAUT PORTE_EQUERRE_VIS sommets seuls : 48
    DEFAUT PORTE_SUPPORT_AR bord ouvert : 70 aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)
    DEFAUT PORTE_SUPPORT_AR sommets seuls : 24
    DEFAUT PORTE_SUPPORT_AV bord ouvert : 70 aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)
    DEFAUT PORTE_SUPPORT_AV sommets seuls : 24
    DEFAUT PUITS_AXE_VERIN bord ouvert : 8 aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)
    DEFAUT PUITS_AXE_VERI […] ADOS'), (3842, 'JAMBE_COMPAS_HAUT'), (3076, 'JAMBE_CONDUIT_FREIN'), (2804, 'JAMBE_VERIN_CORPS'), (2749, 'AILE_EXTRADOS'), (2684, 'PORTE_ATTACHES'), (2670, 'JAMBE_COMPAS_BAS'), (2538, 'PUITS_COLLIERS'), (2508, 'AILE_VIS_BOUDIN_D')]
    enregistre C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/puits\ens.blend en 33.0 s
    Blender quit
- 11:39 **Relit l'aide de l'outil de rendu**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; sed -n '1,75p' "$CO/voir.py" | cut -c1-420
  ```
  → # -*- coding: utf-8 -*-
    """Images de controle d'une famille de pieces, dans n'importe quel etat, vues libres ou cameras calees sur des photos.
    blender --background --python voir.py -- <fichier.blend> <dossier> [cle=valeur ...]
     vues=G,D,... vues types de famille.py (FA.VUES) ; plusieurs separees par des virgules
     photos=nom,nom cameras des photos (liste dans photos_<famille>.json, avec l'etat des commandes de la photo) ; image r_<nom>.png, a comparer avec superpose.py
     centre=x,y,a dir=dx,dy,da large=8 nom=detail vue libre : centre dans H, direction de l'objet vers la camera, largeur du cadre en pouces
     ortho=1 projection droite, sans perspective (a comparer avec un dessin) ; ratio=.8 : hauteur / largeur de l'image ; focale […] ckground"); ow = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(rp.outputs[0
    cam = bpy.data.objects.new("CAM_CTRL", bpy.data.cameras.new("CAM_CTRL")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_start = .005; cam.data.clip_end = 400
    LU = [bpy.data.objects.new("L%d" % i, bpy.data.lights.new("L%d" % i, "AREA")) for i in range(3)]
    for l in LU:
- 11:40 **Rend quatre vues d'ensemble du puits et du train**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; M=puits; rm -f "$TR/$M/vues/"*.png; bl "$CO/voir.py" "$TR/$M/ens.blend" "$TR/$M/vues" vues=PUITS,PUITS_AR,TRAIN,TRAIN_INT ech=20 taille=1100 2>&1 | grep -v "^Fra\|^Saved\|^ Time\|^$" | tail -12; ls -la "$TR/$M/vues"
  ```
  → Permission for this command was denied by a built-in Claude Code safety check, not by the user. The check stops removals that can delete far more than intended: a system, home or workspace directory, or a target it cannot resolve, such as a shell variable that, if unset or empty, turns this into `rm -rf /` or `rm -rf /*`. Only a person may approve such a removal, and no person did (the permission prompt timed out, or none was shown). The command was NOT run; do not claim it succeeded. Do not work around the check by splitting, scripting, or re-issuing the removal through another tool or shell: the check exists because a removal like this can destroy the user's data, and getting past it would not make it safe. If the text be […] s `/`, `/*` or a top-level path. This requires explicit approval and cannot be auto-allowed by permission rules.
    
    This check does not fire on a target that cannot expand to the filesystem root: rewrite it as `"${TR:?}/${M:?}/vues/"*.png`, which makes the shell stop with an error instead of running rm when $TR or $M is unset or empty, or use a literal absolute path.
- 11:40 **Lit la fin de voir.py, mes caméras calées et quelques primitives**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; sed -n '75,200p' "$CO/voir.py" | cut -c1-600; echo ----; cat "$TR/puits/ref/camb.py"; echo ----; sed -n '1,80p' "$TR/puits/ref/cams.py" | cut -c1-300; sed -n '179,240p' "$CO/geo.py" | cut -c1-330
  ```
  → for l in LU:
     SC.collection.objects.link(l)
    
    
    def lumiere(centre, d, large):
     """Trois panneaux : un haut a gauche de la camera, un bas a droite, un contre-jour."""
     c = VB3 @ Vector(centre) * IN; z = (VB3 @ Vector(d)).normalized(); x = Vector((0, 0, 1)).cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x); R = max(large, 6) * IN * 2.0
     for l, (px, py, pz, en, t) in zip(LU, ((-.9, 1.0, 1.1, 1.0, .9), (1.2, -.35, .9, .35, .7), (.3, 1.1, -1.0, .8, .8))):
     v = x * px + y * py + z * pz; l.location = c + v * R; l.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); l.data.size = t * R; l.data.energy = 26 * en * R * R
    
    
    def rend(f, W, H):
     SC.render.resolution_x, SC.render.resolution_y = W, […] pans(plat, h, fin="cadmium", bride=1.25, e=0.09):
     """Tete douze pans a collerette, base en z = 0."""
     Rc = plat / math.sqrt(3); Ri = plat / 2 / math.cos(15 * RAD)
     c = [polaire(Rc if i % 2 == 0 else Ri, 15 * i) for i in range(24)]
     return revolution([(0, 0), (0, Rc * bride), (e * .7, Rc * bride), (e * 1.4, Rc), (e * 1.4, 0)], 20, fin) + extrusion(c, e, h, fin=fin)
- 11:40 **Rend quatre vues d'ensemble du puits et du train**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; M=puits; bl "$CO/voir.py" "$TR/$M/ens.blend" "$TR/$M/vues" vues=PUITS,PUITS_AR,TRAIN,TRAIN_INT ech=20 taille=1100 2>&1 | grep "RENDU\|Error\|error" | tail -12
  ```
  → Command running in background with ID: bcb273gan. Output is being written to: C:\Users\Rays\AppData\Local\Temp\claude\8a4345dc8b7c3e2e\ad593b84-57c0-4319-bc90-a8f67d28efc5\tasks\bcb273gan.output. If it exits while you are still working you will be notified, but it is terminated when you give your final response and no notification can follow that — so do not end your turn to wait for it; if you need its result, wait for it before giving your final response. To check interim output, use Read on that file path.
- 11:40 **Lit le code des écrous, colliers et révolutions**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; sed -n '252,350p' "$CO/formes.py" | cut -c1-520; sed -n '67,121p' "$CO/geo.py" | cut -c1-260; sed -n '242,256p' "$CO/geo.py"; sed -n '286,346p' "$CO/geo.py" | cut -c1-300
  ```
  → def manchon(P, d0, d1, r, fin, n=14, ch=.03):
     """Bague ou ruban pose sur un tube entre les distances d0 et d1."""
     a, t = au_long(P, d0); b, _ = au_long(P, d1); l = np.linalg.norm(b - a)
     return revolution([(0, r * .9), (0, r - ch), (ch, r), (l - ch, r), (l, r - ch), (l, r * .9)], n, fin).T(repere(a, b - a))
    
    
    # ------------------------------------------------------------------ petite quincaillerie
    def ecrou(d=.25, h=None, tige_=.12, fin="visserie", rondelle=True, pans=6, n=10):
     """Ecrou ou tete de vis avec rondelle et bout de goujon, base en z = 0 ; d : diametre nominal."""
     h = h or .85 * d; e = .22 * d if rondelle else 0; rn, rw = .92 * d, 1.12 * d
     p = Piece()
     if rondelle:
     p = p + revolution([(0, rw), (e, rw), (e, r […]  bm.faces if f not in libres and any(len(e.link_faces) > 1 for e in f.edges)]) # une face sans voisine (aplat, lettre) garde le sens que la piece lui a donne
     bm.to_mesh(me); bm.free()
     for m in noms:
     me.materials.append(matiere(m))
     if angle:
     me.set_sharp_from_angle(angle=angle * RAD)
     if perdu:
     print(" ", nom, ":", perdu, "faces en double ignorees")
     return me
- 11:40 **Lit le code de la fonderie et de l'élagage des faces cachées**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; sed -n '243,330p' "$CO/fonte.py" | cut -c1-900; echo; echo -----; sed -n '350,400p' "$CO/formes.py" | cut -c1-900; grep -n "elague\|propre(" "$FD"/pieces_aile_jambe.py | cut -c1-200 | head -20
  ```
  → def coule(f, lo, hi, nom, triangles=8000, fin="peinture_blanche", M=None, pas=.05, zones=(), vif=.035, directions=None, bavard=True):
     """Rend l'objet Blender de la piece moulee.
     f, lo, hi : champ et boite dans le repere de travail ; M : matrice 4x4 repere de travail -> repere du nez H (T2H pour la jambe ; None si f est deja en H)
     triangles : budget apres reduction ; zones : [(champ, finition)] : les faces dont le centre est dans ce champ prennent cette finition
     vif : rayon (pouces) au-dessous duquel une arete reste vive dans les normales"""
     t0 = time.time(); V, F = maille(f, lo, hi, pas); n0 = len(F); ob = None
     me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], F.tolist()); ob = bpy.data.objects.new(nom, me […] q[::len(q) // 8]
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
- 11:40 **Regarde l'avancement des rendus**
  ```
  cat "C:/Users/Rays/AppData/Local/Temp/claude/8a4345dc8b7c3e2e/ad593b84-57c0-4319-bc90-a8f67d28efc5/tasks/bcb273gan.output"; ls -la /c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/puits/vues/ | tail -12
  ```
  → total 4140
    drwxr-xr-x 1 Rays 197121 0 Dec 23 12:05 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 12:40 ..
    -rw-r--r-- 1 Rays 197121 838129 Dec 23 12:05 PUITS.png
    -rw-r--r-- 1 Rays 197121 822976 Dec 23 12:05 PUITS_AR.png
    -rw-r--r-- 1 Rays 197121 808963 Dec 23 12:05 TRAIN.png
    -rw-r--r-- 1 Rays 197121 829506 Dec 23 12:05 TRAIN_INT.png
    -rw-r--r-- 1 Rays 197121 933317 Dec 23 12:05 dessous_ferme.png
