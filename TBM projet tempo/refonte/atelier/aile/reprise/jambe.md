# Journal condensé de la session coupée, module « jambe »

Heures en temps universel (ajouter 1 h). Les images vues ne sont pas reprises ici ; celles qui ont été fabriquées sont dans le dossier de travail du module.

## Début (résumé)
**10:54** Je commence par lire les fichiers demandés, dans l'ordre.
- 10:54 lit `CONTRAT.md`
- 10:54 lit `CAHIER.md`
- 10:54 lit `cotes_aile.py`
- 10:54 lit `surface_aile.py`
- 10:54 lit `famille.py`
- 10:54 lit `jambe.md`
**10:54** Je lis maintenant les faits de recherche cités par la fiche.
- 10:54 ****
  → <persisted-output>
    Output too large (34.7KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […]  Rays 197121 71531 Dec 23 11:39 faits_equipements.txt
    ...
    </persisted-output>
- 10:54 ****
  → <persisted-output>
    Output too large (29.9KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] e40-489_*.png (95 px per inch) | confidence: estimate
    ...
    </persisted-output>
- 10:54 ****
  → url: https://www.youtube.com/watch?v=-LVYY-tjs-k | aircraft: TBM 900 N406DH | shows: 5:51 main gear | quality: fair, only stills seen
    == mechanism
    Frame: […] the last results come from documents already stored and from known addresses.
- 10:55 lit `faits_train_jambe.txt`
- 10:55 lit `faits_train_jambe.txt` (41…)
- 10:55 lit `faits_train_jambe.txt` (83…)
- 10:55 ****
  → topic: 01 official description | fact: Monocoque bi-spar wings; each main spar is linked to the fuselage by two integral attach fittings; each wing conta […] \refs\captures\planche_0.jpg to planche_5.jpg | confidence: third-party
    -----
- 10:55 ****
  → == mechanism
    Positions are a/x/y in project inches, left side, mirror x for the right. Items marked (official) come from the TBM 960 manual, pages 722 to […] _planche_0.jpg
    -rw-r--r-- 1 Rays 197121 503001 Dec 23 09:51 bas_planche_1.jpg
**10:55** J'ouvre maintenant les images de référence, en commençant par la meilleure.
- 10:55 lit `daher_trappe_basse_b.jpg`
- 10:55 lit `gowx_p11_img1.jpeg`
- 10:55 lit `daher_trappe_basse_e.jpg`
- 10:55 lit `avex_verin_tbm.png`
- 10:55 lit `verin_retrofit_p1_img0.jpeg`
**10:55** Je crée mon dossier de travail et j'agrandis les détails des photos.
- 10:55 ****
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/jambe/ref/b_haut.png (1400, 1360)
    C:/Users/Rays/AppData/Local/Tem […] 2729026642/scratchpad/atelier/travail/aile/jambe/ref/gowx_bas.png (1586, 919)
- 10:55 lit `b_haut.png`
- 10:55 lit `b_compas.png`
- 10:55 lit `b_fourche.png`
- 10:55 lit `gowx_haut.png`
- 10:55 lit `gowx_bas.png`
- 10:55 lit `b_verin.png`
- 10:55 ****
  → photos_videos/officiel_TBM960_Sirocco_sol_avant_gauche_3500.webp (3500, 2333)
    photos_videos/usine_2015_trappe_train.jpg (1024, 683)
    photos_videos/TBM96 […] b.jpg
    video_jambe_porte_c.jpg
    video_jambe_porte_d.jpg
    video_jambe_porte_e.jpg
- 10:56 lit `mini_officiel_TBM960_Sirocco_sol_avant_gauche_3500.jpg`
- 10:56 lit `mini_bas_n101nx_tbm700c2_deux_jambes_deposees_verin_frein.jpg`
- 10:56 lit `mini_avex_jambe_gauche_arriere_verin.jpg`
- 10:56 lit `mini_usine_2015_trappe_train.jpg`
- 10:56 lit `daher_trappe_basse_c.jpg`
- 10:56 lit `mini_TBM940_D-FBNV_2025-05-20_dessous_train_sorti_3332.jpg`
- 10:56 ****
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/jambe/ref/s960_tout.png (672, 1536)
    C:/Users/Rays/AppData/Local/T […] 22729026642/scratchpad/atelier/travail/aile/jambe/ref/verin_d.png (1480, 600)
- 10:56 lit `s960_tout.png`
- 10:56 lit `s960_haut.png`
- 10:56 lit `avex_arr.png`
- 10:56 lit `n101_haut.png`
- 10:56 lit `n101_verin.png`
- 10:56 lit `e_compas.png`
- 10:56 lit `e_verin.png`
- 10:56 lit `verin_g.png`
- 10:56 lit `verin_d.png`
**10:56** Excellentes références. Je lis maintenant la bibliothèque commune.
- 10:56 ****
  → 5766 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/articulation.py
     19695 C:/Users/Rays/AppData/Local/Temp/claude/s/42 […] q)) if cote == 0 else (b_, a, *q)
     F.append(fce); sg = 1 if cote == 0 else -1
- 10:56 lit `formes.py`
- 10:56 lit `fonte.py`
- 10:56 lit `finitions.py`
- 10:56 ****
  → F.append(fce); sg = 1 if cote == 0 else -1
     UV.append([(sg * V[t][0] + (0 if cote == 0 else 50), V[t][1]) for t in fce])
     return p.ajoute(V, F, UV, fin)
     […] ots():
     vu = set(); out = []
     for f in bm.faces:
     if f.index in vu:
     continue
- 10:56 ****
  → # -*- coding: utf-8 -*-
    """Images de controle d'une famille de pieces, dans n'importe quel etat, vues libres ou cameras calees sur des photos.
    blender -- […] TAT :", "aucun contact" if not vus else "%d couple(s) en contact" % len(vus))
- 10:56 ****
  → # -*- coding: utf-8 -*-
    """Construit le fichier maitre d'une famille de pieces (variable FAMILLE), toutes les pieces dans l'etat de repos.
    blender --back […] ean(k < -.2)) # part des coins dont la normale regarde a l'envers (0 attendu)
- 10:56 ****
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src:
    total 1892
    drwxr-xr-x 1 Rays 197121 0 Dec 23 08:28 .
    drwxr-xr-x 1 Rays 19712 […] r/travail/gpu:
    cable
    caisse
    chassis
    essai
    interieur
    marquages
    pupitre
    reunion
