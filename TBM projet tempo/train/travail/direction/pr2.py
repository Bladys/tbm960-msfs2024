from profil_rev import *
q = np.load(D + (sys.argv[1] if len(sys.argv) > 1 else "pose_liaison.npz"))["q"]; YL, zb = K.DIR_LIAISON["y"], K.DIR_ARBRE["z"] + K.DIR_LIAISON["bras"]
def plan(P, e, s):
    C, d = rayons(q, P); t = (YL + e - C[1]) / d[:, 1]; X = C + d * t[:, None]; return np.c_[7.2 - s * X[:, 0], X[:, 2] - zb]
print("face proche, e = .46 (gauche puis droite) : s, hauteur")
for n, s, P in (("g", 1, dict(trou=(38,358.3), bout=(13.5,356), meplat_ht=(80,347), meplat_bs=(80,371.5), fin_meplat=(122,358), coin_h=(118.5,348), coin_b=(122,372), tr_g=(28.5,358), tr_d=(47.5,358), tr_h=(38,349.5), tr_b=(38,368.5))), ("d", -1, dict(trou=(904.8,358), bout=(926.5,355), meplat_ht=(860,348), meplat_bs=(860,371), fin_meplat=(824.5,358), coin_h=(826,348), coin_b=(823.5,371), tr_g=(894,357), tr_d=(914.5,357), tr_h=(904,347.5), tr_b=(904,369)))):
    for k, v in P.items(): print(n, k, np.round(plan([v], .46, s)[0], 3))
print("aretes hautes : proche (e .30) et lointaine (e -.46)")
for n, s, x in (("g", 1, 80), ("d", -1, 860)):
    yh = 334 if n == "g" else 334.7; print(n, "haut proche", np.round(plan([(x, yh)], .29, s)[0], 3), "bas proche", np.round(plan([(x, 378.3 if n == "g" else 377.6)], .29, s)[0], 3), "haut lointain", np.round(plan([(x, 322.3 if n == "g" else 323.3)], -.29, s)[0], 3), np.round(plan([(x, 322.3 if n == "g" else 323.3)], -.46, s)[0], 3), "dedans de la joue lointaine", np.round(plan([(x, 322.3)], -.27, s)[0], 3))
for n, s, P in (("g", 1, [(60, 330), (55,330.4), (47,331.5), (66,332)]), ("d", -1, [(886, 330), (878,332), (893,332)])): print(n, "bague lointaine", np.round(plan(P, -.27, s), 3).tolist())
C, d = rayons(q, [(158,350),(188,350),(189,350),(199.5,350),(203,350),(787,350),(757,350),(746,350)]); print("sur l'axe : filet, ecrou")
for v in d: t = (YL - C[1]) / v[1]; X = C + v * t; print(np.round(7.2 - abs(X[0]), 3))
