# -*- coding: utf-8 -*-
"""jours_fus.py <dossier model> [niveaux=0] [images=1] : fichiers EXPORTES du fuselage. Pixels ou la premiere face est vue de dos (le jeu ne la dessine pas) ET ou l'on voit alors le ciel ou une surface a plus de 12 cm derriere : un trou visible.
Vues dehors (portes fermees, ouvertes) et depuis les places de la cabine. Sans Blender."""
import os, sys, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "refonte/exterieur/travail"); A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); sys.argv = sys.argv[:1]
from rendu import Scene, regarde
from collections import Counter
from PIL import Image
MOD = ["FUSELAGE", "EMPENNAGE", "PORTES", "CABINE", "CAPOT", "AILE_GAUCHE", "AILE_DROITE", "TRAIN"]
DEH = dict(av_g=((4.2, 1.3, -.6), (0, .1, -4.0), .75), flanc_g=((5.2, .7, -5.0), (0, .1, -5.0), .8), ar_g=((4.6, 1.0, -10.6), (0, .3, -6.6), .75), av_d=((-4.2, 1.3, -.6), (0, .1, -4.0), .75), flanc_d=((-5.2, .7, -5.0), (0, .1, -5.0), .8), ar_d=((-4.6, 1.0, -10.6), (0, .3, -6.6), .75), dessus=((.6, 5.2, -5.0), (0, 0, -5.0), .9), dessous=((.8, -2.4, -4.6), (0, 0, -5.2), 1.1), queue_g=((3.8, 1.8, -13.2), (0, .9, -10.2), .7), queue_d=((-3.8, 1.8, -13.2), (0, .9, -10.2), .7), queue_b=((1.6, -1.6, -11.6), (0, .4, -9.4), .8), porte_g=((1.9, .5, -6.6), (.3, .1, -6.2), .8), pilote_g=((2.0, .6, -3.4), (.4, .3, -3.6), .7), issue_d=((-2.0, .5, -5.0), (-.4, .2, -5.0), .8))
DED = dict(siege_av=((-.3, .45, -5.2), (0, .2, -7.4), 1.4), siege_ar=((.3, .45, -6.6), (0, .2, -4.0), 1.4), siege_g=((-.3, .45, -5.8), (.9, .2, -6.0), 1.4), siege_d=((.3, .45, -5.8), (-.9, .2, -5.6), 1.4), plafond=((0, .1, -6.2), (0, .9, -5.4), 1.4), plancher=((0, .55, -5.4), (0, -.5, -6.2), 1.4))
ETATS = dict(ferme=(dict(), {**DEH, **DED}), ouvert=(dict(PORTE_CABINE=6.67, PORTE_PILOTE=5.33, PORTE_COFFRE=3.33), {k: DEH[k] for k in ("porte_g", "pilote_g", "av_g", "ar_g", "av_d")}))
def anims(m, q): import json; return {a["name"] for a in json.load(open("%s/TBM960_%s_LOD%s.gltf" % (A[0], m, q), encoding="utf-8")).get("animations", [])}
for q in O.get("niveaux", "0").split(","):
    for e, (t, V) in ETATS.items():
        if O.get('etat', e) != e: continue
        S = Scene(MOD, {m: {k: v for k, v in t.items() if k in anims(m, q)} for m in MOD}, livree=None, niveau=int(q), dossier=A[0]); g = S.C == 0; tot = Counter(); D2 = np.array([p["deux"] for p in S.pieces])
        for n, (o, v, c) in V.items():
            K = regarde(o, v, c); I, z = S.lance(g, K, 1100, 700, deux=True)[:2]; J, y = S.lance(g, K, 1100, 700)[:2]; o_ = np.asarray(o, float); m = I >= 0; dos = np.zeros(I.shape, bool); i = I[m]; dos[m] = (((S.P[i].mean(1) - o_) * S.G[i]).sum(1) > 1e-4) & ~D2[S.M[i]]
            c1 = np.zeros(I.shape); c1[m] = np.linalg.norm(S.P[I[m]].mean(1) - o_, axis=1); trou = dos & ((J < 0) | (y > z + .12)); C = Counter(S.pieces[p]["noeud"] for p in S.M[I[trou]]); s = int((trou & (J < 0)).sum())
            if trou.sum() >= 12: print("  niveau %s %-6s %-9s %6d px (dont ciel %d) : %s" % (q, e, n, trou.sum(), s, ", ".join("%s %d" % x for x in C.most_common(5))), flush=True)
            tot.update(C)
            if O.get("images") and trou.sum() >= 40: im = np.where(I[..., None] >= 0, 170, 60).repeat(3, 2).astype(np.uint8) if I[..., None].shape[-1] == 1 else None; im[trou] = (255, 0, 0); yx = np.argwhere(trou); Image.fromarray(im).save(T + "refonte/assemblage/images_jours/%s_%s_%s.png" % (q, e, n)); print("    centre", yx.mean(0).round(), "etendue", yx.min(0), yx.max(0))
        print("niveau %s %-6s TOTAL %d px ; %s" % (q, e, sum(tot.values()), tot.most_common(8)), flush=True)