- 10:56 ****
  → # -*- coding: utf-8 -*-
    """Module corps du train avant : fonderie principale, axe chrome, tourillons, butees, joint de jupe, bras a galet, graisseurs, pl […] v, float) for v in V]; F = [tuple(int(v) for v in t) for t in F]; n0 = len(F)
- 10:56 ****
  → 26:def v_(p): return np.asarray(p, float)
    27:def pt(M, *p): return v_((np.asarray(M) @ np.r_[v_(p), 1.0])[:3])
    28:def di(M, *d): return np.asarray(M)[:3, […] ibelle=libelle, ref=ref, eclate=ecl, **k); C, T = "VERIN_CORPS", "VERIN_TIGE"
- 10:57 ****
  → 33:def revx(profil, y, z, n, fin, **k):
    38:def revy(profil, n, fin, **k):
    44:def _aretes(f, V, F, pas, tours=3):
    57:def _calque(V, F, R, brut, trous):
    80 […] nom=n, os_=g, libelle=l, ref=r, eclate=e), **k) for n, g, p, l, r, e, k in L]
- 10:57 ****
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad:
    aile_cor.py
    aile_mes.py
    apercus
    arc_c.npy
    arc_c.py
    arc_rail.npy
    arc_rail.py
    atelier
    av […] 026642/scratchpad/fuselage/travail/essai_complet/decors/cab_train_secours.png
- 10:57 ****
  → # Module `roue_princ` (préfixe `ROUEP_`, atlas `J`) : pneu, jante, roulements, disque et frein. Maximum 26 000 triangles
    
    Faits : `faits_train_jambe.txt` […] u
    equipement
    gauchissement
    jambe
    mecavolet
    peau
    puits
    roue_princ
    saumon
    volet
- 10:57 ****
  → axe virtuel : u [0.987 0.149 0.063] arriere [ 0.062 0.009 -0.998] haut [-0.149 0.989 0. ]
    sous la peau (in) : [14.33, 12.14, 9.57]
    rail I origine [ 34. […] 894 -15.779 -144.9 ] extrados -8.927981219484304 intrados -18.750714884698443
- 10:57 ****
  → total 179
    drwxr-xr-x 1 Rays 197121 0 Dec 23 10:40 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 09:10 ..
    -rw-r--r-- 1 Rays 197121 2048 Dec 23 09:35 b_jante.npy
    -rw […] 4s'%n,' | '.join('x%4.1f a%6.2f hb%6.2f'%((x,)+tuple(pt(uv,x))) for x in xs))
- 10:57 ****
  → aopa_d_fut_x11.png aopa_d_haut.png aopa_d_roue_x9.png aopa_face_droite.png aopa_face_gauche.png aopa_g_fut_x11.png aopa_g_haut.png aopa_g_roue_x9.png ave […] g
    -rw-r--r-- 1 Rays 197121 1146413 Dec 23 09:02 hydroleduc_verin_de_train.png
- 10:57 ****
  → # camera de la photo C-GOWX p.11 (jambe gauche deposee) : pneu (corps de revolution) + axe de tige ; repere jambe x ext, a avant, h haut (depuis centre r […]  ce).normalized(), q["large"]); rend(os.path.join(OUT, "r_%s.png" % v), W, H)
**10:57** Les caméras des deux meilleures photos sont déjà calculées : je redresse les photos dans le plan de la jambe pour obtenir des gabarits mesurables.
- 10:58 ****
  → g_cote_x065.png (1400, 1260)
    g_cote_x200.png (1400, 1260)
    b_cote_xm085.png (1400, 1232)
    b_cote_xm220.png (1120, 1540)
- 10:58 lit `g_cote_x065.png`
- 10:58 lit `b_cote_xm085.png`
- 10:58 lit `b_cote_xm220.png`
- 10:59 ****
  → gowx_bas_fut (1482, 1144)
    gowx_fut (1792, 1959)
    gowx_haut_fut (1625, 1443)
    gowx_haut_arriere (1848, 924)
    gowx_pivot_avant (1680, 1440)
    gowx_triangle […] g_fut_x11 (1155, 1540)
    aopa_d_fut_x11 (1155, 1540)
    aopa_g_haut (1080, 1740)
- 10:59 lit `gowx_fut.png`
- 10:59 lit `gowx_haut_arriere.png`
- 10:59 lit `gowx_pivot_avant.png`
- 10:59 lit `gowx_haut_fut.png`
- 10:59 ****
  → (1560, 1050)
    (1560, 600)
- 11:01 lit `n101_ouverture.png`
- 11:01 lit `gowx_ouverture.png`
- 11:01 ****
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile:
    total 136
    drwxr-xr-x 1 Rays 197121 0 Dec 23 11:43 .
    drwxr-xr-x 1 Rays 197 […] 11:52 verifier_famille.py
    -rw-r--r-- 1 Rays 197121 10450 Dec 23 11:58 voir.py
- 11:01 lit `jambe.md`
- 11:01 ****
  → No matches found
- 11:01 lit `avex_arr.png`
- 11:01 lit `avex_jambe_haut.png`
- 11:01 lit `n101nx_jambe_haut.png`
- 11:02 ****
  → camera C-GOWX (x ext, a av, hb) [42.3 0.17 7.94]
    bord av ouverture bas (880,500) devant [ 2.26 -0.43 7.71] phi(ext->arr) 11 | derriere [-2.24 -0.5 7.68] […]  1 [ 0.12 2.3 18. ] [1150.92 505.84] 18 -1 [ 0.13 -2.3 18. ] [1122.07 617.06]
- 11:02 lit `s960_tout.png`
- 11:02 ****
  → 2:[Omitted long matching line]
    16:[Omitted long matching line]
    17:[Omitted long matching line]
    36:[Omitted long matching line]
    37:topic: 08 pivot axis |  […]  front pivot height measured on the removed C-GOWX leg and the kinematic fit.
- 11:03 ****
  → 208:R_BIELLE = .42 # rayon des tubes (in)
    209:BIELLES = [(MOTEUR_VOLET + P3(3.6, 0, 0), _c), (_c, PALIERS[0]), (PALIERS[0], PALIERS[1]), (PALIERS[1], PAL […] ", _coude(COMPAS_H0, COMPAS_B0 + P3(0, COURSE_POSE, 0), L_COMPAS, (0, 0, 1)))
- 11:03 ****
  → Wed Dec 23 12:03:02 2026
    CONTRAT.md
    __pycache__
    articulations.py
    assembler.py
    atlas.py
    bombe_ventre.py
    collisions_train.py
    comportements.py
    construire.py […] er_integration.py
    verifier_mouvements.py
    verifier_paquet.py
    verifier_trous.py
- 11:03 ****
  → # Module `puits` (préfixes `PUITS_` et `PORTE_`, atlas `J` dedans, `Y` faces extérieures des portes) : puits du train et portes. Maximum 27 000 triangles […] _PH = _PH - _PH[0]
    def angle_porte(th): return float(np.interp(th, _TH, _PH))
- 11:03 ****
  → # Contrat commun des auteurs de pièces (atelier 2 : groupe de parc, puis ailes)
    
    But général : des modèles 3D pour Microsoft Flight Simulator 2024 et pou […] changer. Ne déclare « conforme » que ce que `controle.py` a vraiment accepté.
- 11:03 ****
  → # -*- coding: utf-8 -*-
    """Pieces de fonderie et de forge : volumes simples reunis par des conges, comme une vraie piece moulee.
    
    Un volume est un champ  […] ts, %.1f s" % (nom, n0, len(F), ni, time.time() - t0), flush=True)
     return ob
