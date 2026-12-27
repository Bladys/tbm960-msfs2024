import pickle, os, sys, numpy as np, geo as G
D = pickle.load(open(os.path.join(G.TRAV, "places.pkl"), "rb")); R, C, cap, tan, base = D["R"], D["C"], D["cap"], D["tan"], D["base"]
def montre(q, cle, n=14, titre=""):
    print("==", titre, q.sum()); I = np.flatnonzero(q); I = I[np.argsort(cle[I])]; vus = []
    for j in I:
        if any(np.linalg.norm(C[j] - v) < .018 for v in vus): continue
        vus.append(C[j]); x = R[j]; b = base[j]; print("  %.3f %.3f %.3f | cap %5.1f tan %5.1f | angle %4.1f dist %.3f | rot %2.0f %2.0f | vu %3.0f%% | av %4.0f cote %4.0f haut %4.0f | cmd %4.1f planche %4.0f volant %3.0f | %5.0f | corps %3.0f | socle %.2f %.2f %3.0f %.1f" % (*C[j], cap[j], tan[j], x[4], x[5], x[2], x[3], 100 * x[6], *x[7:10], *x[11:14], x[14], x[15] * 1000, b[4], b[5], b[6], b[3]))
        if len(vus) >= n: break
PFD, cmd, pl, vol, vu, haut, av, co = R[:, 10], R[:, 11], R[:, 12], R[:, 13], R[:, 6], R[:, 9], R[:, 7], R[:, 8]
montre((PFD == 0) & (cmd < .5), -vu, titre="le plus visible, sans cacher ecran ni commande")
montre((PFD == 0) & (cmd < .5) & (haut < 1), -vu, titre="idem, rien de cache dehors au-dessus de -12 deg")
montre((PFD == 0) & (cmd < .5) & (haut < 60), -vu, titre="idem, moins de 60 deg2 caches au-dessus de -12 deg")
montre((PFD == 0) & (cmd < 15) & (haut < 1) & (pl < 60), -vu, titre="commandes un peu cachees")
