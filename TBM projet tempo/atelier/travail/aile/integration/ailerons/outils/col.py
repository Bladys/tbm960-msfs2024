# encombrement de la peau autour des ferrures du spoiler, vu dans le repere de la ferrure (mm : X arriere, Y dehors) pour toute la course ; sert a dessiner les cols
import sys, math; sys.path[:0] = [sys.argv[1]]
import numpy as np, cotes_aile as G, mouv_aile_gauchissement as K
def rep(x):
    z = K.AXE_SPOILER; t = np.array([0, float(G.y_haut(x, G.SPOILER_AR(x)) - G.y_haut(x, G.SPOILER_AV(x))), float(G.SPOILER_AR(x) - G.SPOILER_AV(x))]); t = K.norme(t - (t @ z) * z); M = K.mat(K._axs(x), t, np.cross(z, t), z); return M
for x in (G.X_SPOILER_COMMANDE, G.X_SPOILER_APPUI):
    M = rep(x); I = np.linalg.inv(M); R15 = G.tourne_spoiler(G.SPOILER_REPOS)
    av = float(G.SPOILER_AV(x)); P = []
    # levre de la peau : face haute puis coin avant du logement et dessous de la levre
    for a, d in [(av + v, 0) for v in (1.2, .9, .6, .3, .1, 0)] + [(av, -.04), (av, -.06), (av + .3, -.06), (av + .9, -.06)]:
        P.append([x, float(G.y_haut(x, a)) + d, a])
    P = np.array(P); L = (P - M[:3, 3]) @ M[:3, :3] * 25.4
    print("x", x, "bord avant du logement dans le repere au repos (mm) :"); print(np.round(L[:, :2], 1).tolist())
    # panneau du logement du volet, longeron
    al = float(G.LONGERON_AR(x)); Q = np.array([[x, float(G.y_haut(x, a)) - .22 * float(G.y_haut(x, G.LEVRE_B(x)) - G.y_bas(x, G.LEVRE_B(x))) , a] for a in (al, av + 1, av, av - 1.5, float(G.SPOILER_AR(x)))]); q = (Q - M[:3, 3]) @ M[:3, :3] * 25.4; print("  dessous du panneau du logement :", np.round(q[:, :2], 1).tolist())
    for v in (-5, 0, 5, 10, 12, 15):
        T = G.tourne_spoiler(G.loi_spoiler(v)) @ R15 @ M; l = (P - T[:3, 3]) @ T[:3, :3] * 25.4; print("  aileron %3d spoiler %.1f : coin haut %s, coin bas %s" % (v, G.loi_spoiler(v), np.round(l[5, :2], 1).tolist(), np.round(l[7, :2], 1).tolist()))
