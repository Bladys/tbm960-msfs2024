"""profil de l'encadrement et de la porte ouverte dans le plan (u1, v1) du cordon"""
exec(open("cord2.py", encoding="utf-8").read().split("if __name__")[0]); w1 = np.cross(u1, v1)
for t in (.66, 1.0):
    EE = MK.etat(pilote=t); P = EE["PORTE_PILOTE"]
    for lib, noms, M in (("encadrement", FUS, None), ("porte", POR, P)):
        N = np.concatenate([x for _, x in nuage(noms, M, cen=A + 2.7 * u1, n=150000, ray=5)]); q = (N - A); s, h, w = q @ u1, q @ v1, q @ w1; ok = np.abs(w) < .13
        print("etat %.2f %s : s -> h de la matiere" % (t, lib))
        for a in np.arange(-.4, 6.0, .2):
            m = ok & (np.abs(s - a) < .1); H = np.sort(h[m]); 
            if len(H): c = np.nonzero(np.diff(H) > .12)[0]; i0 = np.r_[0, c + 1]; i1 = np.r_[c, len(H) - 1]; print("   s %4.1f : %s" % (a, "  ".join("%.2f..%.2f" % (H[i], H[j]) for i, j in zip(i0, i1) if H[i] < 2.5 and H[j] > -1.5)))