- 11:03 ****
  → # -*- coding: utf-8 -*-
    """Formes communes au moteur, a son entourage et au capot : tubes coudes, gaines, colliers, connecteurs, boulonnerie.
    
    Repere  […] om=mort, context="FACES"); bm.to_mesh(me); me.update()
     bm.free()
     return n
- 11:03 ****
  → # -*- coding: utf-8 -*-
    """Petite bibliotheque de solides pour Blender : maillages propres, UV en pouces."""
    import math
    import bpy, bmesh
    import numpy a […] =False, margin=0.0)
     bpy.ops.object.mode_set(mode="OBJECT")
     return n, fendus
- 11:03 ****
  → # -*- coding: utf-8 -*-
    """Module corps du train avant : fonderie principale, axe chrome, tourillons, butees, joint de jupe, bras a galet, graisseurs, pl […] ax(1) > 12 * h) & ((N.reshape(-1, 3, 3) * g[:, None]).sum(2).min(1) < .7))[0]
- 11:03 ****
  → # -*- coding: utf-8 -*-
    """Module bas du train avant : tube et collier tournants, index de braquage, amortisseur, deux compas, demi-fourche, essieu, boul […] = {}
     for n, t in enumerate(F):
     for a in t: tour.setdefault(a, set()).add(n)
- 11:04 ****
  → Wed Dec 23 12:04:27 2026
    -rw-r--r-- 1 Rays 197121 47513 Dec 23 11:49 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/cotes […]  np.float64(-165.9649715))]
    78.4 [('LONGERON_AR', np.float64(-165.9449965))]
- 11:05 lit `aopa_g_fut_x11.png`
- 11:06 ****
  → (3500, 2333)
    (6590, 4472)
    1:# Relecture de la photo de face du TBM 960 (AOPA, 6590 px) : cotes par rapport a l'axe de la jambe
    6:im=np.asarray(Image.op […] oin('%6.2f%s'%q for q in t))
     print('h %4.1f | G %-62s | D %s'%(h,L[0],L[1]))
- 11:06 ****
  → (1290, 1280)
- 11:06 lit `aopa_grille.png`
- 11:07 lit `b_compas.png`
- 11:07 lit `e_compas.png`
- 11:07 lit `b_fourche.png`
- 11:09 lit `verin_g.png`
- 11:09 lit `verin_d.png`
- 11:09 lit `e_verin.png`
- 11:10 ****
  → # -*- coding: utf-8 -*-
    """Articulation d'une famille de pieces : reunit la cinematique commune (cotes_<famille>.GROUPES et etat) et celle de chaque modu […] ces_gpu_interieur.py
    pieces_gpu_marquages.py
    pieces_gpu_pupitre.py
    references
- 11:10 ****
  → # -*- coding: utf-8 -*-
    """Famille « ailes » du TBM 960 : ailes, volets et leur mecanisme, ailerons, spoilers, winglets, train principal. Noms, planches  […] ier/commun/niveaux.py:244:def assemble(morceaux, nom, coll, parent, inverse):
- 11:13 ****
  → longueur 12.00
    0 ampleur 9.60 long. 11.999 anneau [ 1.8 -0.61 4.65] [ 0.3 -0.9 0.31] max d [ 2.69 -3.83 5.21] max u [ 3.45 -8.68 3.66]
    0.2 ampleur 13.7 […] e-13), 'VIS_E', {'volet': 0.82, 'aileron': 11.34, 'tab': 8.62, 'roue': 0.61})
- 11:15 ****
  → ok
- 11:17 ****
  → 22938
- 11:19 ****
  → Claude Code did not run this command: it is too long to hand to the shell on Windows in one piece, and it does not fit when sent in pieces either. Save i […] mp, with the Write tool for example, then run that file with a short command.
**11:19** Le dernier ajout était trop long pour le shell. Je vérifie l'état du fichier, puis je l'écris en morceaux avec l'outil d'écriture.
- 11:19 ****
  → Wed Dec 23 12:19:54 2026
    total 236
    drwxr-xr-x 1 Rays 197121 0 Dec 23 12:18 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 10:16 ..
    -rw-r--r-- 1 Rays 197121 11739 De […] , .085), (.15, .07), (.19, .075), (.225, .05), (.235, 0)], 10, fin, seuil=50)
- 11:19 ****
  → <persisted-output>
    Output too large (40.8KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […]  matrices 4x4 (points en colonnes)
    def rot(axe, deg):
    ...
    </persisted-output>
- 11:19 ****
  → 65:def LONGERON_AR(x): return -167.7 + .03995 * (np.asarray(x, float) - 34.47) # face ARRIERE de l'ame du longeron arriere ; ame de 3 mm, face avant .12  […] ", _coude(COMPAS_H0, COMPAS_B0 + P3(0, COURSE_POSE, 0), L_COMPAS, (0, 0, 1)))
- 11:19 lit `mouv_aile_jambe.py`
- 11:19 lit `pieces_aile_puits.py`
- 11:20 ****
  → 14434
    fonte_grise fonte_sombre noir_mat acier_chaud acier_aube acier_sombre acier_usine acier_poli anodise_noir alu_noir_fond anodise_brun anodise_gris  […] 0.6, dist=2e-5, lisse=35.0):
    407:def deplie(ob, angle=35.0):
    416: def lots():
- 11:20 ****
  → 4:F = {
    34: "vert_vif": ((.0150, .2300, .0500), .38, 0, .06, .05, ((.1, .4, .15), .2), .08, "repère vert"),
    # -*- coding: utf-8 -*-
    """Finitions du moteu […] , .33, 0, .03, .05, ((.72, .72, .70), .1), .15, "faisceau électrique gainé"),
