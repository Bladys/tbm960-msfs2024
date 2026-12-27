# -*- coding: utf-8 -*-
"""voisins.py : ma zone avec les dernieres formes basses des voisins (lues seulement) : images depuis l'oeil et bords de mes toles encore visibles.
blender -b --python voisins.py -- [images=oeil,pointes,bord_g,bord_d,dessous] [ech=48]"""
import os, sys, time
Z_ = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes"; T0 = time.time()
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"); sys.path.insert(0, Z_ + "/src"); sys.dont_write_bytecode = True
import atelier as A
if "TBM960_ECRAN_HOR" not in A.ECRANS: A.ECRANS += ("TBM960_ECRAN_HOR",); A.COMMUNES += ("TBM960_ECRAN_HOR",)
import numpy as np
import assemble as S
from assemble import *
S.ATLAS = Z_ + "/travail/atlas_voisins"; os.makedirs(S.ATLAS, exist_ok=True); IM_ = Z_ + "/travail/rendus/"      # rien n'est ecrit hors de ma zone
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; opt = dict(x.split("=", 1) for x in a if "=" in x)
vide(); Z, d = reunit(opt.get("zones", "planche_centre,planche_cotes,console,volants,coque").split(",")); [print("defaut", x) for x in d]
O = solides(Z); V, T, I = S._nuage(O); b = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True); zo = [o["zone"] for o in O]; no = [o.name for o in O]
yeux = dict(pilote=R.OEIL, jeu=R.OEIL_JEU, copilote=R.OEIL_DROIT, penche=(np.array(R.OEIL) + np.array([-4, -9, 6])).tolist())
for nom in ("PLC_FOND", "PLC_BAS", "PLC_NOIR_BAS", "PLC_NOIR_COL"):
    o = bpy.data.objects[nom]; me = o.data; v = np.array([o.matrix_world @ x.co for x in me.vertices]); e = {}
    for p in me.polygons:
        for k in p.edge_keys: e[k] = e.get(k, 0) + 1
    B = [k for k, n in e.items() if n == 1]; H = R.blender_vers_h(v); print("==", nom, len(B), "aretes de bord")
    for y, P in yeux.items():
        E = Vector(R.h_vers_blender(P).tolist()); vu = []
        for i, j in B:
            m = (v[i] + v[j]) / 2; w = Vector(m.tolist()) - E; l = w.length; q, _, f, di = b.ray_cast(E, w / l, l - .0015)
            if f is None: vu.append((H[i] + H[j]) / 2)
        vu = np.array(vu) if vu else np.zeros((0, 3)); g = vu[np.lexsort((vu[:, 1], np.round(vu[:, 0])))] if len(vu) else vu
        print("  oeil", y, len(vu), "bords visibles :", " ".join("(%.1f;%.1f)" % (x[0], x[1]) for x in g[:60]))
print("bords %.0f s" % (time.time() - T0), flush=True)
if "images" in opt:
    habille(Z); textes(Z); C = {"oeil": None, "pointes": (R.OEIL, (8.0, 3.4, -114.6), 26), "bord_g": (R.OEIL, (21.5, 11.5, -113.5), 26), "bord_d": (R.OEIL, (-20.5, 9.5, -113.5), 26), "dessous": ((11.4, 12.0, -128.0), (6.5, 3.0, -114.6), 60), "bord_g_pres": ((15.0, 17.0, -124.0), (22.3, 11.2, -113.4), 50)}
    for o in bpy.data.objects:
        if "LUM_" in o.name or o.name.endswith("_LUM") or o.name == "GAU_015_VERRE": o.hide_render = True
    RE.prepare("studio", int(opt.get("ech", 48)))
    for v in opt["images"].split(","):
        f = IM_ + "v_" + v + ".png"
        if v == "oeil": RE.oeil(f, 0, -30, 74)
        else: p, c, ch = C[v]; RE._camera(p, c, ch, d_lum=.5); RE.fait(f)
print("fini en %.0f s" % (time.time() - T0), flush=True)
