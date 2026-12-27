# Journal condensé de la session coupée, module « gauchissement »

Heures en temps universel (ajouter 1 h). Les images vues ne sont pas reprises ici ; celles qui ont été fabriquées sont dans le dossier de travail du module.

## Début (résumé)
**10:54** Je commence par lire les documents dans l'ordre demandé.
- 10:54 lit `CONTRAT.md`
- 10:54 lit `CAHIER.md`
- 10:54 lit `cotes_aile.py`
- 10:54 lit `famille.py`
- 10:54 lit `gauchissement.md`
- 10:54 **Charger l'environnement et lister les dossiers**
  → SP=/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad W=C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad PY=/c/Users/Rays […] 1 0 Dec 23 11:43 ..
    -rw-r--r-- 1 Rays 197121 5707349 Dec 23 11:33 avion.blend
- 10:54 **Lire l'en-tête de surface_aile.py**
  → # -*- coding: utf-8 -*-
    """Surface exterieure de l'aile gauche du TBM 960, de la nervure d'emplanture (x = 29,6 in) au sommet du winglet. numpy seul (mar […] 'amincissement
    
    
    def _chemin():
     """stations q, points (x, y) de la corde a 2
- 10:54 **Lire les faits sur les ailerons, lignes 2 à 30**
  → total 1336
    drwxr-xr-x 1 Rays 197121 0 Dec 23 11:39 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 09:42 ..
    -rw-r--r-- 1 Rays 197121 48612 Dec 23 11:39 faits_aileron […]  source: RIAT 2019 and Alamy 2CCA7TG | confidence: estimate | value: +/-15 mm
- 10:55 **Lire les faits sur les ailerons, lignes 31 à 56**
  → topic: Trim wiring | fact: Wire from the pedestal to the wing root, along the leading edge almost to the tip, then aft to the actuator at the inboard end […] zonaws.com/2026/11/C-GOWX_Salvage-Tender.pdf p.3-12 | confidence: third-party
- 10:55 **Lire les faits sur les ailerons, lignes 57 à 115**
  → topic: Simulator captures (checklist only) | fact: The six captures confirm that these parts exist: rod blister with three-screw base, two-walled channel […] ze and place of the balance weight.
    Any gap seal: none seen, none documented.
- 10:55 **Lire les faits cités des trois autres fichiers**
  → === faits_cotes 8p;10,13p;34,36p
    topic: TABLE 2 lines of boot, flap, spoiler, aileron, tab every 0.25 m (arms in m) | fact: Row format: |y|: boot rear ed […] 0, https://aeroval.com/ref/?search=daher-socata&pg=209 | confidence: estimate
- 10:55 **Lister les références et la table de points**
  → /h/TBM 980/TBM 960/TBM projet tempo/ailes/recherche:
    total 156
    drwxr-xr-x 1 Rays 197121 0 Dec 23 08:54 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 09:42 ..
    drwxr […] 00;244.1;-164.60;125;2.5;interieur;960 (schema a l'echelle);PIM 960 fig 7.4.1
- 10:55 **Vérifier les tailles des images de référence**
  → ailerons/TBM930_N2PD_spoiler_G_leve.jpg (1900, 407) RGB
    photos_videos/TBM930_N2PD_2018-05-28_arriere_exact_spoiler_leve_5760.jpg (5760, 3840) RGB
    ailer […] 0, 1375) RGB
    ailerons/TBM900_usine2014_Alamy2CCA7TG_1300.jpg (1300, 956) RGB
**10:55** Je regarde maintenant chaque image citée.
- 10:55 lit `TBM930_N2PD_spoiler_G_leve.jpg`
- 10:55 lit `fig742_C_spoiler_control.png`
- 10:55 lit `fig742_D_aileron_control.png`
- 10:55 lit `fig744_B_actuator.png`
- 10:55 lit `TBM700_N101NX_logement_spoiler_D.jpg`
- 10:55 lit `TBM700_N101NX_baie_aileron_G_dessous_grille.jpg`
- 10:55 lit `TBM700_N101NX_ferrure_charniere_ext_G_zoom_grille.jpg`
- 10:55 lit `TBM700_N101NX_nervure_saumon_G_grille.jpg`
- 10:55 lit `TBM940_DGA1372_spoiler_G_encoche.jpg`
- 10:55 lit `TBM940_DGA1372_aileron_G_dessus.jpg`
- 10:55 lit `TBM940_DFBNV_bande_fixe_aileron_D.jpg`
- 10:55 lit `TBM900_usine2014_Alamy2CCA7TG_1300.jpg`
- 10:55 lit `commande_spoiler_LH_2148706.jpg`
- 10:55 lit `TBM900_usine2014_biellettes_compensateur_nues.jpg`
- 10:55 lit `TBM930_N2PD_spoiler_G_leve_ferrure_int.jpg`
- 10:55 lit `TBM930_N2PD_spoiler_G_leve_charniere_ext.jpg`
- 10:55 lit `TBM910_N910ZB_spoiler_arriere.jpg`
- 10:55 lit `TBM850_N850BN_carenage_biellettes_3vis.jpg`
- 10:56 lit `TBM700_N101NX_commande_spoiler_LH_zoom.jpg`
- 10:56 lit `TBM850_CGOWX_saumon_D_arrache_renvoi.jpg`
- 10:56 lit `PIM960_fig741_500dpi.png`
- 10:56 lit `TBM700_N101NX_ferrure_charniere_ext_D_dessous_grille.jpg`
- 10:56 lit `TBM700_N101NX_bout_int_baie_aileron_G_grille.jpg`
- 10:56 lit `plan_points_aileron_spoiler_repere_projet.png`
**10:56** J'ai vu les références principales. Je lis maintenant la bibliothèque commune.
- 10:56 **Lire geo.py**
  → # -*- coding: utf-8 -*-
    """Petite bibliotheque de solides pour Blender : maillages propres, UV en pouces."""
    import math
    import bpy, bmesh
    import numpy a […] =False, margin=0.0)
     bpy.ops.object.mode_set(mode="OBJECT")
     return n, fendus
