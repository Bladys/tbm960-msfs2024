# Journal condensé de la session coupée, module « mecavolet »

Heures en temps universel (ajouter 1 h). Les images vues ne sont pas reprises ici ; celles qui ont été fabriquées sont dans le dossier de travail du module.

## Début (résumé)
**10:54** Je commence par lire les documents dans l'ordre demandé.
- 10:54 lit `CONTRAT.md`
- 10:54 lit `CAHIER.md`
- 10:54 lit `cotes_aile.py`
- 10:54 lit `surface_aile.py`
- 10:54 lit `famille.py`
- 10:54 lit `mecavolet.md`
**10:54** Je lis maintenant l'environnement et les faits cités par la fiche.
- 10:54 ****
  → # a lire au debut de chaque commande bash : . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu (ou aile)
    export FAM […]  197121 0 Dec 23 10:13 ..
    drwxr-xr-x 1 Rays 197121 0 Dec 23 11:33 _essai_peau
- 10:54 ****
  → total 1336
    drwxr-xr-x 1 Rays 197121 0 Dec 23 11:39 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 09:42 ..
    -rw-r--r-- 1 Rays 197121 48612 Dec 23 11:39 faits_aileron […] fil_4000.jpg 
    232577 usine_Tarbes_hangar_rouge_blanc.jpg 
    0 vignettes 
    0 vues
- 10:55 ****
  → == facts (69)
    topic: Architecture - correction of the premise (no rails) | fact: The flaps ARE guided by rails. The manual text speaks of "large span slo […]  contour line in PIM 960 p.616 Fig. 7.2.5 C, rectified | confidence: estimate
- 10:55 ****
  → topic: Flap movement at the rails | fact: Trailing edge displacement (rearwards / down). Inner: TO 65 / 69 mm, LDG 166 / 273 mm. Central: TO 54 / 59, LDG […] ne_RH_T700A5755054001_2150904.jpg | quality: Excellent, almost no perspective
- 10:55 ****
  → url: https://upload.wikimedia.org/wikipedia/commons/a/ae/Daher_TBM_940_%28c-n_1403%2C_D-FBNV%29_2025-09-24_Andre_Gerwing_Collection_ID_025641.jpg | aircr […] se given come from a TBM 700C2, except the light rail face seen on a TBM 940.
- 10:55 ****
  → == facts (66)
    topic: 01 Principle | fact: Large-span slotted flaps turning about a single rotation point, moved by screw jacks that are driven through ro […] ia/commons/2/24/TBM900_N755JG_%2833066667412%29.jpg | confidence: third-party
- 10:55 ****
  → topic: 32 Octagonal fitting and fairing brackets at the centre track | fact: Yellow-green primed octagonal plate about 95 mm long with a central boss and […] source: https://www.youtube.com/watch?v=EmZpf0a5nGo | confidence: third-party
- 10:55 ****
  → <persisted-output>
    Output too large (37.6KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] e\volets_photos\avions\F-HAHF_volets_rentres_crop.jpg
    ...
    </persisted-output>
- 10:55 lit `bo74uydfa.txt`
- 10:55 ****
  → # -*- coding: utf-8 -*-
    """Petite bibliotheque de solides pour Blender : maillages propres, UV en pouces."""
    import math
    import bpy, bmesh
    import numpy a […] =False, margin=0.0)
     bpy.ops.object.mode_set(mode="OBJECT")
     return n, fendus
- 10:55 ****
  → # -*- coding: utf-8 -*-
    """Formes communes au moteur, a son entourage et au capot : tubes coudes, gaines, colliers, connecteurs, boulonnerie.
    
    Repere  […] om=mort, context="FACES"); bm.to_mesh(me); me.update()
     bm.free()
     return n
- 10:55 ****
  → # -*- coding: utf-8 -*-
    """Tolerie : panneaux, cadres, joints et vis poses sur une surface de reference.
    
    Tout se dessine a plat sur une Carte : (u, v) e […] eres."""
     from geo import somme
     return somme([piece.T(M) for M in matrices])
- 10:55 ****
  → <persisted-output>
    Output too large (29.5KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] bouts plats de a vers b ; ch : arrondi des aretes."""
    ...
    </persisted-output>
- 10:55 ****
  → # -*- coding: utf-8 -*-
    """Construit le fichier maitre d'une famille de pieces (variable FAMILLE), toutes les pieces dans l'etat de repos.
    blender --back […]  ce).normalized(), q["large"]); rend(os.path.join(OUT, "r_%s.png" % v), W, H)
- 10:55 ****
  → # -*- coding: utf-8 -*-
    """Articulation d'une famille de pieces : reunit la cinematique commune (cotes_<famille>.GROUPES et etat) et celle de chaque modu […] ean(k < -.2)) # part des coins dont la normale regarde a l'envers (0 attendu)
