"""D-FBNV : calage resserre avec les antennes de l'axe deja placees sur les photos de 960 ; le DME et les transpondeurs restent dehors pour etre controles."""
exec(open("calage_fbnv.py", encoding="utf-8").read().split('if __name__')[0])
Z = np.load("eq_mesh.npz"); V = lambda n: Z[n + "|V"].astype(float)
def ext(n, i, s, f=None):
    v = V(n); v = v if f is None else v[f(v)]; k = (v[:, i] * s).argmax(); w_ = v[np.abs(v[:, i] - v[k, i]) < .03]; return w_.mean(0)
A = []
def q(X, u, n, k=1.0): p(X, u, n, k); A.append(n)
c1, c2, t, c3 = "EQ_COM1_TUBE", "EQ_COM2_TUBE", "EQ_TAS_VENTRE", "EQ_COM3"
q(ext(c1, 2, -1), (1478.3, 1610.3), "COM1 tige ar"); q(ext(c1, 2, 1, lambda v: v[:, 1] < -31), (1566.4, 1631.7), "COM1 tige av"); q(ext(c2, 2, -1), (1656.9, 1023.5), "COM2 tige ar")
q(ext(t, 2, -1), (1745, 1594.5), "TAS semelle ar"); q(ext(t, 2, 1), (1792.2, 1608.3), "TAS semelle av"); q(ext(c3, 2, -1), (2576.4, 1748.9), "COM3 tige ar")
q(ext(c3, 2, 1), (2723.6, 1714.6), "COM3 semelle av"); q(ext("EQ_ELT_ANTENNE", 1, 1), (1240.4, 942.0), "balise bout")
for i, n in enumerate(nom):
    if n[:2] in ("R3", "R4"): w[i] = .5
best = None
for d in ((-2944, -783, 134), (-2500, -800, 0), (-3500, -1200, 100), (-2000, -300, -100)):
    for f0 in (18000, 25000, 34000):
        try: c, e = cale(P, 4032, 2688, f0, d, (-10, 0, -190), poids=w)
        except Exception: continue
        r = np.sqrt((e ** 2).sum(1).mean()); best = (r, c, e) if best is None or r < best[0] else best
r, c, e = best; print("f %.0f pos %s k1 %.4f eqm %.2f px, 8,3 px/po" % (c["f"], np.round(c["pos"], 1), c["k1"], r))
for n, d in zip(nom, e): print("%-16s %6.1f %6.1f" % (n, *d))
json.dump(c, open("cam_fbnv.json", "w")); CAM["fbnv"] = c; FIC["fbnv"] = R0 + "recherche/antennes/img/z_dfbnv1.jpg"
print("--- controle (modele - photo, px ; 8,3 px/po)")
for n, X, u in (("DME semelle ar", ext("EQ_DME", 2, -1), (1931.9, 1631.7)), ("DME semelle av", ext("EQ_DME", 2, 1), (1964.4, 1636.7)), ("DME bout", ext("EQ_DME", 1, -1), (1941, 1658.3)), ("XPDR D ar", ext("EQ_XPDR_VENTRE_D", 2, -1), (2605, 1666.4)), ("XPDR D av", ext("EQ_XPDR_VENTRE_D", 2, 1), (2638.9, 1669.7)), ("XPDR D bout", ext("EQ_XPDR_VENTRE_D", 1, -1), (2613, 1690.6)), ("XPDR G bout", ext("EQ_XPDR_VENTRE_G", 1, -1), (2630, 1750))):
    print("%-16s %6.1f %6.1f" % (n, *(cam("fbnv", X)[0] - np.array(u))))
