# Journal condensé de la session coupée, module « equipement »

Heures en temps universel (ajouter 1 h). Les images vues ne sont pas reprises ici ; celles qui ont été fabriquées sont dans le dossier de travail du module.

## Début (résumé)
**10:54** Je commence par lire les documents dans l'ordre demandé.
- 10:54 lit `CONTRAT.md`
- 10:54 lit `CAHIER.md`
- 10:54 lit `cotes_aile.py`
- 10:54 lit `surface_aile.py`
- 10:54 lit `famille.py`
- 10:54 lit `equipement.md`
**10:54** Les documents de base sont lus. Je passe aux faits cités par ma fiche et à l'état du dossier.
- 10:54 **Affiche les variables de l'atelier et liste les dossiers communs**
  → SP=/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad
    W=C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad
    PY=/c/Users/Rays […] use_nodes|DeprecationWarning|\.use_nodes = True"; } # bl <script> <arguments>
- 10:54 **Lit les faits sur les équipements (lignes 35 à 85)**
  → total 1336
    drwxr-xr-x 1 Rays 197121 0 Dec 23 11:39 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 09:42 ..
    -rw-r--r-- 1 Rays 197121 48612 Dec 23 11:39 faits_aileron […] ure, camera of the dimension topic; DGA TBM 940 photos | confidence: estimate
- 10:55 **Lit la suite des faits sur les équipements et la liste des images**
  → topic: boots cycle | fact: Pneumatic boots work in a 67 s cycle with two inflations: first the wing central and outboard sections; then stabilizers, elev […] centre flap fairing with orange mark) | quality: official, small
    == mechanism
- 10:55 **Lit les faits photos et cotes cités par la fiche**
  → [36]
    topic: LOWER SKIN - fuel drains | fact: Manual: two drain valves per tank on the lower surface, one near the wing root toward the leading edge, one  […]  p.734-763, https://www.flythetbm.com/pims/pim_940.pdf | confidence: official
- 10:55 **Lit la fin des faits d'équipement et liste les images d'équipements**
  → 1. TIP LIGHTS. Each tip holds two separate units behind one clear cover. Inboard: a three-panel LED unit. With the switch on TAXI only the ribbed centre  […] rw-r--r-- 1 Rays 197121 45912 Dec 23 09:11 whelen_71674_landing_taxi_unit.jpg
- 10:55 **Liste les photos et vidéos de référence**
  → 0 . 
    0 .. 
    5811660 TBM700A_XO125_RIAT2019_dessous_train_rentre_6720.jpg 
    7607801 TBM700_FAF103-XI_2011-08-24_cote_gauche_volets_sortis_5616.jpg 
    3750081  […] 1 0 Dec 23 11:43 ..
    -rw-r--r-- 1 Rays 197121 5707349 Dec 23 11:33 avion.blend
**10:55** Je lis maintenant la bibliothèque commune en détail (géométrie, tôlerie, fonte, finitions).
- 10:55 lit `geo.py`
- 10:55 lit `formes.py`
- 10:55 lit `tolerie.py`
- 10:55 lit `fonte.py`
- 10:55 lit `finitions.py`
**10:55** Je lis les outils (construire, contrôler, voir, étiquettes) puis j'ouvrirai les photos.
- 10:55 **Lit les outils de construction, de contrôle et d'étiquettes**
  → # -*- coding: utf-8 -*-
    """Construit le fichier maitre d'une famille de pieces (variable FAMILLE), toutes les pieces dans l'etat de repos.
    blender --back […] , echelle %.2f" % (len(R), cote, k))
    
    
    if __name__ == "__main__": principal()
- 10:55 **Lit les outils de rendu, de miroir, de collisions et de mouvement**
  → # -*- coding: utf-8 -*-
    """Images de controle d'une famille de pieces, dans n'importe quel etat, vues libres ou cameras calees sur des photos.
    blender -- […] le finit en tete
     if d in sys.path: sys.path.remove(d)
     sys.path.insert(0, d)
**10:55** Je regarde comment les étiquettes sont posées, puis j'ouvre les photos.
- 10:55 **Lit la fonction qui pose les étiquettes et liste les exemples du fuselage**
  → 218:def pose_decor(o, d, M):
    219- """Plaque un decor sur la piece o : grille projetee sur la surface suivant l'axe Z du repere M. Rend l'objet cree."""
    2 […] elage.py
    tolerie.py
    trous_fus_coffre.py
    essai.blend
    pieces_aile_essai.py
    vues
- 10:55 **Prépare un outil de recadrage et réduit la photo du radar F-HEGM**
  → (5760, 3840)
    (1600, 1067)
- 10:55 lit `hegm_tout.jpg`
- 10:55 **Agrandit le corps, le radôme, les bandes et les vis du radar F-HEGM**
  → (1600, 1550)
    (1800, 1329)
    (1700, 544)
    (900, 1964)
- 10:56 lit `hegm_corps.jpg`
- 10:56 lit `hegm_radome.jpg`
- 10:56 lit `hegm_bande.jpg`
- 10:56 lit `hegm_vis.jpg`
- 10:56 **Donne la taille des photos du radar et liste les dossiers de cotes et de vues**
  → equipements/n960dh_radar.jpg (1800, 480)
    equipements/oeemh_radar_tip.jpg (1890, 810)
    equipements/oeemh_left_wing.jpg (1942, 546)
    equipements/fhahf_eba […] olet_test2.py
    spoiler_dessous.py
    tourne.py
    vis_panneau.py
    volet_derotation.py
