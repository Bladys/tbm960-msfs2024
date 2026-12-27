# -*- coding: utf-8 -*-
"""rugosite et couleur du DEHORS des portes principales (matiere VOILURE) contre celles du dessous de l'aile, livree Raystudio et base"""
from pbr import *
S = charge_pbr(["TRAIN_GAUCHE", "AILE_GAUCHE", "TRAIN", "FUSELAGE"])
def lit(s, cle, liv):
    n = os.path.basename(s[cle]); f = P + ("texture." + liv + "/" if liv else "texture/") + n; ex = os.path.exists(f); f = f if ex else P + "texture/" + n; return np.asarray(Image.open(f).convert("RGB")), ex
print([k for k in S[0].keys()])
for s in S:
    m = s["mat"].replace("TBM960_", "")
    if not ((s["noeud"] in ("PORTE_JAMBE_G_MESH", "COULISSE_G_MESH") and m == "VOILURE") or (s["noeud"] == "AILES_G_MESH" and m not in ("TRAIN_PRINCIPAL",)) or (s["noeud"].startswith("TRAIN_PORTE_") and m == "SOUTE") or (s["noeud"] == "FUSELAGE_MESH" and "AV" in m)): continue
    if s["comp"] is None: continue
    N = np.cross(s["V"][:, 1] - s["V"][:, 0], s["V"][:, 2] - s["V"][:, 0]); a = np.linalg.norm(N, axis=1); N = N / (a[:, None] + 1e-20); C = s["V"].mean(1)
    if m == "SOUTE": g = (N[:, 0] * (1 if "PORTE_G" in s["noeud"] else -1) > .7) & (C[:, 1] < -.3)
    elif s["noeud"] == "PORTE_JAMBE_G_MESH" or s["noeud"] == "COULISSE_G_MESH": g = N[:, 0] > .7
    else: g = N[:, 1] < -.7
    if g.sum() < 4: continue
    c = s["UV"][g].mean(1); w = a[g] / a[g].sum()
    for liv in ("RAYSTUDIO_N530VX", ""):
        r = []
        for cle in ("comp", "albd") if "albd" in s else ("comp",):
            t, ex = lit(s, cle, liv); h, l = t.shape[:2]; v = t[(c[:, 1] % 1 * h).astype(int), (c[:, 0] % 1 * l).astype(int)] / 255.; r.append((v * w[:, None]).sum(0)); 
        print("%-20s %-12s %5d t %-16s fichier %-7s rugosite %.2f metal %.2f | couleur %s" % (s["noeud"], m, g.sum(), liv or "base", "livree" if ex else "base", r[0][1], r[0][2], np.round(r[1], 2) if len(r) > 1 else "-"))