- 10:56 **Lire formes.py**
  → # -*- coding: utf-8 -*-
    """Formes communes au moteur, a son entourage et au capot : tubes coudes, gaines, colliers, connecteurs, boulonnerie.
    
    Repere  […] om=mort, context="FACES"); bm.to_mesh(me); me.update()
     bm.free()
     return n
- 10:56 **Lire tolerie.py**
  → # -*- coding: utf-8 -*-
    """Tolerie : panneaux, cadres, joints et vis poses sur une surface de reference.
    
    Tout se dessine a plat sur une Carte : (u, v) e […] eres."""
     from geo import somme
     return somme([piece.T(M) for M in matrices])
- 10:56 **Lire fonte.py et finitions.py**
  → <persisted-output>
    Output too large (29.5KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] bouts plats de a vers b ; ch : arrondi des aretes."""
    ...
    </persisted-output>
- 10:56 **Lire fonte.py en entier**
  → # -*- coding: utf-8 -*-
    """Pieces de fonderie et de forge : volumes simples reunis par des conges, comme une vraie piece moulee.
    
    Un volume est un champ  […] ts, %.1f s" % (nom, n0, len(F), ni, time.time() - t0), flush=True)
     return ob
- 10:56 **Lire les finitions communes**
  → # -*- coding: utf-8 -*-
    """Finitions du moteur, de son entourage et du capot.
    nom : couleur lineaire, rugosite, metal, variation de couleur, variation de […] ((.900, .860, .760), .40, 0, 0, .02, ((.9, .9, .9), 0), .02, "plafonnier"),
    }
- 10:56 **Lire construire, controle et collisions**
  → # -*- coding: utf-8 -*-
    """Construit le fichier maitre d'une famille de pieces (variable FAMILLE), toutes les pieces dans l'etat de repos.
    blender --back […] path.exists(_a): print(open(_a, encoding="utf-8").read().strip(), flush=True)
- 10:56 **Lire voir, mouvement, articulation, miroir**
  → # -*- coding: utf-8 -*-
    """Images de controle d'une famille de pieces, dans n'importe quel etat, vues libres ou cameras calees sur des photos.
    blender -- […] (D))), "images dans", D, "; nouvelles", sorted(set(os.listdir(D)) - av)[:40])
