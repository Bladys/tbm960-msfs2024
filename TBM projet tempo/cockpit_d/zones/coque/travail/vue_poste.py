# -*- coding: utf-8 -*-
"""vue_porte.py (Blender) : le poste complet (zones deposees, coque du dernier essai) avec la porte pilote de la refonte, de jour. Reprend le montage de zones/coque/travail/coin_porte.py sans le modifier."""
import sys, os
T0 = "H:/TBM 980/TBM 960/TBM projet tempo/"; os.chdir(T0 + "cockpit_d/zones/coque/travail")
sys.argv = sys.argv[:sys.argv.index("--") + 1] + ["neuf", "essai"]
s = open("coin_porte.py", encoding="utf8").read(); k = s.index("\nvitre_simple()"); exec(compile(s[:k] + "\nvitre_simple()\n", "coin_porte.py", "exec"), globals())
for m in bpy.data.materials:
    for z, c in (("volants", "CKP_VOLANTS"), ("console", "CKP_CONSOLE")):
        if m.name.startswith(c): neuve(m, D_ + "zones/%s/sortie/texture/%s_" % (z, c)); print("matiere rebranchee", m.name)
RE.prepare("jour", 40, (1600, 960)); S = bpy.context.scene; S.cycles.device = "CPU"; S.cycles.denoising_use_gpu = False
O = T0 + "cockpit_d/zones/coque/travail/images/poste_"
V = dict(pilote=((11.4, 25.2, -137), (8.5, 15, -110), 92), porte=((3, 26.5, -141), (22, 13.5, -124), 82), travers=((-9, 28, -149), (13, 13, -115), 74))
for n, (o, v, c) in V.items():
    RE._camera(np.asarray(o, float), np.asarray(v, float), c, d_lum=.8); RE.fait(O + n + ".png")
