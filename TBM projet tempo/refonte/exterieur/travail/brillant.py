"""rugosite, metal, occlusion et couleur de la peinture exterieure, par matiere et par livree : mediane ponderee par l'aire des faces vues du dehors"""
from PIL import Image; import numpy as np, os
Image.MAX_IMAGE_PIXELS = None; P = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/"
for m in ("FUSELAGE_AV", "FUSELAGE_AR", "EMPENNAGE", "CAPOT", "AILE", "VOILURE", "MECANISME_AILE", "OUVRANTS"):
    for l in ("", "RAYSTUDIO_N530VX", "BLANC_NEUTRE"):
        f = P + ("texture." + l if l else "texture") + "/TBM960_%s_COMP.png" % m; a = P + ("texture." + l if l else "texture") + "/TBM960_%s_ALBD.png" % m
        if not os.path.exists(f): print("%-15s %-18s (carte commune)" % (m, l or "de base")); continue
        c = np.asarray(Image.open(f).convert("RGB").resize((512, 512), Image.BOX)).reshape(-1, 3).astype(float); al = np.asarray(Image.open(a).convert("RGB").resize((512, 512), Image.BOX)).reshape(-1, 3).astype(float) if os.path.exists(a) else np.zeros_like(c)
        g = c[:, 2] < 60; h = np.histogram(c[g, 1] / 255, 20, (0, 1))[0] / g.sum(); top = np.argsort(-h)[:3]; print("%-15s %-18s rugosite mediane %.2f, quartiles %.2f-%.2f, valeurs frequentes %s, couleur mediane %s" % (m, l or "de base", np.median(c[g, 1]) / 255, np.percentile(c[g, 1], 25) / 255, np.percentile(c[g, 1], 75) / 255, ["%.2f:%d%%" % (.025 + .05 * k, 100 * h[k]) for k in top], np.median(al[g], 0).round(0)))