**10:56** Les cameras calées de la recherche existent (hegm_cam*). Je regarde leur modèle pour pouvoir superposer mes rendus à la photo.
- 10:56 **Lit les programmes de calage de la caméra de la photo F-HEGM**
  → ######## hegm.py
    """camera of the F-HEGM photo (TBM 910, 5760x3840, 105 mm) from the boot screws of the LEFT wing ; frame: arm (aft), Y (left +), z up (q […] ll=(255,0,0))
     S.save(D+'vues/hegm_vis_%s.jpg'%k,quality=92); print(k,S.size)
- 10:56 **Lit les autres programmes de calage de caméras (N694PB, face 960, dessous)**
  → <persisted-output>
    Output too large (39KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\ […] 28; YI=YB[k-i0:k-i0+36]; YO=YB[-12:]; YS=np.r_[YI,YO]
    ...
    </persisted-output>
- 10:56 lit `fhahf_ebace_pod_winglet.jpg`
- 10:56 lit `oeemh_radar_tip.jpg`
- 10:56 lit `n960dh_radar.jpg`
- 10:56 lit `n850bn_left_wing_under.jpg`
- 10:56 **Recadre les vues de dessous et de côté de la nacelle du radar**
  → ailerons/TBM850_N850BN_2014_dessous_original_3764.jpg (3764, 2541)
    photos_videos/TBM940_D-FBNV_2025-05-20_dessous_train_sorti_3332.jpg (3332, 2221)
    pho […] 6720.jpg (6720, 4480)
    (1800, 1200)
    (1600, 1646)
    (1600, 1067)
    (1600, 1067)
- 10:57 lit `n850_pod.jpg`
- 10:57 lit `dfbnv_g.jpg`
- 10:57 lit `ebace554.jpg`
- 10:57 lit `ebace651.jpg`
- 10:57 **Agrandit la nacelle sur les photos EBACE et D-FBNV**
  → (1800, 768)
    (1800, 675)
    (1600, 1067)
    (1800, 559)
- 10:57 lit `ebace554_pod.jpg`
- 10:57 lit `ebace651_pod.jpg`
- 10:57 lit `dfbnv_pod2.jpg`
- 10:57 **Réduit les vues de dessus pour localiser la nacelle**
  → (1600, 1067)
    (1600, 900)
    (1600, 900)
    (1524, 1052)
- 10:57 lit `fhahf_air.jpg`
- 10:57 lit `t980_dessus.jpg`
- 10:57 lit `off_dessus.jpg`
- 10:57 lit `guide06.jpg`
- 10:57 **Agrandit la nacelle et le bouchon vus de dessus**
  → (1800, 762)
    (1800, 900)
    RGBA (4724, 2657)
    (1800, 1487)
- 10:57 lit `fhahf_air_pod.jpg`
- 10:57 lit `t980_pod.jpg`
- 10:57 lit `off_dessus_pod.jpg`
- 10:57 lit `guide06_pod.jpg`
- 10:57 lit `n694pb_900_left_wing_top.jpg`
- 10:57 lit `dga1372_940_left_wing_top.jpg`
- 10:57 lit `fhahf_ebace_oat_tiedown.jpg`
- 10:58 lit `fhahf_vane_fence.jpg`
- 10:58 **Recadre le bouchon et la nacelle sur la photo DGA et réduit N961PG**
  → (1744, 1064)
    (1800, 1157)
    (1800, 1137)
    (1600, 1067)
- 10:58 lit `n961pg_vane_fence.jpg`
- 10:58 lit `n961pg_pitot_tiedown.jpg`
- 10:58 lit `fhahf_pitot_tiedown.jpg`
- 10:58 **Réduit la vue de face AOPA et la photo F-HAHF 2022**
  → (1647, 1118)
    (1600, 1067)
- 10:58 lit `dga_bouchon.jpg`
- 10:58 lit `dga_pod.jpg`
- 10:58 lit `n961_tout.jpg`
**11:01** Je continue l'étude des références restantes, puis j'écris le module.
- 11:01 **Liste les fichiers des voisins et mon dossier de travail**
  → total 136
    drwxr-xr-x 1 Rays 197121 0 Dec 23 11:43 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 10:16 ..
    -rw-r--r-- 1 Rays 197121 11739 Dec 23 11:43 CAHIER.md
    -rw- […] .jpg
    off_dessus_pod.jpg
    t980_dessus.jpg
    t980_pod.jpg
    Wed Dec 23 12:01:09 2026
- 11:01 lit `pim_p084.png`
- 11:01 lit `an5812_rev7_p1.png`
- 11:01 lit `aopa_tout.jpg`
- 11:01 lit `fhahf2022_tout.jpg`
- 11:01 lit `pim_p790.png`
- 11:01 lit `bas_tbm700_fuel_drain_valve_TB1052050001.jpg`
- 11:01 lit `dfbnv_940_right_wing_under.jpg`
- 11:01 lit `equipement.md`
- 11:01 lit `CONTRAT.md`
- 11:01 lit `CAHIER.md`
- 11:01 **Liste les fonctions de la bibliothèque commune**
  → === geo
    9:RAD = math.pi / 180
    12:def rot(axe, deg):
    16:def tra(x=0.0, y=0.0, z=0.0):
    20:def polaire(R, deg):
    24:class Piece:
    27: def __init__(self):
    30:  […] ": dict(cote="d", pieces=est_train)}
    TOUJOURS = ("volet", "aileron", "train")
- 11:01 **Relit la bibliothèque géométrique**
  → # -*- coding: utf-8 -*-
    """Petite bibliotheque de solides pour Blender : maillages propres, UV en pouces."""
    import math
    import bpy, bmesh
    import numpy a […] =False, margin=0.0)
     bpy.ops.object.mode_set(mode="OBJECT")
     return n, fendus
- 11:01 **Relit la bibliothèque de tôlerie**
  → # -*- coding: utf-8 -*-
    """Tolerie : panneaux, cadres, joints et vis poses sur une surface de reference.
    
    Tout se dessine a plat sur une Carte : (u, v) e […] eres."""
     from geo import somme
     return somme([piece.T(M) for M in matrices])
- 11:01 **Relit fonte et formes**
  → <persisted-output>
    Output too large (35.3KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] bouts plats de a vers b ; ch : arrondi des aretes."""
    ...
    </persisted-output>
- 11:01 lit `fonte.py` (35…)
- 11:01 lit `formes.py`
- 11:01 **Relit les cotes de l'aile utiles au module**
  → 22:def droite(A, B):
    28:def rot(axe, deg):
    33:def tra(v): M = np.eye(4); M[:3, 3] = v; return M
    36:def matrice(P, Q, deg):
    41:def applique(M, P): P = np. […]  return ANGLE_TRAIN * float(lisse(e["train"], *ORDRE_TRAIN))
    421:def etat(e):
