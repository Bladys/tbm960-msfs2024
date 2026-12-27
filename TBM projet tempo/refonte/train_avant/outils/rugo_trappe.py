# -*- coding: utf-8 -*-
"""Constat 1 : rugosite peinte du dehors des trappes, dans chaque teinte, a cote de celle du ventre. python rugo_trappe.py <dossier de l'essai>"""
import sys, os, json
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
E = sys.argv[1]; T = "H:/TBM 980/TBM 960/TBM projet tempo"; O = open(E + "/finitions_ordre.txt", encoding="utf-8").read().split("\n"); F = np.round((np.asarray(Image.open(E + "/soute_finition.png").convert("RGB"))[..., 0].astype(float) - .5) / 2).astype(int) - 1; g = F == O.index("ventre_noir")
for d, l in (("texture", "base, noir brillant"), ("texture.BLANC_NEUTRE", "blanc"), ("texture.NOIR_INTEGRAL", "noir satine (sert aussi a la livree N530VX)")):
    f = "%s/projet/%s/TBM960_SOUTE_COMP.png" % (E, d); a = Image.open(f).convert("RGB"); n = a.size[0]; c = np.asarray(a); q = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((n, n), Image.BOX)) > 250; v = c[q] / 255.
    k = np.asarray(Image.open("%s/projet/%s/TBM960_SOUTE_ALBD.png" % (E, d)).convert("RGB").resize((n, n), Image.BOX))[q]; print("%-46s rugosite mediane %.3f (de %.3f a %.3f), metal %.3f, couleur %s" % (l, np.median(v[:, 1]), *np.percentile(v[:, 1], (5, 95)), np.median(v[:, 2]), np.median(k, 0).round().astype(int).tolist()))
# le ventre a cote : la planche avant du fuselage de l'avion d'essai, pixels les plus frequents
for d in ("texture", "texture.BLANC_NEUTRE", "texture.NOIR_INTEGRAL", "texture.RAYSTUDIO_N530VX"):
    for r in (T + "/refonte/avion/projet", T + "/avion/projet"):
        D = "%s/%s" % (r, d)
        if not os.path.isdir(D): continue
        for x in sorted(os.listdir(D)):
            if x.endswith("_COMP.png") and ("SOUTE" in x or "CAPOT" in x or "FUSELAGE" in x or "FUS_AV" in x): a = np.asarray(Image.open(D + "/" + x).convert("RGB").resize((512, 512), Image.NEAREST))[..., 1]; h = np.bincount(a.ravel(), minlength=256); k = h.argsort()[::-1][:3]; print("   %-28s %-34s valeurs les plus frequentes %s" % (os.path.basename(r[:-7]) + "/" + d, x, ", ".join("%.2f (%d %%)" % (i / 255, 100 * h[i] / a.size) for i in k)))