- 10:56 **Lire les fiches des modules voisins**
  → === peau
    # Module `peau` (préfixe `AILE_`, atlas `W` dehors, `X` dedans) : peaux, boudins, cloison, logements. Maximum 34 000 triangles
    
    Faits : `faits_c […]  11:33 references
    -rw-r--r-- 1 Rays 197121 19907 Dec 23 10:32 surface_aile.py
- 10:56 **Repérer les exemples de modules**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src:
    total 1892
    drwxr-xr-x 1 Rays 197121 0 Dec 23 08:28 .
    drwxr-xr-x 1 Rays 19712 […] p/claude/s/422729026642/scratchpad/avion/src/fuselage/pieces_fus_empennage.py
- 10:56 **Lire la fin de surface_aile.py (interface PEAU)**
  → # (|y| surface moyenne, h, bras du bord d'attaque, bras du bord de fuite) [M] photos AOPA 2024, F-HAHF, Essential Guide
    TABLE_WINGLET = [(6.106, -.500, 4 […] t.append(np.stack([-q, _bil(_S, _TAU, q, t)], 1))
     return np.concatenate(out)
- 10:57 **Afficher les cotes utiles de l'aileron et du spoiler**
  → axe virtuel : u [0.987 0.149 0.063] arriere [ 0.062 0.009 -0.998] haut [-0.149 0.989 0. ]
    sous la peau (in) : [14.33, 12.14, 9.57]
    rail I origine [ 34. […]  spoiler 28.5
    aileron 12 spoiler 38.769538461538474
    aileron 15 spoiler 56.5
- 10:59 **Agrandir les détails du renvoi et des tambours**
  → (Bash completed with no output)
- 10:59 lit `figC_renvoi.png`
- 10:59 lit `figC_tambours.png`
- 10:59 lit `cmd_renvoi.png`
- 10:59 lit `cmd_tambour.png`
- 11:06 lit `TBM930_N2PD_spoiler_D_rentre_A.jpg`
- 11:06 lit `TBM930_N2PD_spoiler_D_rentre_B.jpg`
- 11:06 **Réduire la photo N2PD pour la lire**
  → (5760, 3840)
**11:06** Je reprends le travail. D'abord l'état du dossier et des fichiers des voisins.
- 11:06 **Lister les fichiers de la famille aile et des voisins**
  → Wed Dec 23 12:06:13 2026
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile:
    total 164
    drwxr-xr-x 1 Rays 197121 0 12:05 .
    drw […] nes.py
    squelette.py
    tolerie.py
    verifier_export.py
    verifier_famille.py
    voir.py
- 11:06 lit `n2pd_tout.jpg`
- 11:06 **Recadrer la photo N2PD et lire le module peau**
  → # -*- coding: utf-8 -*-
    """Ailes du TBM 960, module « peau » : peaux d'extrados et d'intrados, boudins de degivrage et leurs vis, plaques de visite, cloi […] + talon() + paroi_racine()
     for d in L: d.setdefault("os_", "AILE")
     return L
- 11:06 **Relire la fiche du module**
  → # Module `gauchissement` (préfixes `AILERON_`, `TAB_`, `SPOILER_`, `COMMANDE_`, atlas `Y` peaux, `X` mécanique) : ailerons, compensateur, spoilers et leu […] s plans parallèles, 11 mm d'écart), ni avec la lèvre. Aile droite : `cote=d`.
- 11:06 lit `n2pd_G.jpg`
- 11:06 lit `n2pd_ail_G.jpg`
- 11:06 lit `n2pd_D.jpg`
- 11:06 **Relire la bibliothèque geo**
  → # -*- coding: utf-8 -*-
    """Petite bibliotheque de solides pour Blender : maillages propres, UV en pouces."""
    import math
    import bpy, bmesh
    import numpy a […] =False, margin=0.0)
     bpy.ops.object.mode_set(mode="OBJECT")
     return n, fendus
- 11:06 **Relire la bibliothèque formes**
  → # -*- coding: utf-8 -*-
    """Formes communes au moteur, a son entourage et au capot : tubes coudes, gaines, colliers, connecteurs, boulonnerie.
    
    Repere  […] om=mort, context="FACES"); bm.to_mesh(me); me.update()
     bm.free()
     return n
- 11:06 **Relire la bibliothèque tolerie**
  → # -*- coding: utf-8 -*-
    """Tolerie : panneaux, cadres, joints et vis poses sur une surface de reference.
    
    Tout se dessine a plat sur une Carte : (u, v) e […] eres."""
     from geo import somme
     return somme([piece.T(M) for M in matrices])
- 11:06 **Relire la bibliothèque fonte**
  → # -*- coding: utf-8 -*-
    """Pieces de fonderie et de forge : volumes simples reunis par des conges, comme une vraie piece moulee.
    
    Un volume est un champ  […] ts, %.1f s" % (nom, n0, len(F), ni, time.time() - t0), flush=True)
     return ob
- 11:06 **Relire le contrat de l'atelier**
  → # Contrat commun des auteurs de pièces (atelier 2 : groupe de parc, puis ailes)
    
    But général : des modèles 3D pour Microsoft Flight Simulator 2024 et pou […] changer. Ne déclare « conforme » que ce que `controle.py` a vraiment accepté.
- 11:06 **Relire les outils de contrôle et de mouvement**
  → # -*- coding: utf-8 -*-
    """Controle des pieces d'une famille. blender --background --python controle.py -- <fichier.blend> [module]
    Rend une ligne par de […] FIXES); print("ecart le plus grand entre noeuds et cinematique :", verifie())
- 11:06 **Relire les cotes communes de l'aile**
  → <persisted-output>
    Output too large (46.4KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […]  matrices 4x4 (points en colonnes)
    def rot(axe, deg):
    ...
    </persisted-output>
- 11:06 lit `cotes_aile.py` (25…)
- 11:06 **Relire famille.py et voir.py**
  → # -*- coding: utf-8 -*-
    """Famille « ailes » du TBM 960 : ailes, volets et leur mecanisme, ailerons, spoilers, winglets, train principal. Noms, planches  […]  ce).normalized(), q["large"]); rend(os.path.join(OUT, "r_%s.png" % v), W, H)
- 11:06 **Relire construire, collisions et miroir**
  → # -*- coding: utf-8 -*-
    """Construit le fichier maitre d'une famille de pieces (variable FAMILLE), toutes les pieces dans l'etat de repos.
    blender --back […] ean(k < -.2)) # part des coins dont la normale regarde a l'envers (0 attendu)
- 11:06 **Relire les faits de recherche sur les ailerons**
  → <persisted-output>
    Output too large (43.8KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] 15 deg up / -20 deg down (+/-1), reference wing chord
    ...
    </persisted-output>
- 11:06 **Relire le cahier et la liste des finitions**
  → # Ailes du TBM 960 : cahier de la famille `aile`
    
    La demande, mot pour mot : « commence les ailes (détailler) avec les mécanisme et les train d'atterriss […] : ((.900, .860, .760), .40, 0, 0, .02, ((.9, .9, .9), 0), .02, "plafonnier"),
- 11:06 lit `bpgc39quh.txt`
- 11:07 lit `fig742_C_spoiler_control.png`
- 11:07 lit `fig742_D_aileron_control.png`
- 11:07 lit `commande_spoiler_LH_2148706.jpg`
- 11:08 **Agrandir les deux ferrures du spoiler levé**
  → (Bash completed with no output)
- 11:08 lit `n2pd_int.jpg`
- 11:08 lit `n2pd_ext.jpg`
- 11:08 lit `TBM940_DGA1372_spoiler_G_encoche.jpg`
- 11:08 lit `TBM700_N101NX_logement_spoiler_D.jpg`
- 11:08 lit `TBM940_DGA1372_aileron_G_dessus.jpg`
- 11:09 **Lister les images de référence**
  → PIM960_fig741_500dpi.png
    PIM960_fig743_500dpi.png
    PIM960_p902_verrou_commandes.png
    TBM700A_XO_RIAT2019_aile_G_dessous_grille.jpg
    TBM700A_XO_RIAT2019_aile […] _2150519.jpg
    verin_externe_RH_2-5297_2148648.jpg
    verin_externe_RH_2148649.jpg
- 11:13 **Chercher ce que les fiches voisines disent du spoiler et de l'aileron**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/fiches/mecavolet.md:11:2. **Rail extérieur** `MVOLET_RAIL_E` : contour et  […] 422729026642/scratchpad/atelier/aile/surface_aile.py
    Wed Dec 23 12:13:05 2026
- 11:13 **Agrandir les détails des dessins C et D**
  → (1798, 1133)
- 11:13 lit `figC_ferrure.png`
- 11:13 lit `figD_tambour.png`
- 11:13 lit `figD_bras.png`
- 11:13 lit `figD_renvoi.png`
- 11:13 lit `TBM700_N101NX_ferrure_charniere_ext_G_zoom_grille.jpg`
- 11:13 lit `TBM700_N101NX_ferrure_charniere_ext_D_dessous_grille.jpg`
- 11:13 lit `TBM700_N101NX_baie_aileron_G_dessous_grille.jpg`
- 11:13 lit `TBM700_N101NX_bout_int_baie_aileron_G_grille.jpg`
- 11:17 lit `TBM900_usine2014_biellettes_compensateur_nues.jpg`
- 11:17 lit `TBM850_N850BN_carenage_biellettes_3vis.jpg`
- 11:17 lit `TBM700A_XO_RIAT2019_carenage_biellettes.jpg`
- 11:17 lit `fig744_B_actuator.png`
- 11:17 lit `TBM940_DFBNV_bande_fixe_aileron_D.jpg`
- 11:19 **Relire l'outil de mouvement et l'état des dossiers**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile:
    total 236
    drwxr-xr-x 1 Rays 197121 0 12:18 .
    drwxr-xr-x 1 Rays 197121 0 1 […] ])).max(); print("chaine", n, len(c["repos"]), "os, ecart au repos %.4f" % d)
- 11:20 **Relire famille.py et articulation.py**
  → # -*- coding: utf-8 -*-
    """Famille « ailes » du TBM 960 : ailes, volets et leur mecanisme, ailerons, spoilers, winglets, train principal. Noms, planches  […] FIXES); print("ecart le plus grand entre noeuds et cinematique :", verifie())
- 11:21 **Imprimer les plans de bout et les cotes utiles**
  → aileron_i (<cotes_aile.Rail object at 0x000001C053419510>, 33.0) [[202.482, -13.533, -170.266], [0.987, 0.149, 0.063]]
     a -160 y+3 199.329 y+.7 199.677  […] t(AILERON_H(239)), "; bas", float(AILERON_B1(201.6)), float(AILERON_B1(239)))
- 11:21 **Lister les signatures de la bibliothèque**
  → tchpad/atelier/commun/geo.py:12:def rot(axe, deg):
    tchpad/atelier/commun/geo.py:16:def tra(x=0.0, y=0.0, z=0.0):
    tchpad/atelier/commun/geo.py:20:def pola […] blanche", M=None, pas=.05, zones=(), vif=.035, directions=None, bavard=True):
- 11:21 lit `formes.py`
- 11:21 lit `geo.py`
- 11:21 lit `tolerie.py`
- 11:21 lit `fonte.py`
- 11:21 **Relire les fonctions de cotes_aile et le style des mouvements voisins**
  → 22:def droite(A, B):
    28:def rot(axe, deg):
    33:def tra(v): M = np.eye(4); M[:3, 3] = v; return M
    36:def matrice(P, Q, deg):
    41:def applique(M, P): P = np. […]  """bande nue autour de la glissiere : 4 mm dessous, 5,3 puis 10 mm dessus"""
- 11:21 lit `cmd_renvoi.png`
- 11:21 lit `cmd_tambour.png`
- 11:21 lit `figC_tambours.png`
- 11:21 lit `figC_renvoi.png`
- 11:22 **Écrire et essayer le mouvement du module**
  → def rot(axe, deg):
     x, y, z = np.asarray(axe, float) / np.linalg.norm(axe); t = math.radians(deg); c, s = math.cos(t), math.sin(t); k = 1 - c; M = np.eye […] ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    ValueError: pas de solution : 1.223 0.106
- 11:23 **Corriger la chaîne du bout d'aile et relancer le contrôle**
  → O [ 153.7 -6.613 -162.937] Q [ 159.459 -5.244 -166.554] L [ 159.575 -7.702 -166.012] repos : renvoi -47.5, tambour -110.3 deg
     aileron spoiler renvoi ta […] ous a l'identite au repos
    chaine FLEXIBLE_FREIN 24 os, ecart au repos 0.0000
- 11:23 **Ajuster deux points de la chaîne et vérifier les nœuds**
  → O [ 153.45 -6.637 -162.947] Q [ 159.459 -5.244 -166.554] L [ 159.344 -7.704 -166.021] repos : renvoi -4
     aileron spoiler renvoi tambour | L (mm) q (mm) p […] emp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_saumon.py
    12:24
- 11:24 **Voir ce que peau et saumon font près du spoiler et de l'aileron**
  → 20:LS = np.asarray(G.LIMITE_SAUMON); _k = int(np.argmin(np.abs(LS[:, 1]))); LIM_H, LIM_B = LS[:_k + 1] + [JEU_S, 0], LS[_k:] + [JEU_S, 0] # limite avec l […] -q.ravel(), v.ravel()], 1)).reshape(q.shape + (3,))
    # ==== FIN DE LA SURFACE

## Dernières étapes (en détail)
- 11:24 **Lire le logement du volet et le longeron du module peau**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; sed -n 236,306p "$FD/pieces_aile_peau.py" | cut -c1-1500; sed -n 345,372p "$FD/pieces_aile_peau.py" | cut -c1-1600
  ```
  → # ================================================================== 8. LOGEMENT DU VOLET
    _XT = np.r_[29.8, np.arange(33, 200, 8.35), 203.0]; _GL = lin(0, .95, 58)
    
    
    def _courbe(x):
     """profondeur sous l'extrados de la courbe que le volet ne depasse jamais (G.logement_volet), en fonction de g = (a - levre) / (levre_b - levre)"""
     L = G.logement_volet(x, 97)[::-1]; a0, a1 = float(G.LEVRE(x)), float(G.LEVRE_B(x)); return np.interp(_GL, (L[:, 0] - a0) / (a1 - a0), y_haut(np.full(97, x), L[:, 0]) - L[:, 1])
    _TD = np.array([_courbe(x) for x in _XT])
    
    
    def d_volet(x, g):
     x, g = np.broadcast_arrays(np.asarray(x, float), np.asarray(g, float)); i = np.clip(np.searchsorted(_XT, x) - 1, 0, len(_XT) - 2); u = (x - _XT[i]) / (_XT[i + 1 […] m, libelle=l, ref="[C] N101NX", eclate=(0, 5, 3), atlas="X", densite=.6, niv=2))
     return R
    
    
    # ================================================================== 7. TALON ET PAROI D'EMPLANTURE
    def talon():
     """coin fixe entre le karman et le plan fixe_i, de la levre au bord de fuite"""
     from mathutils.geometry import tessellate_polygon; from mathutils import Vector