- 10:55 lit `bkrs01tvi.txt`
- 10:55 ****
  → axe virtuel : u [0.987 0.149 0.063] arriere [ 0.062 0.009 -0.998] haut [-0.149 0.989 0. ]
    sous la peau (in) : [14.33, 12.14, 9.57]
    rail I origine [ 34. […] s plans parallèles, 11 mm d'écart), ni avec la lèvre. Aile droite : `cote=d`.
**10:55** Maintenant les images, en commençant par les gabarits en millimètres.
- 10:55 ****
  → volets_documents/rail_interne_axes_avion_UP_TO_LDG.png (2300, 1500)
     -> g_int (2000, 1304)
    volets_documents/rail_externe_reel_axes_avion_UP_TO_LDG.png  […] lets_documents/pim960_p614_fig7.2.4.png (1588, 2380)
     -> fig724 (1068, 1600)
- 10:55 lit `g_int.png`
- 10:55 lit `g_ext.png`
- 10:55 lit `ri_haut.png`
- 10:55 lit `ri_bas.png`
- 10:56 lit `rc_haut.png`
- 10:56 lit `rc_bas.png`
- 10:56 lit `red_C.png`
- 10:56 lit `red_C_num.png`
- 10:56 lit `fig725.png`
- 10:56 ****
  → volets_photos/bas_N101NX/chariot_interne_RH_T700A5755097001_2148563.jpg (1280, 960)
     -> ci1 (1280, 960)
    volets_photos/bas_N101NX/chariot_interne_RH_214 […] s_documents/verin_externe_2-5297_ecrou.png (1750, 1510)
     -> vee (1600, 1381)
- 10:56 lit `ci1.png`
- 10:56 lit `ci2.png`
- 10:56 lit `ci3.png`
- 10:56 lit `ce1.png`
- 10:56 lit `ce2.png`
- 10:56 lit `cc1.png`
- 10:56 lit `cc3.png`
- 10:56 lit `ve1.png`
- 10:56 lit `ve2.png`
- 10:56 lit `veb.png`
- 10:56 lit `vee.png`
- 10:56 lit `pa1.png`
- 10:56 lit `pa2.png`
- 10:56 lit `sf1.png`
- 10:56 lit `sf2.png`
- 10:56 lit `re1.png`
- 10:56 lit `re2.png`
- 10:56 ****
  → volets_photos/bas_N101NX/cache_charniere_centrale_2151269.jpg (1280, 960)
     -> kc1 (1280, 960)
    volets_photos/bas_N101NX/cache_charniere_centrale_2151271 […] tail_rail_central_LH_accidente_2066624.png (1344, 1920)
     -> dc3 (1120, 1600)
- 10:57 lit `kc2.png`
- 10:57 lit `kc3.png`
- 10:57 lit `ke1.png`
- 10:57 lit `ke3.png`
- 10:57 lit `dc1.png`
- 10:57 lit `dc2.png`
- 10:57 lit `di1.png`
- 10:57 lit `dc3.png`
- 11:02 ****
  → Wed Dec 23 12:02:44 2026
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile:
    total 156
    drwxr-xr-x 1 Rays 197121 0 Dec 23 12:0 […] N960JM_volet.png
    z_OE-EKZ_volet.png
    z_T7-960_vol_volet.png
    z_XO125_aile_G.png
- 11:02 ****
  → # Module `mecavolet` (préfixe `MVOLET_`, atlas `X`, carénages `Y`) : LE MÉCANISME DES VOLETS. Maximum 50 000 triangles
    
    C'est le module que la personne r […]  sous le même angle que `usine_Tarbes_2019_volets_sortis_cote.jpg` et N883CA.
- 11:02 ****
  → <persisted-output>
    Output too large (46.4KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […]  matrices 4x4 (points en colonnes)
    def rot(axe, deg):
    ...
    </persisted-output>
- 11:02 ****
  → <persisted-output>
    Output too large (32.9KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] tions de x -> a) [M] plan d'usine et photos, +-0,5 in
    ...
    </persisted-output>
- 11:02 ****
  → P, Q = np.asarray(P, float), np.asarray(Q, float); m = (P + Q) / 2; d = Q - P; e = np.linalg.norm(d); d = d / e; n = np.asarray(avant, float); n = n - (n […] identite", max(float(np.abs(m - np.eye(4)).max()) for m in etat(e).values()))
- 11:02 lit `cotes_aile.py` (60…)
- 11:02 ****
  → officiel_TBM960_Sirocco_sol_avant_gauche_3500.webp
    officiel_TBM960_face_studio_2000.jpg
    officiel_TBM980_air_dessus_1920.jpg
    officiel_TBM980_face_vol_trai […] detail_N961PG_TBM960_carenage_central_vis.png (1800, 780)
     -> cv (1200, 520)
- 11:03 lit `us.png`
- 11:03 lit `pc.png`
- 11:03 lit `ne.png`
- 11:03 lit `nc.png`
- 11:03 lit `fw.png`
- 11:03 lit `cv.png`
- 11:03 ****
  → 125 C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/articulation.py
     258 C:/Users/Rays/AppData/Local/Temp/claude/s/42272 […] ts, %.1f s" % (nom, n0, len(F), ni, time.time() - t0), flush=True)
     return ob
- 11:03 ****
  → # -*- coding: utf-8 -*-
    """Petite bibliotheque de solides pour Blender : maillages propres, UV en pouces."""
    import math
    import bpy, bmesh
    import numpy a […] terial_index = noms.index(m); fa.smooth = True
     for l, c in zip(fa.loops, u):
- 11:04 lit `red_C.png`
- 11:04 lit `g_ext.png`
- 11:04 lit `ri_bas.png`
- 11:04 lit `ri_haut.png`
- 11:06 ****
  → def en_maillage(piece, nom, vers_blender=True, recalcul=True, angle=35.0, souder=1e-5):
     M = np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER if vers_blender el […] =False, margin=0.0)
     bpy.ops.object.mode_set(mode="OBJECT")
     return n, fendus
- 11:06 ****
  → # -*- coding: utf-8 -*-
    """Formes communes au moteur, a son entourage et au capot : tubes coudes, gaines, colliers, connecteurs, boulonnerie.
    
    Repere  […] om=mort, context="FACES"); bm.to_mesh(me); me.update()
     bm.free()
     return n
- 11:06 ****
  → # -*- coding: utf-8 -*-
    """Construit le fichier maitre d'une famille de pieces (variable FAMILLE), toutes les pieces dans l'etat de repos.
    blender --back […] ": dict(cote="d", pieces=est_train)}
    TOUJOURS = ("volet", "aileron", "train")
- 11:07 ****
  → U [0.99 0.15 0.06] R [ 0.06 0.01 -1. ] H [-0.15 0.99 0. ] Z de mat [0.99 0.15 0.06] t=+25.4 -> [0.99 0.15 0.06]
    rail I longeron ar en s [-333.1 -333.1 - […]  11:33 references
    -rw-r--r-- 1 Rays 197121 19907 Dec 23 10:32 surface_aile.py
- 11:07 ****
  → # -*- coding: utf-8 -*-
    """Rangement des ilots UV du moteur, de son entourage et du capot dans les atlas 4096 / 2048.
    Les pieces arrivent avec des UV en  […] use_nodes|DeprecationWarning|\.use_nodes = True"; } # bl <script> <arguments>
- 11:11 ****
  → faits_ailerons.json
    faits_ailerons.txt
    faits_cotes.json
    faits_cotes.txt
    faits_equipements.json
    faits_equipements.txt
    faits_groupe_de_parc.json
    faits_grou […] ailes\recherche\volets_photos\bas_N101NX\cache_charniere_centrale_2151271.jpg
- 11:15 ****
  → Wed Dec 23 12:15:49 2026
    aire 85269.70283078281 42099.5496655254 63 70 chariot I [[-111.9, 397.7], [-8.2, 389.2], [-9.9, 448.5], [69.5, 395.9], [73.3, 45 […] 057, 366.0307632 , 17.5 ]), 'E': array([-17.03162424, 221.34571099, -17.5 ])}
- 11:15 lit `c_red.png`
- 11:15 lit `c_ext.png`
- 11:15 lit `c_int.png`
- 11:16 ****
  → 204:def normales_ponderees(o, ecart=70.0):
    205- """Normales lissees, ponderees par l'aire et l'angle. Securite : un coin dont la normale s'ecarte de plus […] ieces_aile_peau.py
    pieces_aile_puits.py
    racine.npy
    references
    surface_aile.py
- 11:16 ****
  → <persisted-output>
    Output too large (31.6KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […]  else [C[-1:]]))
    
    
    def adoucit(C, pas=.55, sigma=.7):
    ...
    </persisted-output>
- 11:18 ****
  → fonte MVOLET_CHARIOT_I 178144 -> 3000 triangles, 13 ilots, 4.3 s
     fonte MVOLET_CHARIOT_E 83868 -> 2600 triangles, 15 ilots, 1.6 s
    module mecavolet 12 obj […] s (budget 50000)
    RESULTAT : 4 defaut(s)
    Blender quit
    Wed Dec 23 12:18:53 2026
**11:20** Les quatre défauts se corrigent dans mon fichier. Je regarde d'abord leur origine et l'aspect des pièces.
- 11:20 ****
  → Wed Dec 23 12:20:33 2026
     
    0 Dec 23 12:18 .
    0 Dec 23 10:16 ..
    11739 Dec 23 11:43 CAHIER.md
    5636 Dec 23 12:10 comportements_aile.py
    47513 Dec 23 11:49 cot […] -7.0]])
     (1, [[-118.32, 223.21, -7.0], [-119.48, 207.12, -7.0]])
    Blender quit
