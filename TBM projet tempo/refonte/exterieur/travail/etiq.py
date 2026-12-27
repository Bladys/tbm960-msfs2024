from outils import *
P = scene.P
for liv in ("texture", "texture.RAYSTUDIO_N530VX", "texture.BLANC_NEUTRE", "texture.NOIR_INTEGRAL"):
    f = P + liv + "/TBM960_AILE_ETIQUETTES_ALBD.png"
    if not os.path.exists(f): print(liv, "pas la"); continue
    im = Image.open(f); a = np.asarray(im.convert("RGBA")); print(liv, im.size, im.mode, "alpha moyen %.1f" % a[..., 3].mean(), "alpha>128: %.1f %%" % (100 * (a[..., 3] > 128).mean()))
S = [s for s in charge(["AILE_GAUCHE"], FERME) if "ETIQUETTES" in s["mat"]]
for s in S:
    V = s["V"]; c = V.mean(1); g = (c[:, 0] > 6.2) & (c[:, 1] > .1); print(s["noeud"], len(V), "sur le winglet", g.sum())
    if not g.any(): continue
    uv = s["UV"][g]; print("uv", uv.reshape(-1, 2).min(0), uv.reshape(-1, 2).max(0))
    # groupes par morceau d'UV
    q = np.round(uv.mean(1) * 2048).astype(int); pass
for liv in ("texture", "texture.RAYSTUDIO_N530VX"):
    im = Image.open(P + liv + "/TBM960_AILE_ETIQUETTES_ALBD.png").convert("RGBA"); fond = Image.new("RGBA", im.size, (90, 120, 150, 255)); fond.alpha_composite(im); fond.convert("RGB").resize((1024, 1024), Image.LANCZOS).save(W + "etiq_aile_%s.png" % liv.split(".")[-1])