- 11:24 **Construire la peau voisine et sonder la profondeur sous le spoiler**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; M=gauchissement; time bl "$CO/construire.py" "$TR/$M" brut modules=peau nom=peau.blend 2>&1 | tail -15; cat > "$TR/$M/sonde_peau.py" <<'E'
import chemin, file_attente, bpy, sys, numpy as np
from mathutils import Vector
import cotes_aile as G
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); IN = .0254
dg = bpy.context.evaluated_depsgraph_get()
print([o.name for o in bpy.data.objects if o.type == "MESH"])
o = bpy.data.objects["AILE_LOGEMENT"]
for x in (149.5, 153.5, 156, 158, 159.3, 160.5, 165, 171.9, 186.2, 195):
 r = []
 for a in np.arange(-165.0, -170.6, -.5):
 ok, p, n, i = o.ray_cast(o.matrix_world.inverted() @ Vector((x * IN, -a * IN, 20 * IN)), Vector((0, 0, -1)))
 yh = float(G.y_haut(x, a)); r.append("%.1f:%s" % (a, ("%.2f" % (yh - (o.matrix_world @ p).z / IN)) if ok else "--"))
 print("x", x, "AV %.2f AR %.2f" % (G.SPOILER_AV(x), G.SPOILER_AR(x)), " ".join(r))
