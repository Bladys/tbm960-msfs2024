from pbr import *
S = [s for s in charge_pbr(["TRAIN", "CAPOT", "FUSELAGE", "TRAIN_GAUCHE", "AILE_GAUCHE"])]
def val(s, g, liv):
    f = P + ("texture." + liv + "/" if liv else "texture/") + os.path.basename(s["comp"]); f = f if os.path.exists(f) else P + "texture/" + os.path.basename(s["comp"]); t = np.asarray(Image.open(f).convert("RGB")); h, w = t.shape[:2]; c = s["UV"][g].mean(1); v = t[(c[:, 1] % 1 * h).astype(int), (c[:, 0] % 1 * w).astype(int)] / 255.; return v[:, 1], f.split("/")[-2]
for s in S:
    N = np.cross(s["V"][:, 1] - s["V"][:, 0], s["V"][:, 2] - s["V"][:, 0]); a = np.linalg.norm(N, axis=1); N = N / (a[:, None] + 1e-20)
    if s["noeud"] in ("TRAIN_PORTE_G_MESH", "TRAIN_PORTE_D_MESH"): g = (N[:, 0] * (1 if "PORTE_G" in s["noeud"] else -1) > .7) & (s["V"].mean(1)[:, 1] < -.3)
    elif s["noeud"] == "CAPOT_FIXE" and s["mat"].endswith("CAPOT"): g = N[:, 1] < -.6
    elif s["noeud"] == "PORTE_JAMBE_G_MESH": g = N[:, 0] > .7
    elif s["noeud"] == "FUSELAGE_MESH" and "AV" in s["mat"]: g = N[:, 1] < -.7
    else: continue
    if g.sum() < 4 or s["comp"] is None: continue
    for liv in ("RAYSTUDIO_N530VX", ""):
        v, d = val(s, g, liv); o = np.argsort(v); c = np.cumsum(a[g][o]); print("%-22s %-24s %5d t  livree %-18s fichier lu %-26s rugosite mediane (par aire) %.2f  de %.2f a %.2f" % (s["noeud"], s["mat"], g.sum(), liv or "base", d, v[o][np.searchsorted(c, c[-1] / 2)], np.percentile(v, 5), np.percentile(v, 95)))