- 11:20 ****
  → RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/vues\RAIL_I.png
    RENDU C:/Users/Rays/AppData/Local/ […] _C.png
    Blender quit
    RAIL_C.png
    RAIL_E.png
    RAIL_I.png
    Wed Dec 23 12:20:54 2026
- 11:21 lit `RAIL_I.png`
- 11:21 lit `RAIL_E.png`
- 11:21 lit `RAIL_C.png`
- 11:21 ****
  → 188:def six_pans(plat, h, trou=0.0, fin="cadmium", z0=0.0, deux_faces=False, n_trou=12):
    189- """Ecrou ou tete six pans chanfreinee, base en z0."""
    190-  […] ees (c) ; bas : chanfrein du dessous."""
    112- P = [tuple(q) for q in contour]
- 11:21 lit `ri_haut.png`
- 11:21 lit `ve2.png`
- 11:21 lit `veb.png`
- 11:21 lit `vee.png`
- 11:21 lit `ve1.png`
- 11:24 lit `sf1.png`
- 11:24 ****
  → I pivot [-249. 409. 17.5] arbre [-215. 425. 17.5] ecrou [-54.05 366.03 17.5 ] arbre local 29.76 22.94 pas {'I': 5.0, 'E': 3.03} arbre H [ 32.123 -22.364  […] 1), np.stack([np.full(8, x), y_bas(np.full(8, x), ab
    Wed Dec 23 12:24:42 2026
- 11:24 ****
  → _COL = [.14, .21, .32, G_PLI - .015, G_PLI + .015, G_C0 - .012, G_C0 + .012, G_C1 - .012, G_C1 + .012, G_B - .01, G_B + .02, 1.12]; NC = len(_COL) + 4
    
    
     […] ER
    AILERON_I = RAIL_E.pt(-78, 252) # roulement dans la plaque du rail externe
- 11:24 lit `pa1.png`
- 11:24 lit `pa2.png`
- 11:25 lit `pa3.png`
- 11:25 lit `nc.png`
- 11:25 ****
  → 8:Images (`REF/volets_documents/`) : `rail_interne_axes_avion_UP_TO_LDG.png` et `rail_externe_reel_axes_avion_UP_TO_LDG.png` (**gabarits en mm autour de  […] écartent des fixes de ≈ 38/45/53 mm à 10° et 96/126/150 mm à 34°.
    avion.blend
- 11:26 ****
  → x 73.8 axe a,y -170.55 -17.79 longeron -166.13 distance mini au volet 2.77 haut -13.18 bas -19.98 levre b -173.35 nez -173.66
     courbe (a,y) [(-173.29, - […] ut) à `G.FERRURES_LOGEMENT` qui laissent voir le longeron ; joints noirs le l
- 11:26 ****
  → c_ext.png c_int.png c_red.png cc1.png cc2.png cc3.png ce1.png ce2.png ci1.png ci2.png ci3.png cv.png dc1.png dc2.png dc3.png di1.png fig724.png fig725.pn […] 48628.jpg
    palier_commande_volet_2148629.jpg
    palier_commande_volet_2148630.jpg
- 11:26 ****
  → pim960_p616_vueD_palier.png (1286, 1144)
    pim960_p616_vueB_moteur.png (1667, 1191)
- 11:26 lit `vd.png`
- 11:26 lit `vb.png`
- 11:26 lit `dc3.png`
- 11:26 lit `dc1.png`

## Dernières étapes (en détail)
- 11:26 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; date; sed -n 236,262p "$FD/pieces_aile_peau.py" | cut -c1-1200
  ```
  → Wed Dec 23 12:26:43 2026
    # ================================================================== 8. LOGEMENT DU VOLET
    _XT = np.r_[29.8, np.arange(33, 200, 8.35), 203.0]; _GL = lin(0, .95, 58)
    
    
    def _courbe(x):
     """profondeur sous l'extrados de la courbe que le volet ne depasse jamais (G.logement_volet), en fonction de g = (a - levre) / (levre_b - levre)"""
     L = G.logement_volet(x, 97)[::-1]; a0, a1 = float(G.LEVRE(x)), float(G.LEVRE_B(x)); return np.interp(_GL, (L[:, 0] - a0) / (a1 - a0), y_haut(np.full(97, x), L[:, 0]) - L[:, 1])
    _TD = np.array([_courbe(x) for x in _XT])
    
    
    def d_volet(x, g):
     x, g = np.broadcast_arrays(np.asarray(x, float), np.asarray(g, float)); i = np.clip(np.searchsorted(_XT, x) - 1, 0, len(_XT) - 2); u =  […] pe(G_PLI, G_B, p1, b)); avec = np.where(g <= G_PLI, d_plat(x, g), np.where(g < G_C0, rampe(G_PLI, G_C0, p1, c0), np.where(g <= G_C1, d_volet(x, g) - .015, rampe(G_C1, G_B, c1, b)))); return sans + A * (avec - sans)
    
    
    _COL = [.14, .21, .32, G_PLI - .015, G_PLI + .015, G_C0 - .012, G_C0 + .012, G_C1 - .012, G_C1 + .012, G_B - .01, G_B + .02, 1.12]; NC = len(_COL) + 4