- 11:01 **Calcule la géométrie de l'aile au droit du radar**
  → ['AILERON_B0', 'AILERON_B1', 'AILERON_COURSE', 'AILERON_E', 'AILERON_H', 'AILERON_I', 'AMARRAGE', 'ANGLE_PORTE', 'ANGLE_TRAIN', 'AXE_E', 'AXE_I', 'AXE_RO […] dians(DIEDRE)) * (np.asarray(x, float) - 29.606) # hauteur de la corde a 25 %
- 11:01 **Relit l'outil de rendu et la file d'attente**
  → # -*- coding: utf-8 -*-
    """Images de controle d'une famille de pieces, dans n'importe quel etat, vues libres ou cameras calees sur des photos.
    blender -- […] use_nodes|DeprecationWarning|\.use_nodes = True"; } # bl <script> <arguments>
- 11:02 **Cale la caméra de la photo F-HEGM dans le repère de l'avion**
  → 30 43 rms 37.61 px [227.818 22.465 -33.485 -0.407 -0.596 -6.627 10.509 3.381 -9.527]
    30 44 rms 58.18 px [275.521 -3.288 -18.71 -0.032 -4.58 -8.17 -0.908 […] 2691065919 phase -8.137942643363504
    echelle px/in au radar 111.0353990902189
- 11:03 **Lit l'ancienne caméra F-HEGM pour initialiser le calage**
  → anneaux.py
    anneaux2.py
    anneaux_vue.py
    axe_deux_profils.py
    axe_trois_positions.py
    cam980.npy
    cam980.py
    chercher_prise_naca.py
    clair.py
    coupe.py
    dessin_car […] s[3:6]),2),'tau',round(s[-8],2),'k',round(s[-7],3),'ring',np.round(s[-6:],4))
- 11:03 **Lit la convention de caméra des anciens calages**
  → """camera of the F-HEGM photo (TBM 910, 5760x3840, 105 mm) from the boot screws of the LEFT wing ; frame: arm (aft), Y (left +), z up (quarter chord z=0  […]  aft %.2f right %.2f rms %.1f mm'%(H,*q2.x,1000*np.sqrt(np.mean(q2.fun**2))))
- 11:04 **Recale la caméra F-HEGM à partir de l'ancien calage**
  → det 1.0 pos0 [270.462 9.598 -9.289] xb0 [141.646 145.219 148.774 152.356 155.884 186.837 190.318 193.849 197.37 200.888 204.43 ]
    vis hautes rms 2.8 [[-1 […] 
    bord d'attaque a x=178 : y [-3.391] echelle px/in au radar 111.8231159674048
- 11:04 **Vérifie le sens de rotation du motif des vis du radôme**
  → 6:def ring(r,ph): # r = arm,Y,z,R,phase,pitch(nose down +)
    7- a=ph+r[4]; y=r[3]*np.sin(a); z=r[3]*np.cos(a); return np.c_[r[0]-z*np.tan(r[5]),r[1]+y,r[2] […] cherche/photos_videos/TBM910_F-HEGM_2018-05-28_radome_boudin_cloison_5760.jpg
- 11:04 **Affine le calage avec le piqué du radôme mieux tenu**
  → == poids du pique 3
    det 1.0 pos0 [270.462 9.598 -9.289] xb0 [141.646 145.219 148.774 152.356 155.884 186.837 190.318 193.849 197.37 200.888 204.43 ]
    vis […] bord d'attaque a x=178 : y [-3.391] echelle px/in au radar 112.12561392127667
- 11:05 lit `hegm_corps.jpg`
- 11:05 lit `n850_pod.jpg`
- 11:05 lit `ebace554_pod.jpg`
- 11:06 **Relève sur la peau les bords du collier et du mastic vus sur F-HEGM**
  → 171.2 BA [ 171.2 -4.48 -131.48] [2297.5 1919.62] bord boudin haut [2569.61 1496.1 ] bas [2416.58 2028.6 ]
    178 BA [ 178. -3.39 -131.68] [2885.78 1824.7 ] […] .77 -136.18]
     [3555. 1390. 182.46 0.68 -135.68]
     [3590. 1275. nan nan nan]]
- 11:06 **Projette l'intrados dans la photo pour comprendre le bord de mastic**
  → x 178
    [[-133. -135. -137. -139. -141. -143. -145. -148. -151. -154.8 -158. ]
     [ -4.65 -4.99 -5.31 -5.63 -5.96 -6.27 -6.52 -6.81 -7.01 -7.17 -7.23]
     [2 […] 2.14 1955.96 1989.1 2021.59 2052.25 2076.54 2102.37 2118.34 2127.92 2128.93]]
- 11:07 **Récupère les silhouettes déjà relevées et agrandit la photo de part et d'autre**
  → H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/hegm2.py:4:SU=np.array([(50,1637.9),(250,1616.),(450,1594.7),(650,1573.8),(3700, […] 4.,(G2.outline(y,ZL,G2.SL[:,0],1)-G2.SL[:,1])/5.])
    (1860, 1200)
    (1800, 1530)
- 11:07 lit `hegm_droite.jpg`
- 11:07 lit `hegm_gauche.jpg`
- 11:07 **Cale la caméra avec les silhouettes de l'aile et la plaque ronde**
  → === poids pique, tau : 0.5 0.01
    vis hautes rms 2.9 [[-0.7, -5.3], [-0.2, -3.9], [4.7, -3.3], [0.8, -1.6], [2.0, -1.4], [-1.4, 0.6], [-2.3, 0.0], [-5.6, 1 […] [140.83 144.46 148.07 151.7 155.28 186.53 190.03 193.58 197.12 200.65 204.2 ]
- 11:08 **Recale avec la focale EXIF et le rayon du radôme tenus**
  → === poids pique, tau : 0.3 0.01
    vis hautes rms 4.7 [[2.1, -7.1], [1.1, -5.4], [4.6, -4.6], [-0.4, -2.7], [-0.4, -2.3], [-4.6, -0.1], [-6.4, -0.5], [-9.2, […] es [139.24 142.93 146.6 150.29 153.91 185.5 189.03 192.6 196.16 199.7 203.27]
- 11:09 lit `ebace554.jpg`
- 11:09 **Cherche l'original EBACE 554 et les faits sur le calage du radar**
  → -rw-r--r-- 1 Rays 197121 2389068 Dec 23 11:30 TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg
    -rw-r--r-- 1 Rays 197121 2447034 Dec 23 11:30 TBM960_F-HAHF_2 […]  frame H | source: Handbook p.7.2.3 ; project root rib | confidence: estimate
- 11:09 **Relève de nouveau mastic, collier et plaque avec la caméra recalée**
  → Wed Dec 23 12:09:46 2026
    {'o': [178.00859939220615, -4.260808425667048, -128.88206744447606], 'u': [-0.0033335761285049888, 0.03961528255762284, 0.999209 […] 9]
     [4700. 1865. 191.67 -4.02 -139.32]
     [5020. 1870. 193.23 -4.28 -142.13]]
- 11:10 **Cale la photo N850BN prise de dessous**
  → == n850 cout 306
     boudin bas ext rms 10.0 [20.9, 1.6, 0.6, 3.7, 6.4]
     boudin bas int rms 3.2 [5.3, 2.6, 2.3, 0.5]
     aile ext rms 2.1 [3.0, 2.8, 0.6, 0. […]  pos [256.78 -76.04 -33.92] f 5986 y axe -4.49 pique -1.17 echelle 41.9 px/in
- 11:10 **Relève l'empreinte de la nacelle sur l'intrados depuis N850BN**
  → (1690, 2002)
    mastic
    [[ 955. 425. 184.76 -2.93 -131.88]
     [ 985. 500. 184.2 -4.02 -133.63]
     [1050. 560. 184.03 -4.48 -136.36]
     [1100. 600. 184.04 -4.7 […]  int
    [[ 520. 755. 169.72 -5.68 -133.13]
     [ 385. 690. 166.02 -2.76 -132.22]]
- 11:10 lit `n850_q.jpg`
- 11:11 **Relit la carte de la peau et regarde les fichiers des voisins**
  → # ------------------------------------------------------------------ profil : NACA 5 chiffres, ligne moyenne 430
    E_BF = .13 # epaisseur du bord de fuite  […]  11:33 references
    -rw-r--r-- 1 Rays 197121 19907 Dec 23 10:32 surface_aile.py
- 11:11 **Liste les encombrements des pièces du fuselage déjà modélisé**
  → Wed Dec 23 12:11:53 2026
    total 5580
    drwxr-xr-x 1 Rays 197121 0 Dec 23 11:33 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 12:10 ..
    -rw-r--r-- 1 Rays 197121 5707349 […] 3.4 -117.5 128
    CTX_VITRE_PILOTE_VIS x 21.9 26.0 y 9.8 26.7 a -143.9 -117.1 72
- 11:12 **Cherche des repères du fuselage utilisables pour le calage**
  → CTX_CABINE_ACCOUDOIR_DROIT x -24.1 -20.8 y 1.0 7.0 a -140.8 -116.6 301
    CTX_CABINE_ACCOUDOIRS_PAROIS x -22.4 22.7 y -0.7 8.6 a -236.0 -182.4 357
    CTX_CABIN […] .2 -131.8 6
    CTX_ETIQUETTE_CAB_POMPE x -4.2 -3.7 y 31.2 31.8 a -132.3 -131.9 6
- 11:12 **Recadre la photo EBACE de côté pour y pointer des repères**
  → (1800, 1315)
    (1800, 1131)
    (1800, 1236)
- 11:12 **Cherche le cône, le pneu avant et l'empennage dans le modèle du fuselage**
  → CTX_VITRE_PB_DEGIVRAGE x -14.0 14.0 y 17.6 31.7 a -125.2 -97.4 247
    CTX_VITRE_PB_G x 1.6 24.7 y 15.0 32.0 a -128.7 -96.8 202
    CTX_VITRE_PB_JOINT x -24.8 24 […] RMAN
     12 CTX_MP
     51 CTX_PC
     6 CTX_PEAU
     40 CTX_PP
     10 CTX_RAMPE
     33 CTX_VITRE
- 11:12 lit `eb_a.jpg`
- 11:12 lit `eb_b.jpg`
- 11:12 lit `eb_c.jpg`
- 11:12 **Cale la photo EBACE de côté sur le fuselage et lit l'axe du radôme**
  → cout 38.8 pos [ 494.7 18.03 -114.32] f 3828
     hublot 1 ecart px [-0.36 0.11]
     hublot 2 ecart px [3.34 0.16]
     hublot 3 ecart px [ 0.73 -0.22]
     TAS toit […]  1.6 1.9 1.4 3.1 -0.8]
    echelle au radar 12.1 px/in nez y -2.4251011612230537
- 11:15 lit `CONTRAT.md`
- 11:15 lit `equipement.md`
- 11:15 **Relit la bibliothèque de géométrie**
  → Wed Dec 23 12:15:56 2026
    total 212
    drwxr-xr-x 1 Rays 197121 0 Dec 23 12:15 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 10:16 ..
    -rw-r--r-- 1 Rays 197121 11739 De […] =False, margin=0.0)
     bpy.ops.object.mode_set(mode="OBJECT")
     return n, fendus
- 11:15 **Relit la bibliothèque de tôlerie**
  → # -*- coding: utf-8 -*-
    """Tolerie : panneaux, cadres, joints et vis poses sur une surface de reference.
    
    Tout se dessine a plat sur une Carte : (u, v) e […] eres."""
     from geo import somme
     return somme([piece.T(M) for M in matrices])
- 11:15 **Relit la bibliothèque de champs de distance**
  → # -*- coding: utf-8 -*-
    """Pieces de fonderie et de forge : volumes simples reunis par des conges, comme une vraie piece moulee.
    
    Un volume est un champ  […] ts, %.1f s" % (nom, n0, len(F), ni, time.time() - t0), flush=True)
     return ob
- 11:16 **Relit la bibliothèque des formes**
  → # -*- coding: utf-8 -*-
    """Formes communes au moteur, a son entourage et au capot : tubes coudes, gaines, colliers, connecteurs, boulonnerie.
    
    Repere  […] om=mort, context="FACES"); bm.to_mesh(me); me.update()
     bm.free()
     return n
- 11:16 **Lit la peau écrite par le voisin et la famille**
  → # -*- coding: utf-8 -*-
    """Ailes du TBM 960, module « peau » : peaux d'extrados et d'intrados, boudins de degivrage et leurs vis, plaques de visite, cloi […] ": dict(cote="d", pieces=est_train)}
    TOUJOURS = ("volet", "aileron", "train")
- 11:16 **Recale N850BN avec la symétrie de la fente et relève l'empreinte**
  → cout 730 pos [ 316.88 -120.6 32.48] f 10363
     [16.4, 0.1, 0.6, 1.6, 2.4]
     [3.1, 4.0, 3.4, 4.4]
     [5.0, 11.9, 7.6, -0.0, -5.1, -3.1, -1.5, -3.4, -5.7, -5 […]  [12.0, 2.1, 67.4, -33.7]
    [[ 183.18 -5.83 -144.5 ]
     [ 174.02 -7.29 -147.87]
- 11:18 **Relit la silhouette de côté du radar dans le repère de l'avion**
  → # -*- coding: utf-8 -*-
    """outils : camera d'une photo -> projection de points H, rayon d'un pixel, intersection avec la peau ; trace de points sur une c […] [ 2.62 -138.6 ]
     [ 2.4 -137.37]]
    joint [[ 2.64 -134.18]
     [ -8.65 -133.94]]
- 11:19 **Agrandit le raccord du radar vu de côté**
  → (1800, 945)
- 11:19 lit `eb_pod2.jpg`
- 11:19 lit `hegm_corps.jpg`
- 11:20 **Liste les images d'équipements**
  → total 24252
    drwxr-xr-x 1 Rays 197121 0 Dec 23 10:14 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 08:54 ..
    drwxr-xr-x 1 Rays 197121 0 Dec 23 10:15 _vues
    -rw-r--r-- […] 
    n961_tout.jpg
    off_dessus.jpg
    off_dessus_pod.jpg
    t980_dessus.jpg
    t980_pod.jpg
- 11:20 **Assemble des planches de références des sondes et du radar**
  → n960dh_radar.jpg (1800, 480)
    oeemh_radar_tip.jpg (1890, 810)
    pl_radar.jpg (2000, 428)
    fhahf_pitot_tiedown.jpg (1850, 750)
    n961pg_pitot_tiedown.jpg (1 […] jpg (1860, 682)
    n961pg_vane_fence.jpg (1848, 968)
    pl_sondes.jpg (2000, 928)
- 11:20 lit `pl_radar.jpg`
- 11:20 lit `pl_sondes.jpg`
- 11:22 **Relit les faits sur les petits équipements et leurs cotes**
  → ls: cannot access '/h/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/*.txt': No such file or directory
    grep: /h/TBM 980/TBM 960/TBM projet tempo/ailes/ […] ct(x=171.5, a=-165.0, l=mm(40.0), h=mm(45.0)) # anneau d'amarrage sous l'aile
- 11:22 lit `dga_bouchon.jpg`
- 11:22 **Retrouve et relit les faits d'équipements 35 à 107**
  → <persisted-output>
    Output too large (32.9KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] 40.pdf ; PIM 900 pdf p.735-761 | confidence: official
    ...
    </persisted-output>
- 11:23 **Lit les faits sur le radar, les sondes et le carburant**
  → topic: radar unit data | fact: GWX 70: unit 8.6 lb, 10-inch antenna 0.7 lb, 12-inch 0.9 lb. Swept hemisphere radius 5.69 in (144.5 mm) with 10-inch, 6.73 […]  strainer and return pipe inside. | appliesTo: TBM 960 | confidence: official
- 11:23 **Lit les faits sur les purges, l'amarrage et les marquages**
  → topic: fuel vent fairing | fact: On the 850, 940 and 960 photos the vent shows as a small white half-bullet fairing: pointed front, flat open rear, 85-95 […]  wing. | appliesTo: general practice, not TBM-specific | confidence: official
- 11:25 **Regarde un exemple de dessins d'étiquettes et comment l'outil les pose**
  → CAHIER.md
    comportements_gpu.py
    cotes_gpu.py
    decors
    dessins_gpu_cable.py
    dessins_gpu_marquages.py
    famille.py
    fiches
    mouv_gpu_cable.py
    mouv_gpu_caisse.py
    m […] h=f, compress=True); print("enregistre", f, "en %.1f s" % (time.time() - T0))
- 11:25 **Vérifie les cotes du bord d'attaque et la liste des finitions**
  → Exit code 1
    170 BA [ 170. -4.799 -131.442] a_ba -131.441852 BOUDIN_B v 2.010200713835181 BOUDIN_H v -6.24192709975988
    171.2 BA [ 171.2 -4.663 -131.477]  […] din>", line 12, in <module>
    ModuleNotFoundError: No module named 'finitions'
- 11:25 **Liste les finitions communes et relit la pose des étiquettes**
  → fonte_grise ((.300, .310, .312), .46, 0, .05, .06, ((.50, .50, .49), .30), .45, "fonderie de magnésium peinte gris"),
    fonte_sombre ((.140, .138, .130),  […] nes.py
    squelette.py
    tolerie.py
    verifier_export.py
    verifier_famille.py
    voir.py
- 11:26 **Relève l'oreille du collier et la vis grise sur la peau**
  → Wed Dec 23 12:26:12 2026
    20:b_ = np.pi / 2 * np.linspace(0, 1, 60); PR = np.r_[np.stack([np.linspace(0, 5.0, 12), np.full(12, 1.0)], 1), np.stack([5.0 +  […] 83.8 12. 183.8 -5.62 -143.49 25.93]
     [ 184.8 12. 184.8 -5.51 -143.52 50.09]]
- 11:26 **Prépare la vue officielle de dessus du radar**
  → (1500, 1500)
- 11:26 lit `off_dessus_pod.jpg`
- 11:26 **Assemble quatre vues de dessus du radar**
  → fhahf_air_pod.jpg (1800, 762)
    t980_pod.jpg (1800, 900)
    guide06_pod.jpg (1800, 1487)
    dga_pod.jpg (1800, 1137)
    (2000, 1326)
- 11:26 lit `pl_dessus.jpg`
- 11:30 écrit `pieces_aile_equipement.py`
- 11:32 **Corrige le module, dessine les étiquettes et construit une première fois**
  → ok
    equipement : 12 images dans C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\atelier\aile\decors ; nouvelles ['eq_amarrage.png', 'eq […] e/equipement\equipement.blend en 11.5 s
    Blender quit
    Wed Dec 23 12:33:18 2026
- 11:33 **Liste l'état du dossier et relit l'outil de rendu**
  → Wed Dec 23 12:33:40 2026
    total 464
    drwxr-xr-x 1 Rays 197121 0 Dec 23 12:33 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 10:16 ..
    -rw-r--r-- 1 Rays 197121 11739 De […]  ce).normalized(), q["large"]); rend(os.path.join(OUT, "r_%s.png" % v), W, H)
- 11:33 **Contrôle le module et relit les caméras calées**
  → DEFAUT EQ_PURGE_EXT bord ouvert : 10 aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)
    DEFAUT EQ_PURGE_INT bord ouvert : 10 aretes (mettre o[' […] 2560, 'image': 'photos_videos/TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg'}
- 11:33 **Écrit les programmes de rendu depuis la caméra photo et compare à F-HEGM**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun
     ~~~~~~~~~~^^^^^^
     File "<frozen os>", line 717, in __getitem__
    KeyError […] /atelier/travail/aile/equipement/vues/cam_hegm.png'
    Wed Dec 23 12:34:02 2026
- 11:34 **Rend depuis la caméra F-HEGM et mêle à la photo**
  → RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/equipement/vues\cam_hegm.png
    Blender quit
    (2200, 1210)
    Wed Dec 23 12:34:22 2026
- 11:34 lit `mele_hegm.jpg`

## Dernières étapes (en détail)
- 11:35 **Rend la zone du collier et du corps et la compare à la photo F-HEGM**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
"$PY" - "$TR/equipement/photo.py" "$TR/equipement/mele.py" <<'EOF'
import sys
f=sys.argv[1]; s=open(f,encoding="utf8").read()
s=s.replace("C = json.load(", "voir.SC.render.film_transparent = bool(voir.Q.get('alpha')); voir.SC.render.image_settings.color_mode = 'RGBA' if voir.Q.get('alpha') else 'RGB'\nC = json.load(",1); open(f,"w",encoding="utf8").write(s)
f=sys.argv[2]; s='''# mêle une photo et un rendu : mele.py <photo> <rendu> <sortie> x0 y0 w h ; donne photo, rendu, fondu et contours du rendu sur la photo (silhouette en jaune si le rendu a un canal alpha)
import sys
from PIL import Image, ImageFilter, ImageChops, ImageOps
Image.MAX_IMAGE_PIXELS = None
p, r, s = sys.argv[1:4]; x0, y0, w, h = map(float, sys.argv[4:8]); R0 = Image.open(r); al = R0.getchannel("A") if R0.mode == "RGBA" else None; R = R0.convert("RGB"); P = Image.open(p).convert("RGB").crop((round(x0), round(y0), round(x0 + w), rou […] ; print(O.size)
'''
open(f,"w",encoding="utf8").write(s)
EOF
bl "$TR/equipement/photo.py" "$TR/equipement/equipement.blend" "$TR/equipement/vues" alpha=1 ech=24 cams=hegm:3000:1150:1500:1300:1100:hegm_b 2>&1 | grep -v "^$" | tail -5
REF="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"
"$PY" "$TR/equipement/mele.py" "$REF/photos_videos/TBM910_F-HEGM_2018-05-28_radome_boudin_cloison_5760.jpg" "$TR/equipement/vues/cam_hegm_b.png" "$TR/equipement/vues/mele_hegm_b.jpg" 3000 1150 1500 1300; date
  ```
  → RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/equipement/vues\cam_hegm_b.png
    Blender quit
    (2200, 1906)
    Wed Dec 23 12:35:34 2026
- 11:35 lit `mele_hegm_b.jpg`
- 11:36 **Agrandit l'oreille du collier sur la photo F-HEGM avec contraste étiré**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
cd "$TR/equipement"; "$PY" - <<'EOF'
from PIL import Image, ImageOps, ImageEnhance, ImageDraw
Image.MAX_IMAGE_PIXELS=None
P=Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM910_F-HEGM_2018-05-28_radome_boudin_cloison_5760.jpg").convert("RGB")
c=P.crop((3300,1200,3780,1800)); a=c.resize((1440,1800),Image.LANCZOS)
# étire le contraste des clairs
b=a.point(lambda v: max(0,min(255,int((v-150)*255/105))))
o=Image.new("RGB",(2880,1800)); o.paste(a,(0,0)); o.paste(b,(1440,0)); o=o.resize((1920,1200),Image.LANCZOS); o.save("ref/hegm_oreille.jpg",quality=92)
EOF
cd "/h/TBM 980/TBM 960"
  ```
  → (Bash completed with no output)
- 11:36 lit `hegm_oreille.jpg`
- 11:36 **Calcule la forme du bord de l'oreille dans des plans x constants**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
cat "$TR/equipement/trc.py"; cat > "$TR/equipement/essai6.py" <<'EOF'
import numpy as np, sys
from trc import *
from cotes_aile import PEAU, uv, y_haut, y_bas
c = cam("hegm")
E = [(215,1058),(243,1000),(260,900),(300,740),(350,600),(400,460),(450,355),(520,250),(590,150)]; E = [(3300+x/2,1200+y/2) for x,y in E]
AR = [(588,150),(470,165),(330,195),(265,212)]; AR = [(3300+x/2,1200+y/2) for x,y in AR]
CA = [(265,212),(300,160),(350,135),(430,118)]; CA = [(3300+x/2,1200+y/2) for x,y in CA]
R = np.array(c["R"]); pos = np.array(c["pos"])
def ray(p): d = R.T @ np.array([(p[0]-c["cx"])/c["f"], (p[1]-c["cy"])/c["f"], 1.0]); return pos, d/np.linalg.norm(d)
for xe in (182.6, 183.2, 183.8, 184.3):
 print("x =", xe, "a_ba", round(float(G.a_ba(xe)),2))
 for p in E:
 o, d = ray(p); t = (xe - o[0])/d[0]; P = o + t*d
 try: yh = float(np.ravel(y_haut(xe, P[2]))[0]); 
 except Exception as e: yh = float("nan")
 # dis […] (3.0, 3.5, 4.0):
 print(" da", da)
 for p in AR:
 o, d = ray(p); x = 182.0
 for _ in range(20): t = (float(G.a_ba(x)) - da - o[2])/d[2]; P = o + t*d; x = P[0]
 v = np.linspace(-12, 0, 3001); S = PEAU.point(np.stack([np.full(len(v), -x), v], 1)); k = np.argmin(np.hypot(S[:,1]-P[1], S[:,2]-P[2])); n = PEAU.normale(np.array([[-x, v[k]]]))[0]
 print(" x %.2f y %.2f a %.2f | hauteur %.2f" % (P[0], P[1], P[2], (P - S[k]) @ n))
EOF
cd "$TR/equipement"; FDW="$FD" "$PY" essai6.py; cd "/h/TBM 980/TBM 960"
  ```
  → # -*- coding: utf-8 -*-
    """outils : camera d'une photo -> projection de points H, rayon d'un pixel, intersection avec la peau ; trace de points sur une copie reduite de la photo (dossier d'essais)"""
    import sys, os, json, math
    FD = os.environ["FDW"]; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, FD); sys.path.insert(0, ICI)
    import numpy as np, cotes_aile as G
    REF = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"
    CAMS = json.load(open(ICI + "/cams.json"))
    def cam(n): c = dict(CAMS[n]); c["R"] = np.array(c["R"]); c["pos"] = np.array(c["pos"]); return c
    def proj(c, X): q = (np.asarray(X, float) - c["pos"]) @ c["R"].T; return np.stack([c["cx"] + c["f"] * q[..., 0] / q[..., 2], c["cy"] + c["f"] * q[ […]  0.80
     da 3.5
     x 182.65 y 1.34 a -135.32 | hauteur 0.73
     x 182.01 y 1.27 a -135.30 | hauteur 0.72
     x 181.23 y 1.12 a -135.28 | hauteur 0.66
     x 180.87 y 1.04 a -135.26 | hauteur 0.62
     da 4.0
     x 182.29 y 1.31 a -135.81 | hauteur 0.57
     x 181.64 y 1.23 a -135.79 | hauteur 0.56
     x 180.86 y 1.09 a -135.76 | hauteur 0.50
     x 180.50 y 1.01 a -135.75 | hauteur 0.46
- 11:37 lit `pl_dessus.jpg`
- 11:37 lit `off_dessus_pod.jpg`
- 11:37 lit `pl_radar.jpg`
- 11:37 **Projette le pied de l'ombre et le bord du boudin sur la peau**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
cat > "$TR/equipement/essai7.py" <<'EOF'
import numpy as np, sys
from trc import *
from cotes_aile import PEAU, uv
c = cam("hegm")
L = dict(pied_gris=[(565,345),(500,450),(440,560),(390,650),(350,720),(312,830),(285,930),(262,1010),(245,1080),(240,1150)], bord_boudin=[(760,330),(700,420),(620,520),(560,620),(500,720),(450,820),(410,920),(390,1020),(385,1100),(388,1200)], bord_oreille=[(215,1058),(243,1000),(260,900),(300,740),(350,600),(400,460),(450,355),(520,250),(590,150)], joint_haut=[(450,352),(565,345),(760,330),(955,315)], mastic=[(200,1065),(220,1130),(240,1195)])
for n, Q in L.items():
 P = coupe(c, [(3300+x/2,1200+y/2) for x,y in Q], dans_aile, 60, 260)
 print(n)
 for q, p in zip(Q, P):
 x = p[0]; v = np.linspace(-12, 9, 4201); S = PEAU.point(np.stack([np.full(len(v), -x), v], 1)); k = np.argmin(np.hypot(S[:,1]-p[1], S[:,2]-p[2])); print(" ", q, "x %.2f y %.2f a %.2f v %.2f" % (*p, v[k]))
EOF
cd "$TR/equipement"; FDW="$FD" "$PY" essai7.py; cd "/h/TBM 980/TBM 960"
  ```
  → pied_gris
     (565, 345) x 182.65 y 0.48 a -135.11 v -5.56
     (500, 450) x 182.95 y 0.08 a -134.20 v -4.54
     (440, 560) x 183.15 y -0.35 a -133.46 v -3.68
     (390, 650) x 183.22 y -0.71 a -132.98 v -3.06
     (350, 720) x 183.23 y -0.99 a -132.67 v -2.64
     (312, 830) x 183.31 y -1.45 a -132.26 v -2.02
     (285, 930) x 183.36 y -1.86 a -131.97 v -1.51
     (262, 1010) x 183.33 y -2.20 a -131.83 v -1.14
     (245, 1080) x 183.22 y -2.52 a -131.83 v -0.85
     (240, 1150) x 183.18 y -2.83 a -131.83 v -0.50
    bord_boudin
     (760, 330) x 183.76 y 0.57 a -135.07 v -5.48
     (700, 420) x 183.99 y 0.23 a -134.30 v -4.62
     (620, 520) x 184.03 y -0.16 a -133.62 v -3.83
     (560, 620) x 184.09 y -0.56 a -133.07 v -3.14
     (500, 720) x 184.08 y -0.97 a -132.62 […] 8.78 v -9.44
    joint_haut
     (450, 352) x 181.98 y 0.44 a -135.15 v -5.63
     (565, 345) x 182.65 y 0.48 a -135.11 v -5.56
     (760, 330) x 183.76 y 0.57 a -135.07 v -5.48
     (955, 315) x 184.86 y 0.66 a -135.04 v -5.40
    mastic
     (200, 1065) x 183.00 y -2.45 a -131.80 v -0.93
     (220, 1130) x 183.08 y -2.74 a -131.83 v -0.62
     (240, 1195) x 183.19 y -3.02 a -131.82 v -0.29
- 11:38 **Construit avec le module peau et refait la comparaison F-HEGM**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; date
bl "$CO/construire.py" "$TR/equipement" brut modules=equipement,peau nom=avec_peau.blend 2>&1 | grep -v "^$" | tail -30
bl "$TR/equipement/photo.py" "$TR/equipement/avec_peau.blend" "$TR/equipement/vues" ech=24 cams=hegm:3000:1150:1500:1300:1100:hegm_b 2>&1 | grep -v "^$" | tail -3
REF="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"
"$PY" "$TR/equipement/mele.py" "$REF/photos_videos/TBM910_F-HEGM_2018-05-28_radome_boudin_cloison_5760.jpg" "$TR/equipement/vues/cam_hegm_b.png" "$TR/equipement/vues/mele_hegm_b.jpg" 3000 1150 1500 1300; date
  ```
  → Wed Dec 23 12:38:09 2026
     fonte EQ_RADAR_COLLIER 301700 -> 2300 triangles, 12 ilots, 5.2 s
     fonte EQ_RADAR_CORPS 260356 -> 1250 triangles, 8 ilots, 2.2 s
     fonte EQ_RADAR_QUEUE 128964 -> 520 triangles, 5 ilots, 1.0 s
     fonte EQ_PITOT_TUBE 45788 -> 780 triangles, 6 ilots, 0.7 s
    module equipement 39 objets 21397 triangles 9.9 s
     4 lignes a peindre
    module peau 40 objets 35200 triangles 2.3 s
     decor eq_jet_arriere relief 0.003 in hauteur -0.00
     decor eq_jet_avant relief 0.012 in hauteur -0.01
     decor eq_placard_carburant relief 0.008 in hauteur -0.00
     decor eq_bouchon_textes relief 0.005 in hauteur 0.00
     decor eq_bouchon_poignee relief 0.000 in hauteur 0.01
     decor eq_amarrage relief 0.001 in hauteur -0.00
     decor eq_purge_ext relie […] 'EQ_RADOME_VIS'), (1250, 'EQ_RADAR_CORPS')]
    enregistre C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/equipement\avec_peau.blend en 12.4 s
    Blender quit
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/equipement/vues\cam_hegm_b.png
    Blender quit
    (2200, 1906)
    Wed Dec 23 12:38:44 2026
- 11:38 lit `mele_hegm_b.jpg`
- 11:39 **Cherche dans les faits et la liste des photos les vues du collier**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
cd "$TR/equipement"; grep -n "" "/h/TBM 980/TBM 960/TBM projet tempo/ailes/faits/faits_equipements.txt" | grep -i -n "oreill\|collier\|F-HAHF\|dessus" | head -40; ls "/h/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/" | head; ls "/h/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos" | head -120; "$PY" - <<'EOF'
from PIL import Image
for n in ("fhahf_air_pod","guide06_pod","t980_pod","dga_pod","off_dessus_pod","dfbnv_pod","dfbnv_pod2"):
 print(n, Image.open("ref/%s.jpg"%n).size)
EOF
cd "/h/TBM 980/TBM 960"
  ```
  → 6:6:topic: winglet shape | fact: Shape by height below the top: mean-surface Y / leading-edge arm / trailing-edge arm (m) / max thickness (mm). 0: 6.405 / 5.550 / 5.793 / 31. -0.10 m: 6.380 / 5.449 / 5.765 / 37. -0.20: 6.360 / 5.350 / 5.728 / 36. -0.30: 6.333 / 5.250 / 5.690 / 43. -0.40: 6.291 / 5.133 / 5.652 / 83. -0.45: 6.253 / 4.985 / 5.630. -0.50: 6.106 / 4.611 / 5.612. Full table in the dimension topic. | value: outermost point x 252.6 in (Y 6.4165 m); top LE a -175.3, top TE a -184.8 | appliesTo: TBM 900 to 960 | source: Dimension topic: H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/table_winglet_960.csv (from TBM 960 F-HAHF photos) | confidence: estimate
    10:10:topic: winglet surface | fact: Outer face is  […] 0_Alize.jpg
    livree_officielle_TBM980_Meltem.jpg
    livree_officielle_TBM980_Mistral.jpg
    livree_officielle_TBM980_Sirocco.jpg
    livree_officielle_TBM980_Tehuano.jpg
    livree_officielle_TBM980_Zephyr.jpg
    fhahf_air_pod (1800, 762)
    guide06_pod (1800, 1487)
    t980_pod (1800, 900)
    dga_pod (1800, 1137)
    off_dessus_pod (1500, 1500)
    dfbnv_pod (1600, 1067)
    dfbnv_pod2 (1800, 559)
- 11:39 **Fait une planche de photos où le radar pourrait être bien visible**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
cd "$TR/equipement"; "$PY" - <<'EOF'
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
R="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"
L="TBM980_AOPA_2608t-1_air_dessus_6000 TBM980_AOPA_260115-3_air_dessus_avant_droite_4000 TBM960_N132_2025-04-30_sol_dessus_aile TBM940_DGA1372_2021_sol_dessus_gauche_volets34_3488 TBM940_1000e_air_to_air_2020-09_dessus_2000 TBM960_N960DH_2023-07-29_3840 TBM960_N330KT_2024-04-09_6000 TBM960_N14NX_2025-04-12_5184 TBM960_N4MD_2024-11-09_6000 TBM930_F-WWRR_porte_aile_dessus TBM960_OE-EMH_2024-12_3800 TBM960_F-HAHF_2022_air_dessus_avant_gauche_2560 TBM930_F-WWRR_aile_gauche_premier_plan TBM930_F-WWRR_face_contre_plongee TBM900_N694PB_air_to_air_2015-07-21 TBM960_N132_2026-03-25_dessous".split()
W=500; O=Image.new("RGB",(4*W,4*340)); d=ImageDraw.Draw(O)
for i,n in enumerate(L):
 im=Image.open(R+n+".jpg").convert("RGB"); s=im.size; im.thumbnail((W,320)); x,y=(i%4)*W,(i//4)*340; O.paste(im,(x,y+18)); d.text((x+4,y+2),"%s %s"%(n[:52],s),fill=(255,255,0))
O.save("ref/planche_a.jpg",quality=88)
EOF
cd "/h/TBM 980/TBM 960"
  ```
  → (Bash completed with no output)
- 11:39 lit `planche_a.jpg`
- 11:39 **Recadre le radar sur six photos en haute définition**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
cd "$TR/equipement"; "$PY" - <<'EOF'
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
R="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"
L=[("TBM960_N330KT_2024-04-09_6000",(2450,2200,3650,2800)),("TBM960_N960DH_2023-07-29_3840",(2350,1250,3150,1650)),("TBM980_AOPA_260115-3_air_dessus_avant_droite_4000",(3150,520,3750,820)),("TBM900_N694PB_air_to_air_2015-07-21",(2600,1850,3300,2200)),("TBM960_OE-EMH_2024-12_3800",(2550,1500,3150,1800)),("TBM940_DGA1372_2021_sol_dessus_gauche_volets34_3488",(500,1230,1100,1530))]
O=Image.new("RGB",(2000,1560)); d=ImageDraw.Draw(O)
for i,(n,b) in enumerate(L):
 im=Image.open(R+n+".jpg").convert("RGB").crop(b).resize((1000,500),Image.LANCZOS); x,y=(i%2)*1000,(i//2)*520; O.paste(im,(x,y+18)); d.text((x+4,y+2),"%s %s"%(n[:60],b),fill=(255,255,0))
O.save("ref/planche_b.jpg",quality=90)
EOF
cd "/h/TBM 980/TBM 960"
  ```
  → (Bash completed with no output)
- 11:39 lit `planche_b.jpg`
- 11:40 **Agrandit le collier du radar sur quatre photos**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
cd "$TR/equipement"; "$PY" - <<'EOF'
from PIL import Image, ImageDraw, ImageEnhance
Image.MAX_IMAGE_PIXELS=None
R="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"
L=[("TBM980_AOPA_260115-3_air_dessus_avant_droite_4000",(3240,670,3440,820)),("TBM960_N960DH_2023-07-29_3840",(2600,1350,2800,1500)),("TBM900_N694PB_air_to_air_2015-07-21",(2900,1930,3100,2080)),("TBM940_DGA1372_2021_sol_dessus_gauche_volets34_3488",(560,1255,760,1405))]
O=Image.new("RGB",(2000,1540)); d=ImageDraw.Draw(O)
for i,(n,b) in enumerate(L):
 im=Image.open(R+n+".jpg").convert("RGB").crop(b).resize((1000,750),Image.LANCZOS); x,y=(i%2)*1000,(i//2)*770; O.paste(im,(x,y+18)); d.text((x+4,y+2),"%s %s"%(n[:60],b),fill=(255,255,0))
O.save("ref/planche_c.jpg",quality=92)
EOF
cd "/h/TBM 980/TBM 960"
  ```
  → (Bash completed with no output)
- 11:40 lit `planche_c.jpg`
- 11:41 **Agrandit le collier vu de côté à EBACE**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
cd "$TR/equipement"; "$PY" - <<'EOF'
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
R="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"
a=Image.open(R+"TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg").convert("RGB").crop((1590,1160,1790,1290)).resize((1000,650),Image.LANCZOS)
b=a.point(lambda v:max(0,min(255,int((v-120)*255/135))))
im=Image.open(R+"TBM960_F-HAHF_2023-05_EBACE_EB237651_3840.jpg").convert("RGB"); print(im.size)
c=Image.open("ref/ebace651_pod.jpg").convert("RGB"); print(c.size); c.thumbnail((1000,650))
d=Image.open("ref/ebace554_pod.jpg").convert("RGB"); d.thumbnail((1000,650))
O=Image.new("RGB",(2000,1300)); O.paste(a,(0,0)); O.paste(b,(1000,0)); O.paste(c,(0,650)); O.paste(d,(1000,650)); O.save("ref/planche_d.jpg",quality=92)
EOF
cd "/h/TBM 980/TBM 960"
  ```
  → (3840, 2560)
    (1800, 675)
- 11:41 lit `planche_d.jpg`