E
bl "$TR/$M/sonde_peau.py" "$TR/$M/peau.blend" 2>&1 | tail -14
  ```
  → 4 lignes a peindre
    module peau 39 objets 45126 triangles 1.8 s
    triangles {'AILE': 45126} total 45126
    plus lourds [(6923, 'AILE_PLAQUES_VIS'), (4818, 'AILE_VIS_BOUDIN_D'), (4520, 'AILE_INTRADOS'), (4161, 'AILE_VIS_BOUDIN_G'), (3431, 'AILE_VIS_BOUDIN_1'), (2501, 'AILE_EXTRADOS'), (2364, 'AILE_LOGEMENT'), (1592, 'AILE_BOUDIN_1'), (1484, 'AILE_PLAQUES'), (1344, 'AILE_BOUDIN_3D'), (1144, 'AILE_BORD_TRAIN'), (1088, 'AILE_BOUDIN_2G')]
    enregistre C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement\peau.blend en 1.8 s
    Blender quit
    
    real 0m6.359s
    user 0m0.061s
    sys 0m0.387s
    Traceback (most recent call last):
     File "C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\atelier\travail\aile\gauchissement\sonde_peau.py", line 1, in <module>
     import chemin, file_attente, bpy, sys, numpy as np
    ModuleNotFoundError: No module named 'chemin'
    Error: script failed, file: 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/sonde_peau.py', exiting.
    Blender quit
- 11:24 **Relancer la sonde de profondeur**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; M=gauchissement; sed -i '1s#.*#import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]\nimport chemin, file_attente, bpy, numpy as np#' "$TR/$M/sonde_peau.py"; bl "$TR/$M/sonde_peau.py" "$TR/$M/peau.blend" 2>&1 | tail -14
  ```
  → ['AILE_BA_PALETTE', 'AILE_BA_RADAR', 'AILE_BORD_E', 'AILE_BORD_I', 'AILE_BORD_TRAIN', 'AILE_BOUDIN_1', 'AILE_BOUDIN_2D', 'AILE_BOUDIN_2G', 'AILE_BOUDIN_3D', 'AILE_BOUDIN_3G', 'AILE_BOUDIN_FOND', 'AILE_CLOISON', 'AILE_CLOISON_PIED', 'AILE_DOUBLURE_BASSE', 'AILE_DOUBLURE_HAUTE', 'AILE_EQUERRE', 'AILE_EQUERRE_VIS', 'AILE_EXTRADOS', 'AILE_INTRADOS', 'AILE_JOINT_LOGEMENT', 'AILE_JOUE_SPOILER_E', 'AILE_JOUE_SPOILER_I', 'AILE_LEVRE_SPOILER', 'AILE_LOGEMENT', 'AILE_LONGERON_AR', 'AILE_LONGERON_SEMELLES', 'AILE_MARCHE', 'AILE_NERVURE_E', 'AILE_NERVURE_I', 'AILE_PAROI_E', 'AILE_PAROI_RACINE', 'AILE_PAROI_RACINE_BORD', 'AILE_PLAQUES', 'AILE_PLAQUES_FOND', 'AILE_PLAQUES_VIS', 'AILE_TALON', 'AILE_VIS_BOUDIN_1', 'AILE_VIS_BOUDIN_D', 'AIL […] 0.5:0.60
    x 186.2 AV -164.68 AR -167.95 -165.0:0.88 -165.5:0.88 -166.0:0.88 -166.5:0.88 -167.0:0.88 -167.5:0.88 -168.0:0.88 -168.5:0.91 -169.0:1.28 -169.5:1.36 -170.0:1.15 -170.5:0.84
    x 195 AV -164.23 AR -167.51 -165.0:0.85 -165.5:0.85 -166.0:0.85 -166.5:0.85 -167.0:0.85 -167.5:0.85 -168.0:0.87 -168.5:1.21 -169.0:1.32 -169.5:1.10 -170.0:0.80 -170.5:0.44
    Blender quit
- 11:30 **Recaler la chaîne et mesurer la finesse nécessaire des sections**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; "$PY" - <<'E'
p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/mouv_aile_gauchissement.py"; t = open(p, encoding="utf-8").read()
def ch(a, b):
 global t
 assert t.count(a) == 1, (t.count(a), a[:60]); t = t.replace(a, b)
ch("G.y_haut(X_TAMBOURS, -164.0) - 2.415, ", "G.y_haut(X_TAMBOURS, -164.0) - 2.64, ")
ch("BIELLETTE = 64.0 ", "BIELLETTE = 67.0 ")
ch("X_GUIGNOL = 239.80 ", "X_GUIGNOL = 240.02 ")
ch("_c + mm(25.0) * _ha - mm(9.0) * _av # boulon de la bielle sur le guignol, AU-DESSUS de l'axe [M] dessin (31 et 17 mm), ramene a 26,6 mm de bras pour tenir sous l'extrados et dans la niche [E]", "_c + mm(22.0) * _ha - mm(9.0) * _av # boulon de la bielle sur le guignol, AU-DESSUS de l'axe [M] dessin (31 et 17 mm), ramene a 23,8 mm de bras pour tenir dans la niche de la nervure de fermeture [E]")
ch("R_PIV = P3(238.05, 1.62, -155.0) ", "R_PIV = P3(238.30, 1.60, -155.0) […] .interp(q, a, y); print(nm, x, n, "%.4f %.4f" % (e.min(), e.max()), end=" | ")
 print()
for a in (-166.5, -170, -174, -177.5):
 x = np.linspace(200, 239.5, 200)
 for st in ([0, .14, .3, .46, .62, .76, .88, 1], [0, .1, .2, .3, .42, .54, .66, .77, .86, .94, 1]):
 q = 200 + 39.5 * np.array(st); r = []
 for f in (G.y_haut, G.y_bas):
 y = f(q, np.full(len(q), a)); e = f(x, np.full(200, a)) - np.interp(x, q, y); r.append("%.4f %.4f" % (e.min(), e.max()))
 print(a, len(st), r)
E
cd "/h/TBM 980/TBM 960"
  ```
  → O [ 153.45 -6.862 -162.947] Q [ 159.459 -5.244 -166.554] L [ 159.428 -7.826 -166.018] repos : renvoi -43.6, tambour -104.7 deg
     aileron spoiler renvoi tambour | L (mm) q (mm) penche | psi tambour E A B K
     -20.0 -1.50 -45.04 -106.76 | [144.107 -41.16 ] [152.361 24.01 97.181] 7.1 | -19.0 -16.3 [ 239.9 1.6 -155.552] [ 236.331 1.6 -158.04 ] [ 233.175 0.373 -158.974]
     -10.0 -1.50 -45.04 -106.76 | [144.107 -41.16 ] [152.361 24.01 97.181] 7.1 | -14.4 -8.7 [ 239.94 1.6 -155.421] [ 236.582 1.6 -158.189] [ 233.394 0.348 -158.965]
     0.0 0.00 -43.61 -104.69 | [145.169 -40.073] [152.366 25.125 97.656] 6.2 | -9.4 -0.0 [ 239.97 1.6 -155.276] [ 236.867 1.6 -158.327] [ 233.643 0.356 -158.955]
     3.0 5.33 -38.52 -97.36 | [148.725 -35.991]  […] 6.5 8 ['-0.0360 0.0000', '-0.0340 0.0000']
    -166.5 11 ['-0.0145 0.0000', '-0.0146 0.0000']
    -170 8 ['-0.0389 0.0000', '-0.0313 0.0000']
    -170 11 ['-0.0156 0.0000', '-0.0136 0.0000']
    -174 8 ['-0.0413 0.0000', '-0.0291 0.0000']
    -174 11 ['-0.0167 0.0000', '-0.0129 0.0000']
    -177.5 8 ['-0.0425 0.0000', '-0.0281 0.0000']
    -177.5 11 ['-0.0174 0.0000', '-0.0128 0.0000']
- 11:31 **Relire les finitions et le constructeur**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; sed -n 1,139p "$CO/finitions.py" | cut -c1-230 | head -120; sed -n 1,151p "$CO/construire.py" | cut -c1-420
  ```
  → # -*- coding: utf-8 -*-
    """Finitions du moteur, de son entourage et du capot.
    nom : couleur lineaire, rugosite, metal, variation de couleur, variation de rugosite, usure d'arete (couleur, force), crasse, libelle"""
    F = {
     # moteur
     "fonte_grise": ((.300, .310, .312), .46, 0, .05, .06, ((.50, .50, .49), .30), .45, "fonderie de magnésium peinte gris"),
     "fonte_sombre": ((.140, .138, .130), .40, .55, .08, .08, ((.42, .41, .39), .35), .45, "fonderie traitée"),
     "noir_mat": ((.0150, .0150, .0155), .74, 0, .25, .08, ((.075, .072, .070), .35), .10, "acier réfractaire, revêtement noir mat"),
     "acier_chaud": ((.215, .165, .130), .46, 1, .30, .12, ((.42, .36, .30), .4), .45, "acier réfractaire bruni"),
     "acier_aube": ((.310, .280, .2 […] bpy.data.objects.get("ETIQUETTE_" + d["nom"].upper())], open(os.path.join(SORTIE, "decors.json"), "w", encoding="utf-8"))
    bpy.context.preferences.filepaths.save_version = 0
    f = os.path.join(SORTIE, OPT.get("nom", "ens0.blend" if BRUT else "ens1.blend")); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("enregistre", f, "en %.1f s" % (time.time() - T0))
- 11:33 **Écrire la première partie des pièces, construire et contrôler**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cat > "$FD/pieces_aile_gauchissement.py" <<'E'
# -*- coding: utf-8 -*-
"""Aileron, compensateur, spoiler et toute leur commande (aile gauche, repere H en pouces, etat de repos : gouvernes au neutre, spoiler leve de 1,5 deg).

Formes : G.section_aileron pour l'aileron ; photos N2PD (spoiler leve), DGA 1372 (dessus), N850BN, D-FBNV, XO (dessous), usine 2014 (biellettes nues), N101NX (baie, ferrure de charniere) ; dessins 7.4.2 A, C, D et 7.4.4 B ;
photo de la vraie commande de spoiler 2148706, redressee : 0,333 mm par pixel dans le plan du longeron. Points et longueurs de la cinematique : mouv_aile_gauchissement.py (K)."""
import math
import numpy as np
import cotes_aile as G, mouv_aile_gauchissement as K
import tolerie as T
from cotes_aile import y_haut, y_bas, x_plan, PEAU
from geo import *
from formes import *
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

MM = 1 […]  (L - .04, .050), (L, .030), (L, 0)], 8, "meche_noire", fins=["meche_noire"] * 5 + ["jaune_vif"] * 4).T(repere(o1, d)); R.append(dict(p=p, nom=nom, os_=os_, libelle=l, ref="[M] D-FBNV, N2PD", eclate=(0, -1, -24), atlas="Y", cote=cote, niv=3))
 return R


def pieces():
 return ailerons() + compensateur() + bande_droite() + meches()
E
M=gauchissement; bl "$CO/construire.py" "$TR/$M" brut modules=$M nom=$M.blend 2>&1 | tail -20; bl "$CO/controle.py" "$TR/$M/$M.blend" $M 2>&1 | tail -20; date +%H:%M
  ```
  → meche (227.5, -178.4)
    module gauchissement 21 objets 8935 triangles 0.6 s
    triangles {'AILERON': 6181, 'TAB': 1298, 'TAB_TIGE_1': 728, 'TAB_TIGE_2': 728} total 8935
    plus lourds [(864, 'TAB_CHARNIERE'), (860, 'AILERON_CORPS_G'), (832, 'AILERON_TRAPPE_VIS'), (812, 'AILERON_CORPS_D'), (728, 'TAB_BIELLETTE_2'), (728, 'TAB_BIELLETTE_1'), (524, 'TAB_VERIN'), (450, 'AILERON_FIXATIONS'), (432, 'TAB_BOULONS'), (396, 'TAB_MECHE'), (396, 'AILERON_MECHE_D'), (320, 'AILERON_CARTER')]
    enregistre C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement\gauchissement.blend en 0.7 s
    Blender quit
    DEFAUT TAB_BOULONS sommets seuls : 48
    module gauchissement 7259 triangles (budget 34000)
    RESULTAT : 1 defaut(s)
    Blender quit
    12:33
- 11:33 **Relire l'outil de rendu et corriger les têtes six pans**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; M=gauchissement; sed -n 1,125p "$CO/voir.py" | cut -c1-330; "$PY" - <<'E'
p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_gauchissement.py"; t = open(p, encoding="utf-8").read()
t = t.replace('''# ================================================================== outils : solides a sections, plaques ouvertes
''', '''# ================================================================== outils : solides a sections, plaques ouvertes
_six = six_pans
def six_pans(*a, **k): return propre(_six(*a, **k)) # sans les sommets inutilises


''')
open(p, "w", encoding="utf-8").write(t)
E
  ```
  → # -*- coding: utf-8 -*-
    """Images de controle d'une famille de pieces, dans n'importe quel etat, vues libres ou cameras calees sur des photos.
    blender --background --python voir.py -- <fichier.blend> <dossier> [cle=valeur ...]
     vues=G,D,... vues types de famille.py (FA.VUES) ; plusieurs separees par des virgules
     photos=nom,nom cameras des photos (liste dans photos_<famille>.json, avec l'etat des commandes de la photo) ; image r_<nom>.png, a comparer avec superpose.py
     centre=x,y,a dir=dx,dy,da large=8 nom=detail vue libre : centre dans H, direction de l'objet vers la camera, largeur du cadre en pouces
     ortho=1 projection droite, sans perspective (a comparer avec un dessin) ; ratio=.8 : hauteur / largeur de l'image ; focale […] on = (VB3 @ pos) * IN; cam.matrix_world = M
     cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = f / q["w"] * 36; cam.data.shift_x = .5 - (cx - q["x0"]) / q["w"]; cam.data.shift_y = ((cy - q["y0"]) - H * k / 2) / q["w"]; cam.data.type = "PERSP"; ce = Vector(q["centre"]); lumiere(ce, (pos - ce).normalized(), q["large"]); rend(os.path.join
- 11:33 **Préparer un rendu de plusieurs vues et voir la première partie**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; M=gauchissement; cat > "$TR/$M/mes_vues.py" <<'E'
# plusieurs vues libres dans une seule ouverture de Blender : reprend commun/voir.py ; arguments : <blend> <dossier> <vues.json> [avec=...]
import sys, os, json
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path[:0] = [CO, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
a = sys.argv[sys.argv.index("--") + 1:]; VS = json.load(open(a[2], encoding="utf-8")); choix = [x[5:].split(",") for x in a[3:] if x.startswith("vues=")]; choix = choix[0] if choix else None
sys.argv = sys.argv[:sys.argv.index("--") + 1] + a[:2] + [x for x in a[3:] if not x.startswith("vues=")]
__file__ = os.path.join(CO, "voir.py"); src = open(__file__, encoding="utf-8").read(); exec(compile(src, __file__, "exec"))
GRIS = None
for v in VS:
 if choix and v["nom"] not in choix: continue
 COTE = v.get( […] -177],"dir":[0.15,-0.55,-1],"large":7},
 {"nom":"t1_bande_dessous","centre":[221,0,-178],"dir":[-0.2,-1,-0.7],"large":16,"cote":"d"},
 {"nom":"t1_bout_int","centre":[202,-2,-171],"dir":[-1,0.25,-0.3],"large":17}]
E
bl "$CO/construire.py" "$TR/$M" brut modules=$M nom=$M.blend 2>&1 | grep -v "^ \|enreg\|quit" | tail -5; bl "$CO/controle.py" "$TR/$M/$M.blend" $M 2>&1 | tail -4; bl "$TR/$M/mes_vues.py" "$TR/$M/$M.blend" "$TR/$M/vues" "$TR/$M/vues1.json" 2>&1 | grep -i "rendu\|err\|FIN" | cut -c1-160
  ```
  → module gauchissement 21 objets 8935 triangles 0.5 s
    triangles {'AILERON': 6181, 'TAB': 1298, 'TAB_TIGE_1': 728, 'TAB_TIGE_2': 728} total 8935
    plus lourds [(864, 'TAB_CHARNIERE'), (860, 'AILERON_CORPS_G'), (832, 'AILERON_TRAPPE_VIS'), (812, 'AILERON_CORPS_D'), (728, 'TAB_BIELLETTE_2'), (728, 'TAB_BIELLETTE_1'), (524, 'TAB_VERIN'), (450, 'AILERON_FIXATIONS'), (432, 'TAB_BOULONS'), (396, 'TAB_MECHE'), (396, 'AILERON_MECHE_D'), (320, 'AILERON_CARTER')]
    module gauchissement 7259 triangles (budget 34000)
    RESULTAT : conforme
    Blender quit
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/vues\t1_ail_dessus.png
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scrat […] a/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/vues\t1_carter_ar.png
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/vues\t1_bande_dessous.png
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/vues\t1_bout_int.png
    FIN
- 11:34 **Assembler les rendus en planche**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; M=gauchissement; cat > "$TR/$M/planche.py" <<'E'
# assemble plusieurs rendus en une planche : planche.py sortie.png colonnes largeur image...
import sys; from PIL import Image, ImageDraw
out, nc, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = []
for f in sys.argv[4:]:
 im = Image.open(f).convert("RGB"); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((6, 4), f.replace("\\", "/").split("/")[-1], fill=(255, 40, 40)); L.append(im)
R = [L[i:i + nc] for i in range(0, len(L), nc)]; H = [max(i.height for i in r) for r in R]; P = Image.new("RGB", (w * nc, sum(H)), (30, 30, 30)); y = 0
for r, h in zip(R, H):
 for k, i in enumerate(r): P.paste(i, (k * w, y))
 y += h
P.save(out); print(P.size)
E
cd "$TR/$M/vues"; "$PY" ../planche.py p1.png 2 960 t1_ail_dessus.png t1_tab_dessous.png t1_carter_ar.png t1_bande_dessous.png t1_bout_int.png; cd "/h/TBM 980/TBM 960"
  ```
  → (1920, 2304)
- 11:34 lit `p1.png`
- 11:39 **Ajouter le spoiler, son logement et sa commande, puis construire**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; "$PY" - <<'E'
p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_gauchissement.py"; t = open(p, encoding="utf-8").read()
def ch(a, b, n=1):
 global t
 assert t.count(a) == n, (t.count(a), a[:80]); t = t.replace(a, b)
ch('A3 = [(203.1, -174.39), (204.9, -176.68), (201.5, -176.97)]; q = enveloppe([(-x, a, .30) for x, a in A3] + [(-202.35, -177.18, .20), (-204.1, -177.1, .20)], 12)', 'A3 = [(203.12, -174.36), (204.72, -176.66), (201.93, -176.52)]; q = enveloppe([(-x, a, r) for (x, a), r in zip(A3, (.30, .30, .22))] + [(-202.2, -177.20, .18), (-204.1, -177.16, .18)], 12)')
ch('[(203.95, -175.12), (204.0, -177.30), (203.0, -177.32), (202.15, -176.85), (202.4, -175.43)]', '[(203.72, -175.65), (203.98, -177.30), (203.0, -177.32), (202.28, -176.95), (202.62, -175.85)]')
ch('GOUTTE = dict(x=203.12, a0=-174.92, a1=-177.44, w=57 * MM, h=25 * MM)', 'GOUTTE = dict( […] tre axes, embout à rotule réglable", niv=2, **a(eclate=(4, 1, 0), ref="[C] figure 7.4.2 C ; [M] N2PD ; longueur [E]"))); return R


def pieces():
 return ailerons() + compensateur() + bande_droite() + meches() + spoiler() + logement_spoiler() + commande_spoiler()
''')
open(p, "w", encoding="utf-8").write(t)
E
M=gauchissement; bl "$CO/construire.py" "$TR/$M" brut modules=$M nom=$M.blend 2>&1 | grep -v "enreg\|quit" | tail -22; bl "$CO/controle.py" "$TR/$M/$M.blend" $M 2>&1 | tail -20; date +%H:%M
  ```
  → file d'attente : 16 s
     meche (227.5, -178.4)
    module gauchissement 41 objets 26611 triangles 2.1 s
    triangles {'AILERON': 6181, 'TAB': 1298, 'TAB_TIGE_1': 728, 'TAB_TIGE_2': 728, 'SPOILER': 3764, 'AILE': 6968, 'COMMANDE_TAMBOUR': 3648, 'COMMANDE_RENVOI': 1636, 'COMMANDE_MAILLON': 396, 'COMMANDE_NOIX': 632, 'COMMANDE_BIELLETTE': 632} total 26611
    plus lourds [(2116, 'COMMANDE_TAMBOUR_AV'), (1652, 'COMMANDE_JOUE_AR'), (1636, 'COMMANDE_RENVOI_S'), (1568, 'COMMANDE_JOUE_AV'), (1412, 'COMMANDE_TAMBOUR_AR'), (1300, 'SPOILER_APPUI'), (1224, 'COMMANDE_FOND_RIVETS'), (1160, 'SPOILER_BOULONS'), (1008, 'SPOILER_FERRURE'), (864, 'TAB_CHARNIERE'), (860, 'AILERON_CORPS_G'), (832, 'AILERON_TRAPPE_VIS')]
    module gauchissement 24935 triangles (budget 34000)
    RESULTAT : conforme
    Blender quit
    12:40
- 11:40 **Rendre la commande du spoiler, la plaque et les ferrures**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; M=gauchissement; ls -la --time-sort=yes "$FD"/*.py 2>/dev/null | head -40 || ls -lat "$FD"/*.py | head -40; cat > "$TR/$M/vues2.json" <<'E'
[{"nom":"t2_cmd_derriere","centre":[156.6,-7.0,-164.6],"dir":[0.0,0.12,-1],"large":10,"ratio":0.7,"etat":"aileron:0","cache":"SPOILER,COMMANDE_FOND,AILERON,TAB,COMMANDE_CLOISON"},
 {"nom":"t2_cmd_34","centre":[157,-6.6,-165],"dir":[0.55,0.55,-1],"large":10,"ratio":0.8,"etat":"aileron:0","cache":"COMMANDE_FOND,AILERON,TAB,COMMANDE_CLOISON"},
 {"nom":"t2_cmd_leve","centre":[157,-5.6,-165.6],"dir":[0.55,0.45,-1],"large":11,"ratio":0.8,"etat":"aileron:15","cache":"COMMANDE_FOND,AILERON,TAB,COMMANDE_CLOISON"},
 {"nom":"t2_sp_arriere","centre":[172.5,-1.6,-166.5],"dir":[0.0,0.2,-1],"large":52,"ratio":0.25,"etat":"aileron:15","cache":"AILERON,TAB","taille":"1600"},
 {"nom":"t2_sp_dessous","centre":[159.3,-5,-167],"dir":[0.4,-1,-0.3],"large":9,"etat":"aileron:0","seu […] AB","taille":"1500"},
 {"nom":"t2_tambour_av","centre":[156,-6.8,-163.5],"dir":[-0.45,0.35,1],"large":10,"etat":"aileron:0","cache":"SPOILER,COMMANDE_FOND,AILERON,TAB,COMMANDE_CLOISON"}]
E
bl "$TR/$M/mes_vues.py" "$TR/$M/$M.blend" "$TR/$M/vues" "$TR/$M/vues2.json" 2>&1 | grep -i "rendu\|err\|FIN" | cut -c1-160; cd "$TR/$M/vues"; "$PY" ../planche.py p2.png 2 960 t2_cmd_derriere.png t2_cmd_34.png t2_cmd_leve.png t2_tambour_av.png t2_sp_dessous.png t2_appui.png; cd "/h/TBM 980/TBM 960"; date +%H:%M
  ```
  → RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/vues\t2_cmd_derriere.png
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/vues\t2_cmd_34.png
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/vues\t2_cmd_leve.png
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/vues\t2_sp_arriere.png
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/vues\t2_sp_dessous.png
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/vues\t2_appui.png
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/vues\t2_dessus.png
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/vues\t2_tambour_av.png
    FIN
    (1920, 2304)
    12:41
- 11:41 lit `p2.png`
- 11:41 **Voir l'état des fichiers des voisins**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; ls -lat "$FD"/*.py | head -30; ls "$TR"; ls "$TR/gauchissement/ref"
  ```
  → -rw-r--r-- 1 Rays 197121 59067 Dec 23 12:39 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_mecavolet.py
    -rw-r--r-- 1 Rays 197121 42381 Dec 23 12:39 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_gauchissement.py
    -rw-r--r-- 1 Rays 197121 44227 Dec 23 12:38 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_puits.py
    -rw-r--r-- 1 Rays 197121 5630 Dec 23 12:38 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_saumon.py
    -rw-r--r-- 1 Rays 197121 14533 Dec 23 12:36 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/mouv_aile_mecavolet.py […] /Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/surface_aile.py
    _essai_peau
    equipement
    gauchissement
    jambe
    mecavolet
    peau
    puits
    roue_princ
    saumon
    volet
    cmd_renvoi.png
    cmd_tambour.png
    figC_ferrure.png
    figC_renvoi.png
    figC_tambours.png
    figD_bras.png
    figD_renvoi.png
    figD_tambour.png
    n2pd_D.jpg
    n2pd_G.jpg
    n2pd_ail_G.jpg
    n2pd_ext.jpg
    n2pd_int.jpg
    n2pd_tout.jpg