- 11:30 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cat > "$TR/mecavolet/partie2.py" <<'E'
# ================================================================== verins a vis : dessines une fois (mm) dans leur repere, x le long de la vis depuis le pivot, y vers le haut, z = |t| ; miroir pour le verin externe
NOIR = "verin_volet_noir"; AX = np.array([29.7, 22.9]); ZV = 17.5 # axe de l'arbre d'entree dans ce repere ; plan de la vis
def _mv(k):
 r = G.RAILS[k]; p, e = r.sht(G.pivot(r)), r.sht(G.ecrou(r, 0.0)); u = (e - p)[:2]; u = u / np.linalg.norm(u); M = I4.copy(); M[:2, 0] = u; M[:2, 1] = (-u[1], u[0]); M[2, 2] = 1 if k == "I" else -1; M[:3, 3] = (p[0] * K, p[1] * K, 0); return MR[k] @ M
MV = {k: _mv(k) for k in "IE"}; L0 = {k: float(np.linalg.norm(np.array(V.ECR[k][:2]) - G.RAILS[k].sht(G.pivot(G.RAILS[k]))[:2])) for k in "IE"} # longueur pivot -> ecrou, volet rentre
FX = ((1, 0, 0), (0, 1, 0)) # repere tourne : Z le long de la vis, X vers le haut […] ])', '(-103.4, 225.4, 4), (-115.6, 228.4, 5)])')
open(m, "w", encoding="utf-8", newline="\n").write(t)
E
grep -n "def elague" -A 10 "$CO/formes.py" | cut -c1-300; grep -n "def balaye" -A 6 "$CO/formes.py" | cut -c1-300; grep -n "def souple" -A 4 "$CO/formes.py" | cut -c1-200; grep -n "def repere" -A 6 "$CO/formes.py" | cut -c1-300
bl "$CO/construire.py" "$TR/mecavolet" brut modules=mecavolet nom=mecavolet.blend 2>&1 | tail -12; bl "$CO/controle.py" "$TR/mecavolet/mecavolet.blend" mecavolet; date
  ```
  → 351:def elague(o, rayons=20, eps=2e-4, portee=4.0):
    352- """Retire les faces qu'aucun rayon ne relie a l'exterieur de l'objet : bases de vis, recouvrements de volumes."""
    353- import bmesh
    354- from mathutils import Vector
    355- from mathutils.bvhtree import BVHTree
    356- me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); t = BVHTree.FromBMesh(bm); i = np.arange(rayons) + .5; ph = math.pi * (1 + 5 ** .5) * i; u = i / rayons
    357- D = np.stack([np.sqrt(u) * np.cos(ph), np.sqrt(u) * np.sin(ph), np.sqrt(1 - u)], 1); mort = []
    358- for f in bm.faces:
    359- nn = np.array(f.normal); c = np.array(f.calc_center_median())
    360- if np.linalg.norm(nn) < .5:
    361- mort.append(f); continue
    208:def balaye(P, r, n= […] .
    Blender quit
    DEFAUT MVOLET_AXES_E sommets seuls : 60
    DEFAUT MVOLET_AXES_I sommets seuls : 72
    DEFAUT MVOLET_RAIL_E bord ouvert : 34 aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)
    DEFAUT MVOLET_RAIL_E aretes partagees par plus de deux faces : 1
    module mecavolet 29483 triangles (budget 50000)
    RESULTAT : 4 defaut(s)
    Blender quit
    Wed Dec 23 12:30:23 2026
- 11:30 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; "$PY" - <<'E'
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_mecavolet.py"; t = open(f, encoding="utf-8").read()
t = t.replace("o = objet(p, nom, angle=angle); o = FO.elague(o) or o; AT.normales_ponderees(o); return o", "o = objet(p, nom, angle=angle); bm = bmesh.new(); bm.from_mesh(o.data); s = [v for v in bm.verts if not v.link_faces]\n if s: bmesh.ops.delete(bm, geom=s, context=\"VERTS\"); bm.to_mesh(o.data)\n bm.free(); AT.normales_ponderees(o); return o")
t = t.replace("import math\nimport numpy as np\nfrom mathutils import Vector", "import math\nimport numpy as np\nimport bmesh\nfrom mathutils import Vector")
open(f, "w", encoding="utf-8", newline="\n").write(t)
E
bl "$CO/construire.py" "$TR/mecavolet" brut modules=mecavolet nom=mecavolet.blend 2>&1 | tail -12; bl "$CO/controle.py" "$TR/mecavolet/mecavolet.blend" mecavolet; date
  ```
  → fonte MVOLET_CHARIOT_I 178144 -> 3000 triangles, 13 ilots, 7.8 s
     fonte MVOLET_CHARIOT_E 83868 -> 2600 triangles, 15 ilots, 3.4 s
     fonte MVOLET_CORPS_I 19308 -> 1500 triangles, 25 ilots, 0.7 s
     fonte MVOLET_CORPS_E 19308 -> 1500 triangles, 20 ilots, 1.1 s
    module mecavolet 36 objets 65935 triangles 14.6 s
    triangles {'AILE': 26575, 'VOLET': 11500, 'GALET_I1': 824, 'GALET_I2': 824, 'GALET_E1': 824, 'GALET_E2': 824, 'GALET_C': 824, 'VERIN_VOLET_I': 4410, 'VIS_I': 3088, 'ECROU_I': 1384, 'ARBRE_I': 408, 'VERIN_VOLET_E': 4166, 'VIS_E': 2596, 'ECROU_E': 1384, 'ARBRE_E': 204, 'BIELLE_1': 1144, 'BIELLE_2': 1192, 'BIELLE_3': 1192, 'BIELLE_4': 1144, 'BIELLE_0': 1428} total 65935
    plus lourds [(6207, 'MVOLET_RAIL_E'), (5264, 'MVOLET_RAIL […] ert : 34 aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)
    DEFAUT MVOLET_RAIL_E aretes partagees par plus de deux faces : 1
    DEFAUT MVOLET_SUPPORT_E coque de 31 faces retournee (normales vers l'interieur)
    module mecavolet 65935 triangles (budget 50000)
    DEFAUT module mecavolet au-dessus du budget
    RESULTAT : 9 defaut(s)
    Blender quit
    Wed Dec 23 12:31:10 2026
- 11:31 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cat > "$TR/mecavolet/retourne.py" <<'E'
"""situe les coques retournees : centre, taille (mm, repere du rail ou local)"""
import sys; sys.dont_write_bytecode = True
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, file_attente, bpy, numpy as np, bmesh, cotes_aile as G
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for a in A[1:]:
 n, k = a.split(":"); bm = bmesh.new(); bm.from_mesh(bpy.data.objects[n].data); bm.verts.ensure_lookup_table(); vu = set()
 for v0 in bm.verts:
 if v0.index in vu: continue
 pile, isl = [v0], []; vu.add(v0.index)
 while pile:
 v = pile.pop(); isl.append(v)
 for e in v.link_edges:
 w = e.other_vert(v)
 if w.index not in vu: vu.add(w.index); pile.append(w)
 F = {f for v in isl for f in v.link_faces}; c = isl[0].co; vol = sum((f.calc_center_median() - […] r f in F})
E
bl "$TR/mecavolet/retourne.py" "$TR/mecavolet/mecavolet.blend" MVOLET_ECROU_I:I MVOLET_PALIER_1:I MVOLET_SUPPORT_E:E MVOLET_CORPS_E:E 2>&1 | tail; bl "$CO/voir.py" "$TR/mecavolet/mecavolet.blend" "$TR/mecavolet/vues" centre=33.5,-23,-172.5 dir=.8,-.45,-.5 large=15 nom=v1 etat=volet:0 ech=24 taille=1100 2>&1 | tail -2; bl "$CO/voir.py" "$TR/mecavolet/mecavolet.blend" "$TR/mecavolet/vues" centre=36,-25,-178 dir=.8,-.35,-.6 large=22 nom=v2 etat=volet:1 ech=24 taille=1100 2>&1 | tail -2
  ```
  → MVOLET_ECROU_I 36 faces vol -77.73 mm3 min [-68.8, 351.3, 8.3] max [-39.3, 380.8, 31.2] {'verin_volet_noir'}
    MVOLET_PALIER_1 156 faces vol -4083.09 mm3 min [-217.7, 361.4, 1068.3] max [-175.4, 404.5, 1095.1] {'verin_volet_noir'}
    MVOLET_PALIER_1 156 faces vol -881.64 mm3 min [-219.7, 358.6, 1093.8] max [-173.0, 406.9, 1105.8] {'verin_volet_noir'}
    MVOLET_SUPPORT_E 31 faces vol -2628.8 mm3 min [-200.0, 220.9, -39.4] max [-162.4, 242.2, -10.2] {'train_blanc'}
    MVOLET_CORPS_E 1500 faces vol -67580.93 mm3 min [-183.3, 215.0, -46.4] max [-121.5, 272.5, -8.1] {'verin_volet_noir'}
    Blender quit
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/vues\v1.png
    Blender quit
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/vues\v2.png
    Blender quit
- 11:31 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; grep -n "def en_maillage" -A 40 "$CO/geo.py" | cut -c1-260; grep -n "def garde_sens" -A 6 "$CO/geo.py" | cut -c1-260
  ```
  → 318:def en_maillage(piece, nom, vers_blender=True, recalcul=True, angle=35.0, souder=1e-5):
    319- M = np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER if vers_blender else np.eye(4)
    320- q = piece.T(M)
    321- noms = list(dict.fromkeys(q.m)); me = bpy.data.meshes.new(nom)
    322- bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    323- vs = [bm.verts.new(v) for v in q.v]; bm.verts.ensure_lookup_table(); perdu = 0
    324- for f, u, m in zip(q.f, q.uv, q.m):
    325- try:
    326- fa = bm.faces.new([vs[i] for i in f])
    327- except ValueError:
    328- perdu += 1; continue
    329- fa.material_index = noms.index(m); fa.smooth = True
    330- for l, c in zip(fa.loops, u):
    331- l[uvl].uv = c
    332- if souder:
    333- bmesh.ops.remove_doubles(bm, verts=bm.verts, dist= […] 356- return o
    357-
    358-
    293:def garde_sens(piece):
    294- """Les coques ouvertes de la piece (creux, coutures, toles sans epaisseur) garderont le sens donne a la creation : le calcul automatique n'est sur que pour les volumes fermes, et le simulateur ne dessine pas une face vue de dos."""
    295- piece.sens = True
    296- return piece
    297-
    298-
    299-def coques_ouvertes(bm):
- 11:31 lit `v1.png`
- 11:31 lit `v2.png`
- 11:33 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; date; "$PY" - <<'E'
from PIL import Image
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/ref/"
L = [Image.open(D + n + ".png").convert("RGB") for n in ("kv1", "kv2", "kc1", "ke2")]
for i in L: i.thumbnail((760, 760))
W, H = max(L[0].width, L[2].width), max(L[0].height, L[1].height); im = Image.new("RGB", (2 * W, 2 * H))
for k, i in enumerate(L): im.paste(i, ((k % 2) * W, (k // 2) * H))
im.save(D + "kk.png"); print(im.size, [i.size for i in L])
E
ls "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos" | grep -i "volet\|caren\|LDG\|profil" | head -30
  ```
  → Wed Dec 23 12:33:27 2026
    (1520, 1140) [(760, 570), (760, 570), (760, 570), (760, 570)]
    TBM700_FAF103-XI_2011-08-24_cote_gauche_volets_sortis_5616.jpg
    TBM700_N700EL_2019-01-23_profil_droit_volets_decollage_4288.jpg
    TBM700_XK105_2021-02-16_dessous_volets.jpg
    TBM700_marine_dessous_volets_52728779304.jpg
    TBM850_C-GOWX_MSN647_accidente_cote_droit_aile_volet.png
    TBM850_C-GOWX_MSN647_accidente_volet_gauche_emplanture.png
    TBM850_D-FHMS_2013-05-25_cote_gauche_volets_rentres_4272.jpg
    TBM850_G-RIVA_2016-07-26_volets_sortis_carenages_avant_deposes_4288.jpg
    TBM850_N850BL_2018-08-16_cote_gauche_volets_rentres_4831.jpg
    TBM850_N883CA_2011-04-27_profil_volets_atterrissage_3200.jpg
    TBM900_N900XH_dessous_volets.jpg
    TBM940_2-RIDE_dessous_vole […] _2021_sol_dessus_gauche_volets34_3488.jpg
    TBM940_DGA1372_2021_sol_vue_de_dessus_volets34_1920.jpg
    TBM940_N940ZA_dessous_volets.jpg
    TBM_D-FSBG_dessous_volets.jpg
    profils_carenages_volet_UP_TO_LDG_axes_avion.png
    usine_Tarbes_2018-09-15_TBM910_N910ZB_arriere_volets.jpg
    usine_Tarbes_2019_volets_sortis_cote.jpg
    usine_Tarbes_2026_winglets_nus_sur_chariots_profil_4000.jpg
- 11:33 lit `kk.png`
- 11:33 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; "$PY" - <<'E'
from PIL import Image
R = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"; D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/ref/"
for n, s in (("profils_carenages_volet_UP_TO_LDG_axes_avion.png", "prof"), ("TBM940_N940ZA_dessous_volets.jpg", "zd"), ("TBM940_2-RIDE_dessous_volets.jpg", "rd")):
 im = Image.open(R + n).convert("RGB"); print(n, im.size); im.thumbnail((1300, 1300)); im.save(D + s + ".png")
E
  ```
  → profils_carenages_volet_UP_TO_LDG_axes_avion.png (1999, 2455)
    TBM940_N940ZA_dessous_volets.jpg (1024, 739)
    TBM940_2-RIDE_dessous_volets.jpg (1024, 683)
- 11:33 lit `zd.png`
- 11:33 lit `prof.png`
- 11:35 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; grep -n "lani\|fig 8\|Sous la peau\|^8\.\|^7\.\|^3\.\|^4\." "$FD/fiches/mecavolet.md" | cut -c1-1500; grep -n "def y_bas" -A 8 "$FD/surface_aile.py" "$FD/cotes_aile.py" | cut -c1-260; cat > "$TR/mecavolet/partie3.py" <<'E'
# ================================================================== attaches des rails et chape centrale
def _plans(k):
 o = np.array(G.RAILS[k].pt(0, 0, 0)); return o, *[np.array(G.RAILS[k].pt(*e)) - o for e in np.eye(3)]


def h_peau(k, s, t, face="b"):
 """hauteur h (mm) de la peau exterieure au point (s, t) du repere du rail"""
 o, es, eh, et = _plans(k); s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float)); h = np.full(s.shape, 300.0); f = G.y_haut if face == "h" else G.y_bas
 for _ in range(14): P = o + s[..., None] * es + h[..., None] * eh + t[..., None] * et; h = h + (np.asarray(f(P[..., 0].ravel(), P[..., 2].ravel())).reshape(s.shape) - P[..., 1]) /  […] - P[i, j, 0]), 0, 1)); L, M = P[i] * (1 - u) + P[i + 1] * u, N[i] * (1 - u) + N[i + 1] * u
 if prof is None: j = int(np.argmin(L[:, 1])); return L[j], M[j] / np.linalg.norm(M[j])
 o = range(len(L)) if cote == 0 else range(len(L) - 1, -1, -1); o = list(o); h0 = L[o[0], 1]
 for a, b in zip(o[:-1], o[1:]):
 if h0 - L[b, 1] >= prof: w = (prof - (h0 - L[a, 1])) / (L[a, 1] - L[b, 1]); v = M[a] * (1 - w) + M[b] * w; return L[a] * (1 - w) + L[b] * w, v / np.linalg.norm(v)
 return L[o[2]], M[o[2]]
E
date
  ```
  → 12:3. **Rail central** `MVOLET_RAIL_C` : deux jambes en V à âme allégée (poches triangulaires) partant d'un bossage à boulon six pans, bras bas droit le long de la peau, boucle arrière à glissière fermée doublée de noir, rayon 260 (285 dehors, 220 dedans), oreille ovale boulonnée au bord de la peau près de la ferrure du logement. **Pastille octogonale** jaune-vert à six trous et bossage central (point de levage), à a −164,1, cachée par le nez du carénage. Deux cornières blanches parallèles (60 mm d'écart) portent les vis du carénage fixe.
    13:4. **Chariots** (groupe `VOLET`) : intérieur = plaque polygonale blanche ≈ 220 × 130 mm (`RAIL_INTERNE["chariot"]`), face volet à 27 mm du rail, sept trous, cinq boulons dans la nervure […] nalg.norm(q - p) / pas))); Q.append(p + (q - p) * (np.arange(1, n + 1) / n)[:, None])
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/surface_aile.py-254- Q = np.concatenate(Q); return uv(Q[:, 0], Q[:, 1], face)
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/surface_aile.py-255-
    Wed Dec 23 12:35:40 2026
- 11:36 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cat > "$TR/mecavolet/applique.py" <<'E'
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; f = W + "aile/pieces_aile_mecavolet.py"; t = open(f, encoding="utf-8").read(); p3 = open(W + "travail/aile/mecavolet/partie3.py", encoding="utf-8").read()
def r(a, b, n=1):
 global t
 assert t.count(a) >= 1, a[:80]; t = t.replace(a, b)
# coque : bouts et largeurs
a = p3.index(' Q = D["fixe"]; s0, s1'); b = p3.index(' q = _lin([(s0, 0.0)]')
p3 = p3[:a] + ''' Q = D["fixe"]; s0, s1 = Q[0][0], JOINT["fixe"]; u = np.array([0, .035, .09, .16, .25, .36, .48, .61, .74, .87, 1.0]); s = np.repeat((s0 + (s1 - s0) * u)[:, None], len(a), 1); f = 1 - (1 - u) ** 1.95; bout = dict(I=20.0, C=3.0, E=8.0)[k]; g = np.minimum(1, f * dict(I=1.3, C=1.0, E=1.7)[k])
 tl, tr = bout + (t0 - bout) * f, bout + (t1 - bout) * g; t = tl[:, None] + (tr - tl)[:, None] * (a[None] + 1) / 2
''' + p3[b:]
a = p3.in […]  (-104, 231.5, 60), (0, 224.4, 60), (90, 219.6, 40)] + [tuple(np.array(sh(R_C, 31.4)) + 18.5 * np.array([math.cos(q * RAD), math.sin(q * RAD)])) for q in (-100, -74, -48, -22, 6, 32, 58.6)]\n + arc(R_C + 18.5, 28.4, -13.6, 3.4)')
r('(-88, 285, 12), (-104, 293.5, 5)', '(-88, 286, 12), (-104, 293.5, 5)')
open(m, "w", encoding="utf-8", newline="\n").write(t)
E
"$PY" "$TR/mecavolet/applique.py" && bl "$CO/construire.py" "$TR/mecavolet" brut modules=mecavolet nom=mecavolet.blend 2>&1 | tail -14; date
  ```
  → fonte MVOLET_CHARIOT_I 178144 -> 3000 triangles, 13 ilots, 6.4 s
     fonte MVOLET_CHARIOT_E 83868 -> 2600 triangles, 15 ilots, 2.6 s
     fonte MVOLET_CORPS_I 19308 -> 1500 triangles, 25 ilots, 1.0 s
     fonte MVOLET_CORPS_E 19060 -> 1500 triangles, 23 ilots, 1.1 s
    module mecavolet 47 objets 74454 triangles 13.1 s
    triangles {'AILE': 33064, 'VOLET': 16482, 'GALET_I1': 600, 'GALET_I2': 600, 'GALET_E1': 600, 'GALET_E2': 600, 'GALET_C': 600, 'VERIN_VOLET_I': 4408, 'VIS_I': 2628, 'ECROU_I': 1384, 'ARBRE_I': 408, 'VERIN_VOLET_E': 4164, 'VIS_E': 2140, 'ECROU_E': 1384, 'ARBRE_E': 204, 'BIELLE_1': 964, 'BIELLE_2': 1012, 'BIELLE_3': 1012, 'BIELLE_4': 964, 'BIELLE_0': 1236} total 74454
    plus lourds [(5288, 'MVOLET_RAIL_E'), (4560, 'MVOLET_RAIL_I […] _CHARIOT_I'), (2908, 'MVOLET_VERIN_I'), (2816, 'MVOLET_FERRURES'), (2712, 'MVOLET_AXES_E'), (2664, 'MVOLET_VERIN_E'), (2628, 'MVOLET_VIS_I'), (2600, 'MVOLET_CHARIOT_E'), (2274, 'MVOLET_CHAPE_C')]
    enregistre C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet\mecavolet.blend en 13.2 s
    Blender quit
    Wed Dec 23 12:37:06 2026
- 11:37 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; B="$TR/mecavolet/mecavolet.blend"; bl "$CO/controle.py" "$B" mecavolet | grep -v "au-dessus"; V() { bl "$CO/voir.py" "$B" "$TR/mecavolet/vues" "$@" ech=20 taille=1100 2>&1 | grep -v "Blender quit" | tail -1; }
V vues=VOLET,RAIL_C etat=volet:1; V centre=113,-16,-176 dir=.75,-.35,.55 large=30 nom=c1 etat=volet:0; V centre=201,-9,-170 dir=-.75,-.4,-.55 large=17 nom=e1 etat=volet:1 ; V centre=72,-17,-170 dir=.3,-.5,-.8 large=14 nom=p1 etat=volet:0; date
  ```
  → DEFAUT MVOLET_CARENAGE_FIXE_C bord ouvert : 16 aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)
    DEFAUT MVOLET_CARENAGE_FIXE_E bord ouvert : 16 aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)
    DEFAUT MVOLET_CARENAGE_FIXE_I bord ouvert : 16 aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)
    DEFAUT MVOLET_CARENAGE_MOBILE_C bord ouvert : 24 aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)
    DEFAUT MVOLET_CARENAGE_MOBILE_E bord ouvert : 16 aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)
    DEFAUT MVOLET_CARENAGE_MOBILE_I bord ouvert : 16 aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)
    DEFAUT MVOLET_CHAPE_C bord ouvert : 12 aretes (mettre o['ouvert']=1 et le justi […] NDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/vues\c1.png
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/vues\e1.png
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/vues\p1.png
    Wed Dec 23 12:38:16 2026
- 11:38 lit `c1.png`
- 11:38 lit `e1.png`
- 11:38 lit `p1.png`
- 11:38 lit `VOLET.png`
- 11:38 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; ls "$FD" | grep "aile_"; "$PY" - <<'E'
from PIL import Image
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/ref/"
L = [Image.open(D + n + ".png").convert("RGB") for n in ("kc2", "kc3", "cv", "ke1")]
for i in L: i.thumbnail((800, 640))
W, H = 800, 640; im = Image.new("RGB", (2 * W, 2 * H))
for k, i in enumerate(L): im.paste(i, ((k % 2) * W, (k // 2) * H))
im.save(D + "kk2.png"); print(im.size, [i.size for i in L])
E
  ```
  → dessins_aile_equipement.py
    dessins_aile_jambe.py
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
    (1600, 1280) [(800, 600), (800, 600), (800, 347), (800, 600)]
- 11:38 lit `kk2.png`
- 11:38 lit `ne.png`
- 11:38 lit `fw.png`
- 11:39 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; grep -n "ouvert" "$CO/controle.py" "$FD/../commun/construire.py" "$CO/../CONTRAT.md" "$CO/collisions.py" | cut -c1-420; cat > "$TR/mecavolet/applique2.py" <<'E'
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; f = W + "aile/pieces_aile_mecavolet.py"; t = open(f, encoding="utf-8").read()
def r(a, b):
 global t
 assert t.count(a) >= 1, a[:90]; t = t.replace(a, b)
r('def pond(p, nom, angle=35.0):', '''_DIR = [(math.sqrt(1 - ((i + .5) / 26) ** 2) * math.cos(2.39996 * i), math.sqrt(1 - ((i + .5) / 26) ** 2) * math.sin(2.39996 * i), (i + .5) / 26) for i in range(26)]
def _sans_faces_cachees(bm, portee=3.0):
 """retire les faces qu'aucun rayon ne relie au dehors de l'objet (base des vis, dessous des rondelles, bouts enfonces) : elles ne se voient jamais, l'objet est rigide ; chaque face est eprouvee en son centre et pres de chacun de ses coins"""
 t = BVHTree.FromBMesh(b […] i + 30) * RAD) * K, 29 * math.sin((60 * i + 30) * RAD) * K, 4.0 * K), (0, 0, 1)))', 'p = p + fente(3.2, .7, "cadmium_jaune", 30 * i, 1.0, 4).T(M @ FO.repere((17 * math.cos((60 * i + 30) * RAD) * K, 17 * math.sin((60 * i + 30) * RAD) * K, 4.0 * K), (0, 0, 1)))')
open(f, "w", encoding="utf-8", newline="\n").write(t)
E
"$PY" "$TR/mecavolet/applique2.py"; grep -n "def pieces" -A 4 "$FD/pieces_aile_mecavolet.py" | cut -c1-300; grep -n "def rail_c" -B2 -A 3 "$FD/pieces_aile_mecavolet.py" | cut -c1-200
  ```
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/controle.py:31: if not plaque and not o.get("ouvert"):
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/controle.py:32: if ouv: dit(o.name, "bord ouvert :", ouv, "aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)")
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/../commun/construire.py:44: for k in ("ouvert", "creux"):
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/../CONTRAT.md:33: eclate=(dx, dy, da), atlas="P", densite=1.0, niv=0) # + ouvert=1 ou creux=1 si le maillage n'est pas fermé, à justifier
    C:/Users/Rays/AppData/Local/Temp/claud […] [C] N101NX, [E] rayon 266", (0, -10, 0))
    161-
    162-
    163:def rail_c():
    164- R = V.RC; trous = [(R["glissiere"], "graisse")] + [(rond(s, h, r, 12), None) for g, s, h, r in R["trous"]]; po = [(c, 1, 1.5, []) for c in R["poches"].values()] + [(c, -1, -1.5, []) for c in R
    165- return plaque(R["contour"], -6.0, 6.0, trous, po, [(R["bande"], 0)], conge=2.0).T(MR["C"])
    166-
- 11:39 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; "$PY" - <<'E'
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_mecavolet.py"; t = open(f, encoding="utf-8").read()
def r(a, b):
 global t
 assert t.count(a) >= 1, a[:90]; t = t.replace(a, b)
r("X = [(l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w), (-w, -l), (w, -l), (w, -w)]", "v = w * 1.12; X = [(l, -w), (l, w), (v, v), (w, l), (-w, l), (-v, v), (-l, w), (-l, -w), (-v, -v), (-w, -l), (w, -l), (v, -v)]")
r("bm = bmesh.new(); bm.from_mesh(o.data); k = ", "bm = bmesh.new(); bm.from_mesh(o.data); b = [e for e in bm.edges if len(e.link_faces) != 2]\n if b: print(' ', nom, 'bords ouverts avant allegement :', len(b), [np.round(np.array(v.co) / IN, 2).tolist() for v in b[0].verts])\n k = ")
open(f, "w", encoding="utf-8", newline="\n").write(t)
E
bl "$CO/construire.py" "$TR/mecavolet" brut modules=mecavolet nom=mecavolet.blend 2>&1 | tail -14; bl "$CO/controle.py" "$TR/mecavolet/mecavolet.blend" mecavolet; date
  ```
  → fonte MVOLET_CHARIOT_I 178144 -> 3000 triangles, 13 ilots, 6.4 s
     fonte MVOLET_CHARIOT_E 83868 -> 2600 triangles, 15 ilots, 3.2 s
     MVOLET_CHAPE_C bords ouverts avant allegement : 12 [[110.66000366210938, 174.60000610351562, -15.270000457763672], [110.56999969482422, 174.60000610351562, -15.279999732971191]]
     fonte MVOLET_CORPS_I 19308 -> 1500 triangles, 25 ilots, 0.4 s
     fonte MVOLET_CORPS_E 19060 -> 1500 triangles, 23 ilots, 0.4 s
    module mecavolet 47 objets 67187 triangles 15.8 s
    triangles {'AILE': 29715, 'VOLET': 13891, 'GALET_I1': 600, 'GALET_I2': 600, 'GALET_E1': 600, 'GALET_E2': 600, 'GALET_C': 600, 'VERIN_VOLET_I': 4218, 'VIS_I': 2628, 'ECROU_I': 1214, 'ARBRE_I': 376, 'VERIN_VOLET_E': 3903, 'VIS_E': 2140, 'ECROU_E': 12 […]  'MVOLET_AXES_I'), (2140, 'MVOLET_VIS_E'), (2120, 'MVOLET_RAIL_C')]
    enregistre C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet\mecavolet.blend en 15.8 s
    Blender quit
    module mecavolet 67187 triangles (budget 50000)
    DEFAUT module mecavolet au-dessus du budget
    RESULTAT : 1 defaut(s)
    Blender quit
    Wed Dec 23 12:40:31 2026
- 11:40 ****
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cat > "$TR/mecavolet/compte.py" <<'E'
import sys; sys.dont_write_bytecode = True
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, file_attente, bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); L = []
for o in bpy.data.objects:
 if o.type == "MESH" and o.name.startswith("MVOLET"): o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles), o.name[7:]))
L.sort(reverse=True); print(" ".join("%s:%d" % (n, c) for c, n in L), "TOTAL", sum(c for c, _ in L))
E
bl "$TR/mecavolet/compte.py" "$TR/mecavolet/mecavolet.blend" | head -3
V() { bl "$CO/voir.py" "$TR/mecavolet/mecavolet.blend" "$TR/mecavolet/vues" "$@" ech=20 taille=1100 2>&1 | grep -v "Blender quit" | tail -1; }
V vues=PHOTO_AR,DESSOUS etat=volet:1; V centre=113,-16,-176 dir=.75,-.35,.55 large=30 nom=c1 etat=volet:0; V centre=33,-22,-180 dir=.6,-.3,-.75 large=30 nom=i1 etat=volet:1; date
  ```
  → (commande coupée par l'arrêt du programme : elle a pu s'exécuter en partie ; vérifie l'état des fichiers)
