# -*- coding: utf-8 -*-
import sys, os
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(D, "vues_juge.py"), encoding="utf-8").read(); src = src[:src.index('lot = OPT["lot"]')]
exec(compile(src, os.path.join(D, "vues_juge.py"), "exec"))
plan("g_coin_av_30", (12, -25, -190.5), (21.5, -14.5, -200), 70)
plan("g_chant_ar_30", (23.5, 6, -251), (22.6, 5, -238.6), 50, taille=(1000, 1300))
plan("g_levier_30", (9, 17, -222), (22.3, 11, -213.5), 45)
plan("g_pointe_30", (25, -36, -196), (24.5, -20, -205), 40, taille=(1400, 900))
plan("g_pointe_1m", (40, -55, -185), (23, -18, -210), 35, taille=(1400, 1000))
plan("g_coin_ar_30", (9, -26, -247), (19, -13, -236), 55)
plan("g_doigt_av", (27, 6, -187), (24.3, 1, -197.5), 55)
plan("g_montant_ar", (16, 4, -256), (22, 2, -240), 45)
plan("g_hublot_rasant", (15, 20, -232), (22.5, 8, -217), 35, taille=(1300, 1000))
plan("g_crochet_gache_ferme", (10, -8, -201), (20.5, -16.8, -208), 50, etat=0.0, porte=False)
SC.view_settings.exposure = .5
for n_, x in enumerate([(0, 31, -185, 14), (0, 31, -215, 14), (0, 31, -245, 14), (0, 10, -218, 8)]):
    l_ = bpy.data.lights.new("APPOINT%d" % n_, "AREA"); l_.energy = x[3]; l_.size = 16 * IN; l_.color = (1, .96, .90); m_ = bpy.data.objects.new("APPOINT%d" % n_, l_); m_.location = B(x[:3]) * IN; SC.collection.objects.link(m_)
plan("g_dedans_ferme", (-10, 10, -218), (22, 2, -218), 18, etat=0.0, porte=False, taille=(1400, 1200))
plan("g_dedans_ferme_bas", (0, 8, -214), (22, -10, -218), 26, etat=0.0, porte=False, taille=(1400, 900))
plan("g_dedans_ferme_av", (4, 8, -214), (22, -2, -200), 28, etat=0.0, porte=False, taille=(1200, 1200))
# quels objets montrent leur envers : lancers de rayons sur les images "dos"
from collections import Counter
for o in [x for x in SC.objects if x.name.startswith("APPOINT")]: bpy.data.objects.remove(o)
pose_etat(dict(cabine=1.0)); dg = bpy.context.evaluated_depsgraph_get(); M = Mo(1.0)
for nom, oeil, cible, foc, taille in (("dos_bas", (-12, -28, -202), (21, -6, -218), 35, (1400, 1100)), ("dos_930_dedans", (-32, 4, -218), (22, 4, -218), 32, (1400, 1400))):
    im = bpy.data.images.load(os.path.join(D, "images", nom + ".png")); W, H = taille; P = np.array(im.pixels[:], np.float32).reshape(H, W, 4)[::-1]
    red = (P[..., 0] > .6) & (P[..., 1] < .2) & (P[..., 2] < .2); ys, xs = np.nonzero(red)
    o, c = tr(M, oeil), tr(M, cible); h = M[:3, :3] @ np.array((0, 1.0, 0)); a = c - o; a /= np.linalg.norm(a); r = np.cross(a, h); r /= np.linalg.norm(r); u = np.cross(r, a); f = foc / 36 * W; C = Counter(); pos = {}
    for k in range(0, len(xs), max(1, len(xs) // 600)):
        d = a * f + r * (xs[k] + .5 - W / 2) - u * (ys[k] + .5 - H / 2); d /= np.linalg.norm(d); hit, loc, nor, idx, ob, mw = SC.ray_cast(dg, B(o * IN), B(d).normalized())
        if hit:
            mat = ob.data.materials[ob.data.polygons[idx].material_index] if ob.type == "MESH" and len(ob.data.materials) else None
            key = (ob.name, mat.name if mat else "", bool(mat.use_backface_culling) if mat else None); C[key] += 1; pos.setdefault(key, []).append((loc.x / IN, loc.z / IN, -loc.y / IN))
    print("ENVERS", nom, "pixels", int(red.sum()))
    for k, n in C.most_common(8):
        q = np.array(pos[k]); print("   %s  %d rayons  x %.1f %.1f y %.1f %.1f z %.1f %.1f" % (k, n, q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(), q[:, 2].min(), q[:, 2].max()))