- 11:20 ****
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/famille.py:38: "verin_gris": ((.330, .312, .280), .36, .15, .04, .06, ((.5 […] ": dict(cote="d", pieces=est_train)}
    TOUJOURS = ("volet", "aileron", "train")
- 11:20 ****
  → M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, p
     return M
    
    
    def radial(e, th, R=0.0, tourne=0.0):
     """Z local vers l'exterieur, X loca […] ---------------------------------------- faces cachees dans leur propre objet
- 11:20 ****
  → aopa_grille.png (1290, 1280)
    avex_arr.png (1218, 1428)
    b_compas.png (1380, 1380)
    b_cote_xm085.png (1400, 1232)
    b_cote_xm220.png (1120, 1540)
    b_fourc […] 121 2627 Dec 23 11:58 redresse.py
    drwxr-xr-x 1 Rays 197121 0 Dec 23 12:06 ref
- 11:20 lit `b_haut.png`
- 11:20 lit `b_compas.png`
- 11:20 lit `gowx_haut.png`
- 11:20 lit `avex_arr.png`
- 11:20 lit `e_compas.png`
- 11:20 lit `verin_g.png`
- 11:20 lit `verin_d.png`
- 11:20 lit `e_verin.png`
- 11:20 lit `n101_verin.png`
- 11:20 lit `b_fourche.png`
- 11:20 lit `n101_haut.png`
- 11:22 ****
  → 3:But général : des modèles 3D pour Microsoft Flight Simulator 2024 et pour une visionneuse 3D où la personne qui a commandé ce travail examine chaque pi […] ocal/Temp/claude/s/422729026642/scratchpad/fuselage/src/dessins_fus_cabine.py
**11:22** Je découpe la suite en deux fichiers écrits directement, puis je les assemble.
- 11:23 écrit `2_pieces.py`
- 11:24 écrit `3_verin.py`
- 11:25 ****
  → syntaxe ok 59705
    # -*- coding: utf-8 -*-
    """Etiquettes du module corps, redessinees d'apres celles de la fonderie de TBM 700 (textes lisibles) et la vue […] ieslice((x - a, y - a, x + a, y + a), -62, 118, fill=c)
     for k in (-1, 0, 1):
- 11:25 écrit `dessins_aile_jambe.py`
- 11:25 ****
  → Wed Dec 23 12:25:39 2026
    jambe : 4 images dans C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\atelier\aile\decors ; nouvelles ['placar […] nder quit
    
    real 1m49.214s
    user 0m0.233s
    sys 0m1.044s
    Wed Dec 23 12:27:30 2026
- 11:27 ****
  → # -*- coding: utf-8 -*-
    """Images de controle d'une famille de pieces, dans n'importe quel etat, vues libres ou cameras calees sur des photos.
    blender -- […] nder quit
    
    real 0m16.841s
    user 0m0.185s
    sys 0m0.076s
    Wed Dec 23 12:27:50 2026

## Dernières étapes (en détail)
- 11:27 lit `TRAIN.png`
- 11:27 lit `TRAIN_INT.png`
- 11:27 lit `TRAIN_AR.png`
- 11:28 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cat "$TR/jambe/redresse.py"; sed -n 1,60p "$CO/mouvement.py" | cut -c1-300; ls "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/" "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos" | head -60
  ```
  → # redresse les photos dans un plan de la jambe. repere jambe : x vers l'exterieur, a vers l'avant (depuis l'axe du fut), hb hauteur au-dessus du bas du fut
    import sys, os, numpy as np
    sys.dont_write_bytecode=True
    D='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/'
    sys.path.insert(0,D+'outils')
    import camera_gowx as cg, camera_b as cb, mesure_b as mb
    from PIL import Image, ImageDraw
    T='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/jambe/ref/'
    V=np.load(D+'outils/cam_gowx3.npy'); H0G=V[7]
    def pg(P): # (x,a,hb) -> pixels C-GOWX
     P=np.atleast_2d(np.asarray(P,float)).copy(); P[:,2]+=H0G; return cg.pj(P,V[:3],V[3:6],V[6]*1000)
    CB=mb.cam(3500); H0B=16.44
    def pb(P,h0=None):
     […] ojet tempo/ailes/recherche/train_jambe/photos:
    avex_banc_essai_verin.png
    avex_jambe_gauche_arriere_verin.jpg
    avex_verin_tbm.png
    bas_n101nx_tbm700c2_deux_jambes_deposees_verin_frein.jpg
    daher_rendu_verin_train.png
    daher_trappe_basse_a.jpg
    daher_trappe_basse_b.jpg
    daher_trappe_basse_c.jpg
    daher_trappe_basse_d.png
    daher_trappe_basse_e.jpg
    hydroleduc_verin_de_train.png
- 11:28 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cat "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils/camera_gowx.py" | head -40 | cut -c1-260; cat "$TR/jambe/recadre.py"; ls "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils"
cat > "$TR/jambe/exporte.py" <<'EOF'
# maillages du .blend -> npz (repere H, pouces) : sommets par triangle, normales par coin, matiere, groupe, piece
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; T, N, M, G, O, noms, gr, mats = [], [], [], [], [], [], [], []
for o in bpy.context.scene.objects:
 if o.type != "MESH" or "os" not in o: continue
 me = o.data; me.calc_loop_triangles(); W = np.array(o.matrix_world); v = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) / IN
 n = len(me.loop_triangles); […] dex(q) for q in k])[np.clip(mi, 0, len(k) - 1)]); G.append(np.full(n, gr.index(o["os"]))); O.append(np.full(n, len(noms) - 1))
np.savez(A[1], T=np.concatenate(T), N=np.concatenate(N), M=np.concatenate(M), G=np.concatenate(G), O=np.concatenate(O), noms=np.array(noms), groupes=np.array(gr), matieres=np.array(mats)); print("exporte", sum(map(len, T)), "triangles", len(noms), "objets")
EOF
bl "$TR/jambe/exporte.py" "$TR/jambe/jambe.blend" "$TR/jambe/jambe.npz" 2>&1 | tail -3; cd "/h/TBM 980/TBM 960"
  ```
  → # camera de la photo C-GOWX p.11 (jambe gauche deposee) : pneu (corps de revolution) + axe de tige ; repere jambe x ext, a avant, h haut (depuis centre roue)
    import numpy as np
    from scipy.optimize import least_squares
    np.set_printoptions(suppress=True,precision=3,linewidth=180)
    W0,H0=1379,776; CX,CY=W0/2,H0/2
    L=np.array([(182,340),(184,370),(190,405),(200,432),(212,455),(228,475),(250,492),(275,505),(300,513)],float)
    T=np.array([(350,158),(370,157),(400,161),(420,167),(440,178),(455,187)],float)
    R=np.array([(505,235),(525,265),(536,295),(540,310)],float)
    BB=np.array([(330,528),(360,530),(400,527),(440,515),(470,495),(490,470)],float)
    obs=np.r_[L,T,R,BB]; w=np.r_[np.full(len(L),1.),np.full(len(T),.8),np.full(len(R),.5),np.fu […] que_avec_portes.py
    cinematique_finale.py
    course_verin_n101nx.py
    eclaire.py
    face_aopa.py
    face_aopa_axe_jambe.py
    frein_parker.py
    mesure_b.py
    mesure_dfbnv.py
    mesure_gowx.py
    montants.py
    plan_jambe.py
    plan_verin.py
    pneu_bas.npy
    porte_de_jambe.py
    redresse_parker.py
    roue_parker.py
    roue_parker2.py
    table_finale.py
    tige_dfbnv.py
    exporte 68042 triangles 50 objets
    Blender quit
- 11:29 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cat > "$TR/jambe/cale.py" <<'EOF'
# rendu logiciel de la jambe avec les cameras calees des photos ; cale.py vue etat x0 y0 x1 y1 zoom sortie [options]
import sys, os, numpy as np
sys.dont_write_bytecode = True
R0 = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/'; os.environ.setdefault("FAMILLE", "aile")
sys.path[:0] = [R0 + 'travail/aile/jambe', R0 + 'commun', R0 + 'aile']
import redresse as rd
import mouvement as K, cotes_aile as G, famille as FA, finitions as FI
from PIL import Image, ImageDraw
BASE = np.array([G.X_JAMBE, G.Y_BAS_FUT, G.A_JAMBE]); D = rd.D; Z = None
def charge(f=R0 + 'travail/aile/jambe/jambe.npz'):
 global Z; Z = dict(np.load(f)); return Z
def pose(etat, sans=()):
 """triangles (n,3,3) et normales en repere jambe (u, d, h), avion pose : la jambe reste verticale"""
 e = {**K.CLES, **etat}; M = K.etat(**e); T, N = Z["T"].copy(), Z["N"].copy()
 for i, […]  "cal_cote.png", tuple(O.get("sans", "?").split(",")), "deux")
EOF
"$PY" - <<'EOF'
import sys; sys.path[:0]=['C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/jambe']
import redresse as rd, numpy as np
print(rd.pb([[0,0,0],[0,0,8],[-2.2,3.45,1.35],[2.2,3.45,1.35],[0,14,12]])); print(rd.pg([[0,0,0],[0,0,18],[1.6,16,14.7]]))
from PIL import Image
print(Image.open(rd.D+'photos/daher_trappe_basse_b.jpg').size, Image.open(rd.D+'gowx/gowx_p11_img1.jpeg').size)
EOF
  ```
  → [[ 856.36 382.64]
     [ 855.41 197.7 ]
     [ 849.23 359.88]
     [ 939.92 355.03]
     [1023.93 107.54]]
    [[ 711.62 440.76]
     [1135.76 561.08]
     [1160.64 151.99]]
    (1500, 1001) (1379, 776)
- 11:29 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cd "$TR/jambe"; (time "$PY" cale.py b boite=790,90,1060,560 zoom=2.6 mode=tout) 2>&1 | tail -5; (time "$PY" cale.py face cote g) 2>&1 | tail -6; cd "/h/TBM 980/TBM 960"
  ```
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/jambe/vues/cal_b.png 2124 1222
    
    real 0m11.383s
    user 0m0.030s
    sys 0m0.046s
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/jambe/vues/cal_cote.png 2812 1260
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/jambe/vues/cal_g.png 2632 1049
    
    real 0m22.608s
    user 0m0.015s
    sys 0m0.031s
- 11:29 lit `cal_b.png`
- 11:30 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cd "$TR/jambe"; cat > zoom_b.py <<'EOF'
# agrandissement de la photo b gradue en pixels d'origine
import sys, redresse as rd
from PIL import Image, ImageDraw, ImageEnhance
x0,y0,x1,y1,z=map(float,sys.argv[1:6]); o=sys.argv[6]; src=sys.argv[7] if len(sys.argv)>7 else 'photos/daher_trappe_basse_b.jpg'; c=float(sys.argv[8]) if len(sys.argv)>8 else 1.2
im=Image.open(rd.D+src if ':' not in src else src).convert('RGB').crop((int(x0),int(y0),int(x1),int(y1))).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.LANCZOS); im=ImageEnhance.Contrast(im).enhance(c); d=ImageDraw.Draw(im)
p=10 if z>=4 else 20
for k in range(int(x0//p+1)*p,int(x1)+1,p): X=(k-x0)*z; d.line([(X,0),(X,im.height)],fill=(0,140,255) if k%50 else (255,60,60),width=1); d.text((X+2,2),str(k),fill=(0,0,0))
for k in range(int(y0//p+1)*p,int(y1)+1,p): Y=(k-y0)*z; d.line([(0,Y),(im.width,Y)],fill=(0,140,255) if k%50 else (255,60,60),width=1); d.tex […] C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile']
import redresse as rd, numpy as np, cotes_aile as G
f,n,A,s,O=rd.CB; print('f',f,'n',n,'A',A,'s',s,'O',O); R=np.stack([n,A,s]); c=-R@O; print('camera en repere jambe (u,d,h)', c-np.array([0,0,rd.H0B])); print('azimut', np.degrees(np.arctan2(-c[0],c[1])))
for d in (13,14,15,16.18): print(d, 'extrados h', G.y_haut(77.9,-161.08+d)-G.Y_BAS_FUT, 'intrados', G.y_bas(77.9,-161.08+d)-G.Y_BAS_FUT)
EOF
cd "/h/TBM 980/TBM 960"
  ```
  → ref/z_bras.png (1330, 1260)
    ref/z_bas.png (1440, 1200)
    f 3500 n [0.89 0.06 0.44] A [ 0.45 -0.11 -0.89] s [-0.01 0.99 -0.13] O [ 4.76 -11.19 153.92]
    camera en repere jambe (u,d,h) [-71.92 133.13 14.26]
    azimut 28.379761866990467
    13 extrados h 21.31924257424701 intrados 11.424837407304121
    14 extrados h 21.40655505705344 intrados 11.512985125128765
    15 extrados h 21.483437546402335 intrados 11.610117275162533
    16.18 extrados h 21.559704052009074 intrados 11.737148821842673
- 11:31 lit `z_bras.png`
- 11:31 lit `z_bas.png`
- 11:31 lit `cal_cote.png`
- 11:31 lit `cal_g.png`
- 11:31 lit `cal_face.png`
- 11:34 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cd "$TR/jambe"; cat > mes1.py <<'EOF'
import redresse as rd, numpy as np, sys
sys.path[:0]=['C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile']
from PIL import Image
import mouv_aile_jambe as MV, cotes_aile as G
np.set_printoptions(suppress=True,precision=2,linewidth=170)
I=np.asarray(Image.open(rd.D+'photos/daher_trappe_basse_b.jpg').convert('L'),float)
# bord gauche du fut, ligne par ligne : plus fort gradient entre x=790 et 815
f,n,A,s,O=rd.CB; R=np.stack([n,A,s]); c=-R@O-np.array([0,0,rd.H0B])
def rayon(p): # direction du rayon dans le repere jambe
 v=np.array([(p[0]-750)/f,-(p[1]-500.5)/f,1.0]); return R@v
def plan_u(p,g): # intersection avec u = g(d) lineaire : u=a+b d
 a,b=g; v=rayon(p); t=(a+b*c[1]-c[0])/(v[0]-b*v[1]); return c+t*v
def rayon_axe(p): # distance du rayon a l'axe du fut et hauteur
 v=rayon(p); w=np.array([v[0],v[1]]); k=np.array([c[0],c[1]]); t= […] sage rond',(927.3,310.5),.60),('nervure avant, milieu',(921,270),.55),('vis laiton',(884.5,310.5),.2),('bouchon patte',(878,342),-.28),('graisseur',(895.5,360.5),0),('rondelle g',(870.5,356),-1.23),('rondelle d',(919,355),1.23),('oeil fuselage haut',(844.6,361.5),-2.28)):
 print(nom,'pour u = %.2f :'%u,plan_u(p,(u,0)))
print('anneau modele a .64',MV.anneau(.64)[0],rd.pb(MV.anneau(.64)[0][[0,2,1]]),'photo (972.6,382.1) -> ',plan_u((972.6,382.1),(1.8,0)))
EOF
"$PY" mes1.py; cd "/h/TBM 980/TBM 960"
  ```
  → fut : hauteur, rayon (bord gauche photo b)
    h 11.77 R 2.06 (x 806.9, contraste 2) ; h 11.44 R 2.81 (x 789.6, contraste 6) ; h 11.09 R 2.35 (x 800.4, contraste 11) ; h 10.75 R 2.18 (x 804.3, contraste 14) ; h 10.41 R 2.36 (x 800.1, contraste 16) ; h 10.07 R 2.28 (x 802.1, contraste 26) ; h 9.72 R 2.27 (x 802.4, contraste 25) ; h 9.38 R 2.32 (x 801.5, contraste 54) ; h 9.03 R 1.95 (x 809.9, contraste 40) ; h 8.69 R 1.95 (x 809.9, contraste 42) ; h 8.35 R 1.96 (x 809.9, contraste 42) ; h 8.00 R 1.95 (x 810.2, contraste 42) ; h 7.66 R 2.29 (x 802.2, contraste 39) ; h 7.32 R 2.31 (x 801.9, contraste 16) ; h 6.97 R 2.26 (x 803.0, contraste 24) ; h 6.63 R 2.05 (x 808.0, contraste 11) ; h 6.28 R 2.08 (x 807.3, contraste 17) ; h 5.9 […] iton pour u = 0.20 : [0.2 2.19 3.26]
    bouchon patte pour u = -0.28 : [-0.28 2.48 1.95]
    graisseur pour u = 0.00 : [0. 3.5 1.22]
    rondelle g pour u = -1.23 : [-1.23 3.55 1.48]
    rondelle d pour u = 1.23 : [1.23 3.35 1.39]
    oeil fuselage haut pour u = -2.28 : [-2.28 3.19 1.27]
    anneau modele a .64 [1.8 0.89 5.71] [[958.31 370.25]] photo (972.6,382.1) -> [1.8 6.9 0.48]
- 11:34 lit `s960_haut.png`
- 11:34 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cd "$TR/jambe"; "$PY" - <<'EOF'
from PIL import Image, ImageEnhance
import redresse as rd
im=Image.open(rd.D+'photos/daher_trappe_basse_b.jpg').convert('RGB').crop((870,95,1000,260)).resize((1040,1320),Image.LANCZOS); im=ImageEnhance.Contrast(im).enhance(1.9); im=ImageEnhance.Brightness(im).enhance(1.05); im.save('ref/z_bras2.png')
EOF
cd "/h/TBM 980/TBM 960"
  ```
  → (Bash completed with no output)
- 11:36 lit `z_bras2.png`
- 11:37 lit `n101_ouverture.png`
- 11:37 lit `gowx_ouverture.png`
- 11:38 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cd "$TR/jambe"; date; "$PY" - <<'EOF'
import numpy as np
Z=np.load('jambe.npz'); n=np.bincount(Z['O'],minlength=len(Z['noms']))
for k in np.argsort(-n): print('%-34s %6d %s'%(Z['noms'][k],n[k],Z['groupes'][Z['G'][Z['O']==k][0]]))
EOF
ls -la "$FD"/*.py | awk '{print $6,$7,$8,$5,$9}' | sed 's#C:.*/##'; cd "/h/TBM 980/TBM 960"
  ```
  → Wed Dec 23 12:38:09 2026
    JAMBE_FUT 9488 JAMBE
    JAMBE_FOURCHE 5352 COULISSE
    JAMBE_COMPAS_HAUT 3842 COMPAS_H
    JAMBE_CONDUIT_FREIN 3076 JAMBE
    JAMBE_VERIN_CORPS 2804 VERIN_CORPS
    JAMBE_COMPAS_BAS 2670 COMPAS_B
    JAMBE_ESSIEU 2328 COULISSE
    JAMBE_VERIN_CONTACTS 2308 VERIN_CORPS
    JAMBE_VERIN_LIGATURES 2268 VERIN_CORPS
    JAMBE_VERIN_BAGUES 2096 VERIN_CORPS
    JAMBE_TOURILLONS 2010 JAMBE
    JAMBE_VERIN_FAISCEAU 1930 VERIN_CORPS
    JAMBE_SOMMET_COMPAS 1920 COMPAS_B
    JAMBE_CONTACTEUR 1586 JAMBE
    JAMBE_PISTON 1408 COULISSE
    JAMBE_BOULON_VERIN 1346 JAMBE
    JAMBE_BAGUES_HAUT 1258 COMPAS_H
    JAMBE_COLLIERS_FUT 1220 JAMBE
    JAMBE_VERIN_FLEXIBLES 1184 VERIN_CORPS
    JAMBE_FLEXIBLE_FREIN 1124 FLEXIBLE_FREIN
    JAMBE_VERIN_VALVE 1070 VERIN_CORPS
    JAMBE_V […] c 23 12:32 38381 pieces_aile_equipement.py
    Dec 23 12:33 20447 pieces_aile_gauchissement.py
    Dec 23 12:25 60066 pieces_aile_jambe.py
    Dec 23 12:36 57313 pieces_aile_mecavolet.py
    Dec 23 12:36 52311 pieces_aile_peau.py
    Dec 23 12:05 5403 pieces_aile_puits.py
    Dec 23 12:28 4201 pieces_aile_saumon.py
    Dec 23 12:34 33648 pieces_aile_volet.py
    Dec 23 10:32 19907 surface_aile.py
- 11:38 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; grep -n "BUDGET\|objets\|45\b" "$CO/controle.py" | cut -c1-300 | head -20; grep -n "tuyau_annele\|flexible_noir\|gaine_noire" "$CO"/*.py | cut -c1-240 | head -20; sed -n 67,122p "$CO/geo.py" | cut -c1-240; sed -n 208,250p "$CO/formes.py" | cut -c1-300
  ```
  → 13:BUDGET = FA.BUDGET; faute = 0; total = {}
    53: print("module %-10s %7d triangles (budget %s)" % (m, n, BUDGET.get(m, "-")))
    54: if n > BUDGET.get(m, 1e9): dit("module", m, "au-dessus du budget")
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/cuisson.py:15:ARRONDI = {"fonte_grise": .07, "fonte_sombre": .06, "alu_coule": .06, "visserie": .022, "cable_blanc": .02, "gaine_noire": .02, "grille": .01, "c
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/cuisson.py:21: "tresse_metal": .015, "phare_corps": .025, "phare_optique": .015, "phare_fond": .015, "phare_diode": .01, "phare_glace": .02, "teflon"
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpa […] nts, r, anneau=.36, creux=.10, n=16, fin="gaine_noire", pas=.5):
     """Gaine souple annelee."""
     P = souple(points, pas); L = longueur(P); k = max(4, int(L[-1] / anneau)); d = np.linspace(0, L[-1], 3 * k + 1); Q = np.stack([np.interp(d, L, P[:, i]) for i in range(3)], 1)
     rr = np.where(np.arange(3 * k + 1) % 3 == 0, r - creux, r)
     return balaye(Q, rr, n, fin, lg=9.0)
- 11:40 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cd "$TR/jambe"; cat > boucle.py <<'EOF'
# boucle du flexible : relevee sur la photo b, puis courbe d'energie minimale a longueur constante
import sys, numpy as np
sys.path[:0]=['C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile']
import redresse as rd, cotes_aile as G, mouv_aile_jambe as MV
from scipy.optimize import minimize
np.set_printoptions(suppress=True,precision=3,linewidth=190)
f,n,A,s,O=rd.CB; R=np.stack([n,A,s]); c=-R@O-np.array([0,0,rd.H0B])
def plan_u(p,g):
 a,b=g; v=R@np.array([(p[0]-750)/f,-(p[1]-500.5)/f,1.0]); t=(a+b*c[2]-c[0])/(v[0]-b*v[2]); return c+t*v # u = a + b h
def seg(z,pts): return [(x/2.448+790,y/2.448+90) for x,y in pts]
pts=seg(0,[(447,715),(490,725),(530,770),(553,820),(552,870),(530,905),(490,930),(455,950),(441,975),(440,995)])
b=(3.45-2.25)/(-4.52-.48); Q=np.array([plan_u(p,(2.25-.48*b,b)) for p in pts]); print('boucle photo b (u,d,h)' […]  print('longueur anneau -> collier %.2f'%np.linalg.norm(np.diff(Q,axis=0),axis=1).sum())
H0,B0=MV.H0,MV.B0
def cadre(v): S=G._coude(H0,B0+np.array([0,6.5*v,0]),G.L_COMPAS,(0,0,1)); s_=MV._u(S-H0); w=np.cross([1.0,0,0],s_); w=w if (w[2]>0 or w[1]>0) else -w; return S,s_,w
S,s_,w=cadre(.64); p=np.array([2.25,.48,5.97])-H0; print('s,w a .64',s_,w,'anneau local (u,s,w)',p[0],p@s_,p@w)
for v in (0,.64,.8,.88,1): S,s_,w=cadre(v); print(v,'S',S,'s',s_,'w',w)
EOF
"$PY" boucle.py; cd "/h/TBM 980/TBM 960"
  ```
  → boucle photo b (u,d,h)
    [[ 2.27 6.092 0.397]
     [ 2.284 7.519 0.339]
     [ 2.449 8.57 -0.351]
     [ 2.647 8.997 -1.176]
     [ 2.864 8.605 -2.079]
     [ 3.035 7.591 -2.79 ]
     [ 3.179 6.002 -3.393]
     [ 3.3 4.597 -3.896]
     [ 3.426 3.896 -4.42 ]
     [ 3.517 3.704 -4.801]]
    longueur anneau -> collier 10.43
    s,w a .64 [ 0. -0.624 0.781] [-0. 0.781 0.624] anneau local (u,s,w) 2.25 2.51151189183137 0.8942080390992199
    0 S [ 0. -3.885 3.852] s [ 0. -0.997 0.077] w [-0. 0.077 0.997]
    0.64 S [ 0. -1.929 7.55 ] s [ 0. -0.624 0.781] w [-0. 0.781 0.624]
    0.8 S [ 0. -1.448 7.892] s [ 0. -0.533 0.846] w [-0. 0.846 0.533]
    0.88 S [ 0. -1.213 8.032] s [ 0. -0.488 0.873] w [-0. 0.873 0.488]
    1 S [ 0. -0.871 8.207] s [ 0. -0.423 0.906] w [-0. 0.906 0.423]
- 11:40 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cd "$TR/jambe"; cat > boucle2.py <<'EOF'
import sys, numpy as np
sys.path[:0]=['C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile']
import cotes_aile as G
from scipy.optimize import minimize
np.set_printoptions(suppress=True,precision=3,linewidth=190)
BASE=np.array([G.X_JAMBE,G.Y_BAS_FUT,G.A_JAMBE]); H0=G.COMPAS_H0-BASE; B0=G.COMPAS_B0-BASE; _u=lambda v:np.asarray(v,float)/np.linalg.norm(v)
DEP,TDEP=np.array([1.66,2.62,3.98]),_u([.02,-.80,.60]); AN,TAN=np.array([2.25,2.51,.89]),_u([.12,.86,.50]); PI,TPI=np.array([3.45,B0[1]+.42,3.66]),_u([.10,-.93,-.35]); LT=13.5
def anneau(v):
 S=G._coude(H0,B0+np.array([0,6.5*v,0]),G.L_COMPAS,(0,0,1)); s=_u(S-H0); w=np.cross([1.0,0,0],s); w=w if (w[2]>0 or w[1]>0) else -w; X=np.array([1.0,0,0]); return H0+AN[0]*X+AN[1]*s+AN[2]*w,_u(TAN[0]*X+TAN[1]*s+TAN[2]*w)
def herm(P,Tp,Q,Tq,n): t=np.linspace(0,1,n)[:,None]; return (2*t**3-3*t**2 […] r.x; sol[v]=q; P=courbe(q,A,ta,C,TPI)
 k=np.linalg.norm(np.diff(np.diff(P,axis=0)/np.linalg.norm(np.diff(P,axis=0),axis=1)[:,None],axis=0),axis=1)/np.linalg.norm(np.diff(P,axis=0),axis=1)[1:]
 print(v,r.success,'L1 %.2f L2 %.2f lg %.3f'%(L1,L2,lg(P)),'E %.2f rayon mini %.2f'%(r.fun,1/k.max()),'d max',P[P[:,2].argmax()],'u',P[:,0].min(),P[:,0].max(),'h',P[:,1].min(),P[:,1].max(),'q',q)
np.save('boucle.npy',np.array([[v,*sol[v]] for v in sorted(sol)]))
EOF
"$PY" boucle2.py; cd "/h/TBM 980/TBM 960"
  ```
  → 0.64 True L1 3.08 L2 10.42 lg 10.425 E 1.99 rayon mini 1.48 d max [ 3.149 -1.366 8.822] u 2.25 3.5086074309172894 h -4.5200000000000085 0.47765753228685637 q [ 3.784 3.06 3.135 -0.485 8.833 4.2 -5.276 10.345]
    0.6 True L1 3.11 L2 10.39 lg 10.391 E 1.90 rayon mini 1.51 d max [ 3.124 -1.487 8.752] u 2.25 3.498344103542815 h -4.780000000000008 0.4025028820594848 q [ 3.689 3.052 3.071 -0.57 8.766 4.2 -5.359 10.324]
    0.5 True L1 3.20 L2 10.30 lg 10.302 E 1.67 rayon mini 1.59 d max [ 3.084 -1.898 8.558] u 2.25 3.4567275812949005 h -5.430000000000009 0.20852640870154115 q [ 2.882 3.099 2.792 -0.339 8.938 4.2 -5.725 10.311]
    0.4 True L1 3.29 L2 10.21 lg 10.208 E 1.46 rayon mini 1.71 d max [ 3.055 -2.23 8.327] u 2.25 3.4507462806766 […] 57 rayon mini 1.21 d max [ 3.221 -0.537 9.164] u 2.25 3.8015956821444625 h -2.830000000000008 0.937834751684799 q [ 6.629 1.935 4.2 -4.456 7.264 4.2 -1.295 8.263]
    1.0 True L1 2.80 L2 10.70 lg 10.703 E 2.81 rayon mini 1.14 d max [ 3.234 -0.245 9.258] u 2.25 3.807317860954085 h -2.1800000000000086 1.1302811823096413 q [ 6.884 1.824 4.2 -4.665 7.251 4.2 -0.499 8.17 ]
- 11:41 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cd "$TR/jambe"; sed -i 's/ordre=\[.64\]+\[.6,.5,.4,.3,.2,.1,0\]+\[.7,.8,.9,1.0\]/ordre=[.6,.5,.4,.3,.2,.1,0]+[.7,.8,.9,1.0]/; s/if v==.7: q=sol\[.64\]/if v==.7: q=sol[.6]/; s/r=minimize(lambda x: energie(courbe(x,A,ta,C,TPI)),q,/r=minimize(lambda x,q0=q.copy(): energie(courbe(x,A,ta,C,TPI))+.004*((x-q0)**2).sum()+.02*np.maximum(x[[2,5]]-3.6,0).sum(),q,/' boucle2.py; "$PY" boucle2.py | cut -c1-230; "$PY" - <<'EOF'
import numpy as np
B=np.load('C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/jambe/boucle.npy'); print(repr(B[:,1:].round(3).tolist()).replace(' ',''))
EOF
cd "/h/TBM 980/TBM 960"
  ```
  → 0.6 True L1 3.11 L2 10.39 lg 10.391 E 1.94 rayon mini 1.48 d max [ 3.131 -1.515 8.766] u 2.25 3.5050173888921097 h -4.780000000000008 0.4025028820594848 q [ 3.516 3.003 3.108 -0.696 9.206 4.2 -5.315 9.897]
    0.5 True L1 3.20 L2 10.30 lg 10.302 E 1.69 rayon mini 1.60 d max [ 3.047 -1.873 8.566] u 2.25 3.45 h -5.430000000000009 0.20852640870154115 q [ 3.288 3.038 2.953 -0.75 8.813 3.965 -5.66 10.096]
    0.4 True L1 3.29 L2 10.21 lg 10.208 E 1.47 rayon mini 1.70 d max [ 2.938 -2.324 8.344] u 2.25 3.45 h -6.080000000000009 0.004723654138119815 q [ 2.976 3.026 2.78 -0.871 8.54 3.6 -5.905 10.129]
    0.3 True L1 3.39 L2 10.11 lg 10.107 E 1.25 rayon mini 1.83 d max [ 2.91 -2.694 8.074] u 2.25 3.45 h -6.730000000000008 -0.211414077010772 […] 3.6,-6.026,10.008],[2.976,3.026,2.78,-0.871,8.54,3.6,-5.905,10.129],[3.288,3.038,2.953,-0.75,8.813,3.965,-5.66,10.096],[3.516,3.003,3.108,-0.696,9.206,4.2,-5.315,9.897],[3.903,3.073,3.242,-0.466,9.043,4.2,-5.161,10.194],[4.419,3.032,3.566,-0.556,8.911,4.2,-4.721,10.181],[4.905,2.973,3.6,-0.79,8.801,4.2,-4.193,10.122],[5.637,2.791,4.2,-1.463,8.442,4.2,-3.195,9.707]]
- 11:41 écrit `mouv_aile_jambe.py`
