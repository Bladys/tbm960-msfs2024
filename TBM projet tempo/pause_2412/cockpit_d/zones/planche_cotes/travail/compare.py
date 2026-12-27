# -*- coding: utf-8 -*-
"""compare.py : colle a la meme echelle l'apercu de face d'une platine et les photos ramenees a plat. compare.py [frein droite colg cold deg train ecs]"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/travail"); quoi = sys.argv[1:]; sys.argv = sys.argv[:1]
import ortho as O
from PIL import Image
R = O.ICI + "../rendus/"
V = dict(frein=("bas", -375, -262, -70, 65, (("E", 1.0), ("V", 1.5)), 6), droite=("bas", 265, 565, -70, 65, (("D", 1.6),), 4), colg=("colonne", -567, -485, -115, 82, (("D", 1.8), ("V", 1.5), ("E", 1.2)), 5), cold=("colonne", 485, 567, -115, 82, (("D", 1.8), ("Q", 1.3), ("A", 1.6)), 5), deg=("bas", -560, -372, -70, 70, (("E", 1.0), ("V", 1.5)), 5), train=("bas", -268, -150, -70, 65, (("D", 1.8), ("V", 1.5)), 6), ecs=("bas", -194, -110, -70, 65, (("D", 1.8), ("A", 1.6)), 6))
for nom in quoi or V:
    plan, u0, u1, v0, v1, photos, px = V[nom]; L = [Image.open(R + "ap_n_%s_bas.png" % nom).convert("RGB").resize((int((u1 - u0) * px), int((v1 - v0) * px)), Image.LANCZOS)] + [O.ortho(k, plan, u0, u1, v0, v1, px, 0, g) for k, g in photos]
    S = Image.new("RGB", (sum(i.size[0] for i in L) + 6 * len(L), L[0].size[1])); x = 0
    for i in L: S.paste(i, (x, 0)); x += i.size[0] + 6
    S.save(R + "cmp2_%s.png" % nom); print(nom, S.size)
