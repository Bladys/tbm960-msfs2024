from rayons import *
np.set_printoptions(suppress=True, precision=2)
f, p, o = S.camera("dga"); print("camera", o); K = (1155 - 858) / 1700; B = (858, 1187); z = lambda u, v: (B[0] + u * K, B[1] + v * K)
print("echelle px/in vers (143, 0, -160):", np.linalg.norm(p([[143, 0, -160.]]) - p([[144, 0, -160.]])))
pts = dict(nez_pied=(337, 398), trou1=(724, 653), trou2=(1221, 1108), arriere_haut=(1306, 1163), arriere_bas=(1300, 1214))
R = {k: rayon(p, o, z(*v)) for k, v in pts.items()}
b = sur_peau(o, R["arriere_bas"]); print("pied arriere sur la peau", b, "levre en x :", float(G.LEVRE(b[0])))
nz = sur_peau(o, R["nez_pied"]); print("nez sur la peau", nz)
for k in ("arriere_haut", "trou1", "trou2"):
    for nom, xx in (("plan x = 143.2", None), ("plan tourne nez -> pied arriere", 1)):
        if xx is None: q = plan(o, R[k], 0, 143.2)
        else:   # plan vertical passant par nz et b
            t = b - nz; n = np.array([t[2], 0, -t[0]]); s = ((nz - o) @ n) / (R[k] @ n); q = o + s * R[k]
        print(k, nom, q, "hauteur au-dessus de la peau %.1f mm" % ((q[1] - G.y_haut(float(q[0]), float(q[2]))) * 25.4))
